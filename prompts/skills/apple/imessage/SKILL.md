---
name: imessage
description: 通过 macOS 上的 imsg CLI 发送和接收 iMessage/SMS 消息。
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [iMessage, SMS, messaging, macOS, Apple]
prerequisites:
  commands: [imsg]
---

# iMessage

使用 `imsg` 通过 macOS Messages.app 读取和发送 iMessage/SMS 消息。

## 前提条件

- **macOS** 系统且 Messages.app 已登录
- 安装：`brew install steipete/tap/imsg`
- 授予终端完全磁盘访问权限（系统设置 → 隐私与安全性 → 完全磁盘访问）
- 当提示时授予 Messages.app 自动化权限

## 使用场景

- 用户要求发送 iMessage 或短信
- 读取 iMessage 对话历史记录
- 查看最近的 Messages.app 聊天
- 发送消息到电话号码或 Apple ID

## 不适用场景

- Telegram/Discord/Slack/WhatsApp 消息 → 使用相应的网关通道
- 群聊管理（添加/移除成员）→ 不支持
- 批量/群发消息 → 始终先与用户确认

## 快速参考

### 列出聊天

```bash
imsg chats --limit 10 --json
```

### 查看历史记录

```bash
# 通过聊天ID
imsg history --chat-id 1 --limit 20 --json

# 包含附件信息
imsg history --chat-id 1 --limit 20 --attachments --json
```

### 发送消息

```bash
# 仅文本
imsg send --to "+14155551212" --text "Hello!"

# 带附件
imsg send --to "+14155551212" --text "Check this out" --file /path/to/image.jpg

# 强制使用 iMessage 或 SMS
imsg send --to "+14155551212" --text "Hi" --service imessage
imsg send --to "+14155551212" --text "Hi" --service sms
```

### 监控新消息

```bash
imsg watch --chat-id 1 --attachments
```

## 服务选项

- `--service imessage` — 强制使用 iMessage（要求接收方有 iMessage）
- `--service sms` — 强制使用 SMS（绿色气泡）
- `--service auto` — 让 Messages.app 决定（默认）

## 规则

1. **发送前始终确认接收方和消息内容**
2. **未经用户明确批准，绝不向未知号码发送消息**
3. **附加文件前验证文件路径是否存在**
4. **不要滥发消息** — 限制发送频率

## 示例工作流程

用户："给妈妈发短信说我可能会迟到"

```bash
# 1. 查找妈妈的聊天
imsg chats --limit 20 --json | jq '.[] | select(.displayName | contains("Mom"))'

# 2. 与用户确认："在 +1555123456 找到妈妈。通过 iMessage 发送'我可能会迟到'吗？"

# 3. 确认后发送
imsg send --to "+1555123456" --text "我可能会迟到"
```
