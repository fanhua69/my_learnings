#!/usr/bin/env python3
"""
tb_insert_chapter.py — 在教材目录树中按编号插入新的一节（自动重编号后续兄弟节点及子树）

用法:
    python tb_insert_chapter.py <节编号> <章节名...> [--dry-run]

示例:
    python tb_insert_chapter.py 1.1 smart pointers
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
import sys
from pathlib import Path
from typing import List, Optional, Tuple

from util_book_paths import find_book_root, find_direct_section_entries, list_section_entries
from util_chapter_numbers import (
    format_section_number,
    parse_section_number,
    validate_section_number,
)
from util_index_paths import normalize_index_filenames, section_index_path
from util_markdown_titles import remove_question_marks_from_name

DIR_NAME_RE = re.compile(r"^(\d+(?:\.\d+)*)_(.+)$")


def validate_section_num(num: str) -> str:
    return validate_section_number(num)


def chapter_to_dir_suffix(chapter_name: str) -> str:
    words = remove_question_marks_from_name(chapter_name.strip()).split()
    if not words:
        raise ValueError("章节名不能为空")
    return "_".join(words)


def chapter_to_intro_text(chapter_name: str) -> str:
    words = chapter_name.strip().split()
    if not words:
        raise ValueError("章节名不能为空")
    return " ".join(words)


def number_parts(num: str) -> List[int]:
    return list(parse_section_number(num))


def calc_width(total_count: int) -> int:
    return max(1, len(str(max(0, total_count))))


def format_parts(parts: List[int], widths: Optional[List[int]] = None) -> str:
    return format_section_number(parts, widths)


def parent_number_parts(parts: List[int]) -> Optional[List[int]]:
    if len(parts) <= 1:
        return None
    return parts[:-1]


def is_same_or_descendant_parts(prefix_parts: List[int], full_parts: List[int]) -> bool:
    if len(full_parts) < len(prefix_parts):
        return False
    return full_parts[: len(prefix_parts)] == prefix_parts


def replace_prefix_parts(
    full_parts: List[int],
    old_prefix_parts: List[int],
    new_prefix_parts: List[int],
) -> List[int]:
    suffix = full_parts[len(old_prefix_parts) :]
    return list(new_prefix_parts) + suffix


def list_numbered_dirs(parent: Path) -> List[Tuple[List[int], str, Path]]:
    result: List[Tuple[List[int], str, Path]] = []
    for p, kind in list_section_entries(parent):
        if kind != "directory":
            continue
        m = DIR_NAME_RE.match(p.name)
        if m:
            raw_num = m.group(1)
            result.append((number_parts(raw_num), raw_num, p))
    result.sort(key=lambda item: item[0])
    return result


def list_numbered_markdown_files(parent: Path) -> List[Tuple[List[int], str, Path]]:
    result: List[Tuple[List[int], str, Path]] = []
    for p, kind in list_section_entries(parent):
        if kind != "file":
            continue
        m = DIR_NAME_RE.match(p.stem)
        if m:
            raw_num = m.group(1)
            result.append((number_parts(raw_num), raw_num, p))
    result.sort(key=lambda item: item[0])
    return result


def list_numbered_entries(parent: Path) -> List[Tuple[List[int], str, Path]]:
    result = list_numbered_dirs(parent) + list_numbered_markdown_files(parent)
    result.sort(key=lambda item: item[0])
    return result


def find_entry_by_parts(parent: Path, target_parts: List[int]) -> Optional[Path]:
    matches = find_direct_section_entries(parent, format_parts(target_parts))
    return matches[0][0] if matches else None


def parent_prefers_markdown(parent: Path) -> bool:
    """目标节所在目录以 Markdown 文件为主时，插入同类型 Markdown 节。"""
    md_count = len(list_numbered_markdown_files(parent))
    dir_count = len(list_numbered_dirs(parent))
    return md_count > dir_count


def find_dir_by_parts(parent: Path, target_parts: List[int]) -> Optional[Path]:
    matches = find_direct_section_entries(
        parent,
        format_parts(target_parts),
        kind="directory",
    )
    return matches[0][0] if matches else None


def has_prefix_in_children(parent: Path, prefix_parts: List[int]) -> bool:
    for parts, _, _ in list_numbered_dirs(parent):
        if is_same_or_descendant_parts(prefix_parts, parts):
            return True
    return False


def resolve_level_widths(
    textbook_root: Path,
    target_parts: List[int],
    has_existing_at_target: bool,
) -> List[int]:
    widths: List[int] = []
    current = textbook_root

    for depth in range(1, len(target_parts) + 1):
        prefix = target_parts[:depth]
        parent_prefix = prefix[:-1]
        siblings = [
            item
            for item in list_numbered_entries(current)
            if len(item[0]) == depth and item[0][:-1] == parent_prefix
        ]
        existing_count = len(siblings)

        if depth < len(target_parts):
            level_total = existing_count
        else:
            if has_existing_at_target:
                level_total = existing_count + 1
            else:
                level_total = max(existing_count + 1, prefix[-1])

        widths.append(calc_width(max(level_total, prefix[-1])))

        if depth < len(target_parts):
            next_dir = find_dir_by_parts(current, prefix)
            if next_dir is not None:
                current = next_dir
            elif not has_prefix_in_children(current, prefix):
                partial_str = format_parts(prefix, widths)
                raise FileNotFoundError(
                    f"找不到编号为 {partial_str} 的目录（在 {current} 下）\n"
                    f"请确认教材根目录是否正确，以及目录命名是否符合「编号_名字」格式。"
                )

    return widths


def find_parent_dir(
    textbook_root: Path, target_parts: List[int], widths: List[int]
) -> Path:
    p_parts = parent_number_parts(target_parts)
    if p_parts is None:
        return textbook_root

    current = textbook_root
    for depth in range(1, len(p_parts) + 1):
        partial_parts = p_parts[:depth]
        found = find_dir_by_parts(current, partial_parts)
        if found is not None:
            current = found
        elif not has_prefix_in_children(current, partial_parts):
            partial_str = format_parts(partial_parts, widths[:depth])
            raise FileNotFoundError(
                f"找不到编号为 {partial_str} 的目录（在 {current} 下）\n"
                f"请确认教材根目录是否正确，以及目录命名是否符合「编号_名字」格式。"
            )
    return current


def tb_insert_chapter(
    textbook_root: Path,
    section_num: str,
    chapter_name: str,
    dry_run: bool = False,
    introduction: str | None = None,
) -> Path:
    raw_num = validate_section_num(section_num)
    target_parts = number_parts(raw_num)
    dir_suffix = chapter_to_dir_suffix(chapter_name)
    clean_chapter = chapter_to_intro_text(chapter_name)
    # Without an explicit introduction, the title itself is the intro.
    intro_text = (introduction or "").strip() or clean_chapter

    parent_dir_probe = find_parent_dir(
        textbook_root, target_parts, [1] * len(target_parts)
    )
    existing = find_entry_by_parts(parent_dir_probe, target_parts)
    prefer_markdown = parent_prefers_markdown(parent_dir_probe)
    widths = resolve_level_widths(
        textbook_root, target_parts, has_existing_at_target=(existing is not None)
    )

    formatted_target_num = format_parts(target_parts, widths)
    new_dir_name = f"{formatted_target_num}_{dir_suffix}"
    level_count = (
        len(list_numbered_entries(parent_dir_probe)) + 1
        if existing is not None
        else max(len(list_numbered_entries(parent_dir_probe)) + 1, target_parts[-1])
    )

    print(f"目标编号 : {formatted_target_num} (输入: {raw_num})")
    print(f"当前层总节数(插入后): {level_count} → 该层数字位宽: {widths[-1]}")
    new_markdown_name = f"{formatted_target_num}_{dir_suffix}.md"
    print(f"新节点名 : {new_markdown_name if prefer_markdown else new_dir_name}")
    print(f"题目     : {formatted_target_num} {clean_chapter}")
    print(f"介绍     : {intro_text}")
    print()

    parent_dir = find_parent_dir(textbook_root, target_parts, widths)
    print(
        f"父目录   : "
        f"{parent_dir.relative_to(textbook_root) if parent_dir != textbook_root else '(教材根目录)'}"
    )
    print()
    insert_path = (
        parent_dir / new_markdown_name
        if prefer_markdown
        else parent_dir / new_dir_name
    )
    if existing is not None:
        print(f"注意: 编号 {formatted_target_num} 已存在 → {existing.name}")
        print("将把该节点及之后的所有兄弟节点整体 +1（并按新位宽格式化）后，再插入新节点。\n")

    siblings = list_numbered_entries(parent_dir)
    to_shift = [
        (parts, num_str, path)
        for parts, num_str, path in siblings
        if len(parts) == len(target_parts) and parts >= target_parts
    ]
    if insert_path.exists() and all(path != insert_path for _, _, path in to_shift):
        raise FileExistsError(f"节点已存在: {insert_path}")
    rename_plan: list[tuple[Path, Path]] = []
    for parts, _, path in sorted(to_shift, key=lambda item: item[0], reverse=True):
        shifted_parts = list(parts)
        shifted_parts[-1] += 1
        new_number = format_parts(shifted_parts, widths)
        if path.is_dir():
            match = DIR_NAME_RE.match(path.name)
            if match is None:
                continue
            new_name = f"{new_number}_{remove_question_marks_from_name(match.group(2))}"
        else:
            match = DIR_NAME_RE.match(path.stem)
            if match is None:
                continue
            new_name = f"{new_number}_{remove_question_marks_from_name(match.group(2))}.md"
        rename_plan.append((path, path.with_name(new_name)))
    source_paths = {source for source, _ in rename_plan}
    planned_targets = [target for _, target in rename_plan]
    if len(set(planned_targets)) != len(planned_targets):
        raise FileExistsError("重编号会产生重复目标路径，未执行任何修改。")
    rename_conflicts = [
        target for target in planned_targets
        if target.exists() and target not in source_paths
    ]
    if rename_conflicts:
        raise FileExistsError(
            "重编号目标已被未参与重编号的路径占用:\n"
            + "\n".join(f"  {path}" for path in rename_conflicts)
        )
    if to_shift:
        print(f"需要重编号/后移的同级节点（共 {len(to_shift)} 个）:")
        for _, _, path in to_shift:
            print(f"  {path.name}")
        print()

        if dry_run:
            for path, new_path in rename_plan:
                print(f"  [DRY] 重命名: {path.name}  →  {new_path.name}")
        else:
            completed_renames: list[tuple[Path, Path]] = []
            try:
                for path, new_path in rename_plan:
                    print(f"  重命名: {path.name}  →  {new_path.name}")
                    path.rename(new_path)
                    completed_renames.append((path, new_path))
            except OSError:
                rollback_errors: list[str] = []
                for old_path, new_path in reversed(completed_renames):
                    try:
                        if new_path.exists():
                            new_path.rename(old_path)
                    except OSError as rollback_error:
                        rollback_errors.append(
                            f"{new_path} -> {old_path}: {rollback_error}"
                        )
                try:
                    normalize_index_filenames(textbook_root)
                except OSError as rollback_error:
                    rollback_errors.append(
                        f"回滚索引文件名时失败: {rollback_error}"
                    )
                if rollback_errors:
                    raise OSError(
                        "插入失败且部分重编号无法回滚:\n"
                        + "\n".join(rollback_errors)
                    )
                raise
            # Section numbers changed; rename index files inside the shifted
            # subtrees only after the structure rename has completed.
            try:
                normalize_index_filenames(textbook_root)
            except OSError:
                rollback_errors = []
                for old_path, new_path in reversed(completed_renames):
                    try:
                        if new_path.exists():
                            new_path.rename(old_path)
                    except OSError as rollback_error:
                        rollback_errors.append(
                            f"{new_path} -> {old_path}: {rollback_error}"
                        )
                try:
                    normalize_index_filenames(textbook_root)
                except OSError as rollback_error:
                    rollback_errors.append(
                        f"回滚索引文件名时失败: {rollback_error}"
                    )
                if rollback_errors:
                    raise OSError(
                        "索引整理失败且章节重编号无法完整回滚:\n"
                        + "\n".join(rollback_errors)
                    )
                raise
    else:
        print("没有需要后移的同级节点，直接插入。\n")

    skeleton = (
        f"# {formatted_target_num} {clean_chapter}\n\n"
        f"**介绍**: {intro_text}\n"
    )
    if dry_run:
        print(f"[DRY] 将创建{'Markdown 文件' if prefer_markdown else '目录'}: {insert_path}")
    elif prefer_markdown:
        insert_path.write_text(skeleton, encoding="utf-8")
        print(f"已创建Markdown文件: {insert_path.relative_to(textbook_root)}")
    else:
        insert_path.mkdir(parents=False)
        index_path = section_index_path(textbook_root, insert_path)
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(skeleton, encoding="utf-8")
        print(f"已创建目录: {insert_path.relative_to(textbook_root)}")

    print("\n完成。")
    return insert_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="在教材目录树中按编号插入新的一节（编号后的所有参数组成章节名）"
    )
    parser.add_argument("section_num", help="节编号，例如 2.1.3")
    parser.add_argument(
        "chapter_name",
        nargs="+",
        help='章节名，例如 name of the chapter（可不加引号）',
    )
    parser.add_argument(
        "--introduction",
        default=None,
        help="介绍文字；省略时直接用章节题目作为介绍",
    )
    parser.add_argument("--dry-run", action="store_true", help="仅预览变更，不修改磁盘")
    args = parser.parse_args()

    try:
        textbook_root = find_book_root(Path.cwd())

        has_chapter = bool(list_section_entries(textbook_root))
        if not has_chapter:
            print(f"警告: 当前目录 {textbook_root} 下没有发现「数字_名字」格式的章节目录。")
            print("请确认你是在教材根目录下运行本脚本。\n")

        tb_insert_chapter(
            textbook_root=textbook_root,
            section_num=args.section_num,
            chapter_name=" ".join(args.chapter_name),
            dry_run=args.dry_run,
            introduction=args.introduction,
        )
    except Exception as e:
        print(f"\n错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
