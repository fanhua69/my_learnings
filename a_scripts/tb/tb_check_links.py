#!/usr/bin/env python3
"""Rebuild textbook Markdown directory sections and navigation links."""

from __future__ import annotations
import sys as _sys
from pathlib import Path as _Path
for _d in ('tb', 'dash', 'util'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)

import argparse
import os
import re
import stat
import sys
import tempfile
import uuid
import unicodedata
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from urllib.parse import quote

from util_book_paths import find_book_root
from tb_convert_to_table import convert_tab_tables
from util_index_paths import (
    contents_path,
    is_contents_marker_name,
    is_index_marker_name,
    is_index_marker_or_legacy_name,
    normalize_index_filenames,
    section_index_path,
)
from util_uuid import extract_uuid, md_uuid_comment
from util_markdown_titles import (
    keep_chinese_slash_component,
    markdown_title_text,
    strip_english_parentheticals,
)


NUMBER_PREFIX = re.compile(r"^(\d+(?:\.\d+)*)(?:[\s._-]+(.*))?$")
H1 = re.compile(r"^#\s+(.+?)\s*$")
H2 = re.compile(r"^##\s+(.+?)\s*$")
INTRO_LINE = re.compile(
    r"^\s*\*\*\s*(?:介绍(?:\s*[（(]\s*Introduction\s*[）)])?|Introduction)"
    r"(?:\s*[/／]\s*(?:介绍|Introduction))?"
    r"(?:\s*\*\*\s*(?:[：:]\s*.*)?|[：:]\s*.*\*\*)\s*$",
    re.IGNORECASE,
)
TOC_HEADINGS = {
    "小节索引",
    "目录",
    "本节目录",
    "本章目录",
    "子目录",
    "子章节",
    "当前存在的内容目录",
}
NAV_HEADINGS = {"导航"}
NAV_LINE = re.compile(
    r"^\s*(?:[-*+]\s*)?(?:⬅️|➡️|⬆️|⏺️|⤴️|↕️|<span[^>]*>\s*(?:⟵|⟶)\s*</span>|⟵|⟶|⤴|←|→|↑|•)?\s*"
    r"(?:前一节|上一节|当前节|后一节|下一节|上一层|返回上级|返回最高层|返回上上级|教材名称)\s*[：:]"
)


@dataclass
class Section:
    directory: Path
    name: str
    book_root: Path
    parent: Section | None = None
    children: list[Section] = field(default_factory=list)
    markdown_path: Path | None = None

    @property
    def is_book_root(self) -> bool:
        return self.directory == self.book_root and self.markdown_path is None

    @cached_property
    def index_path(self) -> Path:
        if self.markdown_path is not None:
            return self.markdown_path
        if self.directory == self.book_root:
            return contents_path(self.book_root)
        return section_index_path(self.book_root, self.directory)

    @property
    def clean_name(self) -> str:
        return " ".join(self.name.split()).strip()

    @property
    def section_number(self) -> str | None:
        match = NUMBER_PREFIX.match(self.clean_name)
        if match is None:
            return None
        return ".".join(
            part.lstrip("0") or "0"
            for part in match.group(1).split(".")
        )

    @property
    def section_title_text(self) -> str:
        match = NUMBER_PREFIX.match(self.clean_name)
        if match and match.group(2):
            return match.group(2).strip()
        return self.clean_name


@dataclass(frozen=True)
class MarkdownState:
    original: str
    title: str
    has_concrete_content: bool


def write_text_atomically(path: Path, content: str) -> None:
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(content)
        temporary.chmod(stat.S_IMODE(path.stat().st_mode))
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def parse_num_tuple(number: str) -> tuple[int, ...]:
    return tuple(int(part) for part in number.split("."))


def sort_key(name: str) -> tuple:
    match = NUMBER_PREFIX.match(name.strip())
    if not match:
        return (1, (), name.lower(), name)
    return (0, parse_num_tuple(match.group(1)), name.lower(), name)


