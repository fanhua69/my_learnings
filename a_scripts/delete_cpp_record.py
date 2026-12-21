#!/usr/bin/env python3
"""Delete one record from the C++ dashboard data.js by relative path."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cpp_dashboard_common import DATA, load_data, save_data


def main() -> int:
    if len(sys.argv) < 2 or not DATA.exists():
        return 1
    rel = sys.argv[1]
    data = load_data()
    for book in data["books"]:
        book["recent"] = [r for r in book["recent"] if r["path"] != rel]
    save_data(data)
    print(f"cpp dashboard record deleted: {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
