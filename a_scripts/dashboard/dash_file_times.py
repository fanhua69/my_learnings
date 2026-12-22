#!/usr/bin/env python3
"""Write file modification times for the cloud dashboard.

Git does not store file mtimes, so this manifest carries them to
GitHub: c_dashboards/file_times.json maps each file (path relative
to ~/Learning) to its local modification time (ISO 8601).

Scans 0_textbooks (*.md) and 1_exercises (code/text files), using
the same skip rules as dash_scan.py. Run by .githooks/pre-commit
before every commit; can also be run by hand:

    python3 ~/Learning/a_scripts/dashboard/dash_file_times.py

If no file time changed, the manifest is left untouched so a
commit with no content change does not dirty the tree.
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
OUT = LEARNING / "c_dashboards" / "file_times.json"
SKIP_DIRS = {".git", ".removed", ".original", "build", "node_modules",
             "__pycache__", "venv", ".venv", ".idea", ".vscode",
             "target", "bin", "obj"}
TEXTBOOK_EXTS = {".md"}
EXERCISE_EXTS = {".cpp", ".h", ".hpp", ".c", ".py", ".md", ".txt",
                 ".sh", ".rs", ".java", ".cs", ".sql", ".cmake",
                 ".json", ".toml", ".yaml", ".yml"}


def scan(root: Path, exts: set, files: dict) -> None:
    if not root.exists():
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            if name.startswith("."):
                continue
            p = Path(dirpath) / name
            if p.suffix.lower() not in exts:
                continue
            mtime = datetime.fromtimestamp(p.stat().st_mtime).astimezone()
            files[str(p.relative_to(LEARNING))] = mtime.isoformat(
                timespec="seconds")


def main() -> int:
    files = {}
    scan(LEARNING / "0_textbooks", TEXTBOOK_EXTS, files)
    scan(LEARNING / "1_exercises", EXERCISE_EXTS, files)
    files = dict(sorted(files.items()))

    if OUT.exists():
        try:
            old = json.loads(OUT.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            old = {}
        if old.get("files") == files:
            print(f"file times unchanged: {len(files)} files")
            print(f"-> {OUT}")
            return 0

    data = {
        "generated_at": datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "files": files,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False,
                              separators=(",", ":"), sort_keys=True) + "\n",
                   encoding="utf-8")
    print(f"file times: {len(files)} files")
    print(f"-> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
