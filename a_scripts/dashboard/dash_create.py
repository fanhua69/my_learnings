#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dash_create.py —— 给目标目录建 dashboard

用法：
  python3 dash_create.py targetfolder
  python3 dash_create.py targetfolder --title "我的仪表盘"
  python3 dash_create.py targetfolder --force   # 已有 dashboard 时覆盖（旧文件备份 .bak）
  python3 dash_create.py --help

目标目录自动识别类型：
  教材目录：目录里（或 textbooks/ 下两层内）有 00_大纲.md /
            0_大纲.md / 0_CONTENTS.md 的书。类别 = 每本书，
            收 .md 文件。
  cpp 项目：目录里有 CMakeLists.txt。类别 = codes/ 下子目录
            （没有 codes/ 就用目标目录子目录），收 .cpp/.h/.hpp，
            点文件以向上找到 CMakeLists.txt 的目录为项目根新开窗口。
  普通目录：以上都不是。类别 = 子目录，收常见代码/文本文件。

生成内容（都在目标目录下）：
  dashboard/dash_dashboard.html   页面：搜索、每类显示 5 条 +「显示更多」、
                             右键「删除此记录」（只删 data.js 记录，
                             不删文件）、「重新扫描」、总仪表盘链接
  dashboard/config.json      本 dashboard 配置（根目录/标题/类型/扩展名）
  dashboard/data.js          首次扫描生成（增量记录数据库，
                             每类最多 100 条，最近的在前）
  scripts/dashboard_common.py
  scripts/scan_dashboard.py        全量扫描（data.js 不存在或 --force）
  scripts/dash_update_record.py  增/更新一条记录：参数为文件路径
  scripts/dash_delete_record.py  删一条记录：参数为相对路径

打开文件和重新扫描走 DashboardHelper.app（dashboardhelper://），
不经 VS Code。本脚本会检查 ~/Applications/helper.sh 是否支持
通用目录（scan?dir= / delete?dir=），不支持就补上并重装 app。

