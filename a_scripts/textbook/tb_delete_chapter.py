#!/usr/bin/env python3
"""Delete one section or a contiguous sibling range.

用法:
    python tb_delete_chapter.py "05.2.1"
    python tb_delete_chapter.py "05.2.1-05.2.3"  # 删除同级连续节
    python tb_delete_chapter.py "05.2.1" --force          # 跳过确认
    python tb_delete_chapter.py "05.2.1" --dry-run        # 只预览

说明:
    - 可在教材目录内任意位置运行；脚本会向上查找教材目录标记文件
    - 参数可以是编号、完整节点名，或同级连续编号范围
    - 本脚本只负责删除；后续整理由 shell 函数 dc 调用 cf 完成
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
import tempfile
from pathlib import Path
from typing import Tuple

from util_book_paths import find_book_root, find_section_entries, list_section_entries
from util_chapter_numbers import (
    parse_section_number,
    validate_section_number,
    validate_sibling_range,
)


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

NUMBER_RE = re.compile(r"^(\d+(?:\.\d+)*)_(.+)$")
NUMBER_PREFIX_RE = re.compile(r"^(\d+(?:\.\d+)*)(?:_|$)")
RANGE_RE = re.compile(r"^(\d+(?:\.\d+)*)-(\d+(?:\.\d+)*)$")


def parse_slug(slug: str) -> Tuple[str, str]:
    """把 '05.2.1_新加测试节' 拆成 ('05.2.1', '新加测试节')"""
    m = NUMBER_RE.match(slug)
    if not m:
        raise ValueError(
            f"无法解析编号格式: {slug!r}\n"
            "正确格式示例: 05.2.1 或 05.2.1_新加测试节"
        )
    return m.group(1), m.group(2)


def find_section_entry(textbook_root: Path, target_num: str) -> tuple[Path, str]:
    matches = find_section_entries(textbook_root, target_num)
    if not matches:
        raise FileNotFoundError(
            f"在教材根目录 {textbook_root} 下找不到编号为 {target_num} 的节点。"
        )
    if len(matches) > 1:
        paths = "\n".join(f"  {path}" for path in matches)
        raise ValueError(f"编号 {target_num} 对应多个节点，无法确定目标:\n{paths}")
    return matches[0]


def resolve_targets(
    textbook_root: Path,
    target: str,
) -> tuple[str, list[tuple[Path, str]]]:
    # A full path deletes exactly that file/directory (e.g. inside
    # .removed/, where the same number may also exist in the book).
    as_path = Path(target).expanduser()
    if as_path.exists():
        kind = "directory" if as_path.is_dir() else "file"
        return as_path.name, [(as_path.resolve(), kind)]

    if "_" in target:
        target_num, _ = parse_slug(target)
    else:
        target_num = target

    range_match = RANGE_RE.fullmatch(target_num)
    if range_match is None:
        validate_section_number(target_num)
        return target_num, [find_section_entry(textbook_root, target_num)]

    start_num, end_num = range_match.groups()
    start_parts, end_parts = validate_sibling_range(start_num, end_num)

    start_path, _ = find_section_entry(textbook_root, start_num)
    end_path, _ = find_section_entry(textbook_root, end_num)
    if start_path.parent != end_path.parent:
        raise ValueError("范围两端必须位于同一父目录下。")

    targets: list[tuple[int, Path, str]] = []
    for path, kind in list_section_entries(start_path.parent):
        name = path.name if kind == "directory" else path.stem
        match = NUMBER_PREFIX_RE.match(name)
        if match is None:
            continue
        parts = tuple(int(part) for part in match.group(1).split("."))
        if (
            len(parts) == len(start_parts)
            and parts[:-1] == start_parts[:-1]
            and start_parts[-1] <= parts[-1] <= end_parts[-1]
        ):
            targets.append((parts[-1], path, kind))

    targets.sort(key=lambda item: (item[0], str(item[1])))
    expected_number = start_parts[-1]
    for number, _, _ in targets:
        if number != expected_number:
            missing = ".".join(map(str, (*start_parts[:-1], expected_number)))
            raise ValueError(f"范围内编号不连续，找不到节 {missing}。")
        expected_number += 1
    if expected_number <= end_parts[-1]:
        missing = ".".join(map(str, (*start_parts[:-1], expected_number)))
        raise ValueError(f"范围内编号不连续，找不到节 {missing}。")

    return f"{start_num}-{end_num}", [
        (path, kind) for _, path, kind in targets
    ]


# ---------------------------------------------------------------------------
# 删除主逻辑
# ---------------------------------------------------------------------------

def tb_delete_chapter(
    textbook_root: Path,
    target_num: str,
    dry_run: bool = False,
    force: bool = False,
) -> bool:
    """Delete one section or a contiguous range; return whether deletion occurred."""
    display_target, targets = resolve_targets(textbook_root, target_num)

    print(f"【删除】")
    print(f"  目标编号 : {display_target}")
    print()

    parent_dir = targets[0][0].parent
    rel_parent = (
        parent_dir.relative_to(textbook_root)
        if parent_dir != textbook_root
        else "(教材根目录)"
    )
    print(f"  父目录   : {rel_parent}")

    file_count = 0
    dir_count = 0
    for path, kind in targets:
        print(f"  将删除   : {path.name}")
        print(f"  完整路径 : {path}")
        if kind == "directory":
            file_count += sum(1 for child in path.rglob("*") if child.is_file())
            dir_count += sum(1 for child in path.rglob("*") if child.is_dir())
        else:
            file_count += 1
    print(f"  包含     : {dir_count} 个子目录, {file_count} 个文件")
    print()

    if not force and not dry_run:
        confirm = input("确认删除？输入 yes 继续: ").strip().lower()
        if confirm != "yes":
            print("已取消。")
            return False

    if dry_run:
        for path, kind in targets:
            node_type = "目录树" if kind == "directory" else "文件"
            print(f"  [DRY] 将删除{node_type}: {path.name}")
        return False

    stage = Path(tempfile.mkdtemp(prefix=".delete_chapter_staging_", dir=parent_dir))
    staged: list[tuple[Path, Path]] = []
    try:
        for index, (path, _) in enumerate(targets, start=1):
            staged_path = stage / f"{index}_{path.name}"
            path.rename(staged_path)
            staged.append((path, staged_path))
    except OSError:
        rollback_errors: list[str] = []
        for original, staged_path in reversed(staged):
            try:
                if staged_path.exists():
                    staged_path.rename(original)
            except OSError as rollback_error:
                rollback_errors.append(
                    f"{staged_path} -> {original}: {rollback_error}"
                )
        if not rollback_errors:
            stage.rmdir()
        if rollback_errors:
            raise OSError(
                "删除预备失败且部分回滚失败:\n" + "\n".join(rollback_errors)
            )
        raise

    # Already inside .removed/: delete permanently this time.
    removed_dir = textbook_root / ".removed"
    if all(
        removed_dir in path.parents or path.parent == removed_dir
        for path, _ in targets
    ):
        try:
            shutil.rmtree(stage)
        except OSError as error:
            raise OSError(
                f"删除未能完整完成；剩余项目保留在临时目录以便恢复: {stage}\n{error}"
            ) from error
        for path, _ in targets:
            print(f"  已永久删除: {path.name}")
        return True

    # Move deleted sections to <textbook root>/.removed/ instead of
    # permanently deleting them, so an accidental delete can be undone.
    removed_dir.mkdir(parents=True, exist_ok=True)
    try:
        for original, staged_path in staged:
            destination = removed_dir / original.name
            counter = 2
            while destination.exists():
                destination = removed_dir / (
                    f"{original.stem}-{counter}{original.suffix}"
                    if original.suffix
                    else f"{original.name}-{counter}"
                )
                counter += 1
            shutil.move(str(staged_path), str(destination))
            print(f"  已移到 .removed: {destination.name}")
        stage.rmdir()
    except OSError as error:
        raise OSError(
            f"移动到 .removed 未能完整完成；剩余项目保留在临时目录以便恢复: {stage}\n{error}"
        ) from error
    return True


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="删除教材中的一节或同级连续范围",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "number",
        help=(
            '要删除的编号，如 "05.2.1"、完整节点名 "05.2.1_xxx"，'
            '或同级范围 "05.2.1-05.2.3"'
        ),
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="跳过确认提示",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只预览，不实际修改",
    )
    args = parser.parse_args()

    try:
        textbook_root = find_book_root(Path.cwd())
        deleted = tb_delete_chapter(
            textbook_root,
            args.number,
            dry_run=args.dry_run,
            force=args.force,
        )
    except (OSError, ValueError) as e:
        print(f"\n错误: {e}", file=sys.stderr)
        return 1

    if deleted:
        print("删除完成。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
