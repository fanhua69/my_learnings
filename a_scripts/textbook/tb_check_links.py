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


# C++ identifiers whose underscores are part of the name.  Titles are
# usually derived from file names, where "_" separates words, so
# markdown_title_text turns "_" into a space; these terms must survive
# that (unique_ptr, not "unique ptr").  The spaced form is also
# restored, because an existing heading may already have lost its
# underscores on an earlier cc run.
_CPP_UNDERSCORE_TERMS = frozenset("""
unique_ptr shared_ptr weak_ptr auto_ptr make_unique make_shared
make_unique_for_overwrite allocate_shared enable_shared_from_this
shared_from_this weak_from_this bad_weak_ptr owner_less pointer_traits
allocator_traits default_delete destroy_at construct_at addressof
static_cast dynamic_cast const_cast reinterpret_cast bit_cast
size_t ptrdiff_t ssize_t int8_t int16_t int32_t int64_t
uint8_t uint16_t uint32_t uint64_t intptr_t uintptr_t intmax_t
uintmax_t char16_t char32_t wchar_t nullptr_t max_align_t
string_view u8string_view wstring_view u16string_view u32string_view
basic_string basic_string_view unordered_map unordered_set
unordered_multimap unordered_multiset priority_queue forward_list
to_string starts_with ends_with
for_each find_if find_if_not count_if any_of all_of none_of copy_if
remove_if replace_if stable_sort partial_sort nth_element lower_bound
upper_bound equal_range binary_search min_element max_element
minmax_element lexicographical_compare next_permutation prev_permutation
is_sorted is_heap make_heap push_heap pop_heap sort_heap
iterator_traits value_type key_type mapped_type difference_type
const_reference const_pointer const_iterator reverse_iterator
const_reverse_iterator cbegin cend rbegin rend crbegin crend
back_inserter front_inserter make_reverse_iterator
push_back pop_back emplace_back push_front pop_front emplace_front
emplace_hint try_emplace insert_or_assign max_size shrink_to_fit
lock_guard unique_lock scoped_lock shared_lock shared_mutex
recursive_mutex recursive_timed_mutex timed_mutex condition_variable
condition_variable_any notify_one notify_all wait_for wait_until
this_thread get_id sleep_for sleep_until atomic_flag atomic_ref
memory_order memory_order_relaxed memory_order_acquire
memory_order_release memory_order_acq_rel memory_order_seq_cst
memory_order_consume thread_local call_once once_flag packaged_task
shared_future future_status
type_traits enable_if enable_if_t conditional_t decay_t
remove_reference remove_cv add_const add_lvalue_reference
add_rvalue_reference is_same is_base_of is_convertible is_invocable
is_constructible is_copy_constructible is_move_constructible
is_nothrow_move_constructible is_default_constructible is_arithmetic
is_integral is_floating_point is_pointer is_reference is_class
is_enum is_union is_function is_array is_const is_volatile
is_trivially_copyable is_standard_layout is_polymorphic is_abstract
is_final is_empty is_signed is_unsigned is_literal_type
is_null_pointer integral_constant true_type false_type void_t
invoke_result common_type underlying_type aligned_storage aligned_union
static_assert as_const reference_wrapper bad_function_call mem_fn
runtime_error logic_error invalid_argument out_of_range length_error
domain_error range_error overflow_error underflow_error bad_alloc
bad_cast bad_typeid bad_variant_access bad_optional_access bad_any_cast
exception_ptr current_exception rethrow_exception make_exception_ptr
nested_exception throw_with_nested holds_alternative get_if
make_optional in_place in_place_type in_place_index make_pair make_tuple
tuple_size tuple_element structured_binding
sync_with_stdio numeric_limits transform_reduce exclusive_scan
inclusive_scan inner_product partial_sum adjacent_difference
regex_match regex_search regex_replace
steady_clock system_clock high_resolution_clock time_point duration_cast
time_point_cast current_path create_directory create_directories
remove_all directory_iterator recursive_directory_iterator file_size
is_directory is_regular_file
filter_view transform_view take_view drop_view reverse_view join_view
split_view common_view single_view empty_view iota_view ref_view
owning_view as_rvalue cartesian_product lazy_split
same_as derived_from convertible_to signed_integral unsigned_integral
floating_point assignable_from swappable_with equality_comparable
totally_ordered strict_weak_order input_iterator output_iterator
forward_iterator bidirectional_iterator random_access_iterator
contiguous_iterator sized_sentinel_for
coroutine_handle coroutine_traits suspend_always suspend_never
pthread_create pthread_join
""".split())

# Identifier shapes that are C++ names even when not listed above:
# *_t types, *_ptr, *_cast, *_type, *_traits, *_iterator, *_view,
# *_lock, *_mutex, *_error, *_exception, *_clock, make_*, is_*,
# has_*, std::* (handled separately, any number of them).
_CPP_UNDERSCORE_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])"
    r"(?:[a-z][a-z0-9]*(?:_[a-z0-9]+)*"
    r"_(?:t|ptr|cast|type|traits|iterator|view|lock|mutex|error"
    r"|exception|clock|handle|category|policy)"
    r"|(?:make|is|has|enable|disable|remove|add)_[a-z][a-z0-9]*"
    r"(?:_[a-z0-9]+)*)"
    r"(?![A-Za-z0-9]|_[A-Za-z0-9])"
)
_STD_IDENTIFIER = re.compile(
    r"(?<![A-Za-z0-9])std::\s*[A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)*"
)


