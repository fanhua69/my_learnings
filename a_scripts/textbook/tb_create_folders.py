#!/usr/bin/env python3
"""Create textbook directories and Markdown files from a JSON outline."""

from __future__ import annotations
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

from util_index_paths import (
    is_contents_marker_name,
    is_index_marker_or_legacy_name,
    contents_path,
    normalize_index_filenames,
    section_index_path,
)
from util_markdown_titles import (
    markdown_title_text,
    remove_question_marks_from_name,
)


def safe_component(value: str) -> str:
    # Question marks never enter directory/file names (titles keep them).
    value = remove_question_marks_from_name(value.strip())
    value = re.sub(r'[<>:"/\\|*\x00-\x1f]', "_", value)
    value = re.sub(r"\s+", " ", value)
    value = value.strip(" ._")
    return value or "untitled"


def jsons_directory() -> Path:
    textbook_path = os.environ.get("TEXTBOOKPATH")
    textbook_root = (
        Path(textbook_path).expanduser()
        if textbook_path
        else Path(__file__).resolve().parent.parent
    )
    # ~/Learning/a_scripts/textbook/ -> ~/Learning/b_jsons
    return (textbook_root.parent / "b_jsons").resolve()


def resolve_json_file(raw_path: Path) -> Path:
    requested = raw_path.expanduser()
    if not requested.suffix:
        requested = requested.with_name(requested.name + ".json")

    if requested.is_absolute():
        return requested.resolve()

    current = (Path.cwd() / requested).resolve()
    if current.is_file():
        return current

    jsons_dir = jsons_directory()
    for candidate in (jsons_dir / requested, jsons_dir / requested.name):
        if candidate.is_file():
            return candidate.resolve()

    if requested.parent == Path(".") and jsons_dir.is_dir():
        prefix = requested.stem.casefold()
        matches = sorted(
            (
                candidate
                for candidate in jsons_dir.glob("*.json")
                if candidate.stem.casefold().startswith(prefix)
            ),
            key=lambda candidate: candidate.name.casefold(),
        )
        if len(matches) == 1:
            return matches[0].resolve()
        if matches:
            print(
                f"缩写“{raw_path}”匹配到多个 JSON 文件，请选择：",
                file=sys.stderr,
            )
            for index, candidate in enumerate(matches, start=1):
                print(f"  {index}. {candidate.name}", file=sys.stderr)
            while True:
                print(
                    f"请输入序号（1-{len(matches)}）：",
                    end="",
                    file=sys.stderr,
                    flush=True,
                )
                choice = sys.stdin.readline().strip()
                if not choice:
                    raise ValueError("未选择 JSON 文件，请重新运行并输入序号")
                if choice.isdigit() and 1 <= int(choice) <= len(matches):
                    return matches[int(choice) - 1].resolve()
                print("序号无效，请重试。", file=sys.stderr)

    return current


def get_children(node: dict[str, Any]) -> list[Any]:
    for key in (
        "parts",
        "chapters",
        "sections",
        "subsections",
        "children",
        "curriculum_modules",
        "modules",
        "units",
        "lessons",
        "topics",
        "items",
    ):
        value = node.get(key)
        if isinstance(value, list):
            return value
    return []


def get_markdown_files(node: dict[str, Any]) -> list[Any]:
    for key in ("files", "markdown_files", "md_files", "documents"):
        value = node.get(key)
        if isinstance(value, list):
            return value
    return []


# "范围说明" in English is "scope" (a scope description / scope notes).
# Outline nodes may carry it as "scope" (aliases below are also accepted):
#   "scope": "只讲 X；不讲 Y（见 3.2 节）；默认已掌握 Z；例子用 ..."
# It states what a section covers, what it must not repeat, and what the
# reader is assumed to know, so sections written independently do not
# duplicate each other.
SCOPE_KEYS = ("scope", "scope_notes", "writing_scope", "范围说明", "范围")

