---
name: webhook-subscriptions
description: 为事件驱动的智能体激活创建和管理Webhook订阅。当用户希望外部服务自动触发智能体运行时使用。
version: 1.0.0
metadata:
  hermes:
    tags: [webhook, events, automation, integrations]
---

# Webhook 订阅

创建动态Webhook订阅，使外部服务（GitHub、GitLab、Stripe、CI/CD、IoT传感器、监控工具）能够通过向URL发送POST事件来触发Hermes智能体运行。

## 设置（首次必需）

在创建订阅之前，必须启用Webhook平台。使用以下命令检查：
```bash
hermes webhook list
```

如果显示"Webhook platform is not enabled"，请按以下步骤设置：

### 选项1：设置向导
```bash
hermes gateway setup
```
按照提示启用Webhook、设置端口和全局HMAC密钥。

### 选项2：手动配置
添加到 `~/.hermes/config.yaml`：
```yaml
platforms:
  webhook:
    enabled: true
    extra:
      host: "0.0.0.0"
      port: 8644
      secret: "generate-a-strong-secret-here"
```

### 选项3：环境变量
添加到 `~/.hermes/.env`：
```bash
WEBHOOK_ENABLED=true
WEBHOOK_PORT=8644
WEBHOOK_SECRET=generate-a-strong-secret-here
```

配置完成后，启动（或重启）网关：
```bash
hermes gateway run
# 如果使用systemd：
systemctl --user restart hermes-gateway
```

验证是否运行正常：
```bash
curl http://localhost:8644/health
```

## 命令

所有管理都通过 `hermes webhook` CLI命令：

### 创建订阅
```bash
hermes webhook subscribe <name> \
  --prompt "提示模板，支持 {payload.fields}" \
  --events "event1,event2" \
  --description "此订阅的功能描述" \
  --skills "skill1,skill2" \
  --deliver telegram \
  --deliver-chat-id "12345" \
  --secret "可选的自定义密钥"
```

返回Webhook URL和HMAC密钥。用户需要配置其服务向该URL发送POST请求。

### 列出订阅
```bash
hermes webhook list
```

### 删除订阅
```bash
hermes webhook remove <name>
```

### 测试订阅
```bash
hermes webhook test <name>
hermes webhook test <name> --payload '{"key": "value"}'
```

## 提示模板

提示支持使用 `{点.表示法}` 访问嵌套的payload字段：

- `{issue.title}` — GitHub issue标题
- `{pull_request.user.login}` — PR作者
- `{data.object.amount}` — Stripe支付金额
- `{sensor.temperature}` — IoT传感器读数

如果未指定提示，完整的JSON payload将直接传递给智能体提示。

## 常见模式

### GitHub：新issue
```bash
hermes webhook subscribe github-issues \
  --events "issues" \
  --prompt "新的GitHub issue #{issue.number}: {issue.title}\n\n操作: {action}\n作者: {issue.user.login}\n内容:\n{issue.body}\n\n请对此issue进行分类处理。" \
  --deliver telegram \
  --deliver-chat-id "-100123456789"
```

然后在GitHub仓库设置 → Webhooks → 添加webhook：
- Payload URL: 返回的webhook_url
- Content type: application/json
- Secret: 返回的密钥
- Events: "Issues"

### GitHub：PR审查
```bash
hermes webhook subscribe github-prs \
  --events "pull_request" \
  --prompt "PR #{pull_request.number} {action}: {pull_request.title}\n作者: {pull_request.user.login}\n分支: {pull_request.head.ref}\n\n{pull_request.body}" \
  --skills "github-code-review" \
  --deliver github_comment
```

### Stripe：支付事件
```bash
hermes webhook subscribe stripe-payments \
  --events "payment_intent.succeeded,payment_intent.payment_failed" \
  --prompt "支付 {data.object.status}: {data.object.amount} 分来自 {data.object.receipt_email}" \
  --deliver telegram \
  --deliver-chat-id "-100123456789"
```

### CI/CD：构建通知
```bash
hermes webhook subscribe ci-builds \
  --events "pipeline" \
  --prompt "构建 {object_attributes.status} 在 {project.name} 分支 {object_attributes.ref}\n提交: {commit.message}" \
  --deliver discord \
  --deliver-chat-id "1234567890"
```

### 通用监控告警
```bash
hermes webhook subscribe alerts \
  --prompt "告警: {alert.name}\n严重程度: {alert.severity}\n消息: {alert.message}\n\n请调查并提供修复建议。" \
  --deliver origin
```

## 安全性

- 每个订阅都会自动生成HMAC-SHA256密钥（或使用 `--secret` 提供自定义密钥）
- Webhook适配器验证每个传入POST请求的签名
- config.yaml中的静态路由不能被动态订阅覆盖
- 订阅持久化到 `~/.hermes/webhook_subscriptions.json`

## 工作原理

1. `hermes webhook subscribe` 写入 `~/.hermes/webhook_subscriptions.json`
2. Webhook适配器在每次传入请求时热重载此文件（基于修改时间，开销可忽略）
3. 当POST请求到达匹配的路由时，适配器格式化提示并触发智能体运行
4. 智能体的响应被发送到配置的目标（Telegram、Discord、GitHub评论等）

## 故障排除

如果Webhook无法工作：

1. **网关是否在运行？** 使用 `systemctl --user status hermes-gateway` 或 `ps aux | grep gateway` 检查
2. **Webhook服务器是否在监听？** `curl http://localhost:8644/health` 应返回 `{"status": "ok"}`
3. **检查网关日志：** `grep webhook ~/.hermes/logs/gateway.log | tail -20`
4. **签名不匹配？** 验证服务中的密钥是否与 `hermes webhook list` 返回的密钥匹配。GitHub发送 `X-Hub-Signature-256`，GitLab发送 `X-Gitlab-Token`。
5. **防火墙/NAT问题？** Webhook URL必须能从服务访问。对于本地开发，使用隧道（ngrok、cloudflared）。
6. **事件类型错误？** 检查 `--events` 过滤器是否匹配服务发送的内容。使用 `hermes webhook test <name>` 验证路由是否正常工作。