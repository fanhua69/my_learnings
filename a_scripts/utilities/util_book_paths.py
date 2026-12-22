"""Helpers for locating textbook roots."""

from __future__ import annotations
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)

import os
import re
from pathlib import Path

from util_index_paths import is_contents_marker_name, is_index_marker_or_legacy_name


SECTION_NUMBER_RE = re.compile(r"^(\d+(?:\.\d+)*)(?:_|$)")
REMOVED_DIRECTORY = ".removed"


def _is_removed_path(path: Path) -> bool:
    return REMOVED_DIRECTORY in path.parts


def _has_book_root_marker(directory: Path) -> bool:
    return any(
        path.is_file()
        and (
            is_contents_marker_name(path.name)
            or path.name.endswith("_大纲.md")
        )
        for path in directory.iterdir()
    )


def find_book_root(start: Path) -> Path:
    """Return the nearest ancestor containing a book marker file, stopping at home."""
    current = start.expanduser().resolve()
    home_dir = Path.home().resolve()
    if not current.is_dir():
        current = current.parent

    numbered_candidate: Path | None = None
    while True:
        if (
            not _is_removed_path(current)
            and _has_book_root_marker(current)
        ):
            if numbered_candidate is None:
                numbered_candidate = current
            if SECTION_NUMBER_RE.match(current.name) is None:
                return current
        if current == home_dir or current.parent == current:
            break
        current = current.parent

    if numbered_candidate is not None:
        return numbered_candidate

    raise FileNotFoundError(
        f"从当前目录向上至 home 目录未找到教材目录标记文件: {start}"
    )


def find_section_entries(start: Path, section_num: str) -> list[tuple[Path, str]]:
    """Find matching section directories and Markdown files under the containing book."""
    book_root = find_book_root(start)
    return _matching_section_entries(
        list_section_entries(book_root, recursive=True),
        section_num,
    )


def list_section_entries(
    start: Path,
    *,
    recursive: bool = False,
    include_start: bool = False,
) -> list[tuple[Path, str]]:
    """List numbered section directories and Markdown files under ``start``."""
    root = start.expanduser().resolve()
    if not root.is_dir() or _is_removed_path(root):
        return []

    candidates: list[Path] = []
    if include_start:
        candidates.append(root)

    if recursive:
        def raise_walk_error(error: OSError) -> None:
            raise error

        for directory, subdirectories, filenames in os.walk(
            root,
            topdown=True,
            onerror=raise_walk_error,
            followlinks=False,
        ):
            folder = Path(directory)
            subdirectories[:] = [
                name
                for name in subdirectories
                if name not in {REMOVED_DIRECTORY}
                and not (folder / name).is_symlink()
            ]
            candidates.extend(folder / name for name in subdirectories)
            candidates.extend(folder / name for name in filenames)
    else:
        candidates.extend(root.iterdir())

    entries: list[tuple[Path, str]] = []
    for path in candidates:
        if path.is_symlink():
            continue
        if path.is_dir():
            kind = "directory"
            name = path.name
        elif path.is_file() and path.suffix.lower() == ".md":
            kind = "file"
            name = path.stem
            if is_index_marker_or_legacy_name(path.name):
                continue
        else:
            continue

        if SECTION_NUMBER_RE.match(name) is not None:
            entries.append((path, kind))

    return sorted(entries, key=lambda item: (str(item[0]), item[1]))


def find_direct_section_entries(
    parent: Path,
    section_num: str,
    *,
    kind: str | None = None,
) -> list[tuple[Path, str]]:
    """Find numbered section entries directly inside ``parent``."""
    entries = _matching_section_entries(list_section_entries(parent), section_num)
    if kind is not None:
        entries = [
            (path, entry_kind)
            for path, entry_kind in entries
            if entry_kind == kind
        ]
    return entries


def _matching_section_entries(
    entries: list[tuple[Path, str]],
    section_num: str,
) -> list[tuple[Path, str]]:
    if re.fullmatch(r"\d+(?:\.\d+)*", section_num.strip()) is None:
        return []
    expected_number = tuple(int(part) for part in section_num.strip().split("."))

    matches = []
    for path, kind in entries:
        name = path.name if kind == "directory" else path.stem
        match = SECTION_NUMBER_RE.match(name.strip())
        if match is None:
            continue
        number = tuple(int(part) for part in match.group(1).split("."))
        if number == expected_number:
            matches.append((path, kind))

    return sorted(matches, key=lambda item: (item[1], str(item[0])))


def list_directories(
    start: Path,
    *,
    recursive: bool = False,
    include_start: bool = False,
) -> list[Path]:
    """List directories while excluding archived (.removed) trees."""
    root = start.expanduser().resolve()
    if not root.is_dir() or _is_removed_path(root):
        return []

    directories: list[Path] = [root] if include_start else []
    if recursive:
        def raise_walk_error(error: OSError) -> None:
            raise error

        for directory, subdirectories, _ in os.walk(
            root,
            topdown=True,
            onerror=raise_walk_error,
            followlinks=False,
        ):
            folder = Path(directory)
            subdirectories[:] = [
                name
                for name in subdirectories
                if name not in {REMOVED_DIRECTORY}
                and not (folder / name).is_symlink()
            ]
            directories.extend(folder / name for name in subdirectories)
    else:
        directories.extend(
            path
            for path in root.iterdir()
            if path.name not in {REMOVED_DIRECTORY}
            and path.is_dir()
            and not path.is_symlink()
        )

    return sorted(set(directories), key=lambda path: str(path))


def discover_book_roots(start: Path) -> list[Path]:
    """Find the nearest ancestor book root, or all roots below ``start``."""
    current = start.expanduser().resolve()
    if not current.is_dir():
        current = current.parent

    try:
        return [find_book_root(current)]
    except FileNotFoundError:
        pass
    if _is_removed_path(current):
        return []

    def raise_walk_error(error: OSError) -> None:
        raise error

    roots: list[Path] = []
    for directory, subdirectories, files in os.walk(current, onerror=raise_walk_error):
        directory_path = Path(directory)
        if directory_path.name in {REMOVED_DIRECTORY}:
            subdirectories[:] = []
            continue
        subdirectories[:] = [
            name
            for name in subdirectories
            if name not in {REMOVED_DIRECTORY}
            and not (directory_path / name).is_symlink()
        ]
        has_root_marker = _has_book_root_marker(directory_path)
        if has_root_marker:
            if (
                SECTION_NUMBER_RE.match(directory_path.name) is not None
                and any(root in directory_path.parents for root in roots)
            ):
                continue
            roots.append(directory_path)

    return sorted(roots)
