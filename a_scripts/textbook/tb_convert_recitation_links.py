#!/usr/bin/env python3
"""Convert long 出处 relative links in recitation cards to @tb:hash."""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import hashlib
import re
from pathlib import Path

ROOT = Path.home() / "Learning" / "my_textbooks"
REC = ROOT / "recitation"
PAT = re.compile(r"出处：\[([^\]]+)\]\((?:\.\./)+([^)]+\.md)\)")


def repl(m):
    rel = f"Learning/my_textbooks/{m.group(2)}"
    h = hashlib.sha256(f"~/{rel}".encode()).hexdigest()[:8]
    return f"出处：[{m.group(1)}](@tb:{h})"


for f in REC.rglob("*.md"):
    text = f.read_text(encoding="utf-8")
    new, n = PAT.subn(repl, text)
    if n:
        f.write_text(new, encoding="utf-8")
        print(f"{f.relative_to(REC)}: {n} 处已转换")
print("done")