# "介绍" in English is "introduction". Unlike "scope" (writing boundaries,
# invisible to the reader), "introduction" is the reader-facing opening
# sentence written into the Markdown as **介绍**: <text>:
#   "introduction": "Task Queue 通常保存可调用对象（Callable），而不是只保存普通数据。"
INTRODUCTION_KEYS = ("introduction", "intro", "介绍")


def node_scope(node: dict[str, Any]) -> str | None:
    """Return the node's scope description as one line, or None."""
    for key in SCOPE_KEYS:
        if key not in node:
            continue
        value = node[key]
        if isinstance(value, list):
            value = "；".join(
                item.strip() for item in value if isinstance(item, str) and item.strip()
            )
        if isinstance(value, str) and value.strip():
            return " ".join(value.split())
        return None
    return None


def node_introduction(node: dict[str, Any]) -> str | None:
    """Return the node's introduction sentence as one line, or None."""
    for key in INTRODUCTION_KEYS:
        if key not in node:
            continue
        value = node[key]
        if isinstance(value, list):
            parts = [
                item.strip()
                for item in value
                if isinstance(item, str) and item.strip()
            ]
            value = ""
            for part in parts:
                if value and not value.endswith(("。", "！", "？", ".", "!", "?")):
                    value += " "
                value += part
        if isinstance(value, str) and value.strip():
            return " ".join(value.split())
        return None
    return None


def validate(
    data: dict[str, Any],
    require_scope: bool = False,
    require_introduction: bool = False,
) -> tuple[int, int, list[str], int, list[str]]:
    """Validate the outline.

    Return (nodes with scope, total nodes, missing scope,
    nodes with introduction, missing introduction). The root (book) node
    is not counted. A present but empty or non-string "scope" /
    "introduction" is an error. Missing values are only errors with the
    matching require flag.
    """
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ValueError('JSON 顶层必须包含非空字符串字段 "title"')

    with_scope = 0
    with_introduction = 0
    total = 0
    missing: list[str] = []
    missing_introduction: list[str] = []

    def walk(node: Any, path: str, is_root: bool = False) -> None:
        nonlocal with_scope, with_introduction, total
        if not isinstance(node, dict):
            raise ValueError(f"{path} 节点必须是 JSON 对象")
        if not isinstance(node.get("title"), str) or not node["title"].strip():
            raise ValueError(f'{path} 缺少非空 "title"')
        if any(key in node for key in SCOPE_KEYS) and node_scope(node) is None:
            raise ValueError(
                f'{path} 的 "scope"（范围说明）必须是非空字符串'
                "或非空字符串列表"
            )
        if (
            any(key in node for key in INTRODUCTION_KEYS)
            and node_introduction(node) is None
        ):
            raise ValueError(
                f'{path} 的 "introduction"（介绍）必须是非空字符串'
                "或非空字符串列表"
            )
        if not is_root:
            total += 1
            if node_scope(node) is not None:
                with_scope += 1
            else:
                missing.append(f"{path} {node['title'].strip()}")
            if node_introduction(node) is not None:
                with_introduction += 1
            else:
                missing_introduction.append(
                    f"{path} {node['title'].strip()}"
                )
        for index, child in enumerate(get_children(node), 1):
            walk(child, f"{path} > [{index}]")

    walk(data, "Root", is_root=True)

    if require_scope and missing:
        shown = "\n".join(f"  - {item}" for item in missing[:20])
        extra = f"\n  ……另有 {len(missing) - 20} 个" if len(missing) > 20 else ""
        raise ValueError(
            f"{len(missing)} 个节点缺少 \"scope\"（范围说明）：\n{shown}{extra}"
        )
    if require_introduction and missing_introduction:
        shown = "\n".join(
            f"  - {item}" for item in missing_introduction[:20]
        )
        extra = (
            f"\n  ……另有 {len(missing_introduction) - 20} 个"
            if len(missing_introduction) > 20
            else ""
        )
        raise ValueError(
            f"{len(missing_introduction)} 个节点缺少 "
            f'\"introduction\"（介绍）：\n{shown}{extra}'
        )
    return with_scope, total, missing, with_introduction, missing_introduction


