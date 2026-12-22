"""Shared bits for the Exercises dashboard (~/Exercises/dashboard/)."""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import json
import os
from datetime import datetime
from pathlib import Path

KIND = "exercises"
ROOT = Path.home() / "Learning" / "1_exercises"
DATA = Path.home() / "Learning" / "c_dashboards" / KIND / "data.js"
MAX_RECORDS = 100
EXTS = {".cpp", ".cc", ".c", ".h", ".hpp", ".py", ".sh", ".bash", ".zsh",
        ".js", ".ts", ".java", ".cs", ".sql", ".md", ".txt", ".f90", ".f",
        ".rs", ".go", ".pl", ".cmake", ".json", ".yaml", ".yml", ".toml",
        ".html", ".css"}
SKIP_DIRS = {".git", "build", "node_modules", "__pycache__", ".vscode",
             "dashboard", "scripts", ".idea", "venv", ".venv", "target"}


def load_data() -> dict:
    text = DATA.read_text(encoding="utf-8")
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def save_data(data: dict) -> None:
    data["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data["total_books"] = len(data["books"])
    data["total_files"] = sum(b["count"] for b in data["books"])
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(
        "window.EXERCISES_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )


def category_of(file_path: Path):
    try:
        rel = file_path.resolve().relative_to(ROOT)
    except ValueError:
        return None
    if len(rel.parts) == 1 or rel.parts[0] in SKIP_DIRS:
        return None
    return ROOT / rel.parts[0]


def iter_files(category: Path):
    for dirpath, dirnames, filenames in os.walk(category):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS
                       and not d.startswith(".")]
        for f in filenames:
            p = Path(dirpath) / f
            if p.suffix.lower() in EXTS or f == "CMakeLists.txt":
                yield p


def count_files(category: Path) -> int:
    return sum(1 for _ in iter_files(category))


def find_project_root(file_path: Path) -> str:
    home = Path.home()
    d = file_path.resolve().parent
    while True:
        if (d / "CMakeLists.txt").exists():
            return str(d)
        if d == home or d.parent == d:
            return str(category_of(file_path) or file_path.resolve().parent)
        d = d.parent
