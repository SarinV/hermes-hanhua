---
name: apple-reminders
description: 通过 remindctl CLI 管理苹果提醒事项（列表、添加、完成、删除）。
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [Reminders, tasks, todo, macOS, Apple]
prerequisites:
  commands: [remindctl]
---

# 苹果提醒事项

使用 `remindctl` 直接从终端管理苹果提醒事项。任务通过 iCloud 在所有苹果设备间同步。

## 先决条件

- **macOS** 系统并安装 Reminders.app
- 安装：`brew install steipete/tap/remindctl`
- 提示时授予提醒事项权限
- 检查：`remindctl status` / 请求授权：`remindctl authorize`

## 何时使用

- 用户提到"提醒"或"提醒事项应用"
- 创建带有截止日期并同步到 iOS 的个人待办事项
- 管理苹果提醒事项列表
- 用户希望任务出现在他们的 iPhone/iPad 上

## 何时不使用

- 安排代理提醒 → 使用 cronjob 工具代替
- 日历事件 → 使用苹果日历或 Google 日历
- 项目任务管理 → 使用 GitHub Issues、Notion 等
- 如果用户说"提醒我"但意思是代理提醒 → 先澄清

## 快速参考

### 查看提醒

```bash
remindctl                    # 今天的提醒
remindctl today              # 今天
remindctl tomorrow           # 明天
remindctl week               # 本周
remindctl overdue            # 过期
remindctl all                # 全部
remindctl 2026-01-04         # 特定日期
```

### 管理列表

```bash
remindctl list               # 列出所有列表
remindctl list Work          # 显示特定列表
remindctl list Projects --create    # 创建列表
remindctl list Work --delete        # 删除列表
```

### 创建提醒

```bash
remindctl add "Buy milk"
remindctl add --title "Call mom" --list Personal --due tomorrow
remindctl add --title "Meeting prep" --due "2026-02-15 09:00"
```

### 完成 / 删除

```bash
remindctl complete 1 2 3          # 按 ID 完成
remindctl delete 4A83 --force     # 按 ID 删除
```

### 输出格式

```bash
remindctl today --json       # JSON 格式用于脚本处理
remindctl today --plain      # TSV 格式
remindctl today --quiet      # 仅计数
```

## 日期格式

`--due` 和日期过滤器接受的格式：
- `today`, `tomorrow`, `yesterday`
- `YYYY-MM-DD`
- `YYYY-MM-DD HH:mm`
- ISO 8601 (`2026-01-04T12:34:56Z`)

## 规则

1. 当用户说"提醒我"时，澄清：苹果提醒事项（同步到手机）vs 代理 cronjob 提醒
2. 创建前始终确认提醒内容和截止日期
3. 使用 `--json` 进行程序化解析
