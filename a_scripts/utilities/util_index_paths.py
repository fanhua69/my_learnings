"""Helpers for textbook contents and section introduction paths.

Layout: the contents file lives in the book root
(0_大纲.md / 0_CONTENTS.md) and each section introduction file lives
inside its section directory, always named with 介绍
(e.g. 1.2.0_介绍.md), whatever language the book is in.
Legacy *_index.md / *_INDEX.md / *_简介.md / index.md names are no
longer generated or treated as the standard name; they are only
recognised so normalize_index_filenames() can rename them in place
to the corresponding *_介绍.md.
"""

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


_SECTION_PREFIX = re.compile(r"^(\d+(?:\.\d+)*)(?=[_\s-]|$)")
# Legacy introduction-file names, recognised only for migration to 介绍.
_INDEX_MARKER = re.compile(r"^(.+)\.(?:0|00)_index(\d*)\.md$", re.IGNORECASE)
_CHINESE_INDEX_MARKER = re.compile(
    r"^(\d+(?:\.\d+)*)(?:\.(?:0|00))?_简介(\d*)\.md$", re.IGNORECASE
)
_INTRODUCTION_MARKER = re.compile(
    r"^(.+)\.(?:0|00)_介绍(\d*)\.md$", re.IGNORECASE
)
_UPPER_INDEX_MARKER = re.compile(
    r"^(.+)\.(?:0|00)_INDEX(\d*)\.md$", re.IGNORECASE
)
_SECTIONED_INDEX_MARKER = re.compile(
    r"^(\d+(?:\.\d+)*)_index(\d*)\.md$", re.IGNORECASE
)
_LEGACY_INDEX = re.compile(r"^(?:~|_)?index(\d*)\.md$", re.IGNORECASE)
_CONTENTS_MARKER = re.compile(r"^\d+_(?:大纲|contents)\.md$", re.IGNORECASE)


def is_contents_marker_name(name: str) -> bool:
    return (
        name == "目录.md"
        or name.casefold() == "contents.md"
        or _CONTENTS_MARKER.fullmatch(name) is not None
    )


def directory_identifier(directory: Path | str) -> str:
    name = directory.name if isinstance(directory, Path) else directory
    match = _SECTION_PREFIX.match(name)
    return match.group(1) if match else name


def index_filename(
    directory: Path | str,
    duplicate: int = 1,
    *,
    chinese: bool | None = None,
) -> str:
    # The introduction file is always *_介绍.md; ``chinese`` is kept
    # only for call-site compatibility and no longer changes the name.
    del chinese
    identifier = directory_identifier(directory)
    suffix = "" if duplicate == 1 else str(duplicate)
    width = 1
    if isinstance(directory, Path) and directory.is_dir():
        sibling_widths = []
        for entry in directory.iterdir():
            if entry.name.startswith("."):
                continue
            if entry.is_file() and is_index_marker_or_legacy_name(entry.name):
                continue
            name = entry.stem if entry.is_file() else entry.name
            match = re.match(
                rf"^{re.escape(identifier)}\.(\d+)(?:[_\s-]|$)",
                name,
            )
            if match:
                sibling_widths.append(len(match.group(1)))
        if sibling_widths:
            width = max(sibling_widths)
    zero = "0" * width
    return f"{identifier}.{zero}_介绍{suffix}.md"


def contents_path(book_root: Path) -> Path:
    """Return the book root contents file (0_大纲.md / 0_CONTENTS.md)."""
    for name in ("0_大纲.md", "0_CONTENTS.md", "contents.md", "目录.md"):
        path = book_root / name
        if path.is_file():
            return path
    for path in sorted(book_root.iterdir(), key=lambda entry: entry.name.casefold()):
        if path.is_file() and is_contents_marker_name(path.name):
            return path
    name = "0_大纲.md" if re.search(
        r"[\u3400-\u4dbf\u4e00-\u9fff]",
        book_root.name,
    ) else "0_CONTENTS.md"
    return book_root / name


def section_index_path(
    book_root: Path,
    section_directory: Path,
    duplicate: int = 1,
    *,
    chinese: bool | None = None,
) -> Path:
    if section_directory.resolve() == book_root.resolve():
        return contents_path(book_root)
    return section_directory / index_filename(
        section_directory,
        duplicate,
        chinese=chinese,
    )


