#!/usr/bin/env python3
"""Rebuild textbook Markdown directory sections and navigation links."""

from __future__ import annotations
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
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
_QUOTE_PREFIX_RE = re.compile(r"^\s*((?:>\s*)+)(.*)$")


def quote_prefix(line: str) -> tuple[str, str]:
    """('> ', rest) for a blockquote line, ('', line) otherwise.

    The prefix is normalized to one '> ' per quote level, so a table
    inside a callout is emitted as '> | ... |' on every row.
    """
    match = _QUOTE_PREFIX_RE.match(line)
    if match is None:
        return "", line
    return "> " * match.group(1).count(">"), match.group(2)


def split_cells(line: str) -> list[str] | None:
    # A blockquote table row is '> | a | b |': the quote marker sits
    # before the first pipe, not inside the first cell.
    _, line = quote_prefix(line) if line.lstrip().startswith(">") else ("", line)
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
    _, line = quote_prefix(line)
    if re.match(r"^\s*[-*+]\s+\S", line):
        return None  # a list item, not a table row
    cells = [cell.strip() for cell in re.split(r"\t| {2,}", line.strip())]
    cells = [cell for cell in cells if cell]
    if len(cells) < 2:
        return None
    return cells


def is_space_separator(line: str) -> int:
    """Return column count if line is dash groups separated by spaces, else 0."""
    _, line = quote_prefix(line)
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