def localized_title(value: Any, language: str) -> str | None:
    if isinstance(value, str) and value.strip():
        return value
    if not isinstance(value, dict):
        return None

    preferred = language.lower().replace("_", "-").split("-", 1)[0]
    if preferred == "cn":
        preferred = "zh"
    for key in dict.fromkeys((preferred, "zh", "en")):
        candidate = value.get(key)
        if isinstance(candidate, str) and candidate.strip():
            return candidate
    return None


def normalize_outline(data: dict[str, Any]) -> None:
    textbook = data.get("textbook")
    if isinstance(textbook, dict):
        for key, value in textbook.items():
            data.setdefault(key, value)

    if "language" not in data and "语言" in data:
        data["language"] = data["语言"]

    language = str(data.get("language") or "zh")
    title = localized_title(data.get("title"), language)
    if title is None:
        for key in (
            "outline_title",
            "course_title",
            "book_title",
            "name",
            "教材名称",
        ):
            title = localized_title(data.get(key), language)
            if title is not None:
                break
    if title is not None:
        data["title"] = title

    if "parts" not in data and isinstance(data.get("目录"), list):
        data["parts"] = data["目录"]


    # Appendices become trailing chapters so they get files too:
    # {"id": "A", "title": "...", "topics": [...]} ->
    # chapter "附录A ..." with each topic as a section.
    appendices = data.get("appendices") or data.get("附录")
    if isinstance(appendices, list) and appendices:
        chapters = data.get("chapters")
        if not isinstance(chapters, list):
            chapters = []
            data["chapters"] = chapters
        for position, appendix in enumerate(appendices, 1):
            if isinstance(appendix, str):
                chapters.append({"title": f"附录 {appendix}"})
                continue
            if not isinstance(appendix, dict):
                continue
            label = str(appendix.get("id") or position).strip()
            title_text = localized_title(appendix.get("title"), language) or ""
            node: dict[str, Any] = {
                "title": f"附录{label} {title_text}".strip(),
            }
            children = get_children(appendix)
            if children:
                node["children"] = children
            chapters.append(node)

    normalize_schedule_outline(data)
    normalize_outline_node(data, language)


def normalize_schedule_outline(data: dict[str, Any]) -> None:
    schedule = data.get("schedule")
    if get_children(data) or not isinstance(schedule, list):
        return

    curriculum: list[dict[str, Any]] = []
    goals = data.get("learning_goals")
    if isinstance(goals, list):
        goal_nodes = [
            {"title": goal.strip()}
            for goal in goals
            if isinstance(goal, str) and goal.strip()
        ]
        if goal_nodes:
            curriculum.append({"title": "学习目标", "children": goal_nodes})

    interview_question = data.get("target_interview_question")
    if isinstance(interview_question, str) and interview_question.strip():
        curriculum.append(
            {
                "title": "目标面试问题",
                "children": [{"title": interview_question.strip()}],
            }
        )

    for index, day in enumerate(schedule, 1):
        if not isinstance(day, dict):
            continue
        day_number = day.get("day", index)
        theme = day.get("theme")
        if not isinstance(theme, str) or not theme.strip():
            theme = f"学习计划 {day_number}"

        day_title = f"第{day_number}天：{theme.strip()}"
        hours = day.get("estimated_study_hours")
        if isinstance(hours, (int, float)):
            day_title += f"（预计 {hours:g} 小时）"

        sections: list[dict[str, Any]] = []
        for key, section_title in (
            ("core_topics", "核心知识点"),
            ("hands_on_exercises", "动手练习"),
            ("deliverable_or_checkpoint", "阶段成果"),
        ):
            values = day.get(key)
            if isinstance(values, str):
                values = [values]
            if not isinstance(values, list):
                continue
            items = [
                {"title": value.strip()}
                for value in values
                if isinstance(value, str) and value.strip()
            ]
            if items:
                sections.append({"title": section_title, "children": items})

        curriculum.append({"title": day_title, "children": sections})

    if curriculum:
        data["parts"] = [{"title": "课程计划", "children": curriculum}]