已有 dashboard 时默认不覆盖，提示加 --force；覆盖前旧文件备份 .bak，
data.js 保留不删（记录不丢）。
"""
import sys as _sys
from pathlib import Path as _Path
for _d in ('textbook', 'dashboard', 'utilities'):
    _p = str(_Path(__file__).resolve().parent.parent / _d)
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
import argparse
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

OUTLINE_NAMES = ("00_大纲.md", "0_大纲.md", "0_CONTENTS.md")
SKIP_DIRS = {"dashboard", "scripts", ".git", ".removed", ".original",
             "__pycache__", "node_modules", "build", ".vscode",
             "recitation", "venv", ".venv"}
GENERIC_EXTS = [".cpp", ".h", ".hpp", ".c", ".py", ".md", ".txt",
                ".js", ".ts", ".java", ".rs", ".go", ".sh", ".json",
                ".ipynb", ".cmake", ".toml", ".yaml", ".yml"]


def detect_type(root: Path) -> str:
    if any((root / n).exists() for n in OUTLINE_NAMES):
        return "textbook"
    for base in (root / "textbooks", root):
        if base.is_dir():
            for book in base.glob("*/*"):
                if book.is_dir() and any((book / n).exists()
                                         for n in OUTLINE_NAMES):
                    return "textbook"
    if (root / "CMakeLists.txt").exists():
        return "cpp"
    return "generic"


COMMON_PY = '''#!/usr/bin/env python3
"""本 dashboard 的共用逻辑：配置、分类、data.js 读写。"""
import json
import os
from datetime import datetime
from pathlib import Path

DASHBOARD_DIR = Path(__file__).resolve().parent.parent / "dashboard"
CONFIG = json.loads((DASHBOARD_DIR / "config.json").read_text("utf-8"))
ROOT = Path(CONFIG["root"])
DATA_JS = DASHBOARD_DIR / "data.js"
MAX_PER_CATEGORY = 100
SKIP_DIRS = {"dashboard", "scripts", ".git", ".removed", ".original",
             "__pycache__", "node_modules", "build", ".vscode",
             "recitation", "venv", ".venv"}
OUTLINE_NAMES = ("00_大纲.md", "0_大纲.md", "0_CONTENTS.md")


def categories():
    """[(类别名, 类别根目录)]，按名字排序。"""
    kind = CONFIG["type"]
    if kind == "textbook":
        books = []
        if any((ROOT / n).exists() for n in OUTLINE_NAMES):
            books.append((ROOT.name, ROOT))
        for base in (ROOT / "textbooks", ROOT):
            if base.is_dir():
                for book in sorted(base.glob("*/*")):
                    if book.is_dir() and any((book / n).exists()
                                             for n in OUTLINE_NAMES):
                        books.append((book.name, book))
        seen, out = set(), []
        for name, path in books:
            if path not in seen:
                seen.add(path)
                out.append((name, path))
        return out or [(ROOT.name, ROOT)]
    base = ROOT / "codes" if kind == "cpp" and (ROOT / "codes").is_dir() else ROOT
    cats = [(d.name, d) for d in sorted(base.iterdir())
            if d.is_dir() and d.name not in SKIP_DIRS
            and not d.name.startswith(".")]
    return cats or [(ROOT.name, ROOT)]


def category_of(file_path):
    file_path = Path(file_path).resolve()
    best = None
    for name, cat_root in categories():
        try:
            file_path.relative_to(cat_root.resolve())
        except ValueError:
            continue
        if best is None or len(str(cat_root)) > len(str(best[1])):
            best = (name, cat_root)
    return best


def project_root(file_path):
    """向上找 CMakeLists.txt 定项目根，找不到用文件所在目录。"""
    d = Path(file_path).resolve().parent
    while True:
        if (d / "CMakeLists.txt").exists():
            return str(d)
        if d.parent == d:
            return str(Path(file_path).resolve().parent)
        d = d.parent


def make_record(file_path):
    p = Path(file_path).resolve()
    return {
        "title": p.stem,
        "path": str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
        "abs": str(p),
        "project_root": project_root(p) if CONFIG["type"] == "cpp" else str(ROOT),
        "date": datetime.fromtimestamp(p.stat().st_mtime)
                .strftime("%Y-%m-%d %H:%M:%S"),
    }


def load_data():
    if DATA_JS.exists():
        text = DATA_JS.read_text("utf-8")
        start = text.index("{")
        return json.loads(text[start:text.rindex("}") + 1])
    return {"books": [], "total": 0, "generated_at": ""}


def save_data(data):
    data["total"] = sum(b["count"] for b in data["books"])
    data["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    DATA_JS.write_text(
        "window.DASHBOARD_DATA = "
        + json.dumps(data, ensure_ascii=False, indent=1) + ";\\n",
        "utf-8")


def iter_category_files(cat_root):
    exts = set(CONFIG["extensions"])
    for dirpath, dirnames, filenames in os.walk(cat_root):
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            p = Path(dirpath) / name
            if p.suffix.lower() in exts:
                yield p
'''

SCAN_PY = '''#!/usr/bin/env python3
"""全量扫描生成 data.js。data.js 已存在且没加 --force 时不扫，
保留增量记录顺序。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dashboard_common import (DATA_JS, MAX_PER_CATEGORY, categories,
                              iter_category_files, make_record, save_data)


