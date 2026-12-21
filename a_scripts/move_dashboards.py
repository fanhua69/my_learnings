#!/usr/bin/env python3
"""Move all dashboards into ~/Learning/c_dashboards/<kind>/.

Kinds: textbook, cpp, exercises, python, all (meta).
Moves dashboard.html + data.js (+ .split_files.txt), updates DATA/ROOT
paths in a_scripts/dash scripts, extension.js and zsh alias.sh.
"""
import re
import shutil
import sys
from pathlib import Path

HOME = Path.home()
LEARNING = HOME / "Learning"
DEST = LEARNING / "c_dashboards"

SOURCES = {
    "textbook": [LEARNING / "0_textbooks/dashboard",
                 LEARNING / "my_textbooks/dashboard"],
    "cpp": [LEARNING / "1_exercises/0_cpp/dashboard",
            LEARNING / "my_exercises/0_cpp/dashboard"],
    "exercises": [LEARNING / "1_exercises/dashboard",
                  LEARNING / "my_exercises/dashboard"],
    "python": [LEARNING / "1_exercises/3_python/dashboard",
               LEARNING / "my_exercises/3_python/dashboard"],
    "all": [LEARNING / "dashboard"],
}

# old path fragments -> new, applied to scripts/extension/alias
REPLACEMENTS = [
    ("Learning/my_textbooks/dashboard", "Learning/c_dashboards/textbook"),
    ("Learning/0_textbooks/dashboard", "Learning/c_dashboards/textbook"),
    ("Learning/my_exercises/0_cpp/dashboard", "Learning/c_dashboards/cpp"),
    ("Learning/1_exercises/0_cpp/dashboard", "Learning/c_dashboards/cpp"),
    ("Learning/my_exercises/3_python/dashboard",
     "Learning/c_dashboards/python"),
    ("Learning/1_exercises/3_python/dashboard",
     "Learning/c_dashboards/python"),
    ("Learning/my_exercises/dashboard", "Learning/c_dashboards/exercises"),
    ("Learning/1_exercises/dashboard", "Learning/c_dashboards/exercises"),
    ("Learning/dashboard/dashboard.html",
     "Learning/c_dashboards/all/dashboard.html"),
    ("Learning/dashboard/data.js", "Learning/c_dashboards/all/data.js"),
    ('"Learning" / "my_exercises" / "0_cpp"',
     '"Learning" / "1_exercises" / "0_cpp"'),
    ('"Learning" / "my_exercises" / "3_python"',
     '"Learning" / "1_exercises" / "3_python"'),
    ('"Learning" / "my_exercises"', '"Learning" / "1_exercises"'),
    ("Learning/my_exercises", "Learning/1_exercises"),
    ("Learning/my_textbooks", "Learning/0_textbooks"),
]


def move_kind(kind: str) -> None:
    dst = DEST / kind
    dst.mkdir(parents=True, exist_ok=True)
    for src in SOURCES[kind]:
        if not src.is_dir():
            continue
        for name in ("dashboard.html", "dash_dashboard.html", "data.js",
                     ".split_files.txt"):
            f = src / name
            if f.exists():
                target = dst / ("dashboard.html" if name.endswith(".html")
                                else name)
                if target.exists():
                    print(f"skip exists: {target}")
                else:
                    shutil.move(str(f), str(target))
                    print(f"{f} -> {target}")
        return
    print(f"no source found for {kind}")


def fix_file(path: Path) -> None:
    if not path.exists():
        print(f"not found: {path}")
        return
    text = path.read_text(encoding="utf-8", errors="ignore")
    fixed = text
    for old, new in REPLACEMENTS:
        fixed = fixed.replace(old, new)
    # DATA paths in dash commons: ROOT / "dashboard" / "data.js"
    fixed = re.sub(
        r'DATA = ROOT / "dashboard" / "data\.js"',
        'DATA = Path.home() / "Learning" / "c_dashboards" / KIND / "data.js"',
        fixed)
    if fixed != text:
        path.write_text(fixed, encoding="utf-8")
        print(f"paths fixed: {path}")


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    for kind in SOURCES:
        move_kind(kind)

    dash = LEARNING / "a_scripts/dash"
    # tag each common with its KIND before DATA rewrite
    kinds = {"dash_cpp_common.py": "cpp",
             "dash_exercises_common.py": "exercises"}
    for name, kind in kinds.items():
        p = dash / name
        if p.exists() and "KIND =" not in p.read_text(encoding="utf-8"):
            t = p.read_text(encoding="utf-8")
            t = t.replace("ROOT =", f'KIND = "{kind}"\nROOT =', 1)
            p.write_text(t, encoding="utf-8")
    # python common may not exist as separate file; handle generically
    for py in sorted(dash.glob("*.py")) + sorted(dash.glob("*.html")):
        fix_file(py)
    for extra in [
            HOME / ".vscode/extensions/huafan.textbook-split-0.0.1/extension.js",
            HOME / "Library/Mobile Documents/com~apple~CloudDocs"
                   "/fanhua/zsh/alias.sh",
            LEARNING / "a_scripts/dashboard_helper/helper.sh"]:
        fix_file(extra)
    print("done. Reload VS Code, terminal reload, rerun install_helper.sh")
    return 0


if __name__ == "__main__":
    sys.exit(main())