def format_table(rows: list[list[str]], columns: int,
                 prefix: str = "") -> list[str]:
    """Markdown table with each column padded to a uniform display width,
    cell content left-aligned. prefix (e.g. '> ') goes before the first
    pipe of every row, for tables inside a blockquote/callout."""
    normalized = [
        (row + [""] * (columns - len(row)))[:columns] for row in rows
    ]
    widths = [
        max(3.0, *(display_width(row[col]) for row in normalized))
        for col in range(columns)
    ]
    lines = [
        prefix + "| " + " | ".join(pad_cell(cell, widths[col])
                           for col, cell in enumerate(normalized[0])) + " |",
        prefix + "| " + " | ".join("-" * round(widths[col]) for col in range(columns)) + " |",
    ]
    for row in normalized[1:]:
        lines.append(
            prefix + "| " + " | ".join(pad_cell(cell, widths[col])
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
        while probe < len(lines) and not quote_prefix(lines[probe])[1].strip():
            probe += 1
        if probe >= len(lines):
            break
        _, line = quote_prefix(lines[probe])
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


_CPP_MARKER = re.compile(r"^(\s*(?:>\s*)+|\s*)(cpp|c\+\+)\s*$", re.IGNORECASE)
_FENCE_LINE = re.compile(r"^\s*(?:>\s*)*(`{3,}|~{3,})")


def _fence_transition(state, line):
    """CommonMark fence tracking: state is None or (char, length).

    Returns (new_state, is_boundary). A closing fence must use the
    same character, be at least as long as the opening fence, and
    carry no info string. Simple parity toggling breaks on a stray
    ```` (four backticks) wrapping a ```cpp block: every later fence
    flips, and prose lines get judged as inside code.
    """
    match = _FENCE_LINE.match(line)
    if not match:
        return state, False
    fence = match.group(1)
    if state is None:
        return (fence[0], len(fence)), True
    if (fence[0] == state[0] and len(fence) >= state[1]
            and not line[match.end():].strip()):
        return None, True
    return state, False


def remove_orphan_fences(text: str) -> tuple[str, int]:
    """Remove a stray ```` line that swallows prose (intro/heading).

    A bare fence of 4+ with no info string whose enclosed content
    starts with markdown prose (**介绍** or a heading) before any
    nested fence is an orphan left by copy-paste, e.g. line 7 of
    2.1.1_对象创建问题.md enclosed the intro, ## 1 heading and a
    ```cpp block, so the whole intro rendered as one code block.
    Legitimate ```` wrapping a ``` example has the nested fence as
    the first non-blank line, so it is left alone. When one nested
    fence is inside, only the orphan opening is removed and the
    closing ```` then closes the nested block; with no nested fence
    both orphan lines go.
    """
    lines = text.splitlines()
    removed = 0
    index = 0
    state = None
    while index < len(lines):
        line = lines[index]
        match = _FENCE_LINE.match(line)
        if state is not None or not match:
            state, _ = _fence_transition(state, line)
            index += 1
            continue
        fence = match.group(1)
        if len(fence) < 4 or line[match.end():].strip():
            state, _ = _fence_transition(state, line)
            index += 1
            continue
        # Candidate orphan: find its closing fence.
        close = None
        nested = []
        for probe in range(index + 1, len(lines)):
            probe_match = _FENCE_LINE.match(lines[probe])
            if not probe_match:
                continue
            probe_fence = probe_match.group(1)
            if (probe_fence[0] == fence[0]
                    and len(probe_fence) >= len(fence)
                    and not lines[probe][probe_match.end():].strip()):
                close = probe
                break
            nested.append(probe)
        if close is None:
            state, _ = _fence_transition(state, line)
            index += 1
            continue
        first_nested = nested[0] if nested else close
        has_prose = any(
            re.match(r"\s*(#{1,6}\s|\*\*介绍\*\*)", lines[probe])
            for probe in range(index + 1, first_nested)
        )
        if not has_prose or len(nested) > 1:
            state, _ = _fence_transition(state, line)
            index += 1
            continue
        del lines[index]
        removed += 1
        if not nested:
            del lines[close - 1]
            removed += 1
        # Re-scan from the same index with fresh fence state.
        state = None
        index = 0
    result = "\n".join(lines)
    if text.endswith("\n"):
        result += "\n"
    return result, removed


_CODE_START = re.compile(
    r"^(#\s*(include|define|pragma|ifdef|ifndef|endif|else|elif)\b"
    r"|//|/\*|\*|}|\)|\]|;|"
    r"(struct|class|template|namespace|using|typedef|enum|union|"
    r"void|int|bool|char|double|float|long|short|unsigned|signed|"
    r"auto|const|constexpr|static|virtual|public|private|protected|"
    r"return|if|else|for|while|do|switch|case|default|break|continue|"
    r"new|delete|this|sizeof|friend|inline|explicit|override|final|"
    r"try|catch|throw|noexcept|nullptr|true|false|"
    r"typename|concept|requires|co_await|co_return|co_yield)\b)"
)
# A code line ending in one of these continues on the next line, even when
# that next line alone does not look like code (a bare argument, an enum
# value, a template parameter, ...).
_CONTINUATION_END = (",", "(", "[", "<", "=", "+", "-", "*", "/",
                     "&&", "||", "?", ":", "<<", ">>", "\\")


def _is_prose_line(content: str) -> bool:
    """Conservative prose test for ending an auto-fenced cpp block."""
    stripped = content.strip()
    if not stripped:
        return False
    if stripped.startswith("//"):
        return False
    # Long Chinese prose is prose even when it starts with a code token,
    # e.g. "delete p 时，编译器只知道 p 的静态类型是 Shape*。..." was
    # swallowed into the fence because _CODE_START matched "delete".
    # Judge the part before any // comment, and never a line that ends
    # like code (; { }), so Chinese comments / string literals in real
    # code stay code.
    before_comment = stripped.split("//", 1)[0].rstrip()
    if (len(re.findall(r"[一-鿿]", before_comment)) >= 8
            and re.search(r"[。，]", before_comment)
            and not before_comment.endswith((";", "{", "}"))):
        return True
    if _CODE_START.match(stripped):
        return False
    if stripped.startswith(("[!", "# ", "##", "- ", "* ", "|")):
        return True
    # Code before a trailing // comment decides, Chinese comment or not.
    code_part = stripped.split("//", 1)[0].rstrip()
    if code_part.endswith((";", "{", "}", ":", "\\")) and \
            not re.search(r"[。；]$", code_part):
        # A lone label-like Chinese line ending in ： is prose, handled below.
        if not (code_part.endswith(":") and
                len(re.findall(r"[一-鿿]", code_part)) >= 4):
            return False
    cjk = len(re.findall(r"[一-鿿]", stripped))
    if cjk >= 4 and re.search(r"[。，：；？！]", stripped):
        return True
    if cjk >= 10:
        return True
    # English sentence: several words, sentence end, no code tokens.
    if (len(stripped.split()) >= 5 and stripped.endswith((".", "?", "!"))
            and not re.search(r"[;{}]|::|->|\(\)", stripped)):
        return True
    return False


def _looks_like_code(content: str) -> bool:
    stripped = content.strip()
    if not stripped:
        return False
    if _is_prose_line(stripped):
        return False
    if _CODE_START.match(stripped):
        return True
    if re.search(r"(;|{|}|::|->|<<|>>|\bstd::)", stripped):
        return True
    if re.match(r"^[\w:<>,&*\s]+\([^)]*\)\s*(const\s*)?[{;]?$", stripped):
        return True
    if re.match(r"^[\w.]+\s*(\.|->|=|\+=|-=|\+\+|--)", stripped):
        return True
    # A short comma-terminated fragment is a continuation item (enum
    # value, argument, parameter), not a sentence.
    if (stripped.endswith(",") and len(stripped.split()) <= 3
            and not re.search(r"[一-鿿]", stripped)
            and re.match(r"^[\w:<>*&.\[\]\s]+,$", stripped)):
        return True
    return False



def _fence_inversion_score(lines: list[str]) -> int:
    """Badness of fence pairing: prose/headings in, code out.

    A stray or missing fence flips every later block: headings and
    Chinese prose render inside code boxes while cpp renders as plain
    text (2.1.1_对象创建问题.md preview, 2026-12-21). Headings need
    '# ' so #include inside a block is not counted.
    """
    state = None
    info = ""
    score = 0
    for line in lines:
        new_state, boundary = _fence_transition(state, line)
        if boundary:
            if new_state is not None:
                match = _FENCE_LINE.match(line)
                rest = line[match.end():].strip() if match else ""
                info = rest.split()[0].lower() if rest else ""
            else:
                info = ""
            state = new_state
            continue
        if state is not None:
            # A labelled block (```markdown example, ```python with
            # Chinese # comments, ```yaml, ...) is intentional: its
            # headings/prose are its content, not inversion evidence.
            if info not in ("", "cpp", "c++"):
                continue
            if re.match(r"#{1,6}\s", line):
                score += 5
            elif _is_prose_line(line):
                score += 2
        elif "uuid:" not in line and _looks_like_code(line):
            score += 2
    if state is not None:
        score += 10  # unclosed fence swallows the rest of the page
    return score


def _code_outside_fences(lines: list[str]) -> int:
    """Code-looking lines outside any fence (inversion evidence)."""
    state = None
    count = 0
    for line in lines:
        new_state, boundary = _fence_transition(state, line)
        if boundary:
            state = new_state
            continue
        if state is None and "uuid:" not in line \
                and _looks_like_code(line):
            count += 1
    return count


def repair_inverted_fences(text: str) -> tuple[str, int]:
    """Repair inverted fence pairing, label bare cpp fences.

    Try deleting each bare fence line; accept a deletion only when
    the inversion score drops by at least 10 and to under half, so
    legitimate fences (score already low) are never touched. Repeat
    for multiple strays. Also drop empty fence pairs and give bare
    openings whose body looks like cpp a ```cpp info string; plain
    diagrams (names/arrows) stay bare.
    """
    lines = text.splitlines()
    changed = 0
    for _ in range(5):
        base = _fence_inversion_score(lines)
        if base < 20:
            break
        # Prose/headings inside a bare block alone may be an
        # intentional example/quotation block. Only repair when
        # real code is also stranded outside fences, which is the
        # inverted-pairing signature.
        if _code_outside_fences(lines) < 3:
            break
        best = None
        for index, line in enumerate(lines):
            match = _FENCE_LINE.match(line)
            if not match or line[match.end():].strip():
                continue  # only bare fences are deletion candidates
            trial = lines[:index] + lines[index + 1:]
            score = _fence_inversion_score(trial)
            if best is None or score < best[0]:
                best = (score, index)
        # Also try inserting a missing bare fence before a line.
        insert_best = None
        # Only lines whose classification disagrees with their fence
        # state can be where a fence is missing; trying every line
        # would make cc crawl on a long page.
        candidates = set()
        scan_state = None
        for index, line in enumerate(lines):
            new_state, boundary = _fence_transition(scan_state, line)
            if boundary:
                scan_state = new_state
                continue
            mismatched = (
                (scan_state is not None
                 and (re.match(r"#{1,6}\s", line)
                      or _is_prose_line(line)))
                or (scan_state is None and _looks_like_code(line)))
            if mismatched:
                candidates.add(index)
                candidates.add(index + 1)
        for index in sorted(candidates):
            if index >= len(lines):
                continue
            line = lines[index]
            if not line.strip() or _FENCE_LINE.match(line):
                continue
            trial = lines[:index] + ["```"] + lines[index:]
            score = _fence_inversion_score(trial)
            if insert_best is None or score < insert_best[0]:
                insert_best = (score, index)
        if insert_best is not None and (best is None
                                        or insert_best[0] < best[0]):
            if base - insert_best[0] < 10 or insert_best[0] * 2 >= base:
                break
            lines.insert(insert_best[1], "```")
            changed += 1
            continue
        if best is None or base - best[0] < 10 or best[0] * 2 >= base:
            break
        del lines[best[1]]
        changed += 1
    # Empty fence pairs and bare-cpp labelling, pairing-aware so a
    # labelled block's closing fence is never taken as an opening and
    # a legitimate ```` wrapping a ``` example is copied untouched.
    out: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        match = _FENCE_LINE.match(line)
        if not match:
            out.append(line)
            index += 1
            continue
        fence = match.group(1)
        close = None
        nested = False
        for probe in range(index + 1, len(lines)):
            probe_match = _FENCE_LINE.match(lines[probe])
            if not probe_match:
                continue
            if (probe_match.group(1)[0] == fence[0]
                    and len(probe_match.group(1)) >= len(fence)
                    and not lines[probe][probe_match.end():].strip()):
                close = probe
                break
            nested = True
        if close is None:
            out.extend(lines[index:])
            break
        body = lines[index + 1:close]
        if not nested and not any(part.strip() for part in body):
            changed += 1
            index = close + 1
            continue
        if not nested and not line[match.end():].strip():
            code_lines = sum(1 for part in body if _looks_like_code(part))
            prose_lines = sum(1 for part in body if _is_prose_line(part))
            # Only label cpp on strong C/C++ evidence, so bare
            # python/sql/bash/text blocks are not relabelled cpp.
            strong = sum(1 for part in body if re.search(
                r"#\s*include|std::|::\w+\s*\(|->|template\s*<"
                r"|\bnamespace\b|\b(class|struct)\s+\w+[^;]*[{;]"
                r"|\b(public|private|protected)\s*:|\boverride\b"
                r"|\bnullptr\b|\bconstexpr\b|\bunique_ptr\b"
                r"|\bshared_ptr\b|\bcout\b|\bcin\b|\bprintf\s*\("
                r"|\bint\s+main\s*\(", part))
            other_lang = any(re.search(
                r"^\s*(def\s+\w+\s*\(|import\s+\w+|from\s+\w+\s+import"
                r"|SELECT\s|INSERT\s|UPDATE\s|DELETE\s+FROM|echo\s"
                r"|export\s+\w+=|console\.log|System\.out)", part)
                for part in body)
            if (code_lines >= 1 and code_lines >= prose_lines
                    and strong >= 2 and not other_lang):
                prefix = line[:match.start(1)]
                out.append(f"{prefix}{fence}cpp")
                changed += 1
            else:
                out.append(line)
        else:
            out.append(line)
        out.extend(body)
        out.append(lines[close])
        index = close + 1
    result = "\n".join(out)
    if text.endswith("\n"):
        result += "\n"
    return result, changed


# Copying a rendered mermaid diagram out of ChatGPT pastes one huge
# line of CSS ("#chatgpt-mermaid-_r_...{font-family:...@keyframes...}")
# with the diagram's node labels glued onto the end, e.g.
# "...}Application 客户端Logger 抽象接口对象创建组件选择具体类型
# FileLoggerConsoleLogger执行 log 操作实现实现". The CSS is garbage;
# the labels are worth keeping as a simple editable flowchart chain.
_MERMAID_GARBAGE = re.compile(r"chatgpt-mermaid", re.IGNORECASE)
_CJK_WORDS = sorted(
    (
        "抽象接口", "对象创建组件", "选择具体类型", "对象创建", "创建组件",
        "具体类型", "客户端", "服务端", "抽象", "接口", "对象", "创建",
        "组件", "选择", "具体", "类型", "执行", "操作", "实现", "使用",
        "逻辑", "业务", "代码", "系统", "模块", "服务", "数据", "请求",
        "响应", "输入", "输出", "处理", "调用", "返回", "开始", "结束",
        "判断", "条件", "循环", "初始化", "配置", "注册", "加载", "保存",
        "读取", "写入", "发送", "接收", "数据库", "缓存", "队列", "线程",
        "进程", "资源", "文件", "网络", "协议", "状态", "事件", "消息",
        "命令", "工厂", "模式", "策略", "观察者", "单例", "适配器",
        "装饰器", "代理", "桥接", "组合", "外观", "享元", "模板", "方法",
        "责任链", "中介者", "备忘录", "解释器", "迭代器", "访问者",
        "原型", "建造者", "用户", "管理员", "订单", "支付", "登录",
        "验证", "权限", "通知", "日志", "错误", "异常", "成功", "失败",
        "对象创建问题", "直接创建具体对象", "客户端依赖具体实现",
        "增加耦合与维护成本", "考虑分离创建逻辑", "面向抽象编程",
        "引入适当的创建机制", "简单工厂", "工厂方法", "抽象工厂",
        "问题", "直接", "依赖", "增加", "耦合", "维护", "成本",
        "考虑", "分离", "面向", "编程", "引入", "适当", "机制",
        "简单", "所有权", "生命周期", "封装", "复杂", "变化",
    ),
    key=len, reverse=True,
)
_COMPOUND_SUFFIXES = (
    "Logger", "Manager", "Factory", "Service", "Controller", "Handler",
    "Builder", "Provider", "Repository", "Client", "Server", "Adapter",
    "Decorator", "Proxy", "Strategy", "Observer", "Command", "State",
)


def _split_latin_chunk(chunk: str) -> list[str]:
    """'FileLoggerConsoleLogger' -> ['FileLogger', 'ConsoleLogger'].

    Capitalised words are grouped when the second is a common class-name
    suffix, so glued class names stay whole; a lone word stays as-is.
    """
    words = re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z][a-z]+|[A-Z]+|[a-z]+|\d+",
                       chunk)
    if not words:
        return [chunk] if chunk else []
    # A trailing underscore is part of the identifier (logger_ is a
    # member name, not 'logger'); the word regex above drops it.
    trailing_underscore = chunk.endswith("_")
    out: list[str] = []
    index = 0
    while index < len(words):
        if (index + 1 < len(words)
                and words[index + 1] in _COMPOUND_SUFFIXES
                and words[index][:1].isupper()):
            out.append(words[index] + words[index + 1])
            index += 2
        else:
            out.append(words[index])
            index += 1
    if trailing_underscore and out:
        out[-1] += "_"
    return out