def discover(root_path: Path) -> Section:
    root = Section(
        directory=root_path,
        name=root_path.name,
        book_root=root_path,
    )

    def zero_index_container_index(directory: Path) -> Path | None:
        match = NUMBER_PREFIX.match(directory.name)
        if match is None:
            return None
        parts = match.group(1).split(".")
        if len(parts) < 2 or re.fullmatch(r"0+", parts[-1]) is None:
            return None
        index_path = section_index_path(root_path, directory)
        if index_path.is_file() and is_index_marker_name(index_path.name):
            return index_path
        return None

    def walk(
        section: Section,
        directory: Path | None = None,
        recurse: bool = True,
    ) -> None:
        scan_directory = directory or section.directory
        entries = [
            entry
            for entry in scan_directory.iterdir()
            if not entry.name.startswith(".")
            and not (
                scan_directory == root_path
                and entry.is_dir()
                and entry.name == "removed"
            )
        ]
        for entry in entries:
            if entry.is_dir():
                container_index = zero_index_container_index(entry)
                if container_index is not None:
                    # The introduction lives inside its directory now;
                    # a same-named sibling .md is a stale duplicate
                    # left by an earlier split, so remove it instead
                    # of regenerating it.
                    stale_sibling = entry.parent / f"{entry.name}.md"
                    if stale_sibling.is_file() and is_index_marker_name(
                        stale_sibling.name
                    ):
                        stale_sibling.unlink()
                        print(f"已删除多余的介绍文件: {stale_sibling.name}")
                    section.markdown_path = container_index
                    walk(section, entry, recurse=False)
                    continue
                children = Section(
                    directory=entry,
                    name=entry.name,
                    book_root=root_path,
                    parent=section,
                )
                section.children.append(children)
            elif (
                entry.is_file()
                and entry.suffix.lower() == ".md"
                and not is_contents_marker_name(entry.name)
                and not is_index_marker_or_legacy_name(entry.name)
            ):
                section.children.append(
                    Section(
                        directory=scan_directory,
                        name=entry.stem,
                        book_root=root_path,
                        parent=section,
                        markdown_path=entry,
                    )
                )

        section.children.sort(key=lambda child: sort_key(child.name))
        if recurse:
            for child in section.children:
                if child.markdown_path is None:
                    walk(child)

    walk(root)
    return root


def iter_sections(section: Section):
    yield section
    for child in section.children:
        yield from iter_sections(child)


def title_of(section: Section, text: str | None = None) -> str:
    raw_title = ""
    if text is None and section.index_path.is_file():
        text = section.index_path.read_text(encoding="utf-8")
    if text is not None:
        for line in text.splitlines():
            match = H1.match(line)
            if match:
                raw_title = match.group(1).strip()
                break

    if not raw_title:
        raw_title = section.section_title_text or section.clean_name

    raw_title = re.sub(r"^\d+(?:\.\d+)*(?:[\s._-]+)?", "", raw_title).strip()
    raw_title = strip_english_parentheticals(raw_title)
    if section.section_number and raw_title:
        return f"{section.section_number} {raw_title}"
    if section.section_number:
        return section.section_number
    return raw_title or section.clean_name


def display_title_text(title: str) -> str:
    title = keep_chinese_slash_component(title)
    words = title.split("-")
    if len(words) > 1 and all(word.strip() for word in words) and not any(
        char.isspace() for char in title
    ):
        title = " ".join(words)
    return markdown_title_text(title)


def normalized_title(section: Section, text: str | None = None) -> str:
    title = title_of(section, text)
    number = section.section_number
    if number:
        title = re.sub(
            rf"^{re.escape(number)}(?:[\s._-]+)?",
            "",
            title,
        ).strip()
        title = re.sub(
            r"^\d+[\s._-]+",
            "",
            title,
        ).strip()
        return f"{number} {display_title_text(title)}".strip()

    title = re.sub(r"^\d+(?:\.\d+)*[\s._-]+", "", title).strip()
    return display_title_text(title)


def normalized_intro(text: str) -> str:
    intro = re.sub(r"^\d+(?:\.\d+)*(?:[\s._-]+)?", "", text.strip()).strip()
    return intro


def relative_link(source: Section, target: Section) -> str:
    rel = Path(
        os.path.relpath(target.index_path, source.index_path.parent)
    ).as_posix()
    if any(char in rel for char in " ()"):
        return quote(rel, safe="/-._~")
    return rel


