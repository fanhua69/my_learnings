#!/usr/bin/env python3
"""Rename a_scripts files by function prefix and fix all references.

tb_   textbook scripts
dash_ dashboard scripts
util_ shared utilities
References updated in: a_scripts/*.py|*.html|*.md, dashboard_helper/helper.sh,
VS Code extension extension.js, zsh textbook.sh (iCloud fanhua).
"""
import re
import sys
from pathlib import Path

RENAMES = {
    # textbook
    "add_chapter.py": "tb_add_chapter.py",
    "add_to_recitation.py": "tb_add_to_recitation.py",
    "change_folder_to_file.py": "tb_change_folder_to_file.py",
    "check_chapter_links.py": "tb_check_links.py",
    "check_folder_names.py": "tb_check_folders.py",
    "collect_index.py": "tb_collect_index.py",
    "convert_recitation_links.py": "tb_convert_recitation_links.py",
    "convert_to_table.py": "tb_convert_to_table.py",
    "create_folder_and_files.py": "tb_create_folders.py",
    "delete_chapter.py": "tb_delete_chapter.py",
    "insert_chapter.py": "tb_insert_chapter.py",
    "move_chapters.py": "tb_move_chapters.py",
    "rename_index_contents.py": "tb_rename_index.py",
    "restore_index.py": "tb_restore_index.py",
    "split_chapter.py": "tb_split_chapter.py",
    "write_book.py": "tb_write_book.py",
    "textbook_create_scripts.py": "install_scripts.py",
    # dashboard
    "cpp_dashboard_common.py": "dash_cpp_common.py",
    "create_dash_board.py": "dash_create.py",
    "dashboard.html": "dash_dashboard.html",
    "delete_cpp_record.py": "dash_delete_cpp_record.py",
    "delete_dashboard_record.py": "dash_delete_record.py",
    "delete_exercises_record.py": "dash_delete_exercises_record.py",
    "exercises_dashboard_common.py": "dash_exercises_common.py",
    "scan_cpp_dashboard.py": "dash_scan_cpp.py",
    "scan_dashboards.py": "dash_scan_all.py",
    "scan_exercises_dashboard.py": "dash_scan_exercises.py",
    "scan_textbooks.py": "dash_scan_textbooks.py",
    "update_cpp_record.py": "dash_update_cpp_record.py",
    "update_dashboard_record.py": "dash_update_record.py",
    "update_exercises_record.py": "dash_update_exercises_record.py",
    # shared utilities
    "add_execute_to_all_pythons.py": "util_add_execute.py",
    "book_paths.py": "util_book_paths.py",
    "chapter_numbers.py": "util_chapter_numbers.py",
    "index_paths.py": "util_index_paths.py",
    "markdown_titles.py": "util_markdown_titles.py",
    "uuid_util.py": "util_uuid.py",
}

HERE = Path(__file__).resolve().parent
HOME = Path.home()


def fix_text(text: str) -> str:
    # longest names first so prefixes do not shadow
    for old, new in sorted(RENAMES.items(), key=lambda kv: -len(kv[0])):
        text = text.replace(old, new)
        old_mod, new_mod = old[:-3], new[:-3]
        if old.endswith(".py"):
            text = re.sub(rf"\b{re.escape(old_mod)}\b", new_mod, text)
    return text


def main() -> int:
    # 1) rename files
    for old, new in RENAMES.items():
        src, dst = HERE / old, HERE / new
        if src.exists() and not dst.exists():
            src.rename(dst)
            print(f"{old} -> {new}")
        elif dst.exists():
            print(f"skip (exists): {new}")
        else:
            print(f"missing: {old}")

    # 2) fix references
    targets = list(HERE.glob("*.py")) + list(HERE.glob("*.html")) \
        + list(HERE.glob("*.md")) \
        + [HERE / "dashboard_helper" / "helper.sh",
           HOME / ".vscode/extensions/huafan.textbook-split-0.0.1/extension.js",
           HOME / "Library/Mobile Documents/com~apple~CloudDocs"
                  "/fanhua/zsh/functions/textbook.sh"]
    for path in targets:
        if not path.exists() or path.name == Path(__file__).name:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        fixed = fix_text(text)
        if fixed != text:
            path.write_text(fixed, encoding="utf-8")
            print(f"refs fixed: {path}")

    # 3) verify imports compile
    import py_compile
    bad = []
    for py in sorted(HERE.glob("*.py")):
        if py.name == Path(__file__).name:
            continue
        try:
            py_compile.compile(str(py), doraise=True)
        except Exception as e:  # noqa: BLE001
            bad.append(f"{py.name}: {e}")
    print("compile errors:", bad or "none")
    print("done. Reload VS Code windows and run: reload (zsh)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
