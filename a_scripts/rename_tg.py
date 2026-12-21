#!/usr/bin/env python3
"""Rename in ~/Learning/0_textbooks:
  ?TG_*  -> ?tg_*   (top level)
  ?T_*   -> ?t_*    (inside each group)
Usage: python3 rename_tg.py [--dry-run]
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path.home() / "Learning" / "0_textbooks"
DRY = "--dry-run" in sys.argv


def rename(src: Path, new_name: str) -> None:
    dst = src.parent / new_name
    if src.name == new_name:
        return
    if dst.exists() and not os.path.samefile(dst, src):
        print(f"skip exists: {dst}")
        return
    print(f"{src.relative_to(ROOT)} -> {new_name}")
    if not DRY:
        tmp = src.parent / (new_name + ".renaming-tmp")
        src.rename(tmp)
        tmp.rename(dst)


def main() -> int:
    for group in sorted(ROOT.iterdir()):
        if not group.is_dir():
            continue
        # inside first: ?T_* -> ?t_*
        for child in sorted(group.iterdir()):
            m = re.match(r"^(.)T_(.*)$", child.name)
            if m:
                rename(child, f"{m.group(1)}t_{m.group(2)}")
        # then group itself: ?TG_* -> ?tg_*
        m = re.match(r"^(.)TG_(.*)$", group.name)
        if m:
            rename(group, f"{m.group(1)}tg_{m.group(2)}")
            continue
        m = re.match(r"^(.)T_(.*)$", group.name)
        if m:
            rename(group, f"{m.group(1)}t_{m.group(2)}")
    print("dry-run, nothing renamed" if DRY else "done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