def normalize_outline_node(node: dict[str, Any], language: str) -> None:
    title = localized_title(node.get("title"), language)
    if title is None:
        for key in (
            "name",
            "label",
            "outline_title",
            "course_title",
            "章节",
            "教材名称",
            "标题",
        ):
            title = localized_title(node.get(key), language)
            if title is not None:
                break
    if title is None:
        title = localized_title(
            {"zh": node.get("zh"), "en": node.get("en")}, language
        )
    if title is not None:
        node["title"] = title

    if "sections" not in node and isinstance(node.get("小节"), list):
        node["sections"] = node["小节"]

    scope = node_scope(node)
    if scope is not None:
        node["scope"] = scope

    introduction = node_introduction(node)
    if introduction is not None:
        node["introduction"] = introduction

    child_keys = (
        "parts",
        "chapters",
        "sections",
        "subsections",
        "children",
        "curriculum_modules",
        "modules",
        "units",
        "lessons",
        "topics",
        "items",
    )
    for key in child_keys:
        children = node.get(key)
        if not isinstance(children, list):
            continue
        for index, child in enumerate(children):
            if isinstance(child, str) and key in child_keys:
                children[index] = {"title": child}
            elif isinstance(child, dict):
                normalize_outline_node(child, language)


def node_number(node: dict[str, Any], fallback: str) -> str:
    for key in (
        "part_number",
        "chapter_id",
        "section_id",
        "subsection_id",
        "part_id",
        "module_id",
        "unit_id",
        "lesson_id",
        "topic_id",
        "item_id",
        "chapter",
    ):
        value = node.get(key)
        if isinstance(value, (str, int)) and re.fullmatch(
            r"\d+(?:\.\d+)*", str(value).strip()
        ):
            return str(value).strip()
    return fallback


def node_slug(node: dict[str, Any], fallback: str) -> str:
    slug = node.get("slug")
    return safe_component(str(slug or node.get("title") or fallback))


def numbered_slug(node: dict[str, Any], number: str) -> str:
    raw = node_slug(node, f"{number}_section")
    suffix = re.sub(r"^(?:\d+(?:\.\d+)*[_\s]+)+", "", raw)
    return safe_component(f"{number}_{suffix}")


def pretty_title(raw: str) -> str:
    title = raw.strip()
    title = re.sub(r"^\d+(?:\.\d+)*[_\s]+", "", title)
    return markdown_title_text(title)


def has_chinese_text(data: dict[str, Any]) -> bool:
    language = str(data.get("language") or "").lower()
    if language.startswith(("zh", "cn")):
        return True
    text = " ".join(
        str(data.get(key) or "")
        for key in ("title", "outline_title", "course_title", "book_title")
    )
    return bool(re.search(r"[\u3400-\u4dbf\u4e00-\u9fff]", text))


def contents_index_path(book_root: Path, chinese: bool) -> Path:
    if any(
        path.is_file() and is_contents_marker_name(path.name)
        for path in book_root.iterdir()
    ):
        return contents_path(book_root)
    return book_root / ("0_大纲.md" if chinese else "0_CONTENTS.md")


SCOPE_COMMENT_RE = re.compile(r"^<!-- scope: .* -->$", re.MULTILINE)
INTRODUCTION_COMMENT_RE = re.compile(
    r"^<!-- introduction: (.*) -->$", re.MULTILINE
)
INTRO_LINE_RE = re.compile(
    r"^\*\*介绍\*\*\s*[:：]\s*(.*?)\s*$", re.MULTILINE
)


