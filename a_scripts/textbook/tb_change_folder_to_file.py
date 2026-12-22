#!/usr/bin/env python3
"""Flatten leaf textbook directories that contain only a section
introduction file (XXX_介绍.md)."""

from __future__ import annotations
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)

import argparse
import os
import sys
from pathlib import Path

from util_book_paths import REMOVED_DIRECTORY, discover_book_roots
from util_index_paths import (
    is_index_marker_or_legacy_name,
    normalize_index_filenames,
    section_index_path,
)
from util_markdown_titles import remove_question_marks_from_name

CONTAINER_INDEX_NAMES = {"目录.md", "contents.md"}


def find_leaf_index_directories(
    root: Path,
    *,
    show_progress: bool = False,
) -> list[Path]:
    """Return leaf directories whose only entries are introduction files."""
    candidates: list[Path] = []

    def raise_walk_error(error: OSError) -> None:
        raise error

    scanned_directories = 0
    for directory, subdirectories, filenames in os.walk(
        root,
        onerror=raise_walk_error,
    ):
        scanned_directories += 1
        if show_progress and scanned_directories % 50 == 0:
            relative = Path(directory).relative_to(root).as_posix() or "."
            print(
                f"已检查 {scanned_directories} 个目录（当前：{relative}）...",
                flush=True,
            )
        directory_path = Path(directory)
        existing_subdirectories = tuple(subdirectories)
        subdirectories[:] = [
            name
            for name in subdirectories
            if name not in {REMOVED_DIRECTORY}
            and not (directory_path / name).is_symlink()
        ]
        if directory_path == root:
            continue

        index_path = section_index_path(root, directory_path)
        has_non_index_entries = bool(existing_subdirectories)
        has_local_index = False
        for filename in filenames:
            path = directory_path / filename
            is_local_index = (
                is_index_marker_or_legacy_name(filename)
                or filename in CONTAINER_INDEX_NAMES
            )
            if path.is_symlink():
                has_non_index_entries = True
            elif path.is_file() and is_local_index:
                has_local_index = True
            else:
                has_non_index_entries = True
        if (
            not subdirectories
            and not has_non_index_entries
            and (
                (index_path.is_file() and not index_path.is_symlink())
                or has_local_index
            )
        ):
            candidates.append(directory_path)

    return sorted(candidates)


def change_folders_to_files(
    root: Path,
    dry_run: bool = False,
    *,
    skip_index_normalization: bool = False,
) -> int:
    """Move eligible numbered 介绍 files to their parent and remove their directories."""
    root = root.resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Book root not found: {root}")

    if not dry_run and not skip_index_normalization:
        normalize_index_filenames(root)
    print("正在扫描可转换的叶子目录...", flush=True)
    candidates = find_leaf_index_directories(root, show_progress=True)
    blocked = 0
    moved = 0

    print(f"书籍根目录: {root}")
    print(f"符合条件的叶子目录: {len(candidates)}\n")

    for directory in candidates:
        source = section_index_path(root, directory)
        destination = directory.parent / f"{remove_question_marks_from_name(directory.name)}.md"

        if destination.exists() or destination.is_symlink():
            print(f"[跳过] 目标文件已存在: {destination}", file=sys.stderr)
            blocked += 1
            continue

        if dry_run:
            print(f"[预览] {source} -> {destination}，删除目录 {directory}")
            continue

        try:
            source.rename(destination)
        except OSError as exc:
            print(f"[失败] {directory}: {exc}", file=sys.stderr)
            blocked += 1
            continue

        moved += 1
        try:
            directory.rmdir()
        except OSError as exc:
            print(
                f"[部分完成] 文件已移动到 {destination}，"
                f"但无法删除目录 {directory}: {exc}",
                file=sys.stderr,
            )
            blocked += 1
            continue

        print(f"[完成] {source} -> {destination}")

    if dry_run:
        print(f"\n预览完成: {len(candidates) - blocked} 个目录可处理，{blocked} 个跳过。")
    else:
        print(f"\n处理完成: 移动 {moved} 个目录，{blocked} 个跳过或失败。")

    return 1 if blocked else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="将只有索引文件的叶子目录转换为同名 Markdown 文件"
    )
    parser.add_argument(
        "--root",
        type=Path,
        help="指定书籍根目录；省略时根据教材目录标记文件自动查找",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只预览，不修改",
    )
    args = parser.parse_args()

    if args.root is not None:
        roots = [args.root.expanduser().resolve()]
    else:
        try:
            roots = discover_book_roots(Path.cwd())
        except OSError as exc:
            print(f"搜索书籍根目录失败: {exc}", file=sys.stderr)
            return 1

    if len(roots) != 1:
        if not roots:
            print(
                "未找到书籍根目录（包含教材目录标记文件的目录）；请使用 --root 指定。",
                file=sys.stderr,
            )
        else:
            print(
                "找到多个书籍根目录，请使用 --root 指定其中一个:\n"
                + "\n".join(str(root) for root in roots),
                file=sys.stderr,
            )
        return 1

    try:
        return change_folders_to_files(roots[0], args.dry_run)
    except OSError as exc:
        print(f"处理书籍目录失败: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