_CPP_TERM_SPACED = {
    term.replace("_", " "): term for term in _CPP_UNDERSCORE_TERMS}
_CPP_SPACED_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_])(?:"
    + "|".join(re.escape(s) for s in sorted(
        _CPP_TERM_SPACED, key=len, reverse=True))
    + r")(?![A-Za-z0-9_])")
_CPP_TERM_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    + "|".join(re.escape(t) for t in sorted(
        _CPP_UNDERSCORE_TERMS, key=len, reverse=True))
    + r")(?![A-Za-z0-9]|_[A-Za-z0-9])")


def restore_cpp_underscore_terms(title: str) -> str:
    """unique ptr -> unique_ptr for known C++ terms in a title."""
    if " " not in title:
        return title
    return _CPP_SPACED_PATTERN.sub(
        lambda m: _CPP_TERM_SPACED[m.group()], title)


def display_title_text(title: str) -> str:
    title = keep_chinese_slash_component(title)
    title = restore_cpp_underscore_terms(title)
    words = title.split("-")
    if len(words) > 1 and all(word.strip() for word in words) and not any(
        char.isspace() for char in title
    ):
        title = " ".join(words)
    # Protect C++ identifiers from markdown_title_text's "_" -> " ".
    protected: list[str] = []

    def protect(match: re.Match[str]) -> str:
        term = match.group()
        trailing = term[len(term.rstrip("_")) :]
        protected.append(term.rstrip("_"))
        return f"\ue000{len(protected) - 1}\ue001{trailing}"

    title = _STD_IDENTIFIER.sub(protect, title)
    if "_" in title:
        title = _CPP_TERM_PATTERN.sub(protect, title)
    title = _CPP_UNDERSCORE_PATTERN.sub(protect, title)
    title = markdown_title_text(title)
    for index, term in enumerate(protected):
        title = title.replace(f"\ue000{index}\ue001", term)
    return title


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


# David's rule (2026-12-25, measured in his editor): one Chinese
# character counts as 1.66 Latin letters. A column is as wide as
# its widest row, title row included. Pad shorter cells to that
# width: ideographic spaces U+3000 first (each 1.66 wide, as many
# as fit), then plain spaces for the remainder.
HANZI_WIDTH = 1.66


def display_width(text: str) -> float:
    return sum(HANZI_WIDTH if unicodedata.east_asian_width(ch) in "WF" else 1
               for ch in text)