def _split_cjk_chunk(chunk: str) -> list[str]:
    """Greedy dictionary split of a glued Chinese label run."""
    out: list[str] = []
    index = 0
    while index < len(chunk):
        for word in _CJK_WORDS:
            if chunk.startswith(word, index):
                out.append(word)
                index += len(word)
                break
        else:
            # Unknown run: take chars until a known word starts (max 6).
            end = index + 1
            while end < len(chunk) and end - index < 6 and not any(
                    chunk.startswith(word, end) for word in _CJK_WORDS):
                end += 1
            out.append(chunk[index:end])
            index = end
    return out


def _mermaid_labels(tail: str) -> list[str]:
    """Segment the label text glued after the CSS into node labels."""
    tokens: list[str] = []
    for chunk in re.findall(
            r"[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)*_?|[一-鿿]+", tail):
        if re.match(r"[A-Za-z]", chunk):
            tokens.extend(_split_latin_chunk(chunk))
        else:
            tokens.extend(_split_cjk_chunk(chunk))
    # Merge 'Application 客户端' / 'Logger 抽象接口' style pairs and
    # '执行 log 操作' verb phrases into single nodes.
    merged: list[str] = []
    index = 0
    while index < len(tokens):
        if (index + 1 < len(tokens)
                and tokens[index] in ("unique", "shared", "weak")
                and tokens[index + 1] == "ptr"):
            merged.append(f"{tokens[index]}_ptr")
            index += 2
        elif (index + 1 < len(tokens)
                and tokens[index] == "depends"
                and tokens[index + 1] == "on"):
            merged.append("depends on")
            index += 2
        elif (index + 1 < len(tokens)
                and tokens[index] in ("log", "run", "create", "make",
                                      "get", "set", "open", "close")
                and tokens[index + 1] in ("message", "msg", "name",
                                          "type", "value", "config")
                and tokens[index] != "run"):
            merged.append(f"{tokens[index]}({tokens[index + 1]})")
            index += 2
        elif (index + 1 < len(tokens)
                and tokens[index] == "简单工厂"
                and tokens[index + 1] == "方法"):
            merged.append("简单工厂、工厂方法")
            index += 2
        elif (index + 2 < len(tokens)
                and tokens[index] in ("执行", "调用", "处理", "发送")
                and re.match(r"[A-Za-z]", tokens[index + 1])
                and tokens[index + 2] in ("操作", "请求", "消息", "命令")):
            merged.append(" ".join(tokens[index:index + 3]))
            index += 3
        elif (index + 1 < len(tokens)
                and re.match(r"[A-Za-z]", tokens[index])
                and tokens[index + 1] in (
                    "客户端", "服务端", "抽象接口", "接口", "服务",
                    "组件", "模块", "系统")):
            merged.append(f"{tokens[index]} {tokens[index + 1]}")
            index += 2
        else:
            merged.append(tokens[index])
            index += 1
    labels: list[str] = []
    for label in merged:
        if not labels or labels[-1] != label:
            labels.append(label)
    return labels


