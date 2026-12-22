#!/usr/bin/env python3
"""Full scan: create ~/Exercises/0_cpp/dashboard/data.js.

Only runs when data.js does not exist yet, or with --force.
Afterwards dash_update_cpp_record.py maintains it incrementally.
"""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from dash_cpp_common import (CODES, DATA, MAX_RECORDS, ROOT,
                                  count_cpp, find_project_root, save_data)


def main() -> None:
    if DATA.exists() and "--force" not in sys.argv:
        print(f"cpp dashboard data exists, skip scan: {DATA} (use --force to rebuild)")
        return
    books = []
    categories = [CODES] + sorted(p for p in CODES.iterdir() if p.is_dir())
    for cat in categories:
        files = []
        for dirpath, dirnames, filenames in os.walk(cat):
            if cat == CODES:
                dirnames[:] = []  # top level only; subdirs are own categories
            for f in filenames:
                if f.endswith(".cpp"):
                    p = Path(dirpath) / f
                    files.append((p.stat().st_mtime, p))
        if not files:
            continue
        files.sort(reverse=True)
        recent = [{
            "title": p.stem,
            "path": str(p.relative_to(ROOT)),
            "abs": str(p),
            "project_root": find_project_root(p),
            "date": datetime.fromtimestamp(m).strftime("%Y-%m-%d"),
        } for m, p in files[:MAX_RECORDS]]
        books.append({
            "name": "codes" if cat == CODES else cat.name,
            "root": str(cat),
            "count": count_cpp(cat) if cat != CODES else len(files),
            "recent": recent,
            "recent_date": recent[0]["date"],
            "recent_mtime": files[0][0],
        })
    books.sort(key=lambda b: b["recent_mtime"], reverse=True)
    save_data({"books": books})
    print(f"cpp dashboard data: {len(books)} categories -> {DATA}")


if __name__ == "__main__":
    main()
