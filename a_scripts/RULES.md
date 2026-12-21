正则表达式行尾锚点必须用 $，严禁写成 \$（否则匹配的是字面量 $ 字符）。
命令行或 python3 -c 拼接 f-string 时，避免在表达式内部写 \"。
修改 tb_split_chapter.py 后，顺手核对 re.match 行尾是否带 \$。

# 教材脚本速查

## 脚本职责

- `tb_write_book.py`：完整建书流程，调用大纲生成、命名整理和链接重建。
- `tb_create_folders.py`：从 JSON 大纲创建目录、章节骨架和大纲。
- `tb_add_chapter.py`：在当前目录新增一节，自动选择空闲编号。
- `tb_insert_chapter.py`：在指定编号插入一节，将后续同级章节及子树后移。
- `tb_split_chapter.py`：按 Markdown 标题拆分章节索引或章节文件。
- `tb_move_chapters.py` / `tb_delete_chapter.py`：移动或删除章节，支持编号范围。
- `tb_check_folders.py`：统一节号、目录名、Markdown 标题和索引名；整理叶子目录。
- `tb_check_links.py`：检查并重建章节链接、目录导航和索引内容。
- `tb_convert_to_table.py`：将连续的制表符分隔行转换为 Markdown 表格。
- `tb_collect_index.py` / `tb_restore_index.py`：收集教材文件，以及按目录匹配恢复索引文件。
- `tb_rename_index.py`：迁移旧版目录/索引文件名。
- `tb_change_folder_to_file.py`：把只有介绍索引的叶子目录转换成 Markdown 文件。
- `util_book_paths.py` / `util_chapter_numbers.py` / `util_index_paths.py` / `util_markdown_titles.py`：公共查找、节号、索引和标题逻辑，通常由其他脚本调用。
- `util_add_execute.py`：为 scripts 目录下的 Python 脚本添加可执行权限。

## 常用工作流

从大纲生成一本新书：

```sh
python3 scripts/tb_write_book.py 大纲.json --output-dir textbooks
```

单独新增、插入、拆分或整理章节：先用相应命令的 `--help` 查看参数；支持 `--dry-run` 的命令应先预览，再执行写入操作。

## 文件影响范围

- `tb_write_book.py`、`tb_create_folders.py`、`tb_check_folders.py` 和 `tb_check_links.py` 会创建或修改多个文件。
- `tb_insert_chapter.py` 会重命名一组同级章节；`tb_move_chapters.py` 会移动章节；`tb_delete_chapter.py` 会永久删除目标。
- `tb_split_chapter.py` 会创建章节文件并更新索引，原始输入通常会复制到 `.removed/` 归档。
- `tb_restore_index.py` 与 `tb_collect_index.py` 会复制文件；整理脚本可能迁移旧索引文件名。
- `--dry-run` 必须保证不写盘。若修复索引名是查找的前置条件，应提供只读路径解析，不要在查询函数里隐式修复。
- 批量写入应先计算所有目标路径、检查重复和已存在目标，再开始修改；多步重命名或移动在失败时应尽量回滚，并报告无法回滚的路径。
- 查询函数只负责发现和返回结果；命名规范化等修复操作由显式的修复阶段调用。

## 维护约定

- 节号解析、格式化和同级范围校验集中在 `util_chapter_numbers.py`，避免各脚本的规则分叉。
- 新增脚本时，在本节登记职责、常见调用和写盘影响。
- 修改涉及批量文件操作的脚本时，说明冲突处理、dry-run 行为和失败恢复方式。
