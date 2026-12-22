"""Shared parsing and formatting for dotted textbook section numbers."""

from __future__ import annotations
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)

import re
from collections.abc import Sequence


SECTION_NUMBER_RE = re.compile(r"^\d+(?:\.\d+)*$")


def parse_section_number(value: str) -> tuple[int, ...]:
    """Parse a dotted section number, rejecting empty or malformed parts."""
    cleaned = value.strip()
    if not SECTION_NUMBER_RE.fullmatch(cleaned):
        raise ValueError(f"无法解析节编号: {value!r}（格式示例：2.1.3）")
    return tuple(int(part) for part in cleaned.split("."))


def format_section_number(
    parts: Sequence[int], widths: Sequence[int] | None = None
) -> str:
    """Format numeric parts with optional per-level zero padding."""
    if not parts:
        return ""
    return ".".join(
        f"{part:0{widths[index] if widths and index < len(widths) else 1}d}"
        for index, part in enumerate(parts)
    )


def validate_section_number(value: str) -> str:
    """Validate and return a trimmed section number without changing padding."""
    cleaned = value.strip()
    parse_section_number(cleaned)
    return cleaned


def validate_sibling_range(
    start: str, end: str
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Validate and parse an inclusive range under one shared parent."""
    first = parse_section_number(start)
    last = parse_section_number(end)
    if len(first) != len(last) or first[:-1] != last[:-1]:
        raise ValueError("编号范围两端必须是同一父章节下的同级节。")
    if first[-1] > last[-1]:
        raise ValueError("编号范围的起始编号不能大于结束编号。")
    return first, last
