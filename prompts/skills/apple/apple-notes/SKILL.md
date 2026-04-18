---
name: apple-notes
description: 通过 macOS 上的 memo CLI 管理苹果备忘录（创建、查看、搜索、编辑）。
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [Notes, Apple, macOS, note-taking]
    related_skills: [obsidian]
prerequisites:
  commands: [memo]
---

# 苹果备忘录

使用 `memo` 直接从终端管理苹果备忘录。笔记通过 iCloud 在所有 Apple 设备间同步。

## 前提条件

- **macOS** 系统并安装 Notes.app
- 安装：`brew tap antoniorodr/memo && brew install antoniorodr/memo/memo`
- 提示时授予 Notes.app 自动化访问权限（系统设置 → 隐私 → 自动化）

## 何时使用

- 用户要求创建、查看或搜索苹果备忘录
- 将信息保存到 Notes.app 以实现跨设备访问
- 将笔记整理到文件夹中
- 将笔记导出为 Markdown/HTML 格式

## 何时不使用

- Obsidian 仓库管理 → 使用 `obsidian` 技能
- Bear Notes → 独立应用（此处不支持）
- 仅限代理的快速笔记 → 使用 `memory` 工具代替

## 快速参考

### 查看笔记

```bash
memo notes                        # 列出所有笔记
memo notes -f "Folder Name"       # 按文件夹筛选
memo notes -s "query"             # 搜索笔记（模糊匹配）
```

### 创建笔记

```bash
memo notes -a                     # 交互式编辑器
memo notes -a "Note Title"        # 快速添加带标题的笔记
```

### 编辑笔记

```bash
memo notes -e                     # 交互式选择要编辑的笔记
```

### 删除笔记

```bash
memo notes -d                     # 交互式选择要删除的笔记
```

### 移动笔记

```bash
memo notes -m                     # 将笔记移动到文件夹（交互式）
```

### 导出笔记

```bash
memo notes -ex                    # 导出为 HTML/Markdown 格式
```

## 限制

- 无法编辑包含图片或附件的笔记
- 交互式提示需要终端访问（如果需要，请使用 pty=true）
- 仅限 macOS — 需要 Apple Notes.app

## 规则

1. 当用户需要跨设备同步（iPhone/iPad/Mac）时，优先使用苹果备忘录
2. 对于不需要同步的代理内部笔记，使用 `memory` 工具
3. 对于原生 Markdown 知识管理，使用 `obsidian` 技能
