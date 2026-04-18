---
name: codebase-inspection
description: 使用 pygount 检查和分析代码库，进行代码行数统计、语言分类和代码与注释比例分析。当用户询问代码行数、仓库大小、语言构成或代码库统计信息时使用。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [LOC, 代码分析, pygount, 代码库, 指标, 仓库]
    related_skills: [github-repo-management]
prerequisites:
  commands: [pygount]
---

# 使用 pygount 进行代码库检查

使用 `pygount` 分析仓库的代码行数、语言分类、文件数量和代码与注释比例。

## 何时使用

- 用户询问 LOC（代码行数）统计
- 用户需要仓库的语言分类报告
- 用户询问代码库大小或构成
- 用户需要代码与注释比例
- 一般的"这个仓库有多大"问题

## 先决条件

```bash
pip install --break-system-packages pygount 2>/dev/null || pip install pygount
```

## 1. 基本摘要（最常用）

获取完整的语言分类报告，包括文件数量、代码行数和注释行数：

```bash
cd /path/to/repo
pygount --format=summary \
  --folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,.eggs,*.egg-info" \
  .
```

**重要提示：** 始终使用 `--folders-to-skip` 排除依赖/构建目录，否则 pygount 会遍历这些目录，耗时很长甚至卡住。

## 2. 常用文件夹排除

根据项目类型调整：

```bash
# Python 项目
--folders-to-skip=".git,venv,.venv,__pycache__,.cache,dist,build,.tox,.eggs,.mypy_cache"

# JavaScript/TypeScript 项目
--folders-to-skip=".git,node_modules,dist,build,.next,.cache,.turbo,coverage"

# 通用排除
--folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,vendor,third_party"
```

## 3. 按特定语言过滤

```bash
# 只统计 Python 文件
pygount --suffix=py --format=summary .

# 只统计 Python 和 YAML
pygount --suffix=py,yaml,yml --format=summary .
```

## 4. 详细的逐文件输出

```bash
# 默认格式显示每个文件的详细统计
pygount --folders-to-skip=".git,node_modules,venv" .

# 按代码行数排序（通过 sort 管道）
pygount --folders-to-skip=".git,node_modules,venv" . | sort -t$'\t' -k1 -nr | head -20
```

## 5. 输出格式

```bash
# 摘要表格（默认推荐）
pygount --format=summary .

# JSON 输出，用于编程处理
pygount --format=json .

# 管道友好格式：语言、文件数、代码、文档、空行、字符串
pygount --format=summary . 2>/dev/null
```

## 6. 结果解读

摘要表格列说明：
- **Language** — 检测到的编程语言
- **Files** — 该语言的文件数量
- **Code** — 实际代码行数（可执行/声明性代码）
- **Comment** — 注释或文档行数
- **%** — 占总量的百分比

特殊伪语言：
- `__empty__` — 空文件
- `__binary__` — 二进制文件（图片、编译文件等）
- `__generated__` — 自动生成的文件（启发式检测）
- `__duplicate__` — 内容相同的文件
- `__unknown__` — 无法识别的文件类型

## 注意事项

1. **始终排除 .git、node_modules、venv** — 不使用 `--folders-to-skip` 时，pygount 会遍历所有内容，对于大型依赖树可能需要几分钟甚至卡住。
2. **Markdown 文件显示 0 代码行** — pygount 将所有 Markdown 内容分类为注释，而不是代码。这是预期行为。
3. **JSON 文件显示较低的代码计数** — pygount 可能保守地统计 JSON 行数。如需准确的 JSON 行数统计，请直接使用 `wc -l`。
4. **大型单体仓库** — 对于非常大的仓库，考虑使用 `--suffix` 来针对特定语言进行扫描，而不是扫描所有内容。