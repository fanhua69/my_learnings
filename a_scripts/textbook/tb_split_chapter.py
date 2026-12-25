#!/usr/bin/env python3
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import argparse
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid
from dataclasses import dataclass
from util_uuid import extract_uuid, md_uuid_comment, new_uuid
from pathlib import Path

from util_book_paths import (
    find_book_root,
    find_direct_section_entries,
    find_section_entries,
)
from tb_check_links import (
    has_concrete_content_text,
    strip_generated_sections,
)
from util_index_paths import (
    index_filename,
    is_index_marker_or_legacy_name,
    section_index_path,
)
from util_markdown_titles import (
    remove_question_marks_from_name,
    keep_chinese_slash_component,
    strip_english_from_markdown_headings,
    strip_english_parentheticals,
)


EXCLUDED_SECTION_TITLES = {
    "导航",
    "小节索引",
    "目录",
    "目录索引",
    "本节目录",
    "本章目录",
    "子目录",
    "子章节",
}


@dataclass
class SectionSpan:
    raw_title: str
    start_line: int
    end_line: int
    body: str
    heading_level: int = 2


def write_text_atomically(path: Path, text: str) -> None:
    """Replace a UTF-8 file only after its complete contents are written."""
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(text)
        _preserve_or_set_file_mode(path, temporary)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def write_bytes_atomically(path: Path, content: bytes) -> None:
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(content)
        _preserve_or_set_file_mode(path, temporary)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _preserve_or_set_file_mode(path: Path, temporary: Path) -> None:
    if path.exists():
        mode = stat.S_IMODE(path.stat().st_mode)
    else:
        mask = os.umask(0)
        os.umask(mask)
        mode = 0o666 & ~mask
    temporary.chmod(mode)


def find_chapter_dir(root: Path, chapter_id: str) -> Path:
    book_root = find_book_root(root)
    matches = [
        path
        for path, kind in find_section_entries(root, chapter_id)
        if kind == "directory"
    ]
    if not matches:
        raise FileNotFoundError(
            f"错误: 在书籍根目录 '{book_root}' 下未找到以 '{chapter_id}_' 开头的章节目录"
        )

    if len(matches) > 1:
        print(f"提示: 找到多个匹配目录，默认使用第一个: {matches[0]}", file=sys.stderr)

    return matches[0]


def find_chapter_entry(root: Path, chapter_id: str) -> tuple[Path, str]:
    """Return the matched directory or Markdown file and its kind."""
    book_root = find_book_root(root)
    matches = find_section_entries(root, chapter_id)
    if not matches:
        raise FileNotFoundError(
            f"错误: 在书籍根目录 '{book_root}' 下未找到以 '{chapter_id}' 对应的章节目录或 Markdown 文件"
        )
    if len(matches) > 1:
        print(f"提示: 找到多个匹配项，默认使用第一个: {matches[0][0]}", file=sys.stderr)
    return matches[0]


def find_section_index(book_root: Path, section_dir: Path) -> Path:
    """Find the section index without renaming files as a side effect."""
    canonical = section_index_path(book_root, section_dir)
    if canonical.is_file():
        return canonical
    candidates = sorted(
        path for path in section_dir.iterdir()
        if path.is_file() and is_index_marker_or_legacy_name(path.name)
    )
    if len(candidates) > 1:
        raise FileExistsError(
            f"找到多个候选索引文件，无法确定拆分源: {candidates}"
        )
    return candidates[0] if candidates else canonical


def _strip_outer_emphasis(text: str) -> str:
    for marker in ("***", "___", "**", "__", "*", "_"):
        if text.startswith(marker) and text.endswith(marker):
            return text[len(marker) : -len(marker)].strip()
    return text