def main():
    force = "--force" in sys.argv
    if DATA_JS.exists() and not force:
        print(f"data.js 已存在，不扫描（--force 全量重扫）: {DATA_JS}")
        return 0
    books = []
    for name, cat_root in categories():
        files = sorted(iter_category_files(cat_root),
                       key=lambda p: p.stat().st_mtime, reverse=True)
        books.append({
            "name": name,
            "root": str(cat_root),
            "count": len(files),
            "recent": [make_record(p) for p in files[:MAX_PER_CATEGORY]],
        })
    save_data({"books": books})
    total = sum(b["count"] for b in books)
    print(f"dashboard data: {len(books)} categories, {total} files -> {DATA_JS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

UPDATE_PY = '''#!/usr/bin/env python3
"""增/更新一条记录：dash_update_record.py <文件路径>
同文件去重放最前，每类最多 100 条。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dashboard_common import (MAX_PER_CATEGORY, category_of, load_data,
                              make_record, save_data)


def main():
    if len(sys.argv) < 2:
        print("用法: dash_update_record.py <文件路径>")
        return 1
    p = Path(sys.argv[1]).expanduser()
    if not p.exists():
        print(f"文件不存在: {p}")
        return 1
    cat = category_of(p)
    if not cat:
        print(f"不在本 dashboard 范围内: {p}")
        return 1
    name, cat_root = cat
    data = load_data()
    book = next((b for b in data["books"] if b["name"] == name), None)
    if book is None:
        book = {"name": name, "root": str(cat_root), "count": 0, "recent": []}
        data["books"].append(book)
    record = make_record(p)
    book["recent"] = [r for r in book["recent"]
                      if r["abs"] != record["abs"]]
    book["recent"].insert(0, record)
    book["recent"] = book["recent"][:MAX_PER_CATEGORY]
    save_data(data)
    print(f"已记录 {record['path']} -> {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

DELETE_PY = '''#!/usr/bin/env python3
"""删一条记录（只删 data.js 记录，不删文件）：
dash_delete_record.py <相对路径或绝对路径>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dashboard_common import ROOT, load_data, save_data


def main():
    if len(sys.argv) < 2:
        print("用法: dash_delete_record.py <路径>")
        return 1
    target = sys.argv[1]
    abs_target = str((ROOT / target).resolve()) \\
        if not Path(target).is_absolute() else target
    data = load_data()
    removed = 0
    for book in data["books"]:
        before = len(book["recent"])
        book["recent"] = [r for r in book["recent"]
                          if r["path"] != target and r["abs"] != abs_target]
        removed += before - len(book["recent"])
    save_data(data)
    print(f"已删除 {removed} 条记录: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  body { font-family: -apple-system, "PingFang SC", sans-serif; margin: 0;
         color: #1c1e21; background: #faf9f5; min-height: 100vh; }
  @media (prefers-color-scheme: dark) {
    body { background: #1f1e1d; color: #eceae4; }
    .book { background: #2a2927 !important; }
    .meta, .date, .tag { color: #9aa0a6 !important; }
    header, .bar { background: #1f1e1d !important; }
    h1 { color: #eceae4 !important; }
    input { background: #20232b; color: #e8eaed; border-color: #3a3f4b !important; }
  }
  header { padding: 22px 24px 8px; background: #faf9f5; }
  h1 { margin: 0 0 4px; font-size: 26px; color: #1f1e1d; }
  .meta { color: #6b6a66; font-size: 13px; }
  .bar { padding: 12px 24px 16px; background: #faf9f5; display: flex;
         gap: 12px; flex-wrap: wrap; align-items: center; }
  input { flex: 1; min-width: 200px; padding: 9px 12px;
          border: 1.5px solid #d8d5cc; border-radius: 10px;
          font-size: 14px; outline: none; }
  input:focus { border-color: #4a6fa5;
                box-shadow: 0 0 0 3px rgba(74,111,165,.18); }
  main { padding: 8px 24px 32px; display: grid; gap: 14px; }
  .book { background: #fff; border-radius: 14px; padding: 16px 18px;
          box-shadow: 0 1px 4px rgba(31,30,29,.06);
          border: 1px solid #e8e5dc; border-left: 5px solid #4a6fa5; }
  .book:nth-child(even) { border-left-color: #8a9bb5; }
  .book h2 { margin: 0; font-size: 17px; display: inline; color: #2f3a4a; }
  .tag { font-size: 12px; color: #65676b; margin-left: 8px; }
  ol { margin: 10px 0 0; padding-left: 22px; }
  li { margin: 3px 0; font-size: 14px; padding: 3px 6px; border-radius: 6px; }
  li:hover { background: rgba(74,111,165,.07); }
  li a { color: inherit; text-decoration: none; cursor: pointer; font-weight: 500; }
  li a:hover { color: #3d5a87; text-decoration: underline; }
  .date { color: #6b6a66; font-size: 11px; margin-left: 8px; white-space: nowrap;
          background: rgba(107,106,102,.10); padding: 1px 7px; border-radius: 99px; }
  main button { background: #f0eee6; border: 1px solid #d8d5cc;
                color: #3d5a87; font-weight: 600; border-radius: 8px;
                padding: 6px 14px; cursor: pointer; margin-top: 8px; }
  .topbtn { color: #3d5a87; font-size: 13px; font-weight: 600;
            text-decoration: none; border: 1px solid #d8d5cc;
            padding: 6px 14px; border-radius: 8px; background: #f0eee6; }
  #ctx { position: fixed; display: none; background: #fff; color: #1c1e21;
         border: 1px solid #d8d5cc; border-radius: 8px;
         box-shadow: 0 4px 16px rgba(0,0,0,.15); z-index: 10; font-size: 13px; }
  #ctx div { padding: 7px 14px; cursor: pointer; }
  #ctx div:hover { background: rgba(74,111,165,.10); }
</style>
</head>
<body>
<header>
  <h1>__TITLE__</h1>
  <div class="meta" id="summary"></div>
  <div style="margin-top:10px">
    <a class="topbtn" href="__META_LINK__">← 总仪表盘</a>
    <a class="topbtn" style="margin-left:8px"
       href="dashboardhelper://scan?dir=__ROOT_ENCODED__">重新扫描</a>
  </div>
</header>
<div class="bar"><input id="q" type="search" placeholder="搜索类别或文件…"></div>
<main id="main"></main>
<div id="ctx"><div id="ctx-delete">删除此记录</div></div>
<script src="data.js"></script>
<script>
const ROOT = "__ROOT__";
let D = window.DASHBOARD_DATA || { books: [], total: 0, generated_at: "" };
const shown = {};
const deletedNow = new Set();
const esc = s => s.replace(/[&<>"]/g,
  c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

function openHref(r) {
  return 'dashboardhelper://open?root=' +
    encodeURIComponent(r.project_root || ROOT) +
    '&file=' + encodeURIComponent(r.abs);
}

function render() {
  const q = document.getElementById('q').value.trim().toLowerCase();
  document.getElementById('summary').textContent =
    D.books.length + ' 类 · ' + D.total + ' 个文件 · 更新 ' + D.generated_at;
  const main = document.getElementById('main');
  main.innerHTML = '';
  for (const book of D.books) {
    const recs = book.recent.filter(r => !deletedNow.has(r.path) &&
      (!q || book.name.toLowerCase().includes(q) ||
       r.title.toLowerCase().includes(q) ||
       r.path.toLowerCase().includes(q)));
    if (q && !recs.length) continue;
    const limit = q ? recs.length : (shown[book.name] || 5);
    const div = document.createElement('section');
    div.className = 'book';
    let html = '<h2>' + esc(book.name) + '</h2>' +
      '<span class="tag">' + book.count + ' 个文件</span><ol>';
    for (const r of recs.slice(0, limit)) {
      html += '<li data-path="' + esc(r.path) + '"><a href="' +
        openHref(r) + '">' + esc(r.title) + '</a>' +
        '<span class="date">' + esc(r.date) + '</span></li>';
    }
    html += '</ol>';
    if (recs.length > limit) {
      html += '<button data-more="' + esc(book.name) + '">显示更多（还有 ' +
        (recs.length - limit) + ' 条）</button>';
    }
    div.innerHTML = html;
    main.appendChild(div);
  }
  main.querySelectorAll('[data-more]').forEach(btn => {
    btn.onclick = () => {
      shown[btn.dataset.more] = (shown[btn.dataset.more] || 5) + 5;
      render();
    };
  });
  main.querySelectorAll('li').forEach(li => {
    li.oncontextmenu = e => {
      e.preventDefault();
      const ctx = document.getElementById('ctx');
      ctx.style.display = 'block';
      ctx.style.left = e.clientX + 'px';
      ctx.style.top = e.clientY + 'px';
      document.getElementById('ctx-delete').onclick = () => {
        deletedNow.add(li.dataset.path);
        ctx.style.display = 'none';
        location.href = 'dashboardhelper://delete?dir=' +
          encodeURIComponent(ROOT) + '&path=' +
          encodeURIComponent(li.dataset.path);
        render();
      };
    };
  });
}
document.addEventListener('click', () =>
  document.getElementById('ctx').style.display = 'none');
document.getElementById('q').addEventListener('input', render);
render();

// data.js 变了自动重渲染（保留搜索词）
setInterval(() => {
  const s = document.createElement('script');
  s.src = 'data.js?t=' + Date.now();
  s.onload = () => {
    const nd = window.DASHBOARD_DATA;
    if (nd && nd.generated_at !== D.generated_at) { D = nd; render(); }
    s.remove();
  };
  s.onerror = () => s.remove();
  document.body.appendChild(s);
}, 3000);
</script>
</body>
</html>
'''

HELPER_PATCH = '''
  dashboardhelper://delete*)
    dir="$(param dir)"
    relpath="$(param path)"
    /usr/bin/python3 "$dir/scripts/dash_delete_record.py" "$relpath" >/dev/null 2>&1
    ;;
'''


def ensure_helper():
    """给 DashboardHelper 加通用 dir 扫描/删记录支持。"""
    helper = Path.home() / "Applications/helper.sh"
    if not helper.exists():
        print("提醒: ~/Applications/helper.sh 不存在，"
              "打开文件/重新扫描需要 DashboardHelper.app")
        return
    text = helper.read_text("utf-8")
    if "dashboardhelper://delete" in text:
        return
    # scan 分支: kind 为空时用 dir
    text = text.replace(
        '      *) exit 0 ;;',
        '      *) dir="$(param dir)"; '
        '[ -n "$dir" ] && script="$dir/scripts/scan_dashboard.py" '
        '|| exit 0 ;;')
    text = text.replace("  *)\n    kind=", HELPER_PATCH + "  *)\n    kind=")
    helper.with_name("helper.sh.bak").write_text(
        helper.read_text("utf-8"), "utf-8")
    helper.write_text(text, "utf-8")
    print("已给 helper.sh 加通用 dir 支持（旧版备份 helper.sh.bak）")
    installer = Path.home() / "Applications/install_helper.sh"
    if installer.exists() and sys.platform == "darwin":
        r = subprocess.run(["zsh", str(installer)],
                           capture_output=True, text=True)
        print("已重装 DashboardHelper.app" if r.returncode == 0
              else "重装 app 失败，手动跑: zsh ~/Applications/install_helper.sh")


def write(path: Path, content: str, force: bool):
    if path.exists() and path.read_text("utf-8", "ignore") != content:
        if not force:
            print(f"已存在，跳过（--force 覆盖）: {path}")
            return False
        path.with_name(path.name + ".bak").write_bytes(path.read_bytes())
        print(f"备份旧文件 -> {path}.bak")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, "utf-8")
    if path.suffix in (".py", ".sh"):
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP
                   | stat.S_IXOTH)
    print(f"已写 {path}")
    return True


def main():
    ap = argparse.ArgumentParser(
        description="给目标目录建 dashboard（教材/cpp 项目/普通目录自动识别）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="例：python3 dash_create.py ~/Learning/0_textbooks\n"
               "    python3 dash_create.py ~/Learning/1_exercises/0_cpp")
    ap.add_argument("targetfolder", help="目标目录")
    ap.add_argument("--title", default="", help="dashboard 标题（默认按目录名）")
    ap.add_argument("--force", action="store_true",
                    help="已有 dashboard 时覆盖（旧文件备份 .bak，data.js 保留）")
    args = ap.parse_args()

    root = Path(args.targetfolder).expanduser().resolve()
    if not root.is_dir():
        print(f"目标目录不存在: {root}")
        return 1
    kind = detect_type(root)
    title = args.title or {
        "textbook": f"{root.name} 教材仪表盘",
        "cpp": f"{root.name} C++ 仪表盘",
        "generic": f"{root.name} 仪表盘",
    }[kind]
    exts = {".md"} if kind == "textbook" else \
        {".cpp", ".h", ".hpp"} if kind == "cpp" else set(GENERIC_EXTS)
    print(f"目标目录: {root}")
    print(f"识别类型: {kind}   标题: {title}")

    dash = root / "dashboard"
    if (dash / "dash_dashboard.html").exists() and not args.force:
        print(f"已有 dashboard: {dash}/dash_dashboard.html")
        print("要重建加 --force（旧文件备份 .bak，data.js 记录保留）")
        return 1

    config = {"root": str(root), "title": title, "type": kind,
              "extensions": sorted(exts)}
    # 总仪表盘相对链接
    meta = Path.home() / "Learning/dashboard/dash_dashboard.html"
    meta_link = os.path.relpath(meta, dash) if meta.exists() \
        else str(meta)
    from urllib.parse import quote
    html = (HTML_TEMPLATE.replace("__TITLE__", title)
            .replace("__META_LINK__", meta_link)
            .replace("__ROOT_ENCODED__", quote(str(root), safe=""))
            .replace("__ROOT__", str(root)))

    write(dash / "config.json",
          json.dumps(config, ensure_ascii=False, indent=2) + "\n", True)
    write(dash / "dash_dashboard.html", html, args.force)
    write(root / "scripts/dashboard_common.py", COMMON_PY, args.force)
    write(root / "scripts/scan_dashboard.py", SCAN_PY, args.force)
    write(root / "scripts/dash_update_record.py", UPDATE_PY, args.force)
    write(root / "scripts/dash_delete_record.py", DELETE_PY, args.force)

    ensure_helper()

    r = subprocess.run(
        [sys.executable, str(root / "scripts/scan_dashboard.py")],
        capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())

    meta_scan = Path.home() / "Learning/dashboard/dash_scan_all.py"
    if meta_scan.exists():
        subprocess.run([sys.executable, str(meta_scan)],
                       capture_output=True, text=True)
        print("总仪表盘已重新收集")

    print(f"完成。打开: {dash}/dash_dashboard.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