def sibling_section(section: Section, offset: int) -> Section | None:
    current = section
    while current.parent is not None:
        siblings = current.parent.children
        position = next(
            (index for index, sibling in enumerate(siblings) if sibling is current),
            -1,
        )
        if position >= 0:
            target_position = position + offset
            if 0 <= target_position < len(siblings):
                return siblings[target_position]
        current = current.parent
    return None


def strip_navigation_section(text: str) -> str:
    lines = text.splitlines()
    result: list[str] = []
    index = 0

    while index < len(lines):
        line = lines[index]
        heading = H2.match(line)

        if heading and heading.group(1).strip() in NAV_HEADINGS:
            index += 1
            while index < len(lines):
                next_heading = H2.match(lines[index])
                if next_heading:
                    break
                index += 1
            continue

        result.append(line)
        index += 1

    return "\n".join(result)


def strip_generated_sections(text: str, *, is_book_root: bool = True) -> str:
    lines = strip_navigation_section(text).splitlines()
    result: list[str] = []
    index = 0

    while index < len(lines):
        line = lines[index]
        heading = H2.match(line)

        if heading and (
            heading.group(1).strip() in TOC_HEADINGS
            and (
                is_book_root
                or heading.group(1).strip() != "当前存在的内容目录"
            )
        ):
            index += 1
            while index < len(lines):
                next_heading = H2.match(lines[index])
                if next_heading:
                    break
                index += 1
            continue

        if NAV_LINE.match(line):
            index += 1
            continue

        result.append(line)
        index += 1

    while result and not result[-1].strip():
        result.pop()
    while result and result[-1].strip() == "---":
        result.pop()
        while result and not result[-1].strip():
            result.pop()

    return "\n".join(result).rstrip() + "\n"


HTML_COMMENT_LINE = re.compile(r"^\s*<!--.*-->\s*$")


def has_concrete_content_text(text: str) -> bool:
    h1_removed = False

    for line in text.splitlines():
        if H1.match(line) and not h1_removed:
            h1_removed = True
            continue
        if INTRO_LINE.match(line):
            continue
        if HTML_COMMENT_LINE.match(line):
            continue
        if line.strip():
            return True

    return False


def has_concrete_content(
    section: Section,
    text: str | None = None,
) -> bool:
    if text is None:
        if not section.index_path.is_file():
            return False
        text = section.index_path.read_text(encoding="utf-8")
    return has_concrete_content_text(
        strip_generated_sections(
            text,
            is_book_root=section.is_book_root,
        )
    )


def content_tree_lines(
    section: Section,
    root: Section,
    depth: int = 0,
    include_empty_section: bool = False,
    scan_progress: list[int] | None = None,
    part_number: str | None = None,
    states: dict[int, MarkdownState] | None = None,
    titles: dict[int, str] | None = None,
) -> list[str]:
    if scan_progress is not None:
        scan_progress[0] += 1
        if scan_progress[0] % 10 == 0:
            print(
                f"第{part_number}部分已检索 {scan_progress[0]} 个目录或 Markdown 文件...",
                flush=True,
            )

    state = states.get(id(section)) if states is not None else None
    section_has_content = (
        state.has_concrete_content
        if state is not None
        else has_concrete_content(section)
    )
    child_lines: list[str] = []
    for child in section.children:
        child_lines.extend(
            content_tree_lines(
                child,
                root,
                depth + 1,
                scan_progress=scan_progress,
                part_number=part_number,
                states=states,
                titles=titles,
            )
        )

    if not section_has_content and section.markdown_path is not None:
        return []
    if not section_has_content and not child_lines and not include_empty_section:
        return []

    label = (
        titles[id(section)]
        if titles is not None
        else normalized_title(section)
    )
    if section_has_content:
        label = f"[{label}]({relative_link(root, section)})"
    lines = [f"{'  ' * depth}- {label}"]
    lines.extend(child_lines)
    return lines


# --- Table normalization (merged from normalize_tables.py) ---
# Class-table text (pipe / space / tab aligned) becomes Markdown
# tables, columns padded to equal display width, left aligned.
SEPARATOR_CELL_RE = re.compile(r"^:?[-—–]{1,}:?$")