def _mermaid_block(labels: list[str], prefix: str) -> list[str]:
    """Render labels as classDiagram / branching flowchart / chain.

    Class-like tails (an 'interface' marker, capitalised class names,
    method(message) members, unique_ptr members, 'depends on') become
    a classDiagram instead of a word-by-word chain. A tail ending in
    实现 with two concrete classes becomes a branching flowchart.
    Anything else stays a simple editable chain.
    """
    def line(text: str) -> str:
        return f"{prefix}{text}"

    if "interface" in labels:
        classes: list[dict] = []
        relations: list[str] = []
        index = 0
        interface_name = ""
        while index < len(labels):
            label = labels[index]
            if label == "interface" and index + 1 < len(labels):
                interface_name = labels[index + 1]
                classes.append({"name": interface_name, "interface": True,
                                "members": []})
                index += 2
                continue
            if re.match(r"^[A-Z][A-Za-z0-9]*$", label):
                classes.append({"name": label, "interface": False,
                                "members": []})
                index += 1
                continue
            if not classes:
                index += 1
                continue
            current = classes[-1]
            if label in ("unique_ptr", "shared_ptr", "weak_ptr"):
                # unique_ptr Logger logger_ -> member only. The original
                # diagram shows no separate composition edge; the one
                # Application -> Logger edge is the 'depends on' arrow.
                target = labels[index + 1] if index + 1 < len(labels) else ""
                field = labels[index + 2] if index + 2 < len(labels) else ""
                if target:
                    current["members"].append(
                        f"-{label}~{target}~ {field}".rstrip())
                index += 3 if field else 2
                continue
            if label == "depends on":
                target = next(
                    (m.split("~")[1] for m in current["members"]
                     if "~" in m), interface_name)
                if target:
                    relations.append(
                        f"    {current['name']} --> {target} : depends on")
                index += 1
                continue
            if "(" in label:  # log(message)
                current["members"].append(f"+{label}")
            elif re.match(r"^[a-z][A-Za-z0-9]*$", label):
                current["members"].append(f"+{label}()")
            index += 1
        if interface_name and len(classes) >= 2:
            iface_methods = {m for c in classes if c["interface"]
                             for m in c["members"]}
            out = [line("```mermaid"), line("classDiagram")]
            for cls in classes:
                out.append(line(f"    class {cls['name']} {{"))
                if cls["interface"]:
                    out.append(line("        <<interface>>"))
                for member in cls["members"]:
                    out.append(line(f"        {member}"))
                out.append(line("    }"))
                if (not cls["interface"]
                        and iface_methods & set(cls["members"])):
                    relations.append(
                        f"    {interface_name} <|.. {cls['name']}")
            seen = set()
            for relation in relations:
                if relation not in seen:
                    seen.add(relation)
                    out.append(line(relation))
            out.append(line("```"))
            return out

    concrete = [label for label in labels
                if re.match(r"^[A-Z][a-z]+(?:Logger|Manager|Factory|"
                            r"Service|Handler|Builder|Adapter|Proxy)$",
                            label)]
    if "实现" in labels and len(concrete) >= 2:
        others = [label for label in labels
                  if label not in concrete and label != "实现"]
        action = next((label for label in others
                       if label.startswith("执行")), None)
        if action:
            others.remove(action)
        # The client (e.g. 'Application 客户端', often the first label)
        # is NOT part of the creation chain: in the original diagram
        # the creation component is the root and the client sits to
        # the side, pointing only at the abstract interface. Chaining
        # client -> creation component invents an edge that was never
        # there and puts the client on top.
        iface = next((label for label in others if "接口" in label), None)
        clients = [label for label in others
                   if "客户端" in label or label.endswith(" Client")]
        chain = [label for label in others
                 if label != iface and label not in clients]
        # Declare the creation chain first so it renders on top; the
        # client is declared next to the interface it points at.
        ordered = (chain + concrete + ([iface] if iface else [])
                   + clients + ([action] if action else []))
        out = [line("```mermaid"), line("flowchart TD")]
        ids = {}
        for number, label in enumerate(ordered, start=1):
            ids[label] = f"N{number}"
            safe = label.replace('"', "'")
            out.append(line(f'    N{number}["{safe}"]'))
        for first, second in zip(chain, chain[1:]):
            out.append(line(f"    {ids[first]} --> {ids[second]}"))
        if iface:
            for client in clients:
                out.append(line(f"    {ids[client]} --> {ids[iface]}"))
        if chain:
            for cls in concrete:
                out.append(line(f"    {ids[chain[-1]]} --> {ids[cls]}"))
        if iface and action:
            out.append(line(f"    {ids[iface]} --> {ids[action]}"))
        if iface:
            for cls in concrete:
                out.append(line(
                    f"    {ids[cls]} -.->|实现| {ids[iface]}"))
        out.append(line("```"))
        return out

    out = [line("```mermaid"), line("flowchart TD")]
    for number, label in enumerate(labels, start=1):
        safe = label.replace('"', "'")
        out.append(line(f'    N{number}["{safe}"]'))
    for number in range(1, len(labels)):
        out.append(line(f"    N{number} --> N{number + 1}"))
    out.append(line("```"))
    return out


