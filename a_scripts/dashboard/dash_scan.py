#!/usr/bin/env python3
"""One dashboard for ~/Learning: recent changes in 0_textbooks and
1_exercises. Writes ~/Learning/c_dashboards/data.js.

Usage: python3 dash_scan.py [--force]
Without --force it still rescans (scan is fast, only stat calls).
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

LEARNING = Path.home() / "Learning"
OUT = LEARNING / "c_dashboards" / "data.js"
SKIP_DIRS = {".git", ".removed", ".original", "build", "node_modules",
             "__pycache__", "venv", ".venv", ".idea", ".vscode",
             "target", "bin", "obj"}
TEXTBOOK_EXTS = {".md"}
EXERCISE_EXTS = {".cpp", ".h", ".hpp", ".c", ".py", ".md", ".txt",
                 ".sh", ".rs", ".java", ".cs", ".sql", ".cmake",
                 ".json", ".toml", ".yaml", ".yml"}
MAX_PER_GROUP = 100
EXERCISE_SKIP_FILES = {"main.cpp"}  # scp-generated entry, not an exercise


def scan(root: Path, exts: set) -> list:
    """Groups = first-level dirs under root; recent files per group."""
    groups = []
    if not root.exists():
        return groups
    for group in sorted(p for p in root.iterdir() if p.is_dir()):
        if group.name in SKIP_DIRS or group.name.startswith("."):
            continue
        files = []
        for dirpath, dirnames, filenames in os.walk(group):
            dirnames[:] = [d for d in dirnames
                           if d not in SKIP_DIRS and not d.startswith(".")]
            for name in filenames:
                if name in EXERCISE_SKIP_FILES:
                    continue
                p = Path(dirpath) / name
                if p.suffix.lower() in exts:
                    files.append((p.stat().st_mtime, p))
        if not files:
            continue
        files.sort(key=lambda x: x[0], reverse=True)
        recent = [{
            "title": p.stem,
            "path": str(p.relative_to(LEARNING)),
            "abs": str(p),
            "root": str(group),
            "date": datetime.fromtimestamp(m).strftime("%Y-%m-%d %H:%M"),
            "mtime": m,
        } for m, p in files[:MAX_PER_GROUP]]
        groups.append({
            "name": group.name,
            "root": str(group),
            "count": len(files),
            "recent_mtime": files[0][0],
            "recent": recent,
        })
    groups.sort(key=lambda g: g["recent_mtime"], reverse=True)
    return groups


def scan_textbooks() -> list:
    """Books = dirs under 0_textbooks containing 00_大纲.md."""
    root = LEARNING / "0_textbooks"
    books = []
    if not root.exists():
        return books
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_DIRS and not d.startswith(".")]
        if "00_大纲.md" not in filenames and "0_大纲.md" not in filenames:
            continue
        book = Path(dirpath)
        files = []
        for dp, dns, fns in os.walk(book):
            dns[:] = [d for d in dns
                      if d not in SKIP_DIRS and not d.startswith(".")]
            for name in fns:
                f = Path(dp) / name
                if f.suffix.lower() in TEXTBOOK_EXTS:
                    files.append((f.stat().st_mtime, f))
        files.sort(key=lambda x: x[0], reverse=True)
        recent = [{
            "title": f.stem,
            "path": str(f.relative_to(LEARNING)),
            "abs": str(f),
            "root": str(book),
            "date": datetime.fromtimestamp(m).strftime("%Y-%m-%d %H:%M"),
            "mtime": m,
        } for m, f in files[:MAX_PER_GROUP]]
        books.append({
            "name": book.name,
            "group": book.parent.name,
            "root": str(book),
            "count": len(files),
            "recent_mtime": files[0][0] if files else 0,
            "recent": recent,
        })
        dirnames[:] = []  # do not descend into a book looking for books
    books.sort(key=lambda b: b["recent_mtime"], reverse=True)
    return books


def main() -> int:
    textbooks = scan_textbooks()
    exercises = scan(LEARNING / "1_exercises", EXERCISE_EXTS)
    data = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "textbooks": textbooks,
        "exercises": exercises,
        "total_textbook_files": sum(g["count"] for g in textbooks),
        "total_exercise_files": sum(g["count"] for g in exercises),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("window.DASHBOARD_DATA = "
                   + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
                   encoding="utf-8")
    print(f"textbooks: {len(textbooks)} groups, "
          f"{data['total_textbook_files']} files")
    print(f"exercises: {len(exercises)} groups, "
          f"{data['total_exercise_files']} files")
    print(f"-> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