def split_cells(line: str) -> list[str] | None:
    if "|" not in line:
        return None
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    if len(cells) < 2 or all(not cell for cell in cells):
        return None
    return cells


def is_separator(cells: list[str]) -> bool:
    return all(SEPARATOR_CELL_RE.match(cell) for cell in cells if cell) and any(cells)


def split_space_cells(line: str) -> list[str] | None:
    """Split a space/tab-aligned table row on runs of 2+ spaces or tabs."""
    if re.match(r"^\s*[-*+]\s+\S", line):
        return None  # a list item, not a table row
    cells = [cell.strip() for cell in re.split(r"\t| {2,}", line.strip())]
    cells = [cell for cell in cells if cell]
    if len(cells) < 2:
        return None
    return cells


def is_space_separator(line: str) -> int:
    """Return column count if line is dash groups separated by spaces, else 0."""
    groups = line.strip().split()
    if len(groups) >= 2 and all(re.fullmatch(r"-{2,}", group) for group in groups):
        return len(groups)
    return 0


# Measured in David's editor font (2026-12-19 screenshot): one Chinese
# character is 1.6 Latin letters wide, not 2 (regression on the
# 2026-12-19 screenshots: right border vs. hanzi count). PAD_BIAS
# centers the unavoidable integer-space rounding error.
HANZI_WIDTH = 1.66
PAD_BIAS = 0.2


def display_width(text: str) -> float:
    return sum(HANZI_WIDTH if unicodedata.east_asian_width(ch) in "WF" else 1
               for ch in text)


def pad_cell(text: str, width: float) -> str:
    # Mix regular spaces (width 1) and ideographic spaces U+3000
    # (width HANZI_WIDTH=1.6) to hit 0.2-wide steps.
    need = width - display_width(text)
    if need <= 0:
        return text
    best = None
    for full in range(int(need / HANZI_WIDTH) + 2):
        for half in range(int(need) + 2):
            err = abs(full * HANZI_WIDTH + half - need)
            if best is None or err < best[0]:
                best = (err, full, half)
    _, full, half = best
    return text + "\u3000" * full + " " * half


def format_table(rows: list[list[str]], columns: int) -> list[str]:
    """Markdown table with each column padded to a uniform display width,
    cell content left-aligned."""
    normalized = [
        (row + [""] * (columns - len(row)))[:columns] for row in rows
    ]
    widths = [
        max(3.0, *(display_width(row[col]) for row in normalized))
        for col in range(columns)
    ]
    lines = [
        "| " + " | ".join(pad_cell(cell, widths[col])
                           for col, cell in enumerate(normalized[0])) + " |",
        "| " + " | ".join("-" * round(widths[col]) for col in range(columns)) + " |",
    ]
    for row in normalized[1:]:
        lines.append(
            "| " + " | ".join(pad_cell(cell, widths[col])
                               for col, cell in enumerate(row)) + " |"
        )
    return lines


def format_row(cells: list[str], width: int) -> str:
    padded = cells + [""] * (width - len(cells))
    return "| " + " | ".join(padded[:width]) + " |"


def collect_space_rows(lines, index, columns):
    """Collect space/tab-aligned rows (blank lines between rows allowed).

    A continuation line holding a single cell (wrapped column text) is
    appended to the previous row's second cell.
    Returns (rows, next_index).
    """
    rows = []
    while index < len(lines):
        probe = index
        while probe < len(lines) and not lines[probe].strip():
            probe += 1
        if probe >= len(lines):
            break
        line = lines[probe]
        if "|" in line or line.lstrip().startswith(("#", "```")):
            break
        if re.fullmatch(r"\s*-{10,}\s*", line):
            probe += 1
            index = probe
            break
        cells = split_space_cells(line)
        if cells and cells[0] in ("-", "*", "+"):
            break
        if cells is not None and len(cells) == columns - 1:
            # Last two columns merged by single spaces, e.g.
            # "Concrete Implementation 实现抽象接口的具体类型":
            # split where English text meets Chinese text.
            match = re.match(
                r"^([A-Za-z][A-Za-z0-9 /+.-]*?)\s+([\u4e00-\u9fff].*)$",
                cells[-1],
            )
            if match:
                cells = cells[:-1] + [match.group(1).strip(), match.group(2).strip()]
        if cells is not None and len(cells) == columns:
            rows.append(cells)
            index = probe + 1
            continue
        # Wrapped continuation: one indented cell under a middle column.
        stripped = line.strip()
        if rows and stripped and len(line) - len(line.lstrip()) >= 4 \
                and split_space_cells(line) is None:
            rows[-1][1] = (rows[-1][1] + " " + stripped).strip()
            index = probe + 1
            continue
        break
    return rows, index