def convert_chatgpt_mermaid_garbage(text: str) -> tuple[str, int]:
    """Replace ChatGPT mermaid CSS garbage lines with a flowchart.

    A line (or consecutive lines) containing 'chatgpt-mermaid' plus CSS
    markers (font-family / @keyframes) outside any fence is dropped;
    the label text after the last '}' becomes a simple flowchart TD
    chain the author can edit. No labels -> the line is just deleted.
    Normal mermaid and fenced code are untouched; idempotent.
    """
    lines = text.splitlines()
    out: list[str] = []
    converted = 0
    index = 0
    fence_state = None
    while index < len(lines):
        line = lines[index]
        fence_state, is_boundary = _fence_transition(fence_state, line)
        if is_boundary:
            out.append(line)
            index += 1
            continue
        if fence_state is not None or not _MERMAID_GARBAGE.search(line) or not (
                "font-family" in line or "@keyframes" in line):
            out.append(line)
            index += 1
            continue
        prefix_match = re.match(r"^(\s*(?:>\s*)+)", line)
        prefix = prefix_match.group(1) if prefix_match else ""
        garbage = line
        index += 1
        while index < len(lines) and _MERMAID_GARBAGE.search(
                lines[index]) and ("font-family" in lines[index]
                                   or "@keyframes" in lines[index]):
            garbage += lines[index]
            index += 1
        tail = garbage.rsplit("}", 1)[-1] if "}" in garbage else ""
        labels = _mermaid_labels(tail)
        converted += 1
        if not labels:
            continue
        out.extend(_mermaid_block(labels, prefix))
    result = "\n".join(out)
    if text.endswith("\n"):
        result += "\n"
    return result, converted