def normalize_index_filenames(book_root: Path) -> int:
    """Rename section introduction files in place to *_介绍.md.

    The name is made to match the directory number, and legacy
    *_index.md / *_INDEX.md / *_简介.md / index.md files are renamed
    to the corresponding *_介绍.md. If that file already exists with
    different content, the legacy file is kept as a numbered
    duplicate (*_介绍2.md, ...); identical duplicates are removed.
    Also renames a legacy root contents name (目录.md / contents.md)
    to the standard contents filename. Returns how many files were
    renamed.
    """
    book_root = book_root.resolve()
    renamed = 0

    def raise_walk_error(error: OSError) -> None:
        raise error

    for directory, subdirectories, filenames in os.walk(
        book_root,
        topdown=True,
        onerror=raise_walk_error,
        followlinks=False,
    ):
        folder = Path(directory)
        subdirectories[:] = [
            name for name in subdirectories
            if name != ".removed"
            and not (folder / name).is_symlink()
        ]
        if folder == book_root:
            for legacy_name in ("目录.md", "contents.md"):
                source = folder / legacy_name
                if source.is_file():
                    destination = contents_path(book_root)
                    if source != destination:
                        _move_index_files([source], destination)
                        renamed += 1
            continue

        for filename in filenames:
            if not is_index_marker_or_legacy_name(filename):
                continue
            source = folder / filename
            marker = index_marker_parts(filename)
            if marker is None:
                continue
            destination = section_index_path(book_root, folder, marker[1])
            if source != destination:
                _move_index_files([source], destination)
                renamed += 1

    return renamed


def _move_index_files(sources: list[Path], destination: Path) -> None:
    if not sources:
        return
    sources = sorted(
        sources,
        key=lambda path: (path.stat().st_size, path.name.casefold(), path.name),
        reverse=True,
    )
    primary = destination
    primary.parent.mkdir(parents=True, exist_ok=True)
    next_duplicate = 1
    for source in sources:
        target = primary if next_duplicate == 1 else primary.with_name(
            f"{primary.stem}{next_duplicate}{primary.suffix}"
        )
        while target.exists():
            if target.read_bytes() == source.read_bytes():
                source.unlink()
                next_duplicate += 1
                break
            next_duplicate += 1
            target = primary.with_name(
                f"{primary.stem}{next_duplicate}{primary.suffix}"
            )
        else:
            source.rename(target)
            next_duplicate += 1


def index_marker_parts(filename: str) -> tuple[str, int] | None:
    match = _UPPER_INDEX_MARKER.fullmatch(filename)
    if match is not None:
        identifier = match.group(1)
        if identifier.endswith(".00"):
            identifier = identifier[:-3]
        elif identifier.endswith(".0"):
            identifier = identifier[:-2]
        return identifier, int(match.group(2) or 1)

    match = _INTRODUCTION_MARKER.fullmatch(filename)
    if match is not None:
        identifier = match.group(1)
        if identifier.endswith(".00"):
            identifier = identifier[:-3]
        elif identifier.endswith(".0"):
            identifier = identifier[:-2]
        return identifier, int(match.group(2) or 1)

    match = _INDEX_MARKER.fullmatch(filename)
    if match is not None:
        identifier = match.group(1)
        if identifier.endswith(".00"):
            identifier = identifier[:-3]
        elif identifier.endswith(".0"):
            identifier = identifier[:-2]
        return identifier, int(match.group(2) or 1)

    match = _CHINESE_INDEX_MARKER.fullmatch(filename)
    if match is not None:
        identifier = match.group(1)
        if identifier.endswith(".00"):
            identifier = identifier[:-3]
        elif identifier.endswith(".0"):
            identifier = identifier[:-2]
        return identifier, int(match.group(2) or 1)

    match = _SECTIONED_INDEX_MARKER.fullmatch(filename)
    if match is not None:
        return match.group(1), int(match.group(2) or 1)

    match = _LEGACY_INDEX.fullmatch(filename)
    if match is not None:
        # Bare index.md / _index.md / ~index.md: no section number in
        # the name, so the caller derives it from the directory.
        return "", int(match.group(1) or 1)

    return None


def is_index_marker_name(filename: str) -> bool:
    """True only for the standard introduction name, e.g. 1.2.0_介绍.md."""
    return _INTRODUCTION_MARKER.fullmatch(filename) is not None


def is_legacy_index_marker_name(filename: str) -> bool:
    """True for retired introduction names (*_index.md, *_INDEX.md,
    *_简介.md, index.md) that should be renamed to *_介绍.md."""
    return (
        _UPPER_INDEX_MARKER.fullmatch(filename) is not None
        or _INDEX_MARKER.fullmatch(filename) is not None
        or _CHINESE_INDEX_MARKER.fullmatch(filename) is not None
        or _SECTIONED_INDEX_MARKER.fullmatch(filename) is not None
        or _LEGACY_INDEX.fullmatch(filename) is not None
    )


def is_index_marker_or_legacy_name(filename: str) -> bool:
    """True for a standard *_介绍.md or a legacy name awaiting rename.

    Use this where a legacy file must not be mistaken for an ordinary
    section file before normalize_index_filenames() has renamed it.
    """
    return is_index_marker_name(filename) or is_legacy_index_marker_name(
        filename
    )