def pad_cell(text: str, width: float) -> str:
    need = width - display_width(text)
    if need <= 0:
        return text
    # Round first: (13-4)*1.66 is 14.939999... in float, so the
    # floor dropped a whole ideographic space and plain spaces
    # made up the difference at the wrong width.
    need = round(need, 2)
    # Pure Latin/code cells pad with plain spaces: ideographic
    # spaces render narrower than 1.66 letters after English text
    # and the pipe falls short (2026-12-25). Chinese cells keep
    # ideographic-space-first padding.
    if not any(unicodedata.east_asian_width(ch) in "WF" for ch in text):
        return text + " " * round(need)
    full = int((need + 1e-6) // HANZI_WIDTH)
    rest = need - full * HANZI_WIDTH
    return text + "\u3000" * full + " " * round(rest)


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
    # A column of pure hanzi needs no 1.66 arithmetic at all: pad
    # each cell with (longest - own) ideographic spaces, counted
    # in characters (2026-12-25).
    hanzi_columns = []
    for col in range(columns):
        cells = [row[col] for row in normalized if row[col]]
        if cells and all(
                all(unicodedata.east_asian_width(ch) in "WF"
                    for ch in cell)
                for cell in cells):
            hanzi_columns.append(max(len(cell) for cell in cells))
        else:
            hanzi_columns.append(None)

    def pad(cell: str, col: int) -> str:
        if hanzi_columns[col] is not None:
            return cell + "\u3000" * (hanzi_columns[col] - len(cell))
        return pad_cell(cell, widths[col])

    lines = [
        prefix + "| " + " | ".join(pad(cell, col)
                           for col, cell in enumerate(normalized[0])) + " |",
        prefix + "| " + " | ".join("-" * round(widths[col]) for col in range(columns)) + " |",
    ]
    for row in normalized[1:]:
        lines.append(
            prefix + "| " + " | ".join(pad(cell, col)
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
    # Numbered prose heading, e.g. "2. static_cast 按直接初始化来解释"
    # or "3. 编译器的查找过程": ends a cpp marker block, so the
    # closing fence goes before it, not after it.
    if re.match(r"\d+(?:\.\d+)*[.、)）]\s", stripped) and \
            len(re.findall(r"[一-鿿]", stripped)) >= 2 and \
            not stripped.endswith((";", "{", "}")):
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
        # Never delete the closing fence of a labelled block
        # (```text ... ```): bare cpp marker blocks later on the
        # page score as "code outside fences", and deleting that
        # closing fence flips them inside, which looks like a score
        # win but swallows the page (5.1.04.16.03 line 90).
        labelled_closes = set()
        scan_state = None
        scan_info = ""
        for scan_index, scan_line in enumerate(lines):
            new_state, boundary = _fence_transition(scan_state, scan_line)
            if boundary:
                if new_state is not None:
                    scan_match = _FENCE_LINE.match(scan_line)
                    scan_info = (scan_line[scan_match.end():].strip()
                                 if scan_match else "")
                else:
                    if scan_info:
                        labelled_closes.add(scan_index)
                    scan_info = ""
                scan_state = new_state
        best = None
        for index, line in enumerate(lines):
            match = _FENCE_LINE.match(line)
            if not match or line[match.end():].strip():
                continue  # only bare fences are deletion candidates
            if index in labelled_closes:
                continue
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


_CLASS_BLOCK = re.compile(
    r"([A-Z][A-Za-z0-9]*)"
    r"((?:[+\-#~][A-Za-z_][A-Za-z0-9_]*\([^)]*\))+)"
)


def _mermaid_class_diagram(tail: str, prefix: str) -> list[str] | None:
    """Class blocks glued in the tail -> classDiagram, else None.

    A rendered classDiagram pastes its labels as e.g.
    'Abstraction+powerOn()+powerOff()'
    'RefinedAbstraction+mute()+setVolume()': a PascalCase class name
    followed by one or more visibility-marked methods, repeated.
    Only when the whole tail is such blocks (nothing left over) is
    this a class diagram; anything else falls through to the label
    segmentation, so interface/flowchart tails are untouched.
    'RefinedX' inherits from 'X' when both are present (the GoF
    RefinedAbstraction role); no other relation is invented.
    """
    compact = re.sub(r"\s+", "", tail)
    blocks = _CLASS_BLOCK.findall(compact)
    if not blocks or "".join(name + members for name, members in blocks) \
            != compact:
        return None
    names = [name for name, _members in blocks]
    if len(set(names)) != len(names):
        return None

    def line(text: str) -> str:
        return f"{prefix}{text}"

    out = [line("```mermaid"), line("classDiagram")]
    for name, members in blocks:
        out.append(line(f"    class {name} {{"))
        for member in re.findall(r"[+\-#~][A-Za-z_][A-Za-z0-9_]*\([^)]*\)",
                                 members):
            out.append(line(f"        {member}"))
        out.append(line("    }"))
    for name in names:
        if name.startswith("Refined") and name[len("Refined"):] in names:
            out.append(line(
                f"    {name[len('Refined'):]} <|-- {name}"))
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
        converted += 1
        class_diagram = _mermaid_class_diagram(tail, prefix)
        if class_diagram is not None:
            out.extend(class_diagram)
            continue
        labels = _mermaid_labels(tail)
        if not labels:
            continue
        out.extend(_mermaid_block(labels, prefix))
    result = "\n".join(out)
    if text.endswith("\n"):
        result += "\n"
    return result, converted


_BARE_PREFIX = re.compile(r"^(\s*(?:>\s*)+|\s*)(.*)$")
_BARE_CLASS = re.compile(
    r"^(?:template\s*<[^>]*>\s*)?"
    r"(?:(?:public|private|protected|internal|final|abstract|static)\s+)*"
    r"(?:class|struct|union|interface|record)\s+[A-Za-z_]\w*(?:\s+final)?"
    r"(?:\s+(?:extends|implements)\s+[^{;]+)?"
    r"(?:\s*:\s*[^{;]+)?\s*(?:\{\s*)?(?://.*)?$")
_BARE_ENUM = re.compile(
    r"^enum(?:\s+class|\s+struct)?\s+[A-Za-z_]\w*"
    r"(?:\s*:\s*[\w:]+)?\s*(?:\{\s*)?(?://.*)?$")
_BARE_NAMESPACE = re.compile(
    r"^namespace(?:\s+[A-Za-z_][\w:]*)?\s*(?:\{\s*)?(?://.*)?$")
_BARE_TEMPLATE = re.compile(r"^template\s*<.*>\s*(?://.*)?$")
# Function definition: name(...) [qualifiers] {  -- control statements
# (if/for/while/switch/catch) are excluded by the negative lookahead
# on the final name, and a trailing { is required (here or next line)
# so declarations and prose mentioning a function never match.
_BARE_FUNCTION = re.compile(
    r"^(?:template\s*<[^>]*>\s*)?"
    r"(?:[\w:<>,*&~]+\s+)*?"
    r"(?!(?:if|for|while|switch|catch|return|sizeof)\b)"
    r"~?[A-Za-z_][\w:]*(?:\s*<[^>]*>)?\s*\([^;{}]*\)\s*"
    r"(?:const\s*)?(?:noexcept(?:\s*\([^)]*\))?\s*)?"
    r"(?:override\s*)?(?:final\s*)?"
    r"(?:->\s*[\w:<>,*&]+\s*)?"
    r"(?:\{\s*)?(?://.*)?$")


# Lambda assignment: auto f = [capture](params) { -- the [] capture
# is C++-only syntax here (JS/C# arrows have no capture brackets),
# so a pasted JS/C# lambda never matches.
_BARE_LAMBDA = re.compile(
    r"^(?:[\w:]+(?:<[^;{}]*>)?\s*[&*]?\s+)?[A-Za-z_]\w*\s*=\s*"
    r"\[[^\]]*\]\s*(?:\([^;{}]*\))?\s*"
    r"(?:mutable\s*)?(?:->\s*[\w:<>,*&]+\s*)?"
    r"(?:\{\s*)?(?://.*)?$")


def _bare_cpp_start(content: str) -> bool:
    """True for a bare C++ definition opening line (no cpp marker).

    Only class/struct/union/enum/namespace/template/function lines
    whose opening brace is on this line or alone on the next; prose
    mentioning class, inline code, tables and declarations (ending
    in ;) do not match.
    """
    stripped = content.strip()
    if not stripped or stripped[0] in "`|#-*>" or stripped.endswith(";"):
        return False
    if re.search(r"[一-鿿]", stripped.split("//", 1)[0]):
        return False
    return bool(_BARE_CLASS.match(stripped) or _BARE_ENUM.match(stripped)
                or _BARE_NAMESPACE.match(stripped)
                or _BARE_TEMPLATE.match(stripped)
                or _BARE_FUNCTION.match(stripped)
                or _BARE_LAMBDA.match(stripped))


def _code_brace_delta(content: str) -> int:
    """Net { } on a line, ignoring strings, chars and // comments."""
    code = re.sub(r'"(?:\\.|[^"\\])*"', '""', content)
    code = re.sub(r"'(?:\\.|[^'\\])'", "''", code)
    code = code.split("//", 1)[0]
    return code.count("{") - code.count("}")


def _bare_cpp_block(lines: list[str], index: int):
    """(prefix, end_index) if lines[index:] opens a bare C++ block.

    Brace depth is tracked until it balances (``};`` / ``}``); an
    unbalanced block, a fence line, or long Chinese prose before the
    balance means this was not a code block after all -> None.
    """
    match = _BARE_PREFIX.match(lines[index])
    prefix, content = match.group(1), match.group(2)
    if not _bare_cpp_start(content):
        return None
    in_blockquote = ">" in prefix
    depth = 0
    opened = False
    prev_stripped = ""
    probe = index
    while probe < len(lines) and probe - index <= 300:
        raw = lines[probe]
        if _FENCE_LINE.match(raw):
            return None
        if in_blockquote:
            quote = re.match(r"^\s*(?:>\s*)+(.*)$", raw)
            if quote is None:
                if not raw.strip():
                    probe += 1
                    continue
                return None
            line_content = quote.group(1)
        else:
            line_content = raw
        stripped = line_content.strip()
        if not stripped:
            probe += 1
            continue
        if probe > index:
            # A template line must be followed by a definition, and
            # the opening brace may sit alone on the next line.
            if not opened and stripped != "{" \
                    and not _bare_cpp_start(line_content) \
                    and not stripped.startswith((":", ",")) \
                    and not prev_stripped.endswith((":", ",")):
                return None
            if _is_prose_line(line_content) and \
                    len(re.findall(r"[一-鿿]", line_content)) >= 8:
                return None
            if stripped.startswith(("# ", "##", "|", "- ", "* ")):
                return None
        prev_stripped = stripped
        delta = _code_brace_delta(line_content)
        if delta > 0:
            opened = True
        depth += delta
        probe += 1
        if opened and depth <= 0:
            return prefix, probe
        if not opened and probe - index > 2:
            return None
    return None


_NON_CPP_MARKERS = re.compile(
    r"(?m)^\s*(?:>\s*)*"
    r"(?:(?:public|private|protected|internal)\s+"
    r"(?:class|interface|enum|record)\b"
    r"|(?:func|fn|fun)\s+[A-Za-z_]\w*\s*\("
    r"|function\s+[A-Za-z_]\w*\s*\()"
    r"|\bSystem\.out\.|\bConsole\.|\bconsole\.log\s*\("
    r"|\bString\[\]|\bprintln!\s*\(|\bfmt\.[A-Z]"
    r"|\bextends\s+[A-Z]|\bimplements\s+[A-Z]"
    r"|\bthis\.[A-Za-z_]\w*\s*="
    r"|\busing\s+System\s*;|\bimport\s+java\.|\bpackage\s+[\w.]+\s*;")


def _non_cpp_block(lines: list[str]) -> bool:
    """True when a bare block is clearly another language.

    A pasted Java/C#/JS/Go/Rust example also opens with class /
    namespace / a function brace, so the bare-C++ fence would label
    it ```cpp -- and a Java 'public class' was not even recognised
    as the block start, so its inner method got fenced inside the
    class, splitting it. Such blocks are left exactly as pasted;
    only the explicit '> cpp' marker path still fences them.
    """
    return bool(_NON_CPP_MARKERS.search("\n".join(lines)))


def close_swallowed_fence(text: str) -> tuple[str, int]:
    """Close a fence whose closing line is missing, so it swallows
    the rest of the page (5.1.04.16.03: a ```text diagram block had
    no closing fence, so every later cpp marker sat inside it and
    nothing got fenced). When a text/plain/bare fence has no closing
    fence but contains a markdown heading or a bare cpp marker, the
    close was lost: insert it before the first prose/heading line
    after the block's own content. Markdown-example fences and
    fences that close normally are untouched. Idempotent."""
    lines = text.splitlines()
    closed = 0
    index = 0
    state = None
    while index < len(lines):
        line = lines[index]
        match = _FENCE_LINE.match(line)
        if state is not None or not match:
            state, _ = _fence_transition(state, line)
            index += 1
            continue
        info = line[match.end():].strip().lower()
        if info not in ("", "text", "plain", "txt"):
            state, _ = _fence_transition(state, line)
            index += 1
            continue
        fence = match.group(1)
        # Find a real closing fence; none means the rest is swallowed.
        has_close = False
        for probe in range(index + 1, len(lines)):
            probe_match = _FENCE_LINE.match(lines[probe])
            if (probe_match and probe_match.group(1)[0] == fence[0]
                    and len(probe_match.group(1)) >= len(fence)
                    and not lines[probe][probe_match.end():].strip()):
                has_close = True
                break
        if has_close:
            state, _ = _fence_transition(state, line)
            index += 1
            continue
        # Swallowed page: only repair when a heading or cpp marker
        # proves prose follows inside the fence.
        if not any(re.match(r"#{1,6}\s", lines[probe])
                   or _CPP_MARKER.match(lines[probe])
                   for probe in range(index + 1, len(lines))):
            state, _ = _fence_transition(state, line)
            index += 1
            continue
        cut = None
        for probe in range(index + 1, len(lines)):
            content = lines[probe]
            if re.match(r"#{1,6}\s", content) or _CPP_MARKER.match(content) \
                    or _is_prose_line(content):
                cut = probe
                break
        if cut is None or cut == index + 1:
            state, _ = _fence_transition(state, line)
            index += 1
            continue
        while cut > index + 1 and not lines[cut - 1].strip():
            cut -= 1
        lines.insert(cut, fence)
        closed += 1
        state = None
        index = cut + 1
    result = "\n".join(lines)
    if text.endswith("\n") and result:
        result += "\n"
    return result, closed


def fence_cpp_blocks(text: str) -> tuple[str, int]:
    """Fence bare ``cpp`` marker blocks, e.g. inside a [!note] callout:

        > cpp            > ```cpp
        > #include <x>   > #include <x>
        > }          ->  > }
        >                >
        > prose          > prose

    The block ends at the first prose line, the end of the blockquote,
    or EOF. Bare C++ definitions with no marker (class/struct/
    namespace/template/function opening with {) are fenced too, by
    brace depth until the balancing }; / }. Already-fenced code is
    left alone; running twice is a no-op.
    """
    lines = text.splitlines()
    out: list[str] = []
    fenced = 0
    index = 0
    fence_state = None
    fence_start = -1          # index in out of the opening fence
    fence_is_cpp = False
    fence_prefix = ""
    while index < len(lines):
        line = lines[index]
        if _FENCE_LINE.match(line):
            # Stray bare fence directly before a bare C++ block whose
            # balancing }; is followed by prose and then another bare
            # block / a labelled fence before any bare closing fence
            # (3.2.2.00_介绍.md: one ``` swallowed both classes, the
            # prose between them and the mermaid block). Close it
            # around just that block as ```cpp.
            stray = re.match(r"^(\s*(?:>\s*)*)(`{3,}|~{3,})\s*$", line)
            if fence_state is None and stray and index + 1 < len(lines):
                bare = _bare_cpp_block(lines, index + 1)
                if bare is not None and _non_cpp_block(
                        lines[index + 1:bare[1]]):
                    bare = None
                if bare is not None:
                    _bp, bare_end = bare
                    probe = bare_end
                    swallowed = False
                    while probe < len(lines):
                        probe_line = lines[probe]
                        if re.match(r"^\s*(?:>\s*)*(`{3,}|~{3,})\s*$",
                                    probe_line):
                            break
                        if re.match(r"^\s*(?:>\s*)*(`{3,}|~{3,})\s*\S",
                                    probe_line) or \
                                _bare_cpp_block(lines, probe) is not None:
                            swallowed = True
                            break
                        probe += 1
                    if swallowed:
                        out.append(f"{stray.group(1)}```cpp")
                        out.extend(lines[index + 1:bare_end])
                        out.append(f"{stray.group(1)}```")
                        fenced += 1
                        index = bare_end
                        continue
            new_state, boundary = _fence_transition(fence_state, line)
            if not boundary:
                # Nested/shorter fence inside a longer one: content.
                out.append(line)
                index += 1
                continue
            fence_state = new_state
            if new_state is not None:
                opening = re.match(
                    r"^(\s*(?:>\s*)*)(`{3,}|~{3,})\s*(\S*)\s*$", line)
                fence_start = len(out)
                fence_prefix = opening.group(1) if opening else ""
                fence_is_cpp = bool(opening) and opening.group(3).lower() in (
                    "cpp", "c++")
                out.append(line)
            else:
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
                        if _is_prose_line(content) and (
                                len(re.findall(r"[一-鿿]", content)) >= 8
                                or re.match(
                                    r"\d+(?:\.\d+)*[.、)）]\s",
                                    content.strip())):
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
        marker = None if fence_state is not None else _CPP_MARKER.match(line)
        if marker is None:
            # Bare C++ definition with no marker at all, e.g. a pasted
            # class RemoteControl { ... }; between Chinese prose.
            bare = None if fence_state is not None else _bare_cpp_block(lines, index)
            if bare is not None and _non_cpp_block(
                    lines[index:bare[1]]):
                # Another language's example: copy it whole and
                # skip past it, so an inner method is not fenced
                # inside its class either.
                out.extend(lines[index:bare[1]])
                index = bare[1]
                continue
            if bare is not None:
                bare_prefix, bare_end = bare
                out.append(f"{bare_prefix}```cpp")
                out.extend(lines[index:bare_end])
                out.append(f"{bare_prefix}```")
                fenced += 1
                index = bare_end
                continue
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


def normalize_code_fence_blank_lines(text: str) -> tuple[str, int]:
    """Exactly one blank line before and after each code fence.

    Multiple blank lines around a fenced block collapse to one, a
    missing one is added; no blank is left at the start or end of
    the file. Blank lines inside a fence are untouched. A fence
    inside a blockquote/callout keeps a ``>`` blank line when the
    neighbouring content is in the same quote, so the callout is
    not broken; next to plain prose the blank is plain.
    """
    lines = text.splitlines()
    # Parse into outside segments and whole fence blocks (opening
    # through closing inclusive; nested shorter fences are content).
    segments: list[tuple[str, list[str], str]] = []
    outside: list[str] = []
    state = None
    block: list[str] | None = None
    block_prefix = ""
    for line in lines:
        new_state, boundary = _fence_transition(state, line)
        if boundary and state is None:
            if outside:
                segments.append(("outside", outside, ""))
                outside = []
            opening = re.match(r"^(\s*(?:>\s*)*)(`{3,}|~{3,})", line)
            block_prefix = opening.group(1) if opening else ""
            block = [line]
            state = new_state
        elif boundary:
            block.append(line)
            segments.append(("fence", block, block_prefix))
            block = None
            block_prefix = ""
            state = None
        elif block is not None:
            block.append(line)
        else:
            outside.append(line)
    if block is not None:
        segments.append(("fence", block, block_prefix))
    if outside:
        segments.append(("outside", outside, ""))
    if not any(kind == "fence" for kind, _, _ in segments):
        return text, 0

    def is_blank(line: str) -> bool:
        return not re.sub(r"^\s*(?:>\s*)+", "", line).strip()

    def blank_form(fence_prefix: str, adjacent: str | None,
                   other_prefix: str = "") -> str:
        if ">" in fence_prefix:
            if adjacent is not None and re.match(
                    r"^\s*(?:>\s*)+", adjacent):
                return fence_prefix.rstrip()
            if adjacent is None and ">" in other_prefix:
                return fence_prefix.rstrip()
        return ""

    out: list[str] = []
    for pos, (kind, seg, prefix) in enumerate(segments):
        if kind == "fence":
            out.extend(seg)
            continue
        prev = segments[pos - 1] if pos > 0 else None
        nxt = segments[pos + 1] if pos + 1 < len(segments) else None
        prev_fence = prev if prev and prev[0] == "fence" else None
        next_fence = nxt if nxt and nxt[0] == "fence" else None
        if prev_fence is None and next_fence is None:
            out.extend(seg)
            continue
        first = next((i for i, l in enumerate(seg)
                      if not is_blank(l)), None)
        if first is None:
            # Only blanks: one between two fences, none at the
            # start or end of the file.
            if prev_fence is not None and next_fence is not None:
                out.append(blank_form(prev_fence[2], None,
                                      next_fence[2]))
            continue
        last = max(i for i, l in enumerate(seg) if not is_blank(l))
        if prev_fence is not None:
            out.append(blank_form(prev_fence[2], seg[first]))
        out.extend(seg[first:last + 1])
        if next_fence is not None:
            out.append(blank_form(next_fence[2], seg[last]))
    # A fence directly at the file start/end needs no outside
    # segment; a fence right after another fence gets one blank.
    fixed: list[str] = []
    state = None
    prev_was_closing = False
    prev_prefix = ""
    for line in out:
        new_state, boundary = _fence_transition(state, line)
        if boundary and state is None and prev_was_closing:
            opening = re.match(r"^(\s*(?:>\s*)*)(`{3,}|~{3,})", line)
            prefix = opening.group(1) if opening else ""
            fixed.append(blank_form(prev_prefix, None, prefix))
        fixed.append(line)
        if boundary:
            prev_was_closing = state is not None
            if prev_was_closing:
                closing = re.match(r"^(\s*(?:>\s*)*)(`{3,}|~{3,})",
                                   line)
                prev_prefix = closing.group(1) if closing else ""
            state = new_state
        elif state is None:
            # A blank (already collapsed to one above) or prose
            # after a closing fence means no extra blank is due.
            prev_was_closing = False
    result = "\n".join(fixed)
    if text.endswith("\n") and result:
        result += "\n"
    return result, 0 if result == text else 1



def normalize_table_blank_lines(text: str) -> tuple[str, int]:
    """Exactly one blank line before and after each table.

    A table is a run of pipe rows whose second row is a separator
    (``| --- |``); callout tables (``> | ... |``) keep a ``>``
    blank when the neighbouring content is in the same quote.
    Multiple blanks collapse to one, a missing one is added; no
    blank is left at the start or end of the file. Tables inside
    code fences are untouched.
    """
    lines = text.splitlines()

    def split_prefix(line: str) -> tuple[str, str]:
        m = re.match(r"^(\s*(?:>\s*)*)(.*)$", line)
        return m.group(1), m.group(2)

    def is_pipe_row(line: str) -> bool:
        _, body = split_prefix(line)
        body = body.strip()
        return len(body) >= 2 and body.startswith("|") and body.endswith("|")

    def is_separator(line: str) -> bool:
        if not is_pipe_row(line):
            return False
        _, body = split_prefix(line)
        cells = [c.strip() for c in body.strip().strip("|").split("|")]
        return bool(cells) and all(re.fullmatch(r":?-{1,}:?", c) for c in cells)

    def is_blank(line: str) -> bool:
        return not split_prefix(line)[1].strip()

    # Mark table row ranges (outside fences).
    table_ranges: list[tuple[int, int, str]] = []
    state = None
    i = 0
    while i < len(lines):
        new_state, boundary = _fence_transition(state, lines[i])
        if boundary or state is not None:
            state = new_state
            i += 1
            continue
        if (is_pipe_row(lines[i]) and i + 1 < len(lines)
                and is_separator(lines[i + 1])):
            j = i + 2
            while j < len(lines) and is_pipe_row(lines[j]):
                j += 1
            table_ranges.append((i, j, split_prefix(lines[i])[0]))
            i = j
            continue
        i += 1
    if not table_ranges:
        return text, 0

    def blank_form(prefix: str, adjacent: str | None) -> str:
        if ">" in prefix and adjacent is not None and ">" in split_prefix(adjacent)[0]:
            return prefix.rstrip()
        return ""

    out: list[str] = []
    pos = 0
    for start, end, prefix in table_ranges:
        before = lines[pos:start]
        # Trim blanks at the end of the preceding segment, then
        # leave exactly one (unless table is at file start).
        while before and is_blank(before[-1]):
            before.pop()
        out.extend(before)
        if out:
            adjacent = before[-1] if before else (out[-1] if out else None)
            out.append(blank_form(prefix, adjacent))
        out.extend(lines[start:end])
        # Look ahead: skip blanks after the table; add one back
        # only if real content follows.
        k = end
        while k < len(lines) and is_blank(lines[k]):
            k += 1
        if k < len(lines):
            out.append(blank_form(prefix, lines[k]))
        pos = k
    out.extend(lines[pos:])
    result = "\n".join(out)
    if text.endswith("\n") and result:
        result += "\n"
    return result, 0 if result == text else 1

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


def renumber_numbered_headings(text: str) -> tuple[str, int]:
    """Renumber headings: ## 1, ## 2; ### 1.1, 1.2.

    First layer is a single number, never 1.1 (2026-12-24).
    Unnumbered headings get a number too and later ones shift
    (2026-12-25: '## 演示如何…' between ## 1 and ## 2 becomes
    ## 2, 完整代码 becomes ## 3). Code fences are left alone.
    Idempotent.
    """
    lines = text.splitlines()
    counters = [0, 0, 0, 0, 0]
    changed = 0
    # The shallowest numbered heading present is the first layer, even
    # when it is ### with no ## above it (2026-12-24 screenshot:
    # ### 1.1 / ### 1.2 must become ### 1 / ### 2).
    base_depth = None
    fence_state = None
    for line in lines:
        fence_state, is_boundary = _fence_transition(fence_state, line)
        if is_boundary or fence_state is not None:
            continue
        m = re.match(r"^\s*(#{2,6})\s+\S", line)
        if m:
            depth = len(m.group(1))
            base_depth = depth if base_depth is None else min(base_depth, depth)
    if base_depth is None:
        return text, 0
    fence_state = None
    for index, line in enumerate(lines):
        fence_state, is_boundary = _fence_transition(fence_state, line)
        if is_boundary or fence_state is not None:
            continue
        m = re.match(
            r"^(\s*)(#{2,6})\s+(?:\d+(?:\.\d+)*[.、]?\s+)?(\S.*)$", line)
        if not m:
            continue
        indent, hashes, title = m.groups()
        idx = len(hashes) - base_depth
        if idx < 0:
            continue
        counters[idx] += 1
        for j in range(idx + 1, len(counters)):
            counters[j] = 0
        if idx and counters[idx - 1] == 0:
            counters[idx - 1] = 1
        number = ".".join(str(c) for c in counters[:idx + 1])
        new_hashes = "#" * (idx + 2)
        new_line = f"{indent}{new_hashes} {number} {title.strip()}"
        if new_line != line:
            lines[index] = new_line
            changed += 1
    result = "\n".join(lines)
    if text.endswith("\n"):
        result += "\n"
    return result, changed


_VALID_UUID_VALUE = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
_FAKE_UUID_COMMENT = re.compile(
    r"^\s*(?:>\s*)*(?:-\s*)?"
    r"(?:<!--\s*uuid:\s*(\S*?)\s*-->|//\s*uuid:\s*(\S*))\s*$")
# A heading that is only "uuid: <value>" is never real content: the
# real uuid lives in the first-line comment. ChatGPT sometimes emits
# it as a ## heading duplicating that value (2026-12-23 screenshot).
_UUID_HEADING = re.compile(
    r"^\s*(?:>\s*)*(?:#{1,6}\s+)?uuid:\s*\S+\s*$", re.IGNORECASE)


def remove_fake_uuid_comments(text: str) -> tuple[str, int]:
    """Drop whole-line uuid comments whose value is not a real uuid.

    ChatGPT-pasted sections carry slug placeholders such as
    ``<!-- uuid: 3.2.2-bridge-shape-platform-example -->`` below the
    real first-line uuid. extract_uuid only strips the real comment,
    so the slug survived every rebuild. A line counts as fake only
    when the whole line is the comment and its value is not in
    canonical uuid form (the lowercase form util_uuid recognises);
    other comments, prose mentioning uuid, and anything inside a
    code fence are untouched. Idempotent.
    """
    lines = text.splitlines()
    out: list[str] = []
    removed = 0
    fence_state = None
    index = 0
    while index < len(lines):
        line = lines[index]
        fence_state, is_boundary = _fence_transition(fence_state, line)
        if is_boundary or fence_state is not None:
            out.append(line)
            index += 1
            continue
        match = _FAKE_UUID_COMMENT.match(line)
        value = ""
        if match:
            value = match.group(1) if match.group(1) is not None \
                else match.group(2)
        if _UUID_HEADING.match(line) or (
                match and not _VALID_UUID_VALUE.fullmatch(value)):
            removed += 1
            index += 1
            # Do not leave a double blank where the comment sat
            # between two blank lines.
            if out and not out[-1].strip().strip(">").strip():
                while (index < len(lines)
                       and not lines[index].strip().strip(">").strip()):
                    index += 1
            continue
        out.append(line)
        index += 1
    result = "\n".join(out)
    if text.endswith("\n") and result:
        result += "\n"
    return result, removed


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
    original_without_uuid, _fake_uuid = remove_fake_uuid_comments(
        original_without_uuid)
    base, _ = convert_tab_tables(
        strip_generated_sections(
            original_without_uuid,
            is_book_root=section.is_book_root,
        )
    )
    base, _swallowed = close_swallowed_fence(base)
    base, _orphan = remove_orphan_fences(base)
    base, _inverted = repair_inverted_fences(base)
    base, _mermaid = convert_chatgpt_mermaid_garbage(base)
    base, _fenced = fence_cpp_blocks(base)
    base, _headings = restore_numbered_headings(base)
    base, _renumbered = renumber_numbered_headings(base)
    base, _tables = normalize_tables(base)
    base, _table_blanks = normalize_table_blank_lines(base)
    base, _fence_blanks = normalize_code_fence_blank_lines(base)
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
            line = restore_cpp_underscore_terms(line)
        content_lines.append(line)

    while content_lines and not content_lines[0].strip():
        content_lines.pop(0)
    # Drop horizontal rules sitting between the title and the intro
    # (often a pair left where a fake uuid line was removed).
    while content_lines and re.fullmatch(
            r"\s*(?:-{3,}|\*{3,}|_{3,})\s*", content_lines[0]):
        content_lines.pop(0)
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
    nav_start = len(lines)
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
    # Hard breaks: single newlines collapse into one paragraph in
    # preview, so each navigation line ends with two spaces.
    for i in range(nav_start, len(lines) - 1):
        lines[i] += "  "
    rebuilt = "\n".join(lines).rstrip() + "\n"
    # Generated sections (目录/导航) after a closing fence must
    # also sit exactly one blank line away from it.
    rebuilt, _ = normalize_code_fence_blank_lines(rebuilt)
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
    parser.add_argument(
        "--file",
        help="只重建这一个 Markdown 文件（扩展保存时用）",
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
    if args.file:
        target = Path(args.file).expanduser().resolve()
        section = next(
            (s for s in iter_sections(root)
             if s.index_path.resolve() == target), None)
        if section is None:
            print(f"错误: 文件不在教材目录内: {target}", file=sys.stderr)
            return 1
        if section.directory == section.book_root:
            titles = {id(n): normalized_title(n)
                      for n in iter_sections(root)}
        else:
            needed = [section, root, section.parent,
                      section.parent.parent if section.parent else None,
                      sibling_section(section, -1),
                      sibling_section(section, 1),
                      *section.children]
            titles = {id(n): normalized_title(n)
                      for n in needed if n is not None}
        rebuilt, changed = rebuild_markdown(section, root, titles)
        if changed:
            write_text_atomically(section.index_path, rebuilt)
        print(f"cc 单文件: {target.name} "
              f"{'已重建' if changed else '无变化'}")
        return 0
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
