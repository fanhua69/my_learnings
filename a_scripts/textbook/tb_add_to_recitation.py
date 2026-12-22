#!/usr/bin/env python3
"""Append a selected passage to the recitation book (记忆本/背诵本).

Usage (called by the VS Code extension right-click menu 加入记忆本):
  echo "<selected text>" | python3 tb_add_to_recitation.py \
      --chapter 1_cpp --section 1.1_继承与多态.md \
      --title "问题标题" --source textbooks/.../某节.md

The card is appended to recitation/<chapter>/<section>, creating the
chapter/section (with its 介绍 file) when missing.
"""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import argparse
import re
import subprocess
import uuid
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from util_uuid import find_uuid_in_file, md_uuid_comment, new_uuid

ROOT = Path(__file__).resolve().parents[2] / "0_textbooks"  # Learning/0_textbooks
RECITATION = ROOT / "0tg_recitation" / "0t_recitation"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapter", required=True, help="课程目录名，如 1_cpp")
    ap.add_argument("--section", required=True, help="部分文件名，如 1.1_继承与多态.md")
    ap.add_argument("--title", required=True, help="卡片问题标题")
    ap.add_argument("--source", default="", help="出处相对路径")
    args = ap.parse_args()

    text = sys.stdin.read().strip()
    if not text:
        print("错误: 选中内容为空", file=sys.stderr)
        return 1

    chapter_dir = RECITATION / args.chapter
    chapter_dir.mkdir(parents=True, exist_ok=True)

    # 章介绍文件，如 1.0_介绍.md
    num = args.chapter.split("_", 1)[0]
    intro = chapter_dir / f"{num}.0_介绍.md"
    if not intro.exists():
        name = args.chapter.split("_", 1)[1] if "_" in args.chapter else args.chapter
        intro.write_text(f"{md_uuid_comment(new_uuid())}\n\n# {num} {name}\n\n**介绍**: {name} 需要背诵的重要内容。\n",
                         encoding="utf-8")

    section = chapter_dir / args.section
    section_existed = section.exists()
    if not section.exists():
        title = args.section[:-3] if args.section.endswith(".md") else args.section
        section.write_text(f"{md_uuid_comment(new_uuid())}\n\n# {title}\n\n**介绍**: {title} 背诵卡。\n", encoding="utf-8")

    card = f"\n## {args.title}\n"
    if args.source:
        src = ROOT / args.source
        found = find_uuid_in_file(src) if src.exists() else ""
        if found:
            card += f"出处：[{Path(args.source).stem}](@tb:{found})\n"
    card += f"\n<details>\n<summary>答案</summary>\n\n{text}\n\n</details>\n"

    # Dedupe: same title and same selected text already in this
    # section file means this passage was added before; do not
    # append a second identical card.
    existing = section.read_text(encoding="utf-8")
    if f"## {args.title}" in existing and text in existing:
        print(f"已在记忆本中，未重复加入: {section.relative_to(ROOT)}")
        return 0

    with section.open("a", encoding="utf-8") as f:
        f.write(card)
    print(f"已加入记忆本: {section.relative_to(ROOT)}")
    if section_existed:
        # 往已存在的文件加了新卡后，对记忆本跑 cc，
        # 重建该文件的目录/导航（cc 以记忆本为根）。
        cc = Path(__file__).parent / "tb_check_links.py"
        r = subprocess.run([sys.executable, str(cc), str(RECITATION)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            print(f"已对记忆本运行 cc: {section.name}")
        else:
            print(f"cc 运行失败: {r.stderr.strip().splitlines()[-1:]}",
                  file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
