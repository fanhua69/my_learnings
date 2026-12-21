#!/usr/bin/env python3
"""Convert long 出处 relative links in recitation cards to @tb:hash."""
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
