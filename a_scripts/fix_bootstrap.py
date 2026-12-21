#!/usr/bin/env python3
"""Move the sys.path bootstrap below any __future__ imports."""
import py_compile
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOTSTRAP = (
    "import sys as _sys\n"
    "from pathlib import Path as _Path\n"
    "for _d in ('tb', 'dash', 'util'):\n"
    "    _p = str(_Path(__file__).resolve().parent.parent / _d)\n"
    "    if _p not in _sys.path:\n"
    "        _sys.path.insert(0, _p)\n"
)


def fix(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    if BOOTSTRAP not in text:
        return False
    text = text.replace(BOOTSTRAP, "", 1)
    lines = text.splitlines(keepends=True)
    insert_at = 0
    for i, line in enumerate(lines):
        if line.startswith("from __future__"):
            insert_at = i + 1
        elif insert_at and line.strip() and not line.startswith("#"):
            break
    if insert_at == 0:
        # no future import: put back after shebang/docstring start
        insert_at = 1 if lines and lines[0].startswith("#!") else 0
        # skip docstring if present
        import ast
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
    return True


def main() -> int:
    bad = []
    for group in ("tb", "dash", "util"):
        for py in sorted((HERE / group).glob("*.py")):
            if fix(py):
                print(f"fixed: {group}/{py.name}")
            try:
                py_compile.compile(str(py), doraise=True)
            except Exception as e:  # noqa: BLE001
                bad.append(f"{py}: {e}")
    print("compile errors:", bad or "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