def clean_title(name: str) -> str:
    cleaned = name.strip()
    cleaned = _strip_outer_emphasis(cleaned)
    cleaned = re.sub(r"^\d+(?:[.．]\d+)+(?:[.．、])?\s*", "", cleaned)
    cleaned = _strip_outer_emphasis(cleaned)
    cleaned = re.sub(r"^\d+\\?[.．、]\s*", "", cleaned)
    cleaned = _strip_outer_emphasis(cleaned)
    cleaned = re.sub(r"^[零〇一二三四五六七八九十百千万两]+[.．、]\s*", "", cleaned)
    cleaned = strip_english_parentheticals(cleaned)
    cleaned = keep_chinese_slash_component(cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def normalized_section_title(title: str) -> str:
    title = re.sub(
        r"^\s*\d+(?:[.．]\d+)*(?:[.．、])?(?=\s|$)\s*",
        "",
        title,
    )
    return clean_title(title)


def is_navigation_title(title: str) -> bool:
    cleaned = normalized_section_title(title)
    cleaned = re.sub(
        r"\s*[（(]\s*(?:navigation|导航)\s*[）)]\s*$",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    return cleaned.casefold() in {"导航", "navigation"}


def is_excluded_section_title(title: str) -> bool:
    return (
        clean_title(title) in EXCLUDED_SECTION_TITLES
        or is_navigation_title(title)
    )


def is_overview_title(title: str) -> bool:
    cleaned = normalized_section_title(title)
    cleaned = re.sub(
        r"\s*[（(]\s*(?:overview|概述)\s*[）)]\s*$",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    return cleaned.casefold() in {"概述", "overview"}


def is_summary_title(title: str) -> bool:
    cleaned = normalized_section_title(title)
    cleaned = re.sub(
        r"\s*[（(]\s*(?:summary|总结)\s*[）)]\s*$",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    return cleaned.casefold() in {"总结", "summary"}


def is_references_title(title: str) -> bool:
    cleaned = normalized_section_title(title)
    cleaned = re.sub(
        r"\s*[（(]\s*(?:references|参考资料)\s*[）)]\s*$",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    return cleaned.casefold() in {"参考资料", "references"}


def ensure_unique_span_titles(spans: list[SectionSpan]) -> list[SectionSpan]:
    """Avoid generating different subsections with the exact same title."""
    seen: dict[str, int] = {}
    for span in spans:
        title = span.raw_title
        count = seen.get(title, 0) + 1
        seen[title] = count
        if count > 1:
            span.raw_title = f"{title}（续 {count}）"
    return spans


def sanitize_dirname(name: str) -> str:
    base = remove_question_marks_from_name(clean_title(name))
    cleaned = re.sub(r'[\\/:*?"<>|]', " ", base)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def trim_utf8_bytes(text: str, max_bytes: int = 180) -> str:
    raw = text.encode("utf-8")
    if len(raw) <= max_bytes:
        return text
    return raw[:max_bytes].decode("utf-8", errors="ignore").rstrip()


def strip_trailing_navigation_section(content: str) -> str:
    lines = content.splitlines(keepends=True)
    headings: list[tuple[int, int, str]] = []
    in_code = False

    for index, line in enumerate(lines):
        stripped_line = line.rstrip("\r\n")
        if stripped_line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        match = re.match(r"^\s*(#{1,6})\s+(.+)$", stripped_line)
        if match:
            headings.append(
                (index, len(match.group(1)), match.group(2).strip())
            )

    for heading_index, (line_index, level, title) in enumerate(
        headings
    ):
        if not is_navigation_title(title):
            continue
        if any(
            later_level <= level
            for _, later_level, _ in headings[heading_index + 1 :]
        ):
            continue
        prefix = "".join(lines[:line_index]).rstrip()
        return f"{prefix}\n" if prefix else ""

    return content


_CN_NUM = {"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10,
           "十一":11,"十二":12,"十三":13,"十四":14,"十五":15,"十六":16,"十七":17,
           "十八":18,"十九":19,"二十":20}
_NUMBERED_HEADING = re.compile(
    r"^(?:(?P<ar>\d{1,2})|(?P<cn>[一二三四五六七八九十]{1,3}))"
    r"\s*[.。、)）:：]\s*(?P<title>\S.{0,79})$"
)


def numbered_heading_spans(lines: list[str]) -> list[SectionSpan]:
    """Bare numbered headings: 1. / 2、 / 一、 / 二. / 三。 (sequential, >=2)."""
    # A numbered heading swallowed by a fence whose closing ``` sits right
    # after it: move the fence before the heading.
    lines = list(lines)
    in_code = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if (in_code and _NUMBERED_HEADING.match(line.strip())
                and i + 1 < len(lines)
                and lines[i + 1].strip() == "```"):
            lines[i], lines[i + 1] = lines[i + 1], lines[i]
            in_code = False
    found: list[tuple[int, int, str, str]] = []  # idx, number, family, title
    in_code = False
    for idx, line in enumerate(lines):
        stripped = line.rstrip("\r\n")
        if stripped.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or stripped[:1] in (" ", "\t", ">", "|", "-", "*", "#"):
            continue
        m = _NUMBERED_HEADING.match(stripped.strip())
        if not m:
            continue
        title = m.group("title").strip()
        if title.endswith(("。", "，", ",", "；", ";")) and len(title) > 30:
            continue  # long sentence, not a heading
        if m.group("ar"):
            found.append((idx, int(m.group("ar")), "ar", title))
        elif m.group("cn") in _CN_NUM:
            found.append((idx, _CN_NUM[m.group("cn")], "cn", title))
    # longest sequential run starting at 1, same family
    best: list[tuple[int, int, str, str]] = []
    for start in range(len(found)):
        if found[start][1] != 1:
            continue
        run = [found[start]]
        for item in found[start + 1:]:
            if item[2] == run[0][2] and item[1] == run[-1][1] + 1:
                run.append(item)
        if len(run) > len(best):
            best = run
    if len(best) < 2:
        return []
    spans = []
    for i, (idx, _num, _fam, title) in enumerate(best):
        end = best[i + 1][0] if i + 1 < len(best) else len(lines)
        for j in range(idx + 1, end):  # cut generated 目录/导航 tail
            m = re.match(r"^\s*#{1,6}\s+(.+)$", lines[j].rstrip("\r\n"))
            if m and is_excluded_section_title(m.group(1).strip()):
                end = j
                break
        body_lines = [f"## {title}\n"] + lines[idx + 1:end]
        spans.append(SectionSpan(raw_title=title, start_line=idx, end_line=end,
                                 body="".join(body_lines).strip(), heading_level=2))
    return spans


_FILENAME_LINE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\[[^\]]*\]\()?"
    r"(?P<stem>[\w.\-\u3400-\u9fff]+)\.md\)?\s*$"
)


def filename_list_spans(lines: list[str]) -> list[SectionSpan]:
    """Plain filename list, e.g. 5.5.1_内存池.md ... 5.5.6_写时复制.md."""
    found = []  # idx, prefix, number, title
    in_code = False
    for idx, line in enumerate(lines):
        stripped = line.rstrip("\r\n")
        if stripped.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = _FILENAME_LINE.match(stripped)
        if not m:
            continue
        stem = m.group("stem")
        nm = re.match(r"^(?P<prefix>\d+(?:\.\d+)*)\.(?P<num>\d+)[_\s]+(?P<title>.+)$", stem)
        if nm:
            found.append((idx, nm.group("prefix"), int(nm.group("num")),
                          nm.group("title").replace("_", " ")))
    best = []
    for start in range(len(found)):
        run = [found[start]]
        for item in found[start + 1:]:
            if item[1] == run[0][1] and item[2] == run[-1][2] + 1:
                run.append(item)
        if len(run) > len(best):
            best = run
    if len(best) < 2:
        return []
    return [
        SectionSpan(raw_title=title, start_line=idx, end_line=idx + 1,
                    body=f"## {title}\n\n**介绍**: {title}", heading_level=2)
        for idx, _prefix, _num, title in best
    ]


def split_sections_with_spans(content: str) -> list[SectionSpan]:
    """Split at the most appropriate heading level; keep the leading title/preamble."""
    lines = content.splitlines(keepends=True)
    headings: list[tuple[int, int, str]] = []
    first_h1: tuple[int, str] | None = None
    in_code = False

    for idx, line in enumerate(lines):
        stripped_line = line.rstrip("\r\n")
        if stripped_line.lstrip().startswith("```"):
            in_code = not in_code
            continue

        if not in_code:
            match = re.match(r"^\s*(#{1,6})\s+(.+)$", stripped_line)
            if match:
                heading_level = len(match.group(1))
                raw_title = match.group(2).strip()
                headings.append((idx, heading_level, raw_title))
                if heading_level == 1 and first_h1 is None:
                    first_h1 = (idx, raw_title)

    headings_to_remove: set[int] = set()
    for previous, current in zip(headings, headings[1:]):
        previous_idx, previous_level, previous_title = previous
        current_idx, current_level, current_title = current
        if previous_level != current_level or any(
            line.strip()
            for line in lines[previous_idx + 1 : current_idx]
        ):
            continue

        previous_has_chinese = bool(
            re.search(r"[\u3400-\u4dbf\u4e00-\u9fff]", previous_title)
        )
        current_has_chinese = bool(
            re.search(r"[\u3400-\u4dbf\u4e00-\u9fff]", current_title)
        )
        previous_has_english = bool(re.search(r"[A-Za-z]", previous_title))
        current_has_english = bool(re.search(r"[A-Za-z]", current_title))
        if previous_has_chinese and current_has_english and not current_has_chinese:
            headings_to_remove.add(current_idx)
        elif previous_has_english and not previous_has_chinese and current_has_chinese:
            headings_to_remove.add(previous_idx)

    headings = [
        heading for heading in headings if heading[0] not in headings_to_remove
    ]
    for idx in headings_to_remove:
        lines[idx] = lines[idx][len(lines[idx].rstrip("\r\n")) :]

    h1_sections = [
        heading
        for heading in headings
        if heading[1] == 1
        and (first_h1 is None or heading[0] != first_h1[0])
        and not is_excluded_section_title(heading[2])
    ]
    if len(h1_sections) > 1:
        heading_level = 1
    elif any(
        level == 2 and not is_excluded_section_title(title)
        for _, level, title in headings
    ):
        heading_level = 2
    elif any(
        level == 3 and not is_excluded_section_title(title)
        for _, level, title in headings
    ):
        heading_level = 3
    else:
        heading_level = None

    raw_spans: list[SectionSpan] = []
    section_headings = [
        (idx, title)
        for idx, level, title in headings
        if level == heading_level
        and (heading_level != 1 or first_h1 is None or idx != first_h1[0])
    ]
    for heading_idx, (start_line, raw_title) in enumerate(section_headings):
        end_line = (
            section_headings[heading_idx + 1][0]
            if heading_idx + 1 < len(section_headings)
            else len(lines)
        )
        raw_spans.append(
            SectionSpan(
                raw_title=raw_title,
                start_line=start_line,
                end_line=end_line,
                body="".join(lines[start_line:end_line]).strip(),
                heading_level=heading_level or 2,
            )
        )

    section_spans = [
        span
        for span in raw_spans
        if not is_excluded_section_title(span.raw_title)
    ]
    if section_spans:
        return ensure_unique_span_titles(section_spans)

    file_list = filename_list_spans(lines)
    if file_list:
        return ensure_unique_span_titles(file_list)

    numbered = numbered_heading_spans(lines)
    if numbered:
        return ensure_unique_span_titles(numbered)

    fallback_end = raw_spans[0].start_line if raw_spans else len(lines)
    if first_h1 is None:
        raw_title = "主体内容"
        body_lines = lines[:fallback_end]
    else:
        heading_line, raw_title = first_h1
        body_lines = lines[:fallback_end]
        if heading_line < fallback_end:
            body_lines = body_lines[:heading_line] + body_lines[heading_line + 1 :]
    while body_lines and (
        not body_lines[-1].strip()
        or re.fullmatch(r"\s*(?:-{3,}|\*{3,}|_{3,})\s*", body_lines[-1])
    ):
        body_lines.pop()
    # An empty skeleton (title + 介绍 + 导航 only) has nothing to split;
    # do not invent a single same-title subsection for it.
    concrete = [
        line for line in body_lines
        if line.strip()
        and not re.match(r"^\s*\*\*介绍\*\*\s*[:：]", line)
        and not re.fullmatch(r"\s*(?:-{3,}|\*{3,}|_{3,})\s*", line)
    ]
    if not concrete:
        return []
    return ensure_unique_span_titles([
        SectionSpan(
            raw_title=raw_title,
            start_line=0,
            end_line=len(lines),
            body="".join(body_lines).strip(),
            heading_level=heading_level or 2,
        )
    ])


def normalize_sec_body(sec_body: str, heading_level: int = 2) -> str:
    body_lines = sec_body.splitlines()
    if not body_lines:
        return ""
    heading_pattern = rf"^\s*#{{{heading_level}}}\s+(?!#)"
    if re.match(heading_pattern, body_lines[0]):
        body_lines = body_lines[1:]
    return "\n".join(body_lines).strip()


def demote_markdown_headings(text: str) -> str:
    out_lines: list[str] = []
    in_code = False

    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_code = not in_code
            out_lines.append(line)
            continue
        if not in_code:
            match = re.match(r"^(\s*)(#{1,6})\s+(.*)$", line)
            if match:
                indent, hashes, title = match.groups()
                level = min(len(hashes) + 1, 6)
                out_lines.append(f"{indent}{'#' * level} {title}")
                continue
        out_lines.append(line)

    return "\n".join(out_lines).strip()


def append_references_to_summary(
    summary_span: SectionSpan,
    reference_spans: list[SectionSpan],
) -> None:
    for reference_span in reference_spans:
        title = clean_title(reference_span.raw_title)
        body = normalize_sec_body(
            reference_span.body,
            reference_span.heading_level,
        )
        body = demote_markdown_headings(body)
        section = f"### {title}"
        if body:
            section = f"{section}\n\n{body}"
        summary_span.body = f"{summary_span.body.rstrip()}\n\n{section}"


def clean_heading_title(title: str) -> str:
    title = re.sub(
        r"^\s*\d+(?:[.．]\d+)*(?:[.．、])?(?=\s|$)\s*",
        "",
        title,
    )
    return clean_title(title)


def renumber_sub_headings(text: str) -> str:
    """Rebuild heading levels and numbering from H2 within a split section."""
    out_lines: list[str] = []
    in_code = False
    first_heading_level: int | None = None
    counters: list[int] = []

    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_code = not in_code
            out_lines.append(line)
            continue

        if not in_code:
            match = re.match(r"^(\s*)(#{1,6})\s+(.*)$", line)
            if match:
                indent, hashes, title = match.groups()
                original_level = len(hashes)
                if first_heading_level is None:
                    first_heading_level = original_level

                cleaned_title = clean_heading_title(title)
                if is_excluded_section_title(cleaned_title):
                    out_lines.append(line)
                    continue

                heading_level = max(
                    2,
                    original_level - first_heading_level + 2,
                )
                heading_level = min(heading_level, len(counters) + 2)
                counter_index = heading_level - 2
                counters = counters[: counter_index + 1]
                counters.extend([0] * (counter_index + 1 - len(counters)))
                counters[counter_index] += 1
                number = ".".join(str(part) for part in counters)
                out_lines.append(
                    f"{indent}{'#' * heading_level} {number} {cleaned_title}"
                )
                continue

        out_lines.append(line)

    return "\n".join(out_lines).strip()



INTRODUCTION_LINE_RE = re.compile(
    r"^\s*\*\*介绍\*\*\s*[:：]\s*(.*?)\s*$"
)


def extract_introduction(
    sec_title: str, clean_body: str
) -> tuple[str, str]:
    """Return (introduction, body) for a split-out section.

    An existing **介绍** line in the original section is kept as the
    introduction (and removed from the body so it is not duplicated);
    otherwise the section title itself is the introduction.
    """
    lines = clean_body.splitlines()
    in_code = False
    for index, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        match = INTRODUCTION_LINE_RE.match(line)
        if match and match.group(1).strip():
            # 介绍内容前面的号码去掉，如 "8 C++ 版本说明" -> "C++ 版本说明"
            introduction = re.sub(
                r"^\d+(?:\.\d+)*[\s.、:：-]+" , "",
                match.group(1).strip())
            rest = lines[:index] + lines[index + 1 :]
            # Drop a separator/blank lines left where the intro was.
            while rest and (
                not rest[0].strip()
                or re.fullmatch(r"\s*-{3,}\s*", rest[0])
            ):
                rest.pop(0)
            return introduction, "\n".join(rest).strip()
    return (re.sub(r"^\d+(?:\.\d+)*[\s.、:：-]+", "", sec_title),
            clean_body)


def build_links_block(entries: list[tuple[str, str, str]]) -> str:
    out_lines = ["## 小节索引", ""]
    for sub_id, display_title, sub_dir_name in entries:
        out_lines.append(
            f"- [{sub_id} {display_title}](./{index_filename(sub_dir_name)})"
        )
    return "\n".join(out_lines)


def build_file_links_block(entries: list[tuple[str, str, str]]) -> str:
    out_lines = ["## 小节索引", ""]
    for sub_id, display_title, file_name in entries:
        encoded_file = file_name.replace(" ", "%20")
        out_lines.append(f"- [{sub_id} {display_title}](./{encoded_file})")
    return "\n".join(out_lines)


def update_parent_index(
    content: str,
    spans: list[SectionSpan],
    link_entries: list[tuple[str, str, str]],
) -> str:
    lines = content.splitlines(keepends=True)
    first_start = spans[0].start_line
    last_end = spans[-1].end_line

    prefix_text = "".join(lines[:first_start]).rstrip()
    suffix_text = "".join(lines[last_end:]).strip()
    links_block = build_links_block(link_entries)

    parts = [p for p in (prefix_text, links_block, suffix_text) if p]
    return "\n\n".join(parts) + "\n"


def unique_archive_path(removed_dir: Path, name: str) -> Path:
    """Archive path that never collides: name, name-2, name-3, ..."""
    candidate = removed_dir / name
    if not candidate.exists():
        return candidate
    stem, suffix = Path(name).stem, Path(name).suffix
    counter = 2
    while True:
        candidate = removed_dir / f"{stem}-{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1

def record_split_files(paths) -> None:
    """拆分出来的文件一律不进教材仪表盘：记入排除名单，
    dash_update_record / dash_scan_textbooks 据此跳过。"""
    try:
        root = Path.home() / "Learning" / "my_textbooks"
        lst = root / "dashboard" / ".split_files.txt"
        lst.parent.mkdir(parents=True, exist_ok=True)
        with lst.open("a", encoding="utf-8") as f:
            for path in paths:
                f.write(str(Path(path).resolve()) + "\n")
    except OSError:
        pass


def split_directory_chapter(
    target_dir: Path,
    chapter_id: str,
    dry_run: bool,
    force: bool,
    keep_source: bool,
    archive_original: bool = True,
) -> tuple[bool, Path]:
    """Split a directory chapter's numbered index file into sibling Markdown files."""
    book_root = find_book_root(target_dir)
    index_file = find_section_index(book_root, target_dir)
    if not index_file.is_file():
        raise FileNotFoundError(f"错误: 未找到文件 '{index_file}'")

    content = strip_trailing_navigation_section(
        index_file.read_text(encoding="utf-8")
    )
    content = strip_english_from_markdown_headings(content)
    all_spans = split_sections_with_spans(content)
    overview_spans = [
        span for span in all_spans if is_overview_title(span.raw_title)
    ]
    reference_spans = [
        span for span in all_spans if is_references_title(span.raw_title)
    ]
    summary_span = next(
        (span for span in all_spans if is_summary_title(span.raw_title)),
        None,
    )
    if summary_span and reference_spans:
        append_references_to_summary(summary_span, reference_spans)
    spans = [
        span
        for span in all_spans
        if not is_overview_title(span.raw_title)
        and not (
            summary_span is not None
            and is_references_title(span.raw_title)
        )
    ]
    if len(spans) < 2:
        print(
            f"提示: {index_file.name} 只有 {len(spans)} 个可拆分片段"
            "（正文为空或只有一个小节），未执行拆分。"
        )
        return False, index_file
    sub_width = max(2, len(str(len(spans)))) if len(spans) >= 10 else 1
    planned_files = [
        target_dir / trim_utf8_bytes(
            f"{chapter_id}.{idx:0{sub_width}d}_{sanitize_dirname(span.raw_title)}.md",
            max_bytes=180,
        )
        for idx, span in enumerate(spans, start=1)
    ]
    if len(set(planned_files)) != len(planned_files):
        raise FileExistsError("章节标题会生成重复文件名，未执行拆分。")
    collisions = [path for path in planned_files if path.exists()]
    if collisions and not force:
        raise FileExistsError(
            "拆分输出文件已存在（使用 --force 覆盖）:\n"
            + "\n".join(f"  {path}" for path in collisions)
        )

    archived_file: Path | None = None
    if not dry_run and archive_original:
        removed_dir = book_root / ".removed"
        archived_file = unique_archive_path(removed_dir, index_file.name)
        removed_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(index_file, archived_file)
        print(f"\n已将原索引文件复制到: {archived_file}")

    print(f"源目录: {target_dir}")
    print(f"共检测到 {len(spans)} 个可拆分片段:\n")

    link_entries: list[tuple[str, str, str]] = []
    generated_files: dict[Path, str] = {}
    for idx, span in enumerate(spans, start=1):
        sub_id = f"{chapter_id}.{idx:0{sub_width}d}"
        display_title = clean_title(span.raw_title)
        safe_title = sanitize_dirname(span.raw_title)
        # sc 只按最高层拆分；子节内部标题编号等整理交给 cc。
        clean_body = normalize_sec_body(span.body, span.heading_level)
        introduction, clean_body = extract_introduction(
            display_title, clean_body
        )

        raw_file_name = f"{sub_id}_{safe_title}.md"
        sub_file_name = trim_utf8_bytes(raw_file_name, max_bytes=180)
        sub_file_path = target_dir / sub_file_name
        link_entries.append((sub_id, display_title, sub_file_name))
        print(f"  [{idx}] {sub_file_name}")

        if dry_run:
            continue
        sub_markdown = (
            f"{md_uuid_comment(new_uuid())}\n\n"
            f"# {sub_id} {display_title}\n\n"
            f"**介绍**: {introduction}\n\n"
            f"---\n\n"
            f"{clean_body}\n"
        )
        generated_files[sub_file_path] = sub_markdown

    updated_index = update_parent_index_with_files(
        content,
        all_spans,
        overview_spans,
        link_entries,
    )
    # 原文件的 uuid 放进介绍文件（拆分后它代表原节），
    # 链接/仪表盘记录按 uuid 就能跟过来；子文件各有新 uuid。
    original_uuid, updated_index = extract_uuid(updated_index)
    updated_index = (md_uuid_comment(original_uuid) + "\n\n"
                     + updated_index.lstrip("\n"))
    if dry_run:
        print(
            f"\n(--dry-run 模式：未写入任何文件，预览 {index_file.name} 如下)"
        )
        print("---")
        print(updated_index)
        return True, index_file

    touched_paths = set(generated_files)
    touched_paths.add(index_file)
    snapshots = {
        path: path.read_bytes() if path.is_file() else None
        for path in touched_paths
    }
    try:
        for path, text in generated_files.items():
            write_text_atomically(path, text)
        record_split_files(generated_files.keys())
        if not keep_source:
            write_text_atomically(index_file, updated_index)
            print(f"\n已更新目录索引并移除被拆分片段: {index_file}")
        else:
            print("\n(--keep-source 模式：未修改索引文件)")
    except BaseException:
        rollback_errors: list[str] = []
        for path, original in snapshots.items():
            try:
                if original is None:
                    path.unlink(missing_ok=True)
                else:
                    write_bytes_atomically(path, original)
            except OSError as rollback_error:
                rollback_errors.append(f"{path}: {rollback_error}")
        if rollback_errors:
            raise OSError(
                "拆分失败且部分回滚失败:\n" + "\n".join(rollback_errors)
            )
        raise
    return True, index_file


def split_file_chapter(
    source_file: Path,
    chapter_id: str,
    dry_run: bool,
    force: bool,
    keep_source: bool,
) -> tuple[bool, Path]:
    """Convert a Markdown file into a same-name directory, then split it."""
    target_name = remove_question_marks_from_name(source_file.stem)
    target_dir = source_file.with_name(target_name)
    print(f"源文件: {source_file}")
    print(f"新建目录: {target_dir}")

    if dry_run:
        book_root = find_book_root(source_file)
        new_index = section_index_path(book_root, target_dir)
        print(f"  [{new_index}]")
        content = source_file.read_text(encoding="utf-8")
        all_spans = split_sections_with_spans(content)
        has_summary = any(
            is_summary_title(span.raw_title) for span in all_spans
        )
        spans = [
            span
            for span in all_spans
            if not is_overview_title(span.raw_title)
            and not (
                has_summary and is_references_title(span.raw_title)
            )
        ]
        if not spans:
            return False, target_dir
        print(f"共检测到 {len(spans)} 个可拆分片段:\n")
        return split_directory_dry_run(target_dir, chapter_id, spans)

    # Check there is something worth splitting before moving anything.
    precheck_content = strip_trailing_navigation_section(
        source_file.read_text(encoding="utf-8")
    )
    precheck_spans = [
        span
        for span in split_sections_with_spans(precheck_content)
        if not is_overview_title(span.raw_title)
    ]
    if len(precheck_spans) < 2:
        print(
            f"提示: {source_file.name} 只有 {len(precheck_spans)} 个可拆分片段"
            "（正文为空或只有一个小节），未执行拆分。"
        )
        return False, source_file

    if target_dir.exists():
        raise FileExistsError(f"目标目录已存在，未移动源文件: {target_dir}")
    book_root = find_book_root(target_dir)
    index_file = section_index_path(book_root, target_dir)
    if index_file.exists() and not force:
        raise FileExistsError(
            f"目标 {index_file.name} 已存在（使用 --force 覆盖）: {index_file}"
        )

    removed_dir = book_root / ".removed"
    archived_file = unique_archive_path(removed_dir, source_file.name)
    # All destination conflicts are checked before creating directories or
    # moving the source. Index normalization is repair work, so do it only
    # after these preflight checks pass.
    index_file = section_index_path(book_root, target_dir)
    removed_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_file, archived_file)
    print(f"已将原文件复制到: {archived_file}")

    target_dir.mkdir(parents=False)
    index_file.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.move(str(source_file), str(index_file))
    except OSError:
        target_dir.rmdir()
        raise
    print(f"已移动原文件并重命名为: {index_file}")
    try:
        result = split_directory_chapter(
            target_dir,
            chapter_id,
            dry_run=False,
            force=force,
            keep_source=keep_source,
            archive_original=False,
        )
        if not result[0] and index_file.exists() and not source_file.exists():
            shutil.move(str(index_file), str(source_file))
            target_dir.rmdir()
        return result
    except BaseException:
        # The directory split rolls its own outputs back. Restore the original
        # file location too, so a failed file-to-directory conversion leaves
        # the source structure usable.
        if index_file.exists() and not source_file.exists():
            try:
                shutil.move(str(index_file), str(source_file))
                target_dir.rmdir()
            except OSError as rollback_error:
                raise OSError(
                    f"拆分失败，且无法把源文件恢复到原位置: {source_file}\n"
                    f"原始错误后的恢复错误: {rollback_error}"
                )
        raise


def split_directory_dry_run(
    target_dir: Path,
    chapter_id: str,
    spans: list[SectionSpan],
) -> tuple[bool, Path]:
    """Preview file-mode split without creating or moving files."""
    for idx, span in enumerate(spans, start=1):
        display_title = clean_title(span.raw_title)
        safe_title = sanitize_dirname(span.raw_title)
        sub_id = f"{chapter_id}.{idx}"
        sub_file_name = trim_utf8_bytes(
            f"{sub_id}_{safe_title}.md",
            max_bytes=180,
        )
        print(f"  [{idx}] {target_dir.name}/{sub_file_name}")
    return True, target_dir


def update_parent_index_with_files(
    content: str,
    spans: list[SectionSpan],
    inline_spans: list[SectionSpan],
    link_entries: list[tuple[str, str, str]],
) -> str:
    lines = content.splitlines(keepends=True)
    first_start = spans[0].start_line
    last_end = spans[-1].end_line
    prefix_text = "".join(lines[:first_start]).rstrip()
    suffix_text = "".join(lines[last_end:]).strip()
    inline_text = "\n\n".join(span.body for span in inline_spans)
    links_block = build_file_links_block(link_entries)
    parts = [
        part
        for part in (prefix_text, inline_text, links_block, suffix_text)
        if part
    ]
    return "\n\n".join(parts) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="按适用的 Markdown 标题层级拆分章节索引或 Markdown 文件"
    )
    parser.add_argument("chapter_id", help="章节号，例如 1.1.1 或 2.1.4")
    parser.add_argument("--dry-run", action="store_true", help="仅预览将创建的目录与文件，不实际写入")
    parser.add_argument("--force", action="store_true", help="若目标编号索引文件已存在则覆盖")
    parser.add_argument("--keep-source", action="store_true", help="保留父索引文件中已拆分的标题片段")
    parser.add_argument("--root", default=".", help="递归查找章节目录的根路径（默认: 当前目录）")

    args = parser.parse_args()
    root_path = Path(args.root)

    try:
        find_book_root(root_path)
    except FileNotFoundError as exc:
        print(
            f"提示: {exc}\n"
            "请从教材目录中运行，或通过 --root 指定教材目录；未执行拆分。",
            file=sys.stderr,
        )
        return 0

    chapter_parts = args.chapter_id.split(".")
    parent_directories = []
    index_marker_file: Path | None = None
    if len(chapter_parts) > 1:
        parent_id = ".".join(chapter_parts[:-1])
        parent_directories = [
            path
            for path, kind in find_section_entries(root_path, parent_id)
            if kind == "directory"
        ]

    if parent_directories:
        source_files = [
            entry
            for parent_dir in parent_directories
            for entry in find_direct_section_entries(
                parent_dir,
                args.chapter_id,
                kind="file",
            )
        ]
        if not source_files:
            if re.fullmatch(r"0+", chapter_parts[-1]):
                book_root = find_book_root(root_path)
                for parent_dir in parent_directories:
                    candidate = section_index_path(book_root, parent_dir)
                    if candidate.is_file():
                        index_marker_file = candidate
                        break
            if index_marker_file is None:
                print(
                    f"提示: 在目录 '{parent_directories[0]}' 下没有找到"
                    f"以 '{args.chapter_id}_' 开头的 Markdown 文件"
                    "或对应的索引文件，未执行拆分。"
                )
                return 0
            index_content = strip_generated_sections(
                index_marker_file.read_text(encoding="utf-8"),
                is_book_root=False,
            )
            if not has_concrete_content_text(index_content):
                print("提示: 索引文件中没有可拆分的具体内容，未执行拆分。")
                return 0
            target_entry, entry_kind = index_marker_file, "file"
        else:
            if len(source_files) > 1:
                print(
                    f"提示: 找到多个匹配文件，默认使用第一个: {source_files[0][0]}",
                    file=sys.stderr,
                )
            target_entry, entry_kind = source_files[0]
    else:
        try:
            target_entry, entry_kind = find_chapter_entry(
                root_path,
                args.chapter_id,
            )
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    if entry_kind == "directory":
        split_directory_chapter(
            target_dir=target_entry,
            chapter_id=args.chapter_id,
            dry_run=args.dry_run,
            force=args.force,
            keep_source=args.keep_source,
        )
    else:
        split_file_chapter(
            source_file=target_entry,
            chapter_id=args.chapter_id,
            dry_run=args.dry_run,
            force=args.force,
            keep_source=args.keep_source,
        )

    if args.dry_run:
        return 0

    print("拆分完成。")

    scripts_dir = Path(__file__).resolve().parent
    book_root = find_book_root(root_path)
    subprocess.run(
        [
            sys.executable,
            str(scripts_dir / "tb_check_folders.py"),
            "--root",
            str(book_root),
        ],
        check=True,
    )
    subprocess.run(
        [
            sys.executable,
            str(scripts_dir / "tb_check_links.py"),
            str(book_root),
        ],
        check=True,
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
