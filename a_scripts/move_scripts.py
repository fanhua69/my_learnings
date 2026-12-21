#!/usr/bin/env python3
"""Move a_scripts files into tb/ dash/ util/ subdirectories.

Adds a sys.path bootstrap to each moved .py so cross-group imports
(e.g. dash scripts importing util_uuid) keep working unchanged.
Updates script paths in extension.js, textbook.sh, helper.sh.
"""
import ast
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home()
GROUPS = ("tb", "dash", "util")

BOOTSTRAP = (
    "import sys as _sys\n"
    "from pathlib import Path as _Path\n"
    "for _d in ('tb', 'dash', 'util'):\n"
    "    _p = str(_Path(__file__).resolve().parent.parent / _d)\n"
    "    if _p not in _sys.path:\n"
    "        _sys.path.insert(0, _p)\n"
)


def add_bootstrap(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    if "_sys.path.insert" in text:
        return
    lines = text.splitlines(keepends=True)
    insert_at = 0
    if lines and lines[0].startswith("#!"):
        insert_at = 1
    try:
        tree = ast.parse(text)
        if (tree.body and isinstance(tree.body[0], ast.Expr)
                and isinstance(tree.body[0].value, ast.Constant)
                and isinstance(tree.body[0].value.value, str)):
            insert_at = tree.body[0].end_lineno
    except SyntaxError:
        pass
    lines.insert(insert_at, BOOTSTRAP)
    path.write_text("".join(lines), encoding="utf-8")


def main() -> int:
    moved = {}
    for group in GROUPS:
        (HERE / group).mkdir(exist_ok=True)
        for src in sorted(HERE.glob(f"{group}_*.py")):
            dst = HERE / group / src.name
            src.rename(dst)
            moved[src.name] = f"{group}/{src.name}"
            print(f"{src.name} -> {group}/{src.name}")
    html = HERE / "dash_dashboard.html"
    if html.exists():
        html.rename(HERE / "dash" / html.name)
        moved[html.name] = f"dash/{html.name}"
        print(f"{html.name} -> dash/{html.name}")

    for name in moved:
        if name.endswith(".py"):
            add_bootstrap(HERE / moved[name])

    # update external callers' script paths
    targets = [
        HERE / "dashboard_helper" / "helper.sh",
        HOME / ".vscode/extensions/huafan.textbook-split-0.0.1/extension.js",
        HOME / "Library/Mobile Documents/com~apple~CloudDocs"
               "/fanhua/zsh/functions/textbook.sh",
    ]
    for path in targets:
        if not path.exists():
            print(f"not found: {path}")
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        fixed = text
        for name, rel in sorted(moved.items(), key=lambda kv: -len(kv[0])):
            fixed = re.sub(rf"(?<![\w/]){re.escape(name)}", rel, fixed)
        if fixed != text:
            path.write_text(fixed, encoding="utf-8")
            print(f"paths fixed: {path}")

    import py_compile
    bad = []
    for group in GROUPS:
        for py in sorted((HERE / group).glob("*.py")):
            try:
                py_compile.compile(str(py), doraise=True)
            except Exception as e:  # noqa: BLE001
                bad.append(f"{py}: {e}")
    print("compile errors:", bad or "none")
    print("done. Reload VS Code windows, terminal reload, "
          "rerun install_helper.sh")
    return 0


if __name__ == "__main__":
    sys.exit(main())
