
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Recursively collect all files from a textbook directory.

Section index files retain their section-numbered names:
    2.1_示例/2.1.0_介绍.md -> 2.1.0_介绍.md

Other files are prefixed with the same section number when they are
inside a numbered directory:
    1.2.2/readme.pdf -> 1.2.2_readme.pdf

Usage:
    python tb_collect_index.py SOURCE_DIR DEST_DIR
"""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path
import re

from util_index_paths import (
    index_filename,
    index_marker_parts,
    is_index_marker_or_legacy_name,
)
from util_markdown_titles import remove_question_marks_from_name


SECTION_PREFIX = re.compile(r"^(\d+(?:\.\d+)*)[_\s]+")


def get_section_number(directory: Path, source_dir: Path) -> str | None:
    current = directory
    while current != source_dir:
        match = SECTION_PREFIX.match(current.name)
        if match:
            return match.group(1)
        if source_dir not in current.parents:
            break
        current = current.parent
    return None


def collect_index_files(source_dir: Path, dest_dir: Path):
    source_dir = source_dir.resolve()
    dest_dir = dest_dir.resolve()

    if not source_dir.is_dir():
        raise NotADirectoryError(f"Source directory not found: {source_dir}")

    # Recursively find every regular file.
    source_files = [
        p for p in source_dir.rglob("*")
        if p.is_file()
        and not p.is_symlink()
        and dest_dir not in p.parents
    ]

    # Check filename collisions before copying.
    targets = {}

    for src in sorted(source_files, key=lambda p: p.as_posix()):
        section_number = get_section_number(src.parent, source_dir)

        if is_index_marker_or_legacy_name(src.name):
            marker_parts = index_marker_parts(src.name)
            target_name = index_filename(
                src.parent,
                marker_parts[1] if marker_parts is not None else 1,
            )
        elif src.parent == source_dir:
            target_name = src.name
        elif section_number:
            target_name = f"{section_number}_{src.name}"
        else:
            target_name = f"{src.parent.name}_{src.name}"

        target = dest_dir / remove_question_marks_from_name(target_name)

        if target in targets:
            raise RuntimeError(
                f"Filename collision: {target.name}\n"
                f"  First:  {targets[target]}\n"
                f"  Second: {src}\n"
                "Two directories have the same name."
            )

        targets[target] = src

    existing_targets = [target for target in targets if target.exists()]
    if existing_targets:
        raise FileExistsError(
            "Destination files already exist; no files were copied:\n"
            + "\n".join(f"  {path}" for path in existing_targets)
        )

    # Stage every copy first, then publish the full set. A failed copy or
    # rename removes staged/committed files so the destination stays complete.
    print(f"\nFound {len(source_files)} files.\n")
    dest_dir.mkdir(parents=True, exist_ok=True)
    staged: list[tuple[Path, Path, Path]] = []
    committed: list[Path] = []
    try:
        for target, src in targets.items():
            descriptor, temporary_name = tempfile.mkstemp(
                prefix=f".{target.name}.", suffix=".tmp", dir=dest_dir
            )
            os.close(descriptor)
            temporary = Path(temporary_name)
            staged.append((src, temporary, target))
            shutil.copy2(src, temporary)
        for src, temporary, target in staged:
            temporary.rename(target)
            committed.append(target)
            print(f"[COPY] {src.relative_to(source_dir)}")
            print(f"    -> {target}")
    except OSError:
        rollback_errors: list[str] = []
        for target in reversed(committed):
            try:
                target.unlink(missing_ok=True)
            except OSError as rollback_error:
                rollback_errors.append(f"{target}: {rollback_error}")
        for _, temporary, _ in staged:
            try:
                temporary.unlink(missing_ok=True)
            except OSError as rollback_error:
                rollback_errors.append(f"{temporary}: {rollback_error}")
        if rollback_errors:
            raise OSError(
                "Copy failed and partial rollback failed:\n"
                + "\n".join(rollback_errors)
            )
        raise

    print(f"\nCompleted: {len(source_files)} files copied.")
    print(f"Destination: {dest_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="Collect all files recursively, prefixing names with section numbers."
    )

    parser.add_argument("source", help="Source directory")
    parser.add_argument("destination", help="Destination directory")

    args = parser.parse_args()

    try:
        collect_index_files(
            Path(args.source),
            Path(args.destination)
        )
    except (OSError, RuntimeError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
