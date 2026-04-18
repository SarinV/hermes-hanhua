---
name: ocr-and-documents
description: 从PDF和扫描文档中提取文本。对于远程URL使用web_extract，对于本地文本型PDF使用pymupdf，对于OCR/扫描文档使用marker-pdf。对于DOCX使用python-docx，对于PPTX请参阅powerpoint技能。
version: 2.3.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [PDF, Documents, Research, Arxiv, Text-Extraction, OCR]
    related_skills: [powerpoint]
---

# PDF与文档提取

对于DOCX：使用`python-docx`（解析实际文档结构，远优于OCR）。
对于PPTX：请参阅`powerpoint`技能（使用`python-pptx`，支持完整的幻灯片/备注）。
本技能涵盖**PDF和扫描文档**。

## 步骤1：是否有远程URL？

如果文档有URL，**始终首先尝试`web_extract`**：

```
web_extract(urls=["https://arxiv.org/pdf/2402.03300"])
web_extract(urls=["https://example.com/report.pdf"])
```

这通过Firecrawl处理PDF到markdown的转换，无需本地依赖。

仅在以下情况下使用本地提取：文件是本地文件、web_extract失败，或者需要批量处理。

## 步骤2：选择本地提取器

| 功能 | pymupdf (~25MB) | marker-pdf (~3-5GB) |
|---------|-----------------|---------------------|
| **文本型PDF** | ✅ | ✅ |
| **扫描PDF (OCR)** | ❌ | ✅ (90+种语言) |
| **表格** | ✅ (基础) | ✅ (高精度) |
| **公式 / LaTeX** | ❌ | ✅ |
| **代码块** | ❌ | ✅ |
| **表单** | ❌ | ✅ |
| **页眉/页脚移除** | ❌ | ✅ |
| **阅读顺序检测** | ❌ | ✅ |
| **图像提取** | ✅ (嵌入) | ✅ (带上下文) |
| **图像 → 文本 (OCR)** | ❌ | ✅ |
| **EPUB** | ✅ | ✅ |
| **Markdown输出** | ✅ (通过pymupdf4llm) | ✅ (原生，更高质量) |
| **安装大小** | ~25MB | ~3-5GB (PyTorch + 模型) |
| **速度** | 即时 | ~1-14秒/页 (CPU), ~0.2秒/页 (GPU) |

**决策**：除非需要OCR、公式、表单或复杂布局分析，否则使用pymupdf。

如果用户需要marker功能但系统缺少约5GB可用磁盘空间：
> "此文档需要OCR/高级提取(marker-pdf)，这需要约5GB用于PyTorch和模型。您的系统有[X]GB可用空间。选项：释放空间、提供URL以便我可以使用web_extract，或者我可以尝试pymupdf，它适用于文本型PDF但不适用于扫描文档或公式。"

---

## pymupdf (轻量级)

```bash
pip install pymupdf pymupdf4llm
```

**通过辅助脚本**：
```bash
python scripts/extract_pymupdf.py document.pdf              # 纯文本
python scripts/extract_pymupdf.py document.pdf --markdown    # Markdown
python scripts/extract_pymupdf.py document.pdf --tables      # 表格
python scripts/extract_pymupdf.py document.pdf --images out/ # 提取图像
python scripts/extract_pymupdf.py document.pdf --metadata    # 标题、作者、页数
python scripts/extract_pymupdf.py document.pdf --pages 0-4   # 特定页面
```

**内联使用**：
```bash
python3 -c "
import pymupdf
doc = pymupdf.open('document.pdf')
for page in doc:
    print(page.get_text())
"
```

---

## marker-pdf (高质量OCR)

```bash
# 首先检查磁盘空间
python scripts/extract_marker.py --check

pip install marker-pdf
```

**通过辅助脚本**：
```bash
python scripts/extract_marker.py document.pdf                # Markdown
python scripts/extract_marker.py document.pdf --json         # 带元数据的JSON
python scripts/extract_marker.py document.pdf --output_dir out/  # 保存图像
python scripts/extract_marker.py scanned.pdf                 # 扫描PDF (OCR)
python scripts/extract_marker.py document.pdf --use_llm      # LLM增强精度
```

**CLI** (随marker-pdf安装)：
```bash
marker_single document.pdf --output_dir ./output
marker /path/to/folder --workers 4    # 批量处理
```

---

## Arxiv论文

```
# 仅摘要 (快速)
web_extract(urls=["https://arxiv.org/abs/2402.03300"])

# 完整论文
web_extract(urls=["https://arxiv.org/pdf/2402.03300"])

# 搜索
web_search(query="arxiv GRPO reinforcement learning 2026")
```

## 分割、合并与搜索

pymupdf原生支持这些功能——使用`execute_code`或内联Python：

```python
# 分割：提取第1-5页到新PDF
import pymupdf
doc = pymupdf.open("report.pdf")
new = pymupdf.open()
for i in range(5):
    new.insert_pdf(doc, from_page=i, to_page=i)
new.save("pages_1-5.pdf")
```

```python
# 合并多个PDF
import pymupdf
result = pymupdf.open()
for path in ["a.pdf", "b.pdf", "c.pdf"]:
    result.insert_pdf(pymupdf.open(path))
result.save("merged.pdf")
```

```python
# 在所有页面中搜索文本
import pymupdf
doc = pymupdf.open("report.pdf")
for i, page in enumerate(doc):
    results = page.search_for("revenue")
    if results:
        print(f"Page {i+1}: {len(results)} match(es)")
        print(page.get_text("text"))
```

无需额外依赖——pymupdf在一个包中涵盖了分割、合并、搜索和文本提取。

---

## 注意事项

- `web_extract`始终是URL的首选
- pymupdf是安全的默认选择——即时、无需模型、随处可用
- marker-pdf用于OCR、扫描文档、公式、复杂布局——仅在需要时安装
- 两个辅助脚本都接受`--help`查看完整用法
- marker-pdf首次使用时下载约2.5GB模型到`~/.cache/huggingface/`
- 对于Word文档：`pip install python-docx`（优于OCR——解析实际结构）
- 对于PowerPoint：请参阅`powerpoint`技能（使用python-pptx）
