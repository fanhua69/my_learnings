#!/usr/bin/env python3
"""Write sorted file modification times for the cloud dashboard.

Git does not store file mtimes, so this manifest carries them to
GitHub: c_dashboards/file_times.json.

Sorted locally so the cloud dashboard just takes the data:
- "books": textbooks (dirs under 0_textbooks containing
  00_大纲.md / 0_大纲.md), sorted by latest file change, newest
  first. Each book keeps only its 10 most recently changed files,
  sorted newest first; "path" is relative to the book dir.
- "recitation": the recitation book, same shape, or null.
- "exercises": one entry per top-level dir under 1_exercises,
  sorted by latest change, each with its top 10 files.
- "other": textbook files outside any book, top 10.

Run by .githooks/pre-commit before every commit; can also be run
by hand:

    python3 ~/Learning/a_scripts/dashboard/dash_file_times.py

If nothing changed, the manifest is left untouched so a commit
with no content change does not dirty the tree.
"""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import json
import os
import sys
from datetime import datetime
from pathlib import Path

LEARNING = Path(os.environ.get("DASH_LEARNING_ROOT",
                               Path.home() / "Learning"))
OUT = LEARNING / "c_dashboards" / "file_times.json"
TOP_N = 10
SKIP_DIRS = {".git", ".removed", ".original", "build", "node_modules",
             "__pycache__", "venv", ".venv", ".idea", ".vscode",
             "target", "bin", "obj"}
TEXTBOOK_EXTS = {".md"}
EXERCISE_EXTS = {".cpp", ".h", ".hpp", ".c", ".py", ".md", ".txt",
                 ".sh", ".rs", ".java", ".cs", ".sql", ".cmake",
                 ".json", ".toml", ".yaml", ".yml"}
OUTLINE_NAMES = {"00_大纲.md", "0_大纲.md"}
EXERCISE_SKIP_FILES = {"main.cpp"}  # scp-generated entry, not an exercise


def walk_files(root: Path, exts: set, skip_files=frozenset()):
    """Yield (path, mtime_iso) under root, skipping junk dirs."""
    if not root.exists():
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            if name.startswith(".") or name in skip_files:
                continue
            p = Path(dirpath) / name
            if p.suffix.lower() not in exts:
                continue
            mtime = datetime.fromtimestamp(
                p.stat().st_mtime).astimezone()
            yield p, mtime.isoformat(timespec="seconds")


def group_entry(key: str, base: Path, items: list) -> dict:
    """items: [(path, mtime)] -> sorted top-10 entry."""
    items.sort(key=lambda it: it[1], reverse=True)
    return {
        key: str(base.relative_to(LEARNING)),
        "latest": items[0][1] if items else None,
        "count": len(items),
        "files": [{"path": str(p.relative_to(base)), "mtime": m}
                  for p, m in items[:TOP_N]],
    }


def find_books(root: Path) -> list:
    """Book dirs: contain an outline; do not descend into a book."""
    books = []
    if not root.exists():
        return books
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_DIRS and not d.startswith(".")]
        if OUTLINE_NAMES & set(filenames):
            books.append(Path(dirpath))
            dirnames[:] = []
    return books


def main() -> int:
    textbooks = LEARNING / "0_textbooks"
    recitation_dir = textbooks / "0tg_recitation" / "0t_recitation"

    book_items = {}
    other_items = []
    recitation_items = []
    books = find_books(textbooks)
    book_set = set(books)
    for p, m in walk_files(textbooks, TEXTBOOK_EXTS):
        owner = None
        for parent in p.parents:
            if parent in book_set:
                owner = parent
                break
            if parent == textbooks:
                break
        if owner is None:
            other_items.append((p, m))
        elif owner == recitation_dir:
            recitation_items.append((p, m))
        else:
            book_items.setdefault(owner, []).append((p, m))

    book_entries = [group_entry("book", b, book_items.get(b, []))
                    for b in books if b != recitation_dir]
    book_entries.sort(key=lambda e: e["latest"] or "", reverse=True)

    exercise_entries = []
    exercises = LEARNING / "1_exercises"
    if exercises.exists():
        for sub in sorted(exercises.iterdir()):
            if not sub.is_dir() or sub.name in SKIP_DIRS \
                    or sub.name.startswith("."):
                continue
            items = list(walk_files(sub, EXERCISE_EXTS,
                                    EXERCISE_SKIP_FILES))
            if items:
                exercise_entries.append(
                    group_entry("dir", sub, items))
    exercise_entries.sort(key=lambda e: e["latest"] or "",
                          reverse=True)

    data = {
        "books": book_entries,
        "recitation": (group_entry("book", recitation_dir,
                                   recitation_items)
                       if recitation_items else None),
        "exercises": exercise_entries,
        "other": (group_entry("dir", textbooks, other_items)
                  if other_items else None),
    }

    if OUT.exists() and OUT.stat().st_size > 0:
        try:
            old = json.loads(OUT.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            old = None
        if isinstance(old, dict):
            old.pop("generated_at", None)
        if isinstance(old, dict) and old and old == data:
            print("file times unchanged")
            print(f"-> {OUT}")
            return 0

    data = {"generated_at": datetime.now().astimezone().isoformat(
        timespec="seconds"), **data}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False,
                              separators=(",", ":")) + "\n",
                   encoding="utf-8")
    tmp.replace(OUT)
    kept = sum(len(e["files"]) for e in book_entries) \
        + sum(len(e["files"]) for e in exercise_entries)
    print(f"file times: {len(book_entries)} books, "
          f"{kept} files kept (top {TOP_N} each)")
    print(f"-> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
