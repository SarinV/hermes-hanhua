---
name: xitter
description: 通过 x-cli 终端客户端使用官方 X API 凭证与 X/Twitter 交互。用于发布推文、阅读时间线、搜索推文、点赞、转推、书签、提及和用户查找。
version: 1.0.0
author: Siddharth Balyan + Hermes Agent
license: MIT
platforms: [linux, macos]
prerequisites:
  commands: [uv]
  env_vars: [X_API_KEY, X_API_SECRET, X_BEARER_TOKEN, X_ACCESS_TOKEN, X_ACCESS_TOKEN_SECRET]
metadata:
  hermes:
    tags: [twitter, x, social-media, x-cli]
    homepage: https://github.com/Infatoshi/x-cli
---

# Xitter — 通过 x-cli 使用 X/Twitter

使用 `x-cli` 从终端进行官方的 X/Twitter API 交互。

此技能适用于：
- 发布推文、回复和引用推文
- 搜索推文和阅读时间线
- 查找用户、关注者和正在关注的人
- 点赞和转推
- 检查提及和书签

此技能有意不在 Hermes 中提供单独的 CLI 实现。请安装并使用上游的 `x-cli`。

## 重要成本/访问说明

对于大多数实际使用场景，X API 访问并非真正免费。预计需要付费或预付费的 X 开发者访问权限。如果命令因权限或配额错误而失败，请首先检查您的 X 开发者计划。

## 安装

使用 `uv` 安装上游 `x-cli`：

```bash
uv tool install git+https://github.com/Infatoshi/x-cli.git
```

稍后升级：

```bash
uv tool upgrade x-cli
```

验证：

```bash
x-cli --help
```

## 凭证

您需要从 X 开发者门户获取以下五个值：
- `X_API_KEY`
- `X_API_SECRET`
- `X_BEARER_TOKEN`
- `X_ACCESS_TOKEN`
- `X_ACCESS_TOKEN_SECRET`

从以下位置获取：
- https://developer.x.com/en/portal/dashboard

### 为什么 X 需要 5 个密钥？

不幸的是，官方的 X API 将身份验证分为应用级和用户级凭证：

- `X_API_KEY` + `X_API_SECRET` 标识您的应用
- `X_BEARER_TOKEN` 用于应用级读取访问
- `X_ACCESS_TOKEN` + `X_ACCESS_TOKEN_SECRET` 让 CLI 作为您的用户账户执行写入和身份验证操作

是的 — 对于一个集成来说，这确实是很多密钥，但这是稳定的官方 API 路径，仍然比 cookie/会话抓取更可取。

门户中的设置要求：
1. 创建或打开您的应用
2. 在用户身份验证设置中，将权限设置为 `Read and write`
3. 启用写入权限后生成或重新生成访问令牌 + 访问令牌密钥
4. 仔细保存所有五个值 — 缺少其中任何一个通常会产生令人困惑的身份验证或权限错误

注意：上游 `x-cli` 期望存在完整的凭证集，因此即使您主要关心只读命令，配置所有五个也是最简单的。

## 成本/摩擦现实检查

如果此设置感觉比应有的更繁琐，那是因为确实如此。X 的官方开发者流程具有高摩擦性且通常需要付费。此技能选择官方 API 路径，因为它比浏览器 cookie/会话方法更稳定和可维护。

如果用户想要最不脆弱的长期设置，请使用此技能。如果他们想要零设置或非官方路径，那是不同的权衡，不是此技能的目的。

## 存储凭证的位置

`x-cli` 在 `~/.config/x-cli/.env` 中查找凭证。

如果您已经将 X 凭证保存在 `~/.hermes/.env` 中，最简洁的设置是：

```bash
mkdir -p ~/.config/x-cli
ln -sf ~/.hermes/.env ~/.config/x-cli/.env
```

或创建专用文件：

```bash
mkdir -p ~/.config/x-cli
cat > ~/.config/x-cli/.env <<'EOF'
X_API_KEY=your_consumer_key
X_API_SECRET=your_secret_key
X_BEARER_TOKEN=your_bearer_token
X_ACCESS_TOKEN=your_access_token
X_ACCESS_TOKEN_SECRET=your_access_token_secret
EOF
chmod 600 ~/.config/x-cli/.env
```

## 快速验证

```bash
x-cli user get openai
x-cli tweet search "from:NousResearch" --max 3
x-cli me mentions --max 5
```

如果读取有效但写入失败，请在确认 `Read and write` 权限后重新生成访问令牌。

## 常用命令

### 推文

```bash
x-cli tweet post "hello world"
x-cli tweet get https://x.com/user/status/1234567890
x-cli tweet delete 1234567890
x-cli tweet reply 1234567890 "nice post"
x-cli tweet quote 1234567890 "worth reading"
x-cli tweet search "AI agents" --max 20
x-cli tweet metrics 1234567890
```

### 用户

```bash
x-cli user get openai
x-cli user timeline openai --max 10
x-cli user followers openai --max 50
x-cli user following openai --max 50
```

### 自我/身份验证用户

```bash
x-cli me mentions --max 20
x-cli me bookmarks --max 20
x-cli me bookmark 1234567890
x-cli me unbookmark 1234567890
```

### 快速操作

```bash
x-cli like 1234567890
x-cli retweet 1234567890
```

## 输出模式

当代理需要以编程方式检查字段时，使用结构化输出：

```bash
x-cli -j tweet search "AI agents" --max 5
x-cli -p user get openai
x-cli -md tweet get 1234567890
x-cli -v -j tweet get 1234567890
```

推荐默认值：
- `-j` 用于机器可读输出
- `-v` 当您需要时间戳、指标或元数据时
- 纯文本/默认模式用于快速人工检查

## 代理工作流程

1. 确认 `x-cli` 已安装
2. 确认凭证存在
3. 从读取命令开始（`user get`、`tweet search`、`me mentions`）
4. 为后续步骤提取字段时使用 `-j`
5. 只有在确认目标推文/用户和用户意图后才执行写入操作

## 陷阱

- **付费 API 访问**：许多失败是计划/权限问题，而不是代码问题。
- **403 oauth1-permissions**：在启用 `Read and write` 后重新生成访问令牌。
- **回复限制**：X 限制了许多程序化回复。`tweet quote` 通常比 `tweet reply` 更可靠。
- **速率限制**：预计每个端点都有限制和冷却窗口。
- **凭证漂移**：如果在 `~/.hermes/.env` 中轮换令牌，请确保 `~/.config/x-cli/.env` 仍然指向当前文件。

## 注意事项

- 优先选择官方 API 工作流程，而不是 cookie/会话抓取。
- 推文 URL 或 ID 可互换使用 — `x-cli` 都接受。
- 如果书签行为在上游发生变化，请首先检查上游 README：
  https://github.com/Infatoshi/x-cli
