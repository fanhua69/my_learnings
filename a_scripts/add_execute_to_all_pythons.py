#!/usr/bin/env python3
"""把本目录下所有 .py 文件改成可执行的。

用法: python3 add_execute_to_all_pythons.py
（第一次必须用 python3 调用；跑完后包括它自己在内都可直接执行。）
"""

import stat
import sys
import time
from datetime import datetime
from pathlib import Path

OUTPUT_LABEL_WIDTH = len("Latest C++ File") + 4


def print_field(label: str, value: str, file=None) -> None:
    print(f"{label:<{OUTPUT_LABEL_WIDTH}}: {value}", file=file, flush=True)


def main() -> int:
    started_at = datetime.now()
    started_clock = time.perf_counter()
    separator = "=" * 72
    print(separator)
    print("add_execute_to_all_pythons - chmod +x every .py in this directory.")
    print("-" * len(separator))
    print_field("Start time", f"{started_at:%Y-%m-%d %H:%M:%S}")
    completed: str | None = None
    try:
        directory = Path(__file__).resolve().parent
        print_field("Directory", str(directory))
        python_files = sorted(directory.glob("*.py"))
        changed = 0
        for path in python_files:
            mode = path.stat().st_mode
            new_mode = mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
            if new_mode != mode:
                path.chmod(new_mode)
                changed += 1
                print_field("chmod +x", path.name)
        completed = (
            f"{len(python_files)} Python files, {changed} newly executable."
        )
    except OSError as error:
        sys.stdout.flush()
        print_field("Error", str(error), file=sys.stderr)
        return 1
    finally:
        if completed is not None:
            print_field("Completed", completed)
        print_field("End time", f"{datetime.now():%Y-%m-%d %H:%M:%S}")
        print_field(
            "Elapsed time",
            f"{time.perf_counter() - started_clock:.2f} seconds",
        )
        print(separator)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
