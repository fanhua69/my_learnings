"""Formatting helpers for Markdown-visible textbook titles."""

from __future__ import annotations
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)

import re


_STD_QUALIFIED_IDENTIFIER = re.compile(
    r"std::\s*[A-Za-z_]\w*(?:::[A-Za-z_]\w*)*"
)
_THREAD_COLON = re.compile(r":(?=thread:)", re.IGNORECASE)
_ENGLISH_PARENTHETICAL = re.compile(r"([^（）()]*)\s*[（(]([^（）()]*)[）)]")


def keep_chinese_slash_component(title: str) -> str:
    parts = re.split(r"\s*[/／]\s*", title)
    if len(parts) != 2:
        return title

    left_has_chinese = re.search(r"[\u3400-\u4dbf\u4e00-\u9fff]", parts[0])
    right_has_chinese = re.search(r"[\u3400-\u4dbf\u4e00-\u9fff]", parts[1])
    if bool(left_has_chinese) == bool(right_has_chinese):
        return title
    return parts[0] if left_has_chinese else parts[1]


def strip_english_parentheticals(title: str) -> str:
    def replace(match: re.Match[str]) -> str:
        prefix, parenthetical = match.groups()
        has_chinese_prefix = re.search(r"[\u3400-\u4dbf\u4e00-\u9fff]", prefix)
        has_english = re.search(r"[A-Za-z]", parenthetical)
        if has_chinese_prefix and has_english:
            return prefix.rstrip()
        has_chinese_parenthetical = re.search(
            r"[\u3400-\u4dbf\u4e00-\u9fff]",
            parenthetical,
        )
        if has_chinese_parenthetical and not has_chinese_prefix:
            number_prefix = re.match(
                r"^\s*\d+(?:[.．]\d+)*(?:[\s._-]+)?",
                prefix,
            )
            return (
                f"{number_prefix.group(0) if number_prefix else ''}"
                f"{parenthetical.strip()}"
            )
        return match.group(0)

    return _ENGLISH_PARENTHETICAL.sub(replace, title)


def strip_english_from_markdown_headings(content: str) -> str:
    lines = content.splitlines(keepends=True)
    in_code = False

    for index, line in enumerate(lines):
        body = line.rstrip("\r\n")
        if body.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        match = re.match(r"^(\s*#{1,6}\s+)(.*)$", body)
        if match:
            prefix, title = match.groups()
            ending = line[len(body) :]
            lines[index] = (
                f"{prefix}{strip_english_parentheticals(title)}{ending}"
            )

    return "".join(lines)


def markdown_title_text(value: str) -> str:
    value = _THREAD_COLON.sub(": ", value)
    match = _STD_QUALIFIED_IDENTIFIER.search(value)
    if match is None:
        value = value.replace("_", " ")
    else:
        value = (
            value[: match.start()].replace("_", " ")
            + match.group()
            + value[match.end() :].replace("_", " ")
        )
    return " ".join(value.split())


_QUESTION_MARK_RUN = re.compile(r"[\s_]*[?？]+[\s_]*")


def remove_question_marks_from_name(name: str) -> str:
    """Remove ? / ？ from a directory or file name (not from titles).

    Separators that only existed around the question mark are tidied
    too, so no dangling space/underscore tail is left behind:
    ``什么是_Task_Queue? .md`` -> ``什么是_Task_Queue.md``,
    ``a_?_b`` -> ``a_b``, ``a ? b`` -> ``a b``, ``a?b`` -> ``ab``.
    """
    if "?" not in name and "？" not in name:
        return name

    def replace(match: re.Match[str]) -> str:
        text = match.group(0)
        before = name[: match.start()]
        after = name[match.end() :]
        if not before or not after or after.startswith("."):
            return ""
        if "_" in text:
            return "_"
        if any(char.isspace() for char in text):
            return " "
        return ""

    cleaned = _QUESTION_MARK_RUN.sub(replace, name)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    cleaned = re.sub(r"[\s_]+(?=\.)", "", cleaned)
    return cleaned.strip(" _")