def scope_comment(scope: str) -> str:
    # Invisible in rendered Markdown; tells whoever writes the section
    # what it covers and what it must not repeat.
    return f"<!-- scope: {scope.replace('-->', '-- >')} -->"


def introduction_comment(introduction: str) -> str:
    # Provenance marker: records that the **介绍** line below came from
    # the JSON outline, so a later outline edit can sync it without
    # overwriting a hand-written introduction.
    return (
        f"<!-- introduction: {introduction.replace('-->', '-- >')} -->"
    )


def _placeholder_introduction(title: str | None) -> str | None:
    """The title-as-introduction placeholder other scripts generate."""
    if not title:
        return None
    return re.sub(r"^\d+(?:\.\d+)*(?:[\s._-]+)?", "", title).strip()


def _sync_introduction(
    original: str, path: Path, title: str | None, introduction: str
) -> str:
    """Sync the **介绍** line from the outline; never lose handwriting.

    The line is replaced only when it is missing, empty, the
    title-as-introduction placeholder, or identical to the provenance
    marker from a previous sync. A differing hand-written introduction
    is kept and reported on stderr.
    """
    intro_match = INTRO_LINE_RE.search(original)
    marker_match = INTRODUCTION_COMMENT_RE.search(original)
    marker = marker_match.group(1).strip() if marker_match else None
    comment = introduction_comment(introduction)

    if intro_match is None:
        lines = original.splitlines(keepends=True)
        insert_at = 1 if lines and lines[0].startswith("# ") else 0
        # Keep the scope comment (if any) directly under the title.
        while insert_at < len(lines) and (
            not lines[insert_at].strip()
            or SCOPE_COMMENT_RE.match(lines[insert_at].strip())
        ):
            insert_at += 1
        lines.insert(
            insert_at, f"**介绍**: {introduction}\n{comment}\n\n"
        )
        return "".join(lines)

    existing = intro_match.group(1).strip()
    if existing == introduction:
        return original
    replaceable = (
        not existing
        or existing == _placeholder_introduction(title)
        or (marker is not None and existing == marker)
    )
    if not replaceable:
        print(
            f"警告：{path} 已有手写介绍，与 JSON introduction 不同，"
            "保留手写内容，未同步。",
            file=sys.stderr,
        )
        return original

    updated = INTRO_LINE_RE.sub(
        f"**介绍**: {introduction}", original, count=1
    )
    if INTRODUCTION_COMMENT_RE.search(updated):
        updated = INTRODUCTION_COMMENT_RE.sub(comment, updated, count=1)
    else:
        updated = INTRO_LINE_RE.sub(
            f"**介绍**: {introduction}\n{comment}", updated, count=1
        )
    return updated