def fence_cpp_blocks(text: str) -> tuple[str, int]:
    """Fence bare ``cpp`` marker blocks, e.g. inside a [!note] callout:

        > cpp            > ```cpp
        > #include <x>   > #include <x>
        > }          ->  > }
        >                >
        > prose          > prose

    The block ends at the first prose line, the end of the blockquote,
    or EOF. Already-fenced code is left alone; running twice is a no-op.
    """
    lines = text.splitlines()
    out: list[str] = []
    fenced = 0
    index = 0
    in_fence = False
    fence_start = -1          # index in out of the opening fence
    fence_is_cpp = False
    fence_prefix = ""
    while index < len(lines):
        line = lines[index]
        if _FENCE_LINE.match(line):
            if not in_fence:
                opening = re.match(
                    r"^(\s*(?:>\s*)*)(`{3,}|~{3,})\s*(\S*)\s*$", line)
                fence_start = len(out)
                fence_prefix = opening.group(1) if opening else ""
                fence_is_cpp = bool(opening) and opening.group(3).lower() in (
                    "cpp", "c++")
                in_fence = True
                out.append(line)
            else:
                in_fence = False
                # Auto-repair: trailing long prose lines swallowed into
                # a ```cpp fence (earlier cc misjudged the end point)
                # move outside, closing fence goes before them. Only
                # the trailing segment at block end, never the middle.
                repaired = False
                if fence_is_cpp and fence_start >= 0:
                    cut = len(out)
                    prose_start = None
                    while cut > fence_start + 1:
                        raw = out[cut - 1]
                        content = re.sub(
                            r"^\s*(?:>\s*)+", "", raw)
                        if not content.strip():
                            cut -= 1
                            continue
                        if _is_prose_line(content) and \
                                len(re.findall(r"[一-鿿]", content)) >= 8:
                            prose_start = cut - 1
                            cut -= 1
                            continue
                        break
                    if prose_start is not None and \
                            any(out[k].strip()
                                for k in range(fence_start + 1, prose_start)):
                        prose_lines = out[prose_start:]
                        del out[prose_start:]
                        while out and not out[-1].strip():
                            out.pop()
                        out.append(line)
                        out.append(f"{fence_prefix}".rstrip())
                        out.extend(prose_lines)
                        fenced += 1
                        repaired = True
                if not repaired:
                    out.append(line)
                fence_start = -1
                fence_is_cpp = False
            index += 1
            continue
        marker = None if in_fence else _CPP_MARKER.match(line)
        if marker is None:
            out.append(line)
            index += 1
            continue
        prefix = marker.group(1)
        in_blockquote = ">" in prefix
        # Collect following lines; blockquote lines keep their prefix.
        body: list[str] = []
        pending_blank: list[str] = []
        probe = index + 1
        code_lines = 0
        paren_depth = 0
        prev_code = ""
        while probe < len(lines):
            raw = lines[probe]
            if in_blockquote:
                quote = re.match(r"^(\s*(?:>\s*)+)(.*)$", raw)
                if quote is None:
                    break
                content = quote.group(2)
            else:
                if _FENCE_LINE.match(raw) or _CPP_MARKER.match(raw):
                    break
                content = raw
            if not content.strip():
                pending_blank.append(raw)
                probe += 1
                continue
            # Inside unclosed ( or [, or after a line ending in a
            # continuation token, the next line is code even when it
            # alone does not look like code (bare argument / parameter).
            continuing = code_lines > 0 and (
                paren_depth > 0
                or prev_code.rstrip().endswith(_CONTINUATION_END))
            if not continuing and (
                    _is_prose_line(content)
                    or not _looks_like_code(content)):
                break
            if continuing and _is_prose_line(content):
                break
            body.extend(pending_blank)
            pending_blank = []
            body.append(raw)
            code_lines += 1
            # Rough depth: ignore brackets inside // comments.
            code_only = content.split("//", 1)[0]
            paren_depth = max(
                0, paren_depth + code_only.count("(")
                + code_only.count("[") - code_only.count(")")
                - code_only.count("]"))
            prev_code = content
            probe += 1
        if code_lines == 0:
            out.append(line)
            index += 1
            continue
        out.append(f"{prefix}```cpp")
        out.extend(body)
        out.append(f"{prefix}```")
        out.extend(pending_blank)
        fenced += 1
        index = probe
    result = "\n".join(out)
    if text.endswith("\n"):
        result += "\n"
    return result, fenced



