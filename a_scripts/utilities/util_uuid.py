#!/usr/bin/env python3
"""Shared uuid helpers for textbook scripts.

Each .md carries `<!-- uuid: ... -->` and each .cpp
`// uuid: ...`, both on the first line so it is visible at a glance.
All scripts find/strip uuids through here so the format lives in
exactly one place.
"""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import re
import uuid as _uuid
from pathlib import Path

UUID_RE = re.compile(
    r"uuid: ([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-"
    r"[0-9a-f]{4}-[0-9a-f]{12})")
UUID_COMMENT_RE = re.compile(
    r"^\s*(?:-\s*)?(?:<!--|//) uuid:(?: [0-9a-f-]{36})?\s*(?:-->)?\s*$",
    re.MULTILINE)


def new_uuid() -> str:
    return str(_uuid.uuid4())


def find_uuid_in_text(text: str) -> str:
    m = UUID_RE.search(text)
    return m.group(1) if m else ""


def find_uuid_in_file(path: Path) -> str:
    """Uuid is on the first line; also check the tail for files
    written while it briefly lived at the end."""
    try:
        with path.open("rb") as f:
            head = f.read(512)
            f.seek(0, 2)
            size = f.tell()
            f.seek(max(0, size - 4096))
            tail = f.read()
        return (find_uuid_in_text(tail.decode("utf-8", "ignore"))
                or find_uuid_in_text(head.decode("utf-8", "ignore")))
    except OSError:
        return ""


def strip_uuid_comment(text: str) -> str:
    return UUID_COMMENT_RE.sub("", text)


def extract_uuid(text: str) -> tuple[str, str]:
    """Return (uuid, text without the uuid comment); generate a
    fresh uuid when the text has none."""
    found = find_uuid_in_text(text)
    return found or new_uuid(), strip_uuid_comment(text)


def md_uuid_comment(file_uuid: str) -> str:
    return f"<!-- uuid: {file_uuid} -->"


def cpp_uuid_comment(file_uuid: str) -> str:
    return f"// uuid: {file_uuid}"