def normalize_tables(text: str) -> tuple[str, int]:
    lines = text.splitlines()
    out: list[str] = []
    tables = 0
    index = 0
    in_code = False
    while index < len(lines):
        line = lines[index]
        if line.lstrip().startswith("```"):
            in_code = not in_code
            out.append(line)
            index += 1
            continue
        if in_code:
            out.append(line)
            index += 1
            continue




        # Long dash border line right before a table: drop it.
        if re.fullmatch(r"\s*-{10,}\s*", line):
            probe = index + 1
            while probe < len(lines) and not lines[probe].strip():
                probe += 1
            if probe < len(lines) and ("|" in lines[probe]
                                       or split_space_cells(lines[probe])):
                index += 1
                continue

        # Blank-line-separated space-aligned table without separator row:
        # 3+ rows with the same column count, first row is the header.
        if "|" not in line:
            header = split_space_cells(line)
            if header and len(header) >= 2:
                extra, next_index = collect_space_rows(lines, index + 1, len(header))
                if len(extra) >= 2:
                    columns = len(header)
                    out.extend(format_table([header] + extra, columns))
                    tables += 1
                    index = next_index
                    continue

        # Tab-separated table without a separator row: 2+ consecutive lines
        # with the same number of tab-separated cells; first line is header.
        if ("\t" in line and "|" not in line
                and not (index + 1 < len(lines)
                         and is_space_separator(lines[index + 1]))):
            header = [c.strip() for c in line.strip().split("\t")]
            if len(header) >= 2 and all(header):
                rows = [header]
                lookahead = index + 1
                while lookahead < len(lines) and "\t" in lines[lookahead]:
                    cells = [c.strip() for c in lines[lookahead].strip().split("\t")]
                    if len(cells) != len(header):
                        break
                    rows.append(cells)
                    lookahead += 1
                if len(rows) >= 2:
                    columns = len(header)
                    out.extend(format_table(rows, columns))
                    tables += 1
                    index = lookahead
                    continue

        # Space-aligned table: header, dash-group separator, data rows.
        if index + 1 < len(lines) and "|" not in line:
            columns = is_space_separator(lines[index + 1])
            header = split_space_cells(line)
            if columns and header and len(header) == columns:
                rows = [header]
                index += 2
                while index < len(lines) and lines[index].strip():
                    cells = split_space_cells(lines[index])
                    if cells is None or len(cells) != columns:
                        break
                    rows.append(cells)
                    index += 1
                out.extend(format_table(rows, columns))
                tables += 1
                continue

        # A table starts when a pipe line is followed by a separator line.
        header = split_cells(line)
        separator = split_cells(lines[index + 1]) if index + 1 < len(lines) else None
        if header and separator and is_separator(separator):
            rows = [header]
            index += 2
            while index < len(lines):
                cells = split_cells(lines[index])
                if cells is None or is_separator(cells):
                    break
                rows.append(cells)
                index += 1
            width = max(len(row) for row in rows)
            # Repair a list that was wrongly converted earlier: header cell
            # starts with "- " and data rows have a lone "-" first cell.
            if rows and all(
                len(row) >= 2 and row[0] == "-" for row in rows
            ):
                for row in rows:
                    text = " ".join(cell for cell in row if cell and cell != "-")
                    out.append(text if text.startswith("- ") else f"- {text}")
                    out.append("")
                if out and out[-1] == "":
                    out.pop()
                tables += 1
                continue
            extra, index = collect_space_rows(lines, index, width)
            rows.extend(extra)
            out.extend(format_table(rows, width))
            tables += 1
            continue

        out.append(line)
        index += 1

    result = "\n".join(out)
    if text.endswith("\n"):
        result += "\n"
    return result, tables