_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_LATIN_RE = re.compile(r"[A-Za-z]")


def _split_bilingual_cell(cell: str) -> tuple[str, str] | None:
    """'中文 / English' -> ('中文', 'English'), else None.

    The separator is the first ' / ' whose left side contains CJK and
    whose right side contains Latin letters and no CJK, so slashes in
    code/paths (no CJK) never match.
    """
    start = 0
    while True:
        pos = cell.find(" / ", start)
        if pos < 0:
            return None
        left, right = cell[:pos].strip(), cell[pos + 3:].strip()
        if (_CJK_RE.search(left) and _LATIN_RE.search(right)
                and not _CJK_RE.search(right)):
            return left, right
        start = pos + 3


def emit_table(rows: list[list[str]], columns: int,
               prefix: str = "") -> list[str]:
    """Format a table, splitting a bilingual 中文 / English table into
    a Chinese table followed by an English table.

    Split only when a majority of non-empty cells are bilingual.
    Cells without the pattern (empty, numbers, code, single-language)
    are copied as-is into both tables. The split tables contain no
    bilingual cells, so a second cc run leaves them unchanged.
    """
    normalized = [
        (row + [""] * (columns - len(row)))[:columns] for row in rows
    ]
    nonempty = [cell for row in normalized for cell in row if cell.strip()]
    bilingual = sum(
        1 for cell in nonempty if _split_bilingual_cell(cell) is not None
    )
    if not nonempty or bilingual * 2 <= len(nonempty):
        return format_table(rows, columns, prefix)
    chinese: list[list[str]] = []
    english: list[list[str]] = []
    for row in normalized:
        zh_row, en_row = [], []
        for cell in row:
            pair = _split_bilingual_cell(cell)
            if pair is None:
                zh_row.append(cell)
                en_row.append(cell)
            else:
                zh_row.append(pair[0])
                en_row.append(pair[1])
        chinese.append(zh_row)
        english.append(en_row)
    # Inside a blockquote the blank line between the two tables keeps
    # the '>' marker so both tables stay in the same callout.
    blank = prefix.rstrip()
    return (format_table(chinese, columns, prefix) + [blank]
            + format_table(english, columns, prefix))


