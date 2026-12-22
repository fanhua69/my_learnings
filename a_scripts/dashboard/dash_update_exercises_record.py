#!/usr/bin/env python3
"""Add/update one record in the Exercises dashboard data.js on save."""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from dash_exercises_common import (DATA, EXTS, MAX_RECORDS, ROOT,
                                        category_of, count_files,
                                        find_project_root, load_data, save_data)


def main() -> int:
    if len(sys.argv) < 2:
        return 1
    changed = Path(sys.argv[1]).resolve()
    if not DATA.exists():
        subprocess.run([sys.executable, str(
            Path(__file__).parent / "dash_scan_exercises.py")], check=False)
        return 0
    if changed.suffix.lower() not in EXTS and changed.name != "CMakeLists.txt":
        return 0
    cat = category_of(changed)
    if cat is None:
        return 0
    data = load_data()
    book = next((b for b in data["books"] if b["root"] == str(cat)), None)
    if book is None:
        book = {"name": cat.name, "root": str(cat), "count": 0, "recent": []}
        data["books"].append(book)
    mtime = (datetime.now().timestamp() if '--opened' in sys.argv
             else changed.stat().st_mtime if changed.exists()
             else datetime.now().timestamp())
    rel = str(changed.relative_to(ROOT))
    record = {"title": changed.name, "path": rel, "abs": str(changed),
              "project_root": find_project_root(changed),
              "date": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")}
    book["recent"] = [r for r in book["recent"] if r["path"] != rel]
    book["recent"].insert(0, record)
    book["recent"] = book["recent"][:MAX_RECORDS]
    book["recent_date"] = record["date"]
    book["recent_mtime"] = mtime
    book["count"] = count_files(cat)
    data["books"].sort(key=lambda b: b.get("recent_mtime", 0), reverse=True)
    save_data(data)
    print(f"exercises dashboard record updated: {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