def rebuild_markdown(
    section: Section,
    root: Section,
    titles: dict[int, str] | None = None,
    states: dict[int, MarkdownState] | None = None,
    state: MarkdownState | None = None,
) -> tuple[str, bool]:
    if state is None:
        original = (
            section.index_path.read_text(encoding="utf-8")
            if section.index_path.is_file()
            else ""
        )
        title = normalized_title(section, original)
    else:
        original = state.original
        title = state.title
    file_uuid, original_without_uuid = extract_uuid(original)
    base, _ = convert_tab_tables(
        strip_generated_sections(
            original_without_uuid,
            is_book_root=section.is_book_root,
        )
    )
    base, _tables = normalize_tables(base)
    base_lines = base.splitlines()

    has_existing_intro = False
    content_lines: list[str] = []
    h1_removed = False
    for line in base_lines:
        h1_match = H1.match(line)
        if h1_match and not h1_removed:
            h1_removed = True
            continue
        if INTRO_LINE.match(line):
            if has_existing_intro:
                # 只保留第一个介绍；后面的多是拆分时合并进来的
                # 子节介绍，子节文件里已有，不重复留。
                continue
            has_existing_intro = True
            # 介绍内容前面的号码去掉，如 "6 头文件依赖" -> "头文件依赖"
            line = re.sub(
                r"^(\s*\*\*介绍\*\*\s*[:：]\s*)"
                r"\d+(?:\.\d+)*[\s.、:：-]+",
                r"\1", line)
        content_lines.append(line)

    while content_lines and not content_lines[0].strip():
        content_lines.pop(0)
    while content_lines and not content_lines[-1].strip():
        content_lines.pop()

    lines = [md_uuid_comment(file_uuid), "", f"# {title}", ""]
    if not has_existing_intro:
        lines.extend([f"**介绍**: {normalized_intro(title)}", ""])
    if content_lines:
        lines.extend(content_lines)
        lines.append("")

    previous = sibling_section(section, -1)
    following = sibling_section(section, 1)
    parent = section.parent

    if titles is None:
        titles = {
            id(node): normalized_title(node)
            for node in iter_sections(root)
        }

    if section.children:
        lines.extend(["", "## 目录", ""])
        for child in section.children:
            label = titles[id(child)]
            lines.append(
                f"- [{label}]({relative_link(section, child)})"
            )

    if section.directory == section.book_root:
        content_lines: list[str] = []
        for index, child in enumerate(section.children, start=1):
            part_number = child.section_number or f"{index:02d}"
            print(f"正在检索第{part_number}部分......", flush=True)
            scan_progress = [0]
            content_lines.extend(
                content_tree_lines(
                    child,
                    section,
                    scan_progress=scan_progress,
                    part_number=part_number,
                    states=states,
                    titles=titles,
                )
            )
            print(
                f"第{part_number}部分检索完成（共 {scan_progress[0]} 项）",
                flush=True,
            )
        if content_lines:
            lines.extend(["", "## 当前存在的内容目录", ""])
            lines.extend(content_lines)

    lines.extend(["", "---", "", "## 导航", ""])
    if previous is not None:
        lines.append(
            f"⬅️ 上一节：[{titles[id(previous)]}]"
            f"({relative_link(section, previous)})"
        )
    else:
        lines.append("⬅️ 上一节：无（这是本目录的第一页）")

    lines.append(f"⏺️ 当前节：[{titles[id(section)]}]({relative_link(section, section)})")

    if following is not None:
        lines.append(
            f"➡️ 下一节：[{titles[id(following)]}]"
            f"({relative_link(section, following)})"
        )
    else:
        lines.append("➡️ 下一节：无（这是本目录的最后一页）")

    if parent is not None:
        lines.append(
            f"⬆️ 返回上级：[{titles[id(parent)]}]"
            f"({relative_link(section, parent)})"
        )

    grandparent = parent.parent if parent is not None else None
    if grandparent is not None:
        lines.append(
            f"⤴️ 返回上上级：[{titles[id(grandparent)]}]"
            f"({relative_link(section, grandparent)})"
        )

    root_link = relative_link(section, root)
    lines.append(
        f"↕️ 教材名称：[{titles[id(root)]}]({root_link})"
    )
    lines.append("🆗 你写一下这一节，重要内容以及词汇加英语，写成md，如果有图就写mermaid格式")

    rebuilt = "\n".join(lines).rstrip() + "\n"
    return rebuilt, rebuilt != original