def normalize_tables(text: str) -> tuple[str, int]:
    lines = text.splitlines()
    out: list[str] = []
    tables = 0
    index = 0
    fence_state = None
    while index < len(lines):
        line = lines[index]
        # CommonMark fence tracking, not parity toggling: a stray ````
        # (four backticks) wrapping a ```cpp block flipped parity and
        # every later table was judged inside code and skipped, so it
        # stayed character-count aligned instead of display aligned.
        fence_state, is_boundary = _fence_transition(fence_state, line)
        if is_boundary or fence_state is not None:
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
        if "|" not in line and not (
                index + 1 < len(lines)
                and is_space_separator(lines[index + 1])):
            header = split_space_cells(line)
            if header and len(header) >= 2:
                extra, next_index = collect_space_rows(lines, index + 1, len(header))
                if len(extra) >= 2:
                    columns = len(header)
                    out.extend(emit_table([header] + extra, columns,
                                          quote_prefix(line)[0]))
                    tables += 1
                    index = next_index
                    continue

        # Tab-separated table without a separator row: 2+ consecutive lines
        # with the same number of tab-separated cells; first line is header.
        if ("\t" in line and "|" not in line
                and not (index + 1 < len(lines)
                         and is_space_separator(lines[index + 1]))):
            header = [c.strip() for c in
                      quote_prefix(line)[1].strip().split("\t")]
            if len(header) >= 2 and all(header):
                rows = [header]
                lookahead = index + 1
                while lookahead < len(lines) and "\t" in lines[lookahead]:
                    cells = [c.strip() for c in
                             quote_prefix(lines[lookahead])[1].strip().split("\t")]
                    if len(cells) != len(header):
                        break
                    rows.append(cells)
                    lookahead += 1
                if len(rows) >= 2:
                    columns = len(header)
                    out.extend(emit_table(rows, columns,
                                          quote_prefix(line)[0]))
                    tables += 1
                    index = lookahead
                    continue

        # Space-aligned table: header, dash-group separator, data rows.
        if index + 1 < len(lines) and "|" not in line:
            columns = is_space_separator(lines[index + 1])
            header = split_space_cells(line)
            if columns and header and len(header) == columns:
                prefix = quote_prefix(line)[0]
                rows = [header]
                index += 2
                while index < len(lines) and quote_prefix(lines[index])[1].strip():
                    cells = split_space_cells(lines[index])
                    if cells is None or len(cells) != columns:
                        break
                    rows.append(cells)
                    index += 1
                out.extend(emit_table(rows, columns, prefix))
                tables += 1
                continue

        # Pipe table without a separator row (pasted vocabulary table):
        # 3+ consecutive pipe lines, same column count, first is header.
        # Add the separator and align. Every row must start and end
        # with | (after any quote prefix): three list items or shell
        # lines that merely contain a | ('- `O_RDONLY | O_CREAT` ...',
        # 'cat a | grep b') are not a table and stay untouched. A lone
        # pipe line or two rows stay untouched too.
        def _outer_pipe(text_line: str) -> bool:
            _, rest = quote_prefix(text_line)
            rest = rest.strip()
            return len(rest) > 1 and rest.startswith("|") \
                and rest.endswith("|")

        header = split_cells(line)
        if header and len(header) >= 2 and all(header) \
                and _outer_pipe(line):
            rows = [header]
            lookahead = index + 1
            while lookahead < len(lines):
                cells = split_cells(lines[lookahead])
                if (cells is None or len(cells) != len(header)
                        or is_separator(cells)
                        or not _outer_pipe(lines[lookahead])):
                    break
                rows.append(cells)
                lookahead += 1
            if len(rows) >= 3 and not (
                    index + 1 < len(lines)
                    and (sep := split_cells(lines[index + 1]))
                    and is_separator(sep)):
                out.extend(emit_table(rows, len(header),
                                      quote_prefix(line)[0]))
                tables += 1
                index = lookahead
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
            # Blockquote table: '> | a | b |' keeps its marker before
            # the first pipe. Repair the swallowed form produced by an
            # earlier conversion, '| > a | b |' with the '>' inside
            # the first cell, when the preceding context is a
            # blockquote (e.g. a [!tip] callout): move the marker out
            # in front of the table, on every row.
            prefix = quote_prefix(line)[0]
            if not prefix and rows and rows[0] and \
                    re.match(r"^>\s*\S", rows[0][0]):
                preceding = next(
                    (prev for prev in reversed(out) if prev.strip()), "")
                if preceding.lstrip().startswith(">"):
                    prefix = "> "
            if prefix:
                for row in rows:
                    if row:
                        row[0] = re.sub(r"^>\s+", "", row[0])
            out.extend(emit_table(rows, width, prefix))
            tables += 1
            continue

        out.append(line)
        index += 1

    result = "\n".join(out)
    if text.endswith("\n"):
        result += "\n"
    return result, tables




_NUMBERED_HEADING = re.compile(r"^(\d+)\.\s+([一-鿿][^。；：？！，、]{1,29})$")


def restore_numbered_headings(text: str) -> tuple[str, int]:
    """Restore ## lost from numbered section headings when pasting.

    cc itself never strips ## (checked: H2 is only matched to drop
    generated 导航/目录 sections), but a pasted section arrived with
    '## 问题出在哪里' kept and '2. 虚析构怎么解决' etc. plain.
    Repair only when safe: the document already has a numbered
    '## N. ...' heading, and the plain candidates are standalone
    short numbered Chinese title lines, each preceded by a blank
    line, continuing that numbering consecutively (existing
    '## 1. ...' followed by plain '2. ...', '3. ...'). A loose
    numbered list with blank lines between items ('1. 打开文件',
    paragraph, '2. 保存文件', ...) has no such anchor and is left
    alone, even when the document has other ## headings.
    Idempotent.
    """
    lines = text.splitlines()
    existing: list[int] = []
    candidates: list[tuple[int, int]] = []
    fence_state = None
    for index, line in enumerate(lines):
        fence_state, is_boundary = _fence_transition(fence_state, line)
        if is_boundary:
            continue
        if fence_state is not None:
            continue
        heading = re.match(r"^##\s+(\d+)\.\s+\S", line.strip())
        if heading:
            existing.append(int(heading.group(1)))
            continue
        match = _NUMBERED_HEADING.match(line.strip())
        if match and (index == 0 or not lines[index - 1].strip()):
            candidates.append((index, int(match.group(1))))
    if not existing or not candidates:
        return text, 0
    numbers = [number for _, number in candidates]
    if numbers[0] != max(existing) + 1:
        return text, 0
    if any(b != a + 1 for a, b in zip(numbers, numbers[1:])):
        return text, 0
    for index, _ in candidates:
        lines[index] = f"## {lines[index].strip()}"
    result = "\n".join(lines)
    if text.endswith("\n"):
        result += "\n"
    return result, len(candidates)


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
    base, _orphan = remove_orphan_fences(base)
    base, _inverted = repair_inverted_fences(base)
    base, _mermaid = convert_chatgpt_mermaid_garbage(base)
    base, _fenced = fence_cpp_blocks(base)
    base, _headings = restore_numbered_headings(base)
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
