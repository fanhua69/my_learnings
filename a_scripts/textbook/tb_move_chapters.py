#!/usr/bin/env python3
"""
tb_move_chapters.py - Move one or a range of numbered sections.

Usage:
    python3 tb_move_chapters.py 1.10 1.2
    python3 tb_move_chapters.py 1.01-1.20 1.60
    python3 tb_move_chapters.py 1.01-1.20 1.60 --dry-run

Directories keep their existing names; section numbers are not changed.
Source sections may be directories or Markdown files; the target must be a
directory. Run the script from the textbook root or another directory that
contains all source and target sections.
"""

from __future__ import annotations
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)

import argparse
import re
import shutil
import sys
from pathlib import Path

from util_book_paths import find_book_root, find_section_entries
from util_chapter_numbers import (
    parse_section_number,
    validate_section_number,
    validate_sibling_range,
)
from util_index_paths import normalize_index_filenames
from util_markdown_titles import remove_question_marks_from_name


NUMBERED_DIR_RE = re.compile(r"^(\d+(?:\.\d+)*)_(.+)$")


def parse_number(value: str) -> str:
    value = value.strip()
    if "_" in value:
        match = NUMBERED_DIR_RE.match(value)
        if not match:
            raise ValueError(f"无法解析章节目录名: {value!r}")
        value = match.group(1)
    try:
        validate_section_number(value)
    except ValueError:
        raise ValueError(
            f"无法解析章节编号: {value!r}\n"
            "正确格式例如: 1.10 或 1.60_xxx"
        )
    return value


def parse_source(value: str) -> list[str]:
    value = value.strip()
    if "-" not in value:
        return [parse_number(value)]

    parts = value.split("-")
    if len(parts) != 2:
        raise ValueError(
            f"无法解析编号范围: {value!r}（例如: 1.01-1.20）"
        )

    start = parse_number(parts[0])
    end = parse_number(parts[1])
    start_parts_tuple, end_parts_tuple = validate_sibling_range(start, end)
    start_parts = list(start_parts_tuple)
    end_parts = list(end_parts_tuple)
    prefix = start_parts[:-1]

    first = start_parts[-1]
    last = end_parts[-1]

    width = max(
        len(start.split(".")[-1]),
        len(end.split(".")[-1]),
    )

    result = []
    for number in range(first, last + 1):
        parts_out = prefix + [number]
        text_parts = [str(part) for part in parts_out[:-1]]
        text_parts.append(str(parts_out[-1]).zfill(width))
        result.append(".".join(text_parts))
    return result


def number_parts(number: str) -> list[int]:
    return list(parse_section_number(number))


def find_chapter(
    root: Path,
    number: str,
    *,
    require_directory: bool = False,
) -> Path:
    matches = [
        path
        for path, kind in find_section_entries(root, number)
        if not require_directory or kind == "directory"
    ]
    if not matches:
        entry_kind = "章节目录" if require_directory else "章节或 Markdown 文件"
        raise FileNotFoundError(f"找不到编号为 {number} 的{entry_kind}")
    if len(matches) > 1:
        locations = "\n".join(f"  {path}" for path in matches)
        raise RuntimeError(
            f"编号 {number} 对应多个章节目录:\n{locations}"
        )
    return matches[0]


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def tb_move_chapters(
    root: Path,
    source_spec: str,
    target_spec: str,
    dry_run: bool = False,
    force: bool = False,
) -> None:
    root = root.resolve()
    source_numbers = parse_source(source_spec)
    target_number = parse_number(target_spec)

    sources = [find_chapter(root, number) for number in source_numbers]
    target = find_chapter(root, target_number, require_directory=True)

    source_parents = {path.parent.resolve() for path in sources}
    if len(source_parents) != 1:
        raise ValueError("源章节必须位于同一个父目录下")

    for source in sources:
        if target.resolve() == source.resolve():
            raise ValueError("不能把章节移动到自身")
        if is_within(target.resolve(), source.resolve()):
            raise ValueError("不能把章节移动到自己的子目录中")

    target_children = {
        child.name: child
        for child in target.iterdir()
    }
    collisions = [
        remove_question_marks_from_name(source.name)
        for source in sources
        if remove_question_marks_from_name(source.name) in target_children
    ]
    if collisions:
        names = ", ".join(collisions)
        raise FileExistsError(f"目标目录中已存在同名章节: {names}")
    destinations = [
        remove_question_marks_from_name(source.name) for source in sources
    ]
    if len(set(destinations)) != len(destinations):
        raise FileExistsError("多个源章节会映射到同一个目标名称，未移动任何文件。")

    print(f"源范围  : {source_spec}")
    print(f"目标章节: {target.name}")
    print(f"目标目录: {target}")
    print(f"移动节数: {len(sources)}")
    print()

    for source in sources:
        print(
            f"  {source.name}  ->  "
            f"{target.name}/{remove_question_marks_from_name(source.name)}"
        )
    print()

    if not dry_run and not force:
        answer = input("确认移动？输入 yes 继续: ").strip().lower()
        if answer != "yes":
            print("已取消。")
            return

    if not dry_run:
        normalize_index_filenames(find_book_root(root))

    if dry_run:
        for source in sources:
            destination = target / remove_question_marks_from_name(source.name)
            print(f"[DRY] 移动: {source}  ->  {destination}")
    else:
        moved: list[tuple[Path, Path]] = []
        try:
            for source in sources:
                destination = target / remove_question_marks_from_name(source.name)
                shutil.move(str(source), str(destination))
                moved.append((source, destination))
                print(f"已移动: {source}  ->  {destination}")
        except OSError:
            rollback_errors: list[str] = []
            for source, destination in reversed(moved):
                try:
                    shutil.move(str(destination), str(source))
                except OSError as rollback_error:
                    rollback_errors.append(f"{destination} -> {source}: {rollback_error}")
            if rollback_errors:
                raise OSError(
                    "移动失败且部分回滚失败:\n" + "\n".join(rollback_errors)
                )
            raise

    if dry_run:
        print("\n预览完成，未修改磁盘。")
    else:
        print("\n移动完成。")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="移动一个或一串编号章节到指定章节目录下",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "source",
        help='源编号或编号范围，例如 "1.10" 或 "1.01-1.20"',
    )
    parser.add_argument(
        "target",
        help='目标编号或完整目录名，例如 "1.60" 或 "1.60_xxx"',
    )
    parser.add_argument("--dry-run", action="store_true", help="只预览，不修改")
    parser.add_argument("--force", action="store_true", help="跳过确认")

    args = parser.parse_args()

    try:
        tb_move_chapters(
            root=Path.cwd(),
            source_spec=args.source,
            target_spec=args.target,
            dry_run=args.dry_run,
            force=args.force,
        )
    except (ValueError, OSError, RuntimeError) as error:
        print(f"\n错误: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