def all_markdown_sections(root: Section):
    root.book_root.mkdir(parents=True, exist_ok=True)
    for section in iter_sections(root):
        if not section.index_path.exists():
            section.index_path.parent.mkdir(parents=True, exist_ok=True)
            section.index_path.touch()
        yield section


def main() -> int:
    parser = argparse.ArgumentParser(
        description="统一重建教材 Markdown 的目录和前后上级导航"
    )
    parser.add_argument(
        "root",
        nargs="?",
        help="教材根目录；省略时从当前目录向上查找教材目录标记文件",
    )
    args = parser.parse_args()

    try:
        root_path = (
            Path(args.root).expanduser().resolve()
            if args.root is not None
            else find_book_root(Path.cwd())
        )
    except OSError as exc:
        print(f"错误: 无法确定教材根目录: {exc}", file=sys.stderr)
        return 1

    if not root_path.is_dir():
        print(f"错误: 根目录不存在: {root_path}", file=sys.stderr)
        return 1

    # Retired *_index.md names are renamed to *_介绍.md first, so the
    # navigation below only ever sees the standard name.
    renamed = normalize_index_filenames(root_path)
    if renamed:
        print(f"已将 {renamed} 个旧索引文件名改为 *_介绍.md")

    root = discover(root_path)
    sections = list(all_markdown_sections(root))
    progress_interval = max(1, (len(sections) + 19) // 20)
    print(f"正在读取并分析 {len(sections)} 个 Markdown 文件...", flush=True)
    titles: dict[int, str] = {}
    states: dict[int, MarkdownState] = {}
    for index, section in enumerate(sections, start=1):
        original = section.index_path.read_text(encoding="utf-8")
        base = strip_generated_sections(
            original,
            is_book_root=section.is_book_root,
        )
        state = MarkdownState(
            original=original,
            title=normalized_title(section, original),
            has_concrete_content=has_concrete_content_text(base),
        )
        states[id(section)] = state
        titles[id(section)] = state.title
        if (
            index == 1
            or index % progress_interval == 0
            or index == len(sections)
        ):
            display = section.index_path.relative_to(root_path).as_posix()
            print(
                f"正在分析 Markdown（{index}/{len(sections)}）：{display}",
                flush=True,
            )
    print(
        f"正在使用缓存生成并比较 {len(sections)} 个 Markdown 文件的导航...",
        flush=True,
    )
    updates: list[tuple[Path, str, str]] = []
    for index, section in enumerate(sections, start=1):
        display = section.index_path.relative_to(root_path).as_posix()
        if (
            index == 1
            or index % progress_interval == 0
            or index == len(sections)
        ):
            print(
                f"正在生成导航（{index}/{len(sections)}）：{display}",
                flush=True,
            )
        rebuilt, changed = rebuild_markdown(
            section,
            root,
            titles,
            states,
            states[id(section)],
        )
        if not changed:
            continue
        print(display)
        updates.append((section.index_path, rebuilt, states[id(section)].original))

    written: list[tuple[Path, str]] = []
    try:
        for path, rebuilt, original in updates:
            write_text_atomically(path, rebuilt)
            written.append((path, original))
    except OSError:
        rollback_errors: list[str] = []
        for path, original in reversed(written):
            try:
                write_text_atomically(path, original)
            except OSError as rollback_error:
                rollback_errors.append(f"{path}: {rollback_error}")
        if rollback_errors:
            raise OSError(
                "导航重建失败且部分回滚失败:\n" + "\n".join(rollback_errors)
            )
        raise
    changed_count = len(updates)

    print(
        f"\n共处理 {len(sections)} 个 Markdown 文件："
        f"需要重建 {changed_count} 个"
    )
    print("已统一重建目录和前后上级导航")
    return 0


if __name__ == "__main__":
    sys.exit(main())
