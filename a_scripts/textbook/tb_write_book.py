#!/usr/bin/env python3
"""Generate a textbook by running structure and Markdown maintenance phases."""

from __future__ import annotations
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)

import argparse
import subprocess
import sys
from pathlib import Path

from tb_create_folders import jsons_directory


def run_phase(script: Path, arguments: list[str]) -> None:
    subprocess.run(
        [sys.executable, str(script), *arguments],
        check=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="创建教材目录，统一节名，并重建 Markdown 目录和导航"
    )
    parser.add_argument(
        "json_file",
        type=Path,
        nargs="?",
        help="教材大纲 JSON 文件；省略时列出可用 JSON 大纲",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path.cwd(),
        help="输出父目录；省略时使用当前工作目录",
    )
    parser.add_argument(
        "--require-scope",
        action="store_true",
        help='要求 JSON 大纲每个节点都有 "scope"（范围说明），缺失时报错退出',
    )
    parser.add_argument(
        "--require-introduction",
        action="store_true",
        help='要求 JSON 大纲每个节点都有 "introduction"（介绍），缺失时报错退出',
    )
    args = parser.parse_args()

    if args.json_file is None:
        json_files = sorted(
            jsons_directory().glob("*.json"),
            key=lambda path: path.name.casefold(),
        )
        if not json_files:
            print(f"未找到 JSON 大纲：{jsons_directory()}", file=sys.stderr)
            return 1
        print("可用 JSON 大纲：")
        for index, json_file in enumerate(json_files, start=1):
            print(f"  {index}. {json_file.name}")
        while True:
            print(
                f"请输入序号（1-{len(json_files)}）：",
                end="",
                file=sys.stdout,
                flush=True,
            )
            choice = sys.stdin.readline().strip()
            if not choice:
                print("未选择 JSON 大纲。", file=sys.stderr)
                return 1
            if choice.isdigit() and 1 <= int(choice) <= len(json_files):
                selected_index = int(choice) - 1
                args.json_file = json_files[selected_index]
                print(
                    f"已选择：{selected_index + 1}. {args.json_file.name}"
                )
                break
            print("序号无效，请重试。", file=sys.stderr)

    scripts_dir = Path(__file__).resolve().parent
    create_script = scripts_dir / "tb_create_folders.py"
    folder_names_script = scripts_dir / "tb_check_folders.py"
    chapter_links_script = scripts_dir / "tb_check_links.py"

    create_command = [
        sys.executable,
        str(create_script),
        str(args.json_file),
        "--output-dir",
        str(args.output_dir.expanduser().resolve()),
    ]
    if args.require_scope:
        create_command.append("--require-scope")
    if args.require_introduction:
        create_command.append("--require-introduction")
    create_result = subprocess.run(
        create_command,
        stdout=subprocess.PIPE,
        text=True,
    )
    if create_result.returncode:
        if create_result.stdout:
            print(create_result.stdout, file=sys.stderr, end="")
        return create_result.returncode

    root_dir = Path(create_result.stdout.strip()).resolve()

    run_phase(
        folder_names_script,
        ["--root", str(root_dir)],
    )
    run_phase(
        chapter_links_script,
        [str(root_dir)],
    )

    print(f"完成：{root_dir}")
    print(
        "已依次执行 tb_create_folders.py、"
        "tb_check_folders.py、tb_check_links.py"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
