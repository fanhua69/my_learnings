"""Shared bits for the C++ dashboard (~/Exercises/0_cpp/dashboard/)."""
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

KIND = "cpp"
ROOT = Path.home() / "Learning" / "1_exercises" / "0_cpp"
CODES = ROOT / "codes"
DATA = Path.home() / "Learning" / "c_dashboards" / KIND / "data.js"
MAX_RECORDS = 100


def load_data() -> dict:
    text = DATA.read_text(encoding="utf-8")
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def save_data(data: dict) -> None:
    data["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data["total_books"] = len(data["books"])
    data["total_files"] = sum(b["count"] for b in data["books"])
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(
        "window.CPP_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )


def category_of(file_path: Path):
    """codes/<category>/... -> category dir; codes/*.cpp -> codes itself."""
    try:
        rel = file_path.resolve().relative_to(CODES)
    except ValueError:
        return None
    if len(rel.parts) == 1:
        return CODES
    return CODES / rel.parts[0]


def count_cpp(category: Path) -> int:
    return sum(1 for _, _, files in os.walk(category)
               for f in files if f.endswith(".cpp"))


def find_project_root(file_path: Path) -> str:
    """Walk up from the file to the dir containing CMakeLists.txt;
    if none up to home, use the file's own directory."""
    home = Path.home()
    d = file_path.resolve().parent
    while True:
        if (d / "CMakeLists.txt").exists():
            return str(d)
        if d == home or d.parent == d:
            return str(file_path.resolve().parent)
        d = d.parent
