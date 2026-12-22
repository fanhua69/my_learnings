#!/usr/bin/env python3
"""Recursively normalize numbered directories, files, and section indexes.

介绍文件存放在各节目录内，一律命名如 1.0_介绍.md、1.1.0_介绍.md
（英文教材也用介绍，不再用 *_index.md / *_INDEX.md，旧名会被
自动改名为 *_介绍.md），教材根目录的大纲为 0_大纲.md
（或 0_CONTENTS.md）。
目录及文件中的链接由 tb_check_links.py 负责更新。
目录名、文件名中的问号（? / ？）会被去掉，正文标题中的问号保留。
整理完成后，会把无子项且只有目录索引的叶子目录转换为同名 Markdown 文件。

Examples:
    1.01_Alpha
    1.02_Beta
        1.02.1_First
        1.02.2_Second
    Direct Markdown files are also sections:
        1.03_Notes.md
        1.04_Exercises.md

Usage:
    python3 tb_check_folders.py --dry-run
    python3 tb_check_folders.py
"""

from __future__ import annotations
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)

import argparse
import os
import re
import sys
from pathlib import Path

from util_book_paths import discover_book_roots
from util_chapter_numbers import parse_section_number
from tb_change_folder_to_file import change_folders_to_files
from util_index_paths import (
    contents_path,
    index_marker_parts,
    is_contents_marker_name,
    is_index_marker_or_legacy_name,
    normalize_index_filenames,
    section_index_path,
)
from util_markdown_titles import (
    remove_question_marks_from_name,
    strip_english_from_markdown_headings,
    strip_english_parentheticals,
)


NUMBERED_NAME_RE = re.compile(r"^(\d+(?:\.\d+)*)[_\s]+(.+)$")
LEADING_NUMBER_PREFIXES_RE = re.compile(r"^(?:\d+(?:\.\d+)*[_\s]+)+")


def number_parts(number: str) -> list[int]:
    return list(parse_section_number(number))


def parse_directory(directory: Path) -> tuple[str | None, str]:
    name = directory.name
    if directory.is_file() and name.lower().endswith(".md"):
        name = name[:-3]
    match = NUMBERED_NAME_RE.match(name)
    if not match:
        return None, remove_question_marks_from_name(
            strip_english_parentheticals(name)
        )
    suffix = LEADING_NUMBER_PREFIXES_RE.sub("", match.group(2))
    suffix = strip_english_parentheticals(suffix)
    # 目录名/文件名一律去掉问号（正文标题里的问号不动）。
    suffix = remove_question_marks_from_name(suffix)
    return match.group(1), suffix


def is_index_container_directory(root: Path, directory: Path) -> bool:
    number, _ = parse_directory(directory)
    if number is None or number_parts(number)[-1] != 0:
        return False
    # A legacy *_index.md still marks a zero container until it is
    # renamed to *_介绍.md, so the directory is not renumbered away.
    return any(
        entry.is_file() and is_index_marker_or_legacy_name(entry.name)
        for entry in directory.iterdir()
    )


def normalize_markdown_titles(root: Path, dry_run: bool) -> tuple[int, int]:
    processed = 0
    changed = 0
    print("正在检查 Markdown 标题中的中英文括号...", flush=True)

    for directory, subdirectories, filenames in os.walk(root):
        subdirectories[:] = [
            name
            for name in subdirectories
            if not name.startswith(".")
        ]
        for filename in filenames:
            path = Path(directory) / filename
            if (
                path.suffix.lower() != ".md"
                or path.name.startswith(".")
                or path.is_symlink()
            ):
                continue
            processed += 1
            if processed % 100 == 0:
                relative = path.relative_to(root).as_posix()
                print(
                    f"已检查 {processed} 个 Markdown 标题（当前：{relative}）...",
                    flush=True,
                )
            original = path.read_text(encoding="utf-8")
            normalized = strip_english_from_markdown_headings(original)
            if normalized == original:
                continue
            changed += 1
            relative = path.relative_to(root).as_posix()
            if dry_run:
                print(f"  [预览标题] {relative}")
            else:
                path.write_text(normalized, encoding="utf-8")
                print(f"  已精简标题: {relative}")

    print(
        f"标题检查完成：检查 {processed} 个 Markdown 文件，"
        f"{'将更新' if dry_run else '已更新'} {changed} 个文件。",
        flush=True,
    )
    return processed, changed


