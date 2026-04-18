---
name: nano-pdf
description: 使用自然语言指令编辑PDF文件。通过nano-pdf CLI修改文本、修复拼写错误、更新标题，并在特定页面进行内容更改，无需手动编辑。
version: 1.0.0
author: community
license: MIT
metadata:
  hermes:
    tags: [PDF, 文档, 编辑, NLP, 生产力]
    homepage: https://pypi.org/project/nano-pdf/
---

# nano-pdf

使用自然语言指令编辑PDF文件。指定页面并描述需要更改的内容。

## 先决条件

```bash
# 使用uv安装（推荐 — Hermes中已可用）
uv pip install nano-pdf

# 或使用pip安装
pip install nano-pdf
```

## 使用方法

```bash
nano-pdf edit <file.pdf> <page_number> "<instruction>"
```

## 示例

```bash
# 更改第1页的标题
nano-pdf edit deck.pdf 1 "将标题改为'Q3 Results'并修复副标题中的拼写错误"

# 更新特定页面的日期
nano-pdf edit report.pdf 3 "将日期从January更新为February 2026"

# 修复内容
nano-pdf edit contract.pdf 2 "将客户名称从'Acme Corp'改为'Acme Industries'"
```

## 注意事项

- 页面编号可能是0起始或1起始，具体取决于版本 — 如果编辑了错误的页面，请尝试±1重新操作
- 编辑后务必验证输出PDF（使用`read_file`检查文件大小，或直接打开查看）
- 该工具底层使用LLM — 需要API密钥（查看`nano-pdf --help`获取配置信息）
- 适用于文本更改；复杂的布局修改可能需要其他方法
