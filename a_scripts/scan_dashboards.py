#!/usr/bin/env python3
"""Collect every dashboard under ~/Learning and ~/Exercises into
~/Learning/dashboard/data.js. A dashboard is a dashboard/dashboard.html
with a sibling data.js. Run manually or with --force; the meta
dashboard itself is excluded."""
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

HOME = Path.home()
ROOTS = [HOME / "Learning", HOME / "Exercises"]
OUT = HOME / "Learning" / "dashboard" / "data.js"
SKIP = {".git", "build", "node_modules", "__pycache__", "venv", ".venv",
        "qemu", "openssl", "gperftools"}


def dashboard_info(html: Path) -> dict:
    text = html.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"<title>(.*?)</title>", text)
    title = m.group(1) if m else html.parent.parent.name
    info = {"title": title, "path": str(html),
            "dir": str(html.parent.parent.relative_to(HOME))}
    data_js = html.parent / "data.js"
    if data_js.exists():
        d = data_js.read_text(encoding="utf-8", errors="ignore")
        for key in ("total_books", "total_files"):
            mm = re.search(rf'"{key}":\s*(\d+)', d)
            if mm:
                info[key] = int(mm.group(1))
        mm = re.search(r'"generated_at":\s*"([^"]+)"', d)
        if mm:
            info["generated_at"] = mm.group(1)
        info["mtime"] = data_js.stat().st_mtime
    else:
        info["mtime"] = html.stat().st_mtime
    return info


def main() -> None:
    found = []
    for root in ROOTS:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP
                           and not d.startswith(".")]
            p = Path(dirpath)
            if p.name == "dashboard" and "dashboard.html" in filenames:
                html = p / "dashboard.html"
                if html.parent == OUT.parent:
                    continue  # exclude the meta dashboard itself
                found.append(dashboard_info(html))
                dirnames[:] = []
    found.sort(key=lambda x: x["mtime"], reverse=True)
    data = {"dashboards": found,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("window.META_DATA = " +
                   json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
                   encoding="utf-8")
    print(f"meta dashboard: {len(found)} dashboards -> {OUT}")
    for f in found:
        print(" -", f["title"], f["dir"])


if __name__ == "__main__":
    main()
