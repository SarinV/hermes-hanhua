---
name: himalaya
description: 通过IMAP/SMTP管理电子邮件的CLI工具。使用himalaya在终端中列出、阅读、撰写、回复、转发、搜索和组织电子邮件。支持多账户和MML（MIME元语言）消息撰写。
version: 1.0.0
author: community
license: MIT
metadata:
  hermes:
    tags: [Email, IMAP, SMTP, CLI, Communication]
    homepage: https://github.com/pimalaya/himalaya
prerequisites:
  commands: [himalaya]
---

# Himalaya 电子邮件CLI

Himalaya是一个CLI电子邮件客户端，让你可以使用IMAP、SMTP、Notmuch或Sendmail后端从终端管理电子邮件。

## 参考文档

- `references/configuration.md`（配置文件设置 + IMAP/SMTP认证）
- `references/message-composition.md`（用于撰写电子邮件的MML语法）

## 先决条件

1. 已安装Himalaya CLI（运行`himalaya --version`验证）
2. 配置文件位于`~/.config/himalaya/config.toml`
3. 已配置IMAP/SMTP凭据（密码安全存储）

### 安装

```bash
# 预编译二进制文件（Linux/macOS — 推荐）
curl -sSL https://raw.githubusercontent.com/pimalaya/himalaya/master/install.sh | PREFIX=~/.local sh

# macOS通过Homebrew安装
brew install himalaya

# 或通过cargo安装（任何支持Rust的平台）
cargo install himalaya --locked
```

## 配置设置

运行交互式向导设置账户：

```bash
himalaya account configure
```

或手动创建`~/.config/himalaya/config.toml`：

```toml
[accounts.personal]
email = "you@example.com"
display-name = "Your Name"
default = true

backend.type = "imap"
backend.host = "imap.example.com"
backend.port = 993
backend.encryption.type = "tls"
backend.login = "you@example.com"
backend.auth.type = "password"
backend.auth.cmd = "pass show email/imap"  # 或使用密钥环

message.send.backend.type = "smtp"
message.send.backend.host = "smtp.example.com"
message.send.backend.port = 587
message.send.backend.encryption.type = "start-tls"
message.send.backend.login = "you@example.com"
message.send.backend.auth.type = "password"
message.send.backend.auth.cmd = "pass show email/smtp"
```

## Hermes集成注意事项

- **阅读、列出、搜索、移动、删除** 都可通过终端工具直接工作
- **撰写/回复/转发** — 推荐使用管道输入（`cat << EOF | himalaya template send`）以获得可靠性。交互式`$EDITOR`模式可与`pty=true` + 后台 + process工具配合使用，但需要了解编辑器及其命令
- 使用`--output json`获取结构化输出，便于程序解析
- `himalaya account configure`向导需要交互式输入 — 使用PTY模式：`terminal(command="himalaya account configure", pty=true)`

## 常见操作

### 列出文件夹

```bash
himalaya folder list
```

### 列出电子邮件

列出INBOX中的电子邮件（默认）：

```bash
himalaya envelope list
```

列出特定文件夹中的电子邮件：

```bash
himalaya envelope list --folder "Sent"
```

带分页列出：

```bash
himalaya envelope list --page 1 --page-size 20
```

### 搜索电子邮件

```bash
himalaya envelope list from john@example.com subject meeting
```

### 阅读电子邮件

按ID阅读电子邮件（显示纯文本）：

```bash
himalaya message read 42
```

导出原始MIME：

```bash
himalaya message export 42 --full
```

### 回复电子邮件

要从Hermes非交互式回复，请阅读原始消息，撰写回复，并通过管道发送：

```bash
# 获取回复模板，编辑并发送
himalaya template reply 42 | sed 's/^$/\nYour reply text here\n/' | himalaya template send
```

或手动构建回复：

```bash
cat << 'EOF' | himalaya template send
From: you@example.com
To: sender@example.com
Subject: Re: Original Subject
In-Reply-To: <original-message-id>

Your reply here.
EOF
```

回复所有人（交互式 — 需要$EDITOR，建议使用上述模板方法）：

```bash
himalaya message reply 42 --all
```

### 转发电子邮件

```bash
# 获取转发模板并通过管道发送修改后的内容
himalaya template forward 42 | sed 's/^To:.*/To: newrecipient@example.com/' | himalaya template send
```

### 撰写新电子邮件

**非交互式（从Hermes使用此方法）** — 通过stdin管道发送消息：

```bash
cat << 'EOF' | himalaya template send
From: you@example.com
To: recipient@example.com
Subject: Test Message

Hello from Himalaya!
EOF
```

或使用头部标志：

```bash
himalaya message write -H "To:recipient@example.com" -H "Subject:Test" "Message body here"
```

注意：没有管道输入的`himalaya message write`会打开`$EDITOR`。这可以与`pty=true` + 后台模式配合使用，但管道方法更简单可靠。

### 移动/复制电子邮件

移动到文件夹：

```bash
himalaya message move 42 "Archive"
```

复制到文件夹：

```bash
himalaya message copy 42 "Important"
```

### 删除电子邮件

```bash
himalaya message delete 42
```

### 管理标志

添加标志：

```bash
himalaya flag add 42 --flag seen
```

移除标志：

```bash
himalaya flag remove 42 --flag seen
```

## 多账户

列出账户：

```bash
himalaya account list
```

使用特定账户：

```bash
himalaya --account work envelope list
```

## 附件

从消息中保存附件：

```bash
himalaya attachment download 42
```

保存到特定目录：

```bash
himalaya attachment download 42 --dir ~/Downloads
```

## 输出格式

大多数命令支持`--output`用于结构化输出：

```bash
himalaya envelope list --output json
himalaya envelope list --output plain
```

## 调试

启用调试日志：

```bash
RUST_LOG=debug himalaya envelope list
```

完整跟踪和回溯：

```bash
RUST_LOG=trace RUST_BACKTRACE=1 himalaya envelope list
```

## 提示

- 使用`himalaya --help`或`himalaya <command> --help`获取详细用法。
- 消息ID相对于当前文件夹；更改文件夹后重新列出。
- 要撰写带有附件的富文本电子邮件，请使用MML语法（参见`references/message-composition.md`）。
- 使用`pass`、系统密钥环或输出密码的命令安全存储密码。