def sort_siblings(entries: list[Path]) -> list[Path]:
    def key(entry: Path) -> tuple:
        number, suffix = parse_directory(entry)
        if number:
            return (0, number_parts(number), suffix, entry.name.casefold(), entry.name)
        return (1, suffix.casefold(), entry.name.casefold(), entry.name)

    return sorted(entries, key=key)


def collect_renames(
    root: Path,
    *,
    show_progress: bool = False,
) -> list[tuple[Path, Path]]:
    renames: list[tuple[Path, Path]] = []
    scanned_entries = 0

    def visit(
        parent: Path,
        target_parent: Path,
        parent_number: str | None,
    ) -> None:
        nonlocal scanned_entries
        entries = [
            path
            for path in parent.iterdir()
            if (
                path.is_dir()
                and not path.is_symlink()
                and not path.name.startswith(".")
                and not (parent == root and path.name == "removed")
            )
            or (
                path.is_file()
                and path.suffix.lower() == ".md"
                and not is_contents_marker_name(path.name)
                and not is_index_marker_or_legacy_name(path.name)
                and not path.name.startswith(".")
            )
        ]
        index_directories = [
            entry
            for entry in entries
            if entry.is_dir() and is_index_container_directory(root, entry)
        ]
        ordered = sort_siblings(
            [entry for entry in entries if entry not in index_directories]
        )
        number_width = len(str(len(ordered)))

        for index, entry in enumerate(ordered, start=1):
            scanned_entries += 1
            if show_progress and scanned_entries % 100 == 0:
                location = parent.relative_to(root).as_posix() or "."
                print(
                    f"已分析 {scanned_entries} 个目录/文件（当前：{location}）...",
                    flush=True,
                )
            _, suffix = parse_directory(entry)
            suffix = suffix.replace(" ", "_")
            if parent_number:
                target_number = f"{parent_number}.{index:0{number_width}d}"
            else:
                target_number = f"{index:0{number_width}d}"

            if entry.is_dir():
                target_name = f"{target_number}_{suffix}"
                target = target_parent / target_name
                renames.append((entry, target))
                visit(entry, target, target_number)
            else:
                target_name = f"{target_number}_{suffix}.md"
                target = target_parent / target_name
                renames.append((entry, target))

        for entry in sort_siblings(index_directories):
            number, suffix = parse_directory(entry)
            if number is None:
                continue
            suffix = suffix.replace(" ", "_")
            target = target_parent / f"{number}_{suffix}"
            if entry != target:
                renames.append((entry, target))
            visit(entry, target, number)

        if parent == root:
            for entry in parent.iterdir():
                parts = entry.name.split("_", 1)
                if (
                    entry.is_file()
                    and len(parts) == 2
                    and parts[0].isdigit()
                    and is_contents_marker_name(entry.name)
                ):
                    suffix = parts[1]
                    target = target_parent / f"{0:0{number_width}d}_{suffix}"
                    if entry != target:
                        renames.append((entry, target))

    visit(root, root, None)
    return renames


