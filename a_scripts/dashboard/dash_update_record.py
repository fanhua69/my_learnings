#!/usr/bin/env python3
"""Add/update one record in dashboard/data.js when a textbook file changes.

data.js is the persistent database: created once by dash_scan_textbooks.py,
then maintained incrementally here. Each book keeps at most 100 records,
newest first. If data.js is missing, fall back to a full scan.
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
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from util_uuid import find_uuid_in_file as file_uuid

ROOT = Path(__file__).resolve().parent.parent  # my_textbooks 根，相对脚本位置
DATA = Path.home() / "Learning" / "c_dashboards" / KIND / "data.js"
MAX_RECORDS = 100



def load_data() -> dict:
    text = DATA.read_text(encoding="utf-8")
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def save_data(data: dict) -> None:
    data["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data["total_books"] = len(data["books"])
    data["total_files"] = sum(b["count"] for b in data["books"])
    DATA.write_text(
        "window.TEXTBOOK_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )


def repair_stale_records(data: dict) -> bool:
    """记录指向的文件被拆分成目录时，改指到目录里的介绍文件；
    文件真没了就删掉这条记录。"""
    changed_any = False
    for book in data["books"]:
        kept = []
        for r in book["recent"]:
            target = Path(r["abs"])
            if target.exists():
                kept.append(r)
                continue
            changed_any = True
            folder = target.with_suffix("")
            intro = None
            if folder.is_dir():
                intros = sorted(folder.glob("*_介绍.md"))
                intro = intros[0] if intros else None
            if intro:
                r = dict(r)
                r["abs"] = str(intro)
                r["path"] = str(intro.relative_to(ROOT))
                kept.append(r)
        book["recent"] = kept
    return changed_any


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: dash_update_record.py <changed-file>", file=sys.stderr)
        return 1
    changed = Path(sys.argv[1]).resolve()
    # 无论什么文件：亲手改了保存、或打开看满 10 秒（--opened），都进仪表盘。
    if not DATA.exists():
        subprocess.run([sys.executable, str(ROOT / "scripts" / "dash_scan_textbooks.py")],
                       check=False)
        return 0
    data = load_data()
    repaired = repair_stale_records(data)
    if changed.suffix != ".md" or "大纲" in changed.name or changed.name.endswith("_介绍.md"):
        if repaired:
            save_data(data)
        return 0
    try:
        rel = str(changed.relative_to(ROOT))
    except ValueError:
        return 0

    book = None
    for b in data["books"]:
        if str(changed).startswith(b["root"] + os.sep):
            book = b
            break
    if book is None:
        return 0

    mtime = (datetime.now().timestamp() if '--opened' in sys.argv
             else changed.stat().st_mtime if changed.exists()
             else datetime.now().timestamp())
    record = {
        "title": changed.stem,
        "path": rel,
        "abs": str(changed),
        "uuid": file_uuid(changed),
        "date": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d"),
    }
    book["recent"] = [r for r in book["recent"] if r["path"] != rel]
    book["recent"].insert(0, record)
    book["recent"] = book["recent"][:MAX_RECORDS]
    book["recent_date"] = record["date"]
    book["recent_mtime"] = mtime
    book["count"] = sum(
        1 for dirpath, dirnames, filenames in os.walk(book["root"])
        if not any(d in dirpath for d in (".removed", ".original"))
        for f in filenames if f.endswith(".md")
    )
    data["books"].sort(key=lambda b: b.get("recent_mtime", 0), reverse=True)
    save_data(data)
    print(f"dashboard record updated: {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
