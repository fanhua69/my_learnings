#!/usr/bin/env python3
"""Full scan: create dashboard/data.js (100 records per book).

data.js is the persistent database, maintained incrementally by
dash_update_record.py on each save. This full scan only runs
when data.js does not exist yet, or with --force (e.g. it was lost).
"""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import json
import re
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from util_uuid import find_uuid_in_file as file_uuid

ROOT = Path.home() / "Learning" / "0_textbooks"
TEXTBOOKS = ROOT / "textbooks"
RECITATION = ROOT / "recitation"
OUT = Path.home() / "Learning" / "c_dashboards" / "textbook" / "data.js"
SKIP_DIRS = {".removed", ".original", ".git"}
_split_list = OUT.parent / ".split_files.txt"
SPLIT_FILES = set(_split_list.read_text(encoding="utf-8").splitlines()) \
    if _split_list.exists() else set()



def is_book_root(path: Path) -> bool:
    return (path / "00_大纲.md").exists() or (path / "0_大纲.md").exists()


def scan_book(book: Path, group: str) -> dict:
    files = []
    for dirpath, dirnames, filenames in os.walk(book):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if name.endswith(".md"):
                p = Path(dirpath) / name
                files.append((p.stat().st_mtime, p))
    files.sort(key=lambda x: x[0], reverse=True)
    recent = []
    for mtime, p in files:
        if "大纲" in p.name or p.name.endswith("_介绍.md"):
            continue
        if str(p.resolve()) in SPLIT_FILES:
            continue  # 拆分出来的文件不进仪表盘
        recent.append({
            "title": p.stem,
            "path": str(p.relative_to(ROOT)),
            "abs": str(p),
            "uuid": file_uuid(p),
            "date": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d"),
        })
        if len(recent) == 100:
            break
    return {
        "name": book.name,
        "root": str(book),
        "group": group,
        "count": len(files),
        "recent_date": recent[0]["date"] if recent else "",
        "recent_mtime": files[0][0] if files else 0,
        "recent": recent,
    }


def main() -> None:
    if OUT.exists() and "--force" not in sys.argv:
        print(f"dashboard data exists, skip scan: {OUT} (use --force to rebuild)")
        return
    books = []
    if TEXTBOOKS.exists():
        for group in sorted(TEXTBOOKS.iterdir()):
            if not group.is_dir():
                continue
            for book in sorted(group.iterdir()):
                if book.is_dir() and is_book_root(book):
                    books.append(scan_book(book, group.name))
    books.sort(key=lambda b: b["recent_mtime"], reverse=True)

    cards = 0
    chapters = []
    if RECITATION.exists():
        for chapter in sorted(RECITATION.iterdir()):
            if chapter.is_dir():
                chapters.append(chapter.name)
                for md in chapter.glob("*.md"):
                    if not md.name.endswith("_介绍.md"):
                        cards += md.read_text(encoding="utf-8", errors="ignore").count("<details>")

    data = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_books": len(books),
        "total_files": sum(b["count"] for b in books),
        "books": books,
        "recitation": {"chapters": chapters, "cards": cards, "root": str(RECITATION)},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        "window.TEXTBOOK_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )
    print(f"dashboard data: {data['total_books']} books, {data['total_files']} md files -> {OUT}")


if __name__ == "__main__":
    main()