def create_markdown_file(
    path: Path,
    title: str | None = None,
    scope: str | None = None,
    introduction: str | None = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or (
        (title or scope or introduction)
        and not path.read_text(encoding="utf-8").strip()
    ):
        content = f"# {title}\n\n" if title else ""
        if scope:
            content += scope_comment(scope) + "\n\n"
        if introduction:
            content += (
                f"**介绍**: {introduction}\n"
                f"{introduction_comment(introduction)}\n"
            )
        path.write_text(content, encoding="utf-8")
        return
    original = path.read_text(encoding="utf-8")
    updated = original
    if scope:
        # Keep the scope comment in sync with the JSON outline without
        # touching the section body.
        comment = scope_comment(scope)
        if SCOPE_COMMENT_RE.search(updated):
            updated = SCOPE_COMMENT_RE.sub(comment, updated, count=1)
        else:
            lines = updated.splitlines(keepends=True)
            insert_at = 1 if lines and lines[0].startswith("# ") else 0
            lines.insert(insert_at, "\n" + comment + "\n")
            updated = "".join(lines)
    if introduction:
        updated = _sync_introduction(updated, path, title, introduction)
    if updated != original:
        path.write_text(updated, encoding="utf-8")


def create_json_markdown_files(raw_node: dict[str, Any], parent: Path) -> None:
    for raw_file in get_markdown_files(raw_node):
        if isinstance(raw_file, str):
            filename = raw_file
        elif isinstance(raw_file, dict):
            filename = str(
                raw_file.get("file")
                or raw_file.get("filename")
                or raw_file.get("path")
                or raw_file.get("name")
                or ""
            )
        else:
            continue

        filename = remove_question_marks_from_name(Path(filename).name)
        if filename and filename.lower().endswith(".md"):
            if (
                not is_contents_marker_name(filename)
                and not is_index_marker_or_legacy_name(filename)
            ):
                file_title = None
                file_scope = None
                file_introduction = None
                if isinstance(raw_file, dict):
                    raw_title = raw_file.get("title")
                    if isinstance(raw_title, str) and raw_title.strip():
                        file_title = raw_title.strip()
                    file_scope = node_scope(raw_file)
                    file_introduction = node_introduction(raw_file)
                create_markdown_file(
                    parent / filename,
                    file_title,
                    scope=file_scope,
                    introduction=file_introduction,
                )


def create_outline(
    raw_children: list[dict[str, Any]],
    parent: Path,
    number_prefix: str,
    book_root: Path,
    chinese: bool,
) -> None:
    for index, child in enumerate(raw_children, 1):
        fallback = f"{number_prefix}.{index}" if number_prefix else str(index)
        number = node_number(child, fallback)
        slug = numbered_slug(child, number)
        children = get_children(child)

        if children:
            child_dir = parent / slug
            child_dir.mkdir(parents=True, exist_ok=True)
            # Always XXX_介绍.md, even for an English outline.
            index_path = section_index_path(book_root, child_dir)
            title = f"{number} {pretty_title(child['title'])}"
            create_markdown_file(
                index_path,
                title,
                scope=node_scope(child),
                introduction=node_introduction(child),
            )
            create_json_markdown_files(child, child_dir)
            create_outline(children, child_dir, number, book_root, chinese)
        else:
            filename = f"{slug}.md"
            title = f"{number} {pretty_title(child['title'])}"
            create_markdown_file(
                parent / filename,
                title,
                scope=node_scope(child),
                introduction=node_introduction(child),
            )


def strip_markdown_json_fence(text: str) -> str:
    """Remove a Markdown code fence wrapping the JSON, if present.

    Outlines copied from a chat often arrive as:

        # Title

        ```json
        { ... }
        ```

    Extract the fenced block; plain JSON is returned unchanged.
    """
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.strip().lower() in ("```json", "```"):
            start = index
            break
    if start is None:
        return text
    end = None
    for index in range(len(lines) - 1, start, -1):
        if lines[index].strip() == "```":
            end = index
            break
    if end is None:
        return "\n".join(lines[start + 1:])
    return "\n".join(lines[start + 1:end])


def strip_json_comments(text: str) -> str:
    """Remove //, /* */ and # comments outside strings.

    Standard JSON has no comments, but outlines copied from a chat
    often carry them. String contents (including URLs with //)
    are left untouched.
    """
    result: list[str] = []
    index = 0
    in_string = False
    while index < len(text):
        char = text[index]
        following = text[index + 1] if index + 1 < len(text) else ""
        if in_string:
            result.append(char)
            if char == "\\" and following:
                result.append(following)
                index += 2
                continue
            if char == '"':
                in_string = False
            index += 1
            continue
        if char == '"':
            in_string = True
            result.append(char)
            index += 1
        elif char == "#":
            while index < len(text) and text[index] != "\n":
                index += 1
        elif char == "/" and following == "/":
            while index < len(text) and text[index] != "\n":
                index += 1
        elif char == "/" and following == "*":
            index += 2
            while index + 1 < len(text) and text[index:index + 2] != "*/":
                if text[index] == "\n":
                    result.append("\n")
                index += 1
            index += 2
        else:
            result.append(char)
            index += 1
    return "".join(result)


def tb_create_folders(
    json_file: Path,
    output_dir: Path,
    require_scope: bool = False,
    require_introduction: bool = False,
) -> Path:
    raw_text = json_file.read_text(encoding="utf-8")
    cleaned_text = strip_json_comments(strip_markdown_json_fence(raw_text))
    data = json.loads(cleaned_text)
    if cleaned_text.strip() != raw_text.strip():
        # The outline arrived wrapped in a Markdown fence or with
        # comments; write the clean JSON back over the original file.
        json_file.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(
            f"已去掉围栏/注释并写回原文件：{json_file.name}",
            file=sys.stderr,
        )
    if not isinstance(data, dict):
        raise ValueError("JSON 顶层必须是对象")
    normalize_outline(data)
    (
        with_scope,
        total,
        missing,
        with_introduction,
        missing_introduction,
    ) = validate(
        data,
        require_scope=require_scope,
        require_introduction=require_introduction,
    )
    # Report on stderr: stdout must stay the root path for tb_write_book.py.
    print(
        f"范围说明（scope）覆盖：{with_scope}/{total} 个节点",
        file=sys.stderr,
    )
    if missing:
        shown = "；".join(missing[:10])
        extra = f"；……另有 {len(missing) - 10} 个" if len(missing) > 10 else ""
        print(
            f"警告：{len(missing)} 个节点缺少 scope（范围说明）：{shown}{extra}",
            file=sys.stderr,
        )

    print(
        f"介绍（introduction）覆盖：{with_introduction}/{total} 个节点",
        file=sys.stderr,
    )
    # Warn only once introductions are in use, so outlines without any
    # introduction stay quiet (use --require-introduction to enforce).
    if missing_introduction and with_introduction:
        shown = "；".join(missing_introduction[:10])
        extra = (
            f"；……另有 {len(missing_introduction) - 10} 个"
            if len(missing_introduction) > 10
            else ""
        )
        print(
            f"警告：{len(missing_introduction)} 个节点缺少 "
            f"introduction（介绍）：{shown}{extra}",
            file=sys.stderr,
        )

    root_dir = output_dir / safe_component(data["title"])
    root_dir.mkdir(parents=True, exist_ok=True)
    # If the book already exists with legacy *_index.md files, rename
    # them to *_介绍.md first so no duplicate skeleton is created.
    normalize_index_filenames(root_dir)
    chinese = has_chinese_text(data)
    create_json_markdown_files(data, root_dir)
    create_outline(get_children(data), root_dir, "", root_dir, chinese)
    create_markdown_file(
        contents_index_path(root_dir, chinese),
        scope=node_scope(data),
        introduction=node_introduction(data),
    )
    return root_dir


def main() -> int:
    parser = argparse.ArgumentParser(
        description="根据 JSON 大纲创建目录结构和 Markdown 文件骨架"
    )
    parser.add_argument("json_file", type=Path)
    parser.add_argument("-o", "--output-dir", type=Path, default=Path.cwd())
    parser.add_argument(
        "--require-scope",
        action="store_true",
        help='要求每个节点都有 "scope"（范围说明），缺失时报错退出',
    )
    parser.add_argument(
        "--require-introduction",
        action="store_true",
        help='要求每个节点都有 "introduction"（介绍），缺失时报错退出',
    )
    args = parser.parse_args()

    json_file = resolve_json_file(args.json_file)
    output_dir = args.output_dir.expanduser().resolve()

    try:
        root_dir = tb_create_folders(
            json_file,
            output_dir,
            require_scope=args.require_scope,
            require_introduction=args.require_introduction,
        )
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"读取或创建失败：{exc}", file=sys.stderr)
        return 1

    print(root_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
