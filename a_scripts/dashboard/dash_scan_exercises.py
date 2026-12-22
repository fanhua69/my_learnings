#!/usr/bin/env python3
"""Full scan: create ~/Exercises/dashboard/data.js (only if missing
or --force). Afterwards dash_update_exercises_record.py maintains it."""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from dash_exercises_common import (DATA, MAX_RECORDS, ROOT, SKIP_DIRS,
                                        count_files, find_project_root,
                                        iter_files, save_data)


def main() -> None:
    if DATA.exists() and "--force" not in sys.argv:
        print(f"exercises dashboard data exists, skip scan: {DATA} (use --force)")
        return
    books = []
    for cat in sorted(p for p in ROOT.iterdir()
                      if p.is_dir() and p.name not in SKIP_DIRS
                      and not p.name.startswith(".")):
        files = sorted(((p.stat().st_mtime, p) for p in iter_files(cat)),
                       reverse=True)
        if not files:
            continue
        recent = [{
            "title": p.name,
            "path": str(p.relative_to(ROOT)),
            "abs": str(p),
            "project_root": find_project_root(p),
            "date": datetime.fromtimestamp(m).strftime("%Y-%m-%d"),
        } for m, p in files[:MAX_RECORDS]]
        books.append({
            "name": cat.name, "root": str(cat), "count": count_files(cat),
            "recent": recent, "recent_date": recent[0]["date"],
            "recent_mtime": files[0][0],
        })
    books.sort(key=lambda b: b["recent_mtime"], reverse=True)
    save_data({"books": books})
    print(f"exercises dashboard data: {len(books)} categories -> {DATA}")


if __name__ == "__main__":
    main()