def rename_safely(
    renames: list[tuple[Path, Path]],
    dry_run: bool,
) -> None:
    actual = [
        (old, target)
        for old, target in renames
        if old != target
    ]

    if not actual:
        print("所有子目录编号已经正确，无需修改。")
        return

    print(f"共发现 {len(actual)} 个目录需要重命名:\n")
    for old, target in actual:
        print(f"  {old}  ->  {target}")

    if dry_run:
        print("\n预览完成，未修改磁盘。")
        return

    sources = {old for old, _ in actual}
    targets = [target for _, target in actual]
    if len(targets) != len(set(targets)):
        raise FileExistsError("多个文件或目录映射到同一个重命名目标")
    for target in targets:
        if target.exists() and target not in sources:
            raise FileExistsError(f"重命名目标已存在: {target}")

    # Use temporary names so swaps and conflicts cannot overwrite one another.
    temp_paths: dict[Path, Path] = {}
    counter = 1

    staged: list[Path] = []
    committed: list[tuple[Path, Path]] = []
    try:
        for old, _ in sorted(actual, key=lambda item: len(item[0].parts), reverse=True):
            while True:
                temp = old.parent / f".__check_folder_names_tmp_{counter}"
                counter += 1
                if not temp.exists():
                    break
            old.rename(temp)
            temp_paths[old] = temp
            staged.append(old)

        # Restore in hierarchy order: parents first, then their descendants.
        for old, target in sorted(actual, key=lambda item: len(item[0].parts)):
            temp = temp_paths[old]
            target.parent.mkdir(parents=True, exist_ok=True)
            temp_source = target.parent / temp.name
            if not temp_source.exists():
                temp_source = temp
            temp_source.rename(target)
            committed.append((target, temp_source))
            print(f"  已重命名: {old.name}  ->  {target.name}")
    except OSError:
        rollback_errors: list[str] = []
        # Move committed entries back to temporary names before restoring the
        # original tree. Children are reversed before their parent folders.
        for target, temp_source in reversed(committed):
            try:
                if target.exists():
                    target.rename(temp_source)
            except OSError as rollback_error:
                rollback_errors.append(f"{target} -> {temp_source}: {rollback_error}")
        for old in sorted(staged, key=lambda path: len(path.parts)):
            temp = temp_paths[old]
            try:
                if temp.exists():
                    temp.rename(old)
            except OSError as rollback_error:
                rollback_errors.append(f"{temp} -> {old}: {rollback_error}")
        if rollback_errors:
            raise OSError(
                "批量重命名失败且部分回滚失败:\n" + "\n".join(rollback_errors)
            )
        raise


def normalize_index_files(root: Path, dry_run: bool) -> None:
    """Rename introduction files in place to *_介绍.md matching the
    section numbers (legacy *_index.md names included)."""
    if dry_run:
        for directory, subdirectories, files in os.walk(root):
            folder = Path(directory)
            subdirectories[:] = [
                name for name in subdirectories if name != ".removed"
            ]
            for filename in files:
                source = folder / filename
                if folder == root and filename in ("目录.md", "contents.md"):
                    destination = contents_path(root)
                elif folder != root and is_index_marker_or_legacy_name(filename):
                    marker = index_marker_parts(filename)
                    if marker is None:
                        continue
                    destination = section_index_path(root, folder, marker[1])
                else:
                    continue
                if source != destination:
                    print(f"  [预览重命名] {source} -> {destination}")
        return

    renamed = normalize_index_filenames(root)
    print(f"已规范化 {renamed} 个索引文件名")

def main() -> int:
    parser = argparse.ArgumentParser(
        description="递归整理章节编号和索引文件名",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只预览，不修改",
    )
    parser.add_argument(
        "--root",
        help="指定检查根目录；省略时自动根据教材目录标记文件查找书籍根目录",
    )
    args = parser.parse_args()

    if args.root is not None:
        roots = [Path(args.root).resolve()]
    else:
        try:
            roots = discover_book_roots(Path.cwd())
        except OSError as exc:
            print(f"错误: 搜索书籍根目录失败: {exc}", file=sys.stderr)
            return 1

    invalid_roots = [root for root in roots if not root.is_dir()]
    if invalid_roots:
        for root in invalid_roots:
            print(f"错误: 根目录不存在: {root}", file=sys.stderr)
        return 1

    if not roots:
        print(
            f"错误: 当前目录及其上级目录、当前目录的子目录中均未找到教材目录标记文件",
            file=sys.stderr,
        )
        return 1

    for root in roots:
        print(f"检查书籍根目录: {root}")
        try:
            print("正在扫描目录并计算规范编号...", flush=True)
            renames = collect_renames(root, show_progress=True)
            pending_count = sum(old != target for old, target in renames)
            print(
                f"目录扫描完成：分析 {len(renames)} 项，"
                f"需要重命名 {pending_count} 项。",
                flush=True,
            )
            print("正在应用目录和文件编号...", flush=True)
            rename_safely(renames, args.dry_run)
            print("正在整理目录索引...", flush=True)
            normalize_index_files(root, args.dry_run)
            normalize_markdown_titles(root, args.dry_run)
            print("正在检查可转换的叶子目录...", flush=True)
            result = change_folders_to_files(
                root,
                dry_run=args.dry_run,
                skip_index_normalization=True,
            )
            if result:
                return result
        except OSError as exc:
            print(f"错误: 处理书籍根目录失败: {exc}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
