---
name: hermes-agent
description: Hermes代理完整使用与扩展指南——CLI用法、设置、配置、生成额外代理实例、网关平台、技能、语音、工具、配置文件，以及简洁的贡献者参考。当帮助用户配置Hermes、排查问题、生成代理实例或进行代码贡献时，加载此技能。
version: 2.0.0
author: Hermes Agent + Teknium
license: MIT
metadata:
  hermes:
    tags: [hermes, setup, configuration, multi-agent, spawning, cli, gateway, development]
    homepage: https://github.com/NousResearch/hermes-agent
    related_skills: [claude-code, codex, opencode]
---

# Hermes代理

Hermes代理是Nous Research开发的开源AI代理框架，可在终端、消息平台和IDE中运行。它与Claude Code（Anthropic）、Codex（OpenAI）和OpenClaw属于同一类别——使用工具调用来与系统交互的自主编码和任务执行代理。Hermes可与任何LLM提供商（OpenRouter、Anthropic、OpenAI、DeepSeek、本地模型等15+个）配合使用，并在Linux、macOS和WSL上运行。

Hermes的不同之处：

- **通过技能自我改进**——Hermes通过将可重用过程保存为技能来从经验中学习。当它解决复杂问题、发现工作流程或被纠正时，可以将该知识持久化为技能文档，加载到未来的会话中。技能随时间积累，使代理在您的特定任务和环境中表现更好。
- **跨会话的持久内存**——记住您是谁、您的偏好、环境细节和学到的经验教训。可插拔的内存后端（内置、Honcho、Mem0等）让您选择内存的工作方式。
- **多平台网关**——同一个代理在Telegram、Discord、Slack、WhatsApp、Signal、Matrix、Email和10+个其他平台上运行，具有完整的工具访问权限，不仅仅是聊天。
- **提供商无关**——在工作流中交换模型和提供商，无需更改其他任何内容。凭证池自动在多个API密钥之间轮换。
- **配置文件**——运行多个独立的Hermes实例，具有隔离的配置、会话、技能和内存。
- **可扩展**——插件、MCP服务器、自定义工具、Webhook触发器、cron调度和完整的Python生态系统。

人们使用Hermes进行软件开发、研究、系统管理、数据分析、内容创作、家庭自动化以及任何其他受益于具有持久上下文和完整系统访问权限的AI代理的任务。

**此技能帮助您有效使用Hermes代理**——设置、配置功能、生成额外代理实例、排查问题、找到正确的命令和设置，以及在需要扩展或贡献时理解系统的工作原理。

**文档：** https://hermes-agent.nousresearch.com/docs/

## 快速开始

```bash
# 安装
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash

# 交互式聊天（默认）
hermes

# 单次查询
hermes chat -q "What is the capital of France?"

# 设置向导
hermes setup

# 更改模型/提供商
hermes model

# 检查健康状态
hermes doctor
```

---

## CLI参考

### 全局标志

```
hermes [flags] [command]

  --version, -V             显示版本
  --resume, -r SESSION      按ID或标题恢复会话
  --continue, -c [NAME]     按名称恢复，或恢复最近的会话
  --worktree, -w            隔离的git工作树模式（并行代理）
  --skills, -s SKILL        预加载技能（逗号分隔或重复）
  --profile, -p NAME        使用命名配置文件
  --yolo                    跳过危险命令批准
  --pass-session-id         在系统提示中包含会话ID
```

无子命令时默认为`chat`。

### 聊天

```
hermes chat [flags]
  -q, --query TEXT          单次查询，非交互式
  -m, --model MODEL         模型（例如anthropic/claude-sonnet-4）
  -t, --toolsets LIST       逗号分隔的工具集
  --provider PROVIDER       强制提供商（openrouter、anthropic、nous等）
  -v, --verbose             详细输出
  -Q, --quiet               抑制横幅、旋转器、工具预览
  --checkpoints             启用文件系统检查点（/rollback）
  --source TAG              会话来源标签（默认：cli）
```

### 配置

```
hermes setup [section]      交互式向导（model|terminal|gateway|tools|agent）
hermes model                交互式模型/提供商选择器
hermes config               查看当前配置
hermes config edit          在$EDITOR中打开config.yaml
hermes config set KEY VAL   设置配置值
hermes config path          打印config.yaml路径
hermes config env-path      打印.env路径
hermes config check         检查缺失/过时的配置
hermes config migrate       使用新选项更新配置
hermes login [--provider P] OAuth登录（nous、openai-codex）
hermes logout               清除存储的认证信息
hermes doctor [--fix]       检查依赖项和配置
hermes status [--all]       显示组件状态
```

### 工具和技能

```
hermes tools                交互式工具启用/禁用（curses UI）
hermes tools list           显示所有工具和状态
hermes tools enable NAME    启用工具集
hermes tools disable NAME   禁用工具集

hermes skills list          列出已安装的技能
hermes skills search QUERY  搜索技能中心
hermes skills install ID    安装技能
hermes skills inspect ID    预览而不安装
hermes skills config        按平台启用/禁用技能
hermes skills check         检查更新
hermes skills update        更新过时的技能
hermes skills uninstall N   删除中心技能
hermes skills publish PATH  发布到注册表
hermes skills browse        浏览所有可用技能
hermes skills tap add REPO  添加GitHub仓库作为技能源
```

### MCP服务器

```
hermes mcp serve            将Hermes作为MCP服务器运行
hermes mcp add NAME         添加MCP服务器（--url或--command）
hermes mcp remove NAME      移除MCP服务器
hermes mcp list             列出已配置的服务器
hermes mcp test NAME        测试连接
hermes mcp configure NAME   切换工具选择
```

### 网关（消息平台）

```
hermes gateway run          在前台启动网关
hermes gateway install      安装为后台服务
hermes gateway start/stop   控制服务
hermes gateway restart      重启服务
hermes gateway status       检查状态
hermes gateway setup        配置平台
```

支持的平台：Telegram、Discord、Slack、WhatsApp、Signal、Email、SMS、Matrix、Mattermost、Home Assistant、DingTalk、Feishu、WeCom、BlueBubbles（iMessage）、Weixin（WeChat）、API Server、Webhooks。Open WebUI通过API Server适配器连接。

平台文档：https://hermes-agent.nousresearch.com/docs/user-guide/messaging/

### 会话

```
hermes sessions list        列出最近的会话
hermes sessions browse      交互式选择器
hermes sessions export OUT  导出到JSONL
hermes sessions rename ID T 重命名会话
hermes sessions delete ID   删除会话
hermes sessions prune       清理旧会话（--older-than N天）
hermes sessions stats       会话存储统计信息
```

### Cron作业

```
hermes cron list            列出作业（--all显示已禁用的）
hermes cron create SCHED    创建：'30m'、'every 2h'、'0 9 * * *'
hermes cron edit ID         编辑计划、提示、交付
hermes cron pause/resume ID 控制作业状态
hermes cron run ID          在下个时间点触发
hermes cron remove ID       删除作业
hermes cron status          调度器状态
```

### Webhooks

```
hermes webhook subscribe N  在/webhooks/<name>创建路由
hermes webhook list         列出订阅
hermes webhook remove NAME  移除订阅
hermes webhook test NAME    发送测试POST请求
```

### 配置文件

```
hermes profile list         列出所有配置文件
hermes profile create NAME  创建（--clone、--clone-all、--clone-from）
hermes profile use NAME     设置粘性默认值
hermes profile delete NAME  删除配置文件
hermes profile show NAME    显示详细信息
hermes profile alias NAME   管理包装器脚本
hermes profile rename A B   重命名配置文件
hermes profile export NAME  导出到tar.gz
hermes profile import FILE  从存档导入
```

### 凭证池

```
hermes auth add             交互式凭证向导
hermes auth list [PROVIDER] 列出池化凭证
hermes auth remove P INDEX  按提供商+索引移除
hermes auth reset PROVIDER  清除耗尽状态
```

### 其他

```
hermes insights [--days N]  使用分析
hermes update               更新到最新版本
hermes pairing list/approve/revoke  DM授权
hermes plugins list/install/remove  插件管理
hermes honcho setup/status  Honcho内存集成（需要honcho插件）
hermes memory setup/status/off  内存提供商配置
hermes completion bash|zsh  Shell补全
hermes acp                  ACP服务器（IDE集成）
hermes claw migrate         从OpenClaw迁移
hermes uninstall            卸载Hermes
```

---

## 斜杠命令（会话内）

在交互式聊天会话期间输入这些命令。

### 会话控制
```
/new (/reset)        新会话
/clear               清屏+新会话（CLI）
/retry               重新发送最后一条消息
/undo                移除最后一条交换
/title [name]        命名会话
/compress            手动压缩上下文
/stop                终止后台进程
/rollback [N]        恢复文件系统检查点
/background <prompt> 在后台运行提示
/queue <prompt>      排队等待下一个回合
/resume [name]       恢复命名会话
```

### 配置
```
/config              显示配置（CLI）
/model [name]        显示或更改模型
/provider            显示提供商信息
/personality [name]  设置个性
/reasoning [level]   设置推理级别（none|minimal|low|medium|high|xhigh|show|hide）
/verbose             循环：off → new → all → verbose
/voice [on|off|tts]  语音模式
/yolo                切换批准绕过
/skin [name]         更改主题（CLI）
/statusbar           切换状态栏（CLI）
```

### 工具和技能
```
/tools               管理工具（CLI）
/toolsets            列出工具集（CLI）
/skills              搜索/安装技能（CLI）
/skill <name>        将技能加载到会话中
/cron                管理cron作业（CLI）
/reload-mcp          重新加载MCP服务器
/plugins             列出插件（CLI）
```

### 网关
```
/approve             批准待处理命令（网关）
/deny                拒绝待处理命令（网关）
/restart             重启网关（网关）
/sethome             将当前聊天设置为家庭频道（网关）
/update              将Hermes更新到最新（网关）
/platforms (/gateway) 显示平台连接状态（网关）
```

### 实用工具
```
/branch (/fork)      分支当前会话
/btw                 临时侧边问题（不中断主要任务）
/fast                切换优先级/快速处理
/browser             打开CDP浏览器连接
/history             显示对话历史（CLI）
/save                保存对话到文件（CLI）
/paste               附加剪贴板图像（CLI）
/image               附加本地图像文件（CLI）
```

### 信息
```
/help                显示命令
/commands [page]     浏览所有命令（网关）
/usage               令牌使用情况
/insights [days]     使用分析
/status              会话信息（网关）
/profile             活动配置文件信息
```

### 退出
```
/quit (/exit, /q)    退出CLI
```

---

## 关键路径和配置

```
~/.hermes/config.yaml       主配置
~/.hermes/.env              API密钥和密钥
$HERMES_HOME/skills/        已安装的技能
~/.hermes/sessions/         会话记录
~/.hermes/logs/             网关和错误日志
~/.hermes/auth.json         OAuth令牌和凭证池
~/.hermes/hermes-agent/     源代码（如果通过git安装）
```

配置文件使用`~/.hermes/profiles/<name>/`，具有相同的布局。

### 配置部分

使用`hermes config edit`或`hermes config set section.key value`编辑。

| 部分 | 关键选项 |
|------|----------|
| `model` | `default`、`provider`、`base_url`、`api_key`、`context_length` |
| `agent` | `max_turns`（90）、`tool_use_enforcement` |
| `terminal` | `backend`（local/docker/ssh/modal）、`cwd`、`timeout`（180） |
| `compression` | `enabled`、`threshold`（0.50）、`target_ratio`（0.20） |
| `display` | `skin`、`tool_progress`、`show_reasoning`、`show_cost` |
| `stt` | `enabled`、`provider`（local/groq/openai/mistral） |
| `tts` | `provider`（edge/elevenlabs/openai/minimax/mistral/neutts） |
| `memory` | `memory_enabled`、`user_profile_enabled`、`provider` |
| `security` | `tirith_enabled`、`website_blocklist` |
| `delegation` | `model`、`provider`、`base_url`、`api_key`、`max_iterations`（50）、`reasoning_effort` |
| `smart_model_routing` | `enabled`、`cheap_model` |
| `checkpoints` | `enabled`、`max_snapshots`（50） |

完整配置参考：https://hermes-agent.nousresearch.com/docs/user-guide/configuration

### 提供商

支持20+个提供商。通过`hermes model`或`hermes setup`设置。

| 提供商 | 认证 | 密钥环境变量 |
|--------|------|--------------|
| OpenRouter | API密钥 | `OPENROUTER_API_KEY` |
| Anthropic | API密钥 | `ANTHROPIC_API_KEY` |
| Nous Portal | OAuth | `hermes auth` |
| OpenAI Codex | OAuth | `hermes auth` |
| GitHub Copilot | 令牌 | `COPILOT_GITHUB_TOKEN` |
| Google Gemini | API密钥 | `GOOGLE_API_KEY`或`GEMINI_API_KEY` |
| DeepSeek | API密钥 | `DEEPSEEK_API_KEY` |
| xAI / Grok | API密钥 | `XAI_API_KEY` |
| Hugging Face | 令牌 | `HF_TOKEN` |
| Z.AI / GLM | API密钥 | `GLM_API_KEY` |
| MiniMax | API密钥 | `MINIMAX_API_KEY` |
| MiniMax CN | API密钥 | `MINIMAX_CN_API_KEY` |
| Kimi / Moonshot | API密钥 | `KIMI_API_KEY` |
| Alibaba / DashScope | API密钥 | `DASHSCOPE_API_KEY` |
| Xiaomi MiMo | API密钥 | `XIAOMI_API_KEY` |
| Kilo Code | API密钥 | `KILOCODE_API_KEY` |
| AI Gateway (Vercel) | API密钥 | `AI_GATEWAY_API_KEY` |
| OpenCode Zen | API密钥 | `OPENCODE_ZEN_API_KEY` |
| OpenCode Go | API密钥 | `OPENCODE_GO_API_KEY` |
| Qwen OAuth | OAuth | `hermes login --provider qwen-oauth` |
| 自定义端点 | 配置 | `model.base_url` + `model.api_key`在config.yaml中 |
| GitHub Copilot ACP | 外部 | `COPILOT_CLI_PATH`或Copilot CLI |

完整提供商文档：https://hermes-agent.nousresearch.com/docs/integrations/providers

### 工具集

通过`hermes tools`（交互式）或`hermes tools enable/disable NAME`启用/禁用。

| 工具集 | 提供的内容 |
|--------|-----------|
| `web` | 网络搜索和内容提取 |
| `browser` | 浏览器自动化（Browserbase、Camofox或本地Chromium） |
| `terminal` | Shell命令和进程管理 |
| `file` | 文件读/写/搜索/补丁 |
| `code_execution` | 沙盒化Python执行 |
| `vision` | 图像分析 |
| `image_gen` | AI图像生成 |
| `tts` | 文本转语音 |
| `skills` | 技能浏览和管理 |
| `memory` | 跨会话的持久内存 |
| `session_search` | 搜索过去的对话 |
| `delegation` | 子代理任务委派 |
| `cronjob` | 计划任务管理 |
| `clarify` | 向用户询问澄清问题 |
| `messaging` | 跨平台消息发送 |
| `search` | 仅网络搜索（`web`的子集） |
| `todo` | 会话内任务规划和跟踪 |
| `rl` | 强化学习工具（默认关闭） |
| `moa` | 代理混合（默认关闭） |
| `homeassistant` | 智能家居控制（默认关闭） |

工具更改在`/reset`（新会话）时生效。它们不会在对话中途应用，以保留提示缓存。

---

## 语音和转录

### STT（语音→文本）

来自消息平台的语音消息会自动转录。

提供商优先级（自动检测）：
1. **本地faster-whisper** — 免费，无需API密钥：`pip install faster-whisper`
2. **Groq Whisper** — 免费层级：设置`GROQ_API_KEY`
3. **OpenAI Whisper** — 付费：设置`VOICE_TOOLS_OPENAI_KEY`
4. **Mistral Voxtral** — 设置`MISTRAL_API_KEY`

配置：
```yaml
stt:
  enabled: true
  provider: local        # local, groq, openai, mistral
  local:
    model: base          # tiny, base, small, medium, large-v3
```

### TTS（文本→语音）

| 提供商 | 环境变量 | 免费？ |
|----------|---------|-------|
| Edge TTS | 无 | 是（默认） |
| ElevenLabs | `ELEVENLABS_API_KEY` | 免费层级 |
| OpenAI | `VOICE_TOOLS_OPENAI_KEY` | 付费 |
| MiniMax | `MINIMAX_API_KEY` | 付费 |
| Mistral (Voxtral) | `MISTRAL_API_KEY` | 付费 |
| NeuTTS（本地） | 无（`pip install neutts[all]` + `espeak-ng`） | 免费 |

语音命令：`/voice on`（语音到语音）、`/voice tts`（始终语音）、`/voice off`。

---

## 生成额外的Hermes实例

运行额外的Hermes进程作为完全独立的子进程——独立的会话、工具和环境。

### 何时使用此功能 vs delegate_task

| | `delegate_task` | 生成`hermes`进程 |
|-|-----------------|--------------------------|
| 隔离性 | 独立的对话，共享进程 | 完全独立的进程 |
| 持续时间 | 分钟（受父循环限制） | 小时/天 |
| 工具访问 | 父工具的子集 | 完整的工具访问权限 |
| 交互性 | 否 | 是（PTY模式） |
| 使用场景 | 快速并行子任务 | 长期自主任务 |

### 单次模式

```
terminal(command="hermes chat -q 'Research GRPO papers and write summary to ~/research/grpo.md'", timeout=300)

# 长时间任务的后台运行：
terminal(command="hermes chat -q 'Set up CI/CD for ~/myapp'", background=true)
```

### 交互式PTY模式（通过tmux）

Hermes使用prompt_toolkit，需要真实的终端。使用tmux进行交互式生成：

```
# 启动
terminal(command="tmux new-session -d -s agent1 -x 120 -y 40 'hermes'", timeout=10)

# 等待启动，然后发送消息
terminal(command="sleep 8 && tmux send-keys -t agent1 'Build a FastAPI auth service' Enter", timeout=15)

# 读取输出
terminal(command="sleep 20 && tmux capture-pane -t agent1 -p", timeout=5)

# 发送后续消息
terminal(command="tmux send-keys -t agent1 'Add rate limiting middleware' Enter", timeout=5)

# 退出
terminal(command="tmux send-keys -t agent1 '/exit' Enter && sleep 2 && tmux kill-session -t agent1", timeout=10)
```

### 多代理协调

```
# 代理A：后端
terminal(command="tmux new-session -d -s backend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t backend 'Build REST API for user management' Enter", timeout=15)

# 代理B：前端
terminal(command="tmux new-session -d -s frontend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t frontend 'Build React dashboard for user management' Enter", timeout=15)

# 检查进度，在它们之间传递上下文
terminal(command="tmux capture-pane -t backend -p | tail -30", timeout=5)
terminal(command="tmux send-keys -t frontend 'Here is the API schema from the backend agent: ...' Enter", timeout=5)
```

### 会话恢复

```
# 恢复最近的会话
terminal(command="tmux new-session -d -s resumed 'hermes --continue'", timeout=10)

# 恢复特定会话
terminal(command="tmux new-session -d -s resumed 'hermes --resume 20260225_143052_a1b2c3'", timeout=10)
```

### 提示

- **对于快速子任务，优先使用`delegate_task`** — 比生成完整进程的开销小
- **当生成编辑代码的代理时，使用`-w`（工作树模式）** — 防止git冲突
- **为单次模式设置超时** — 复杂任务可能需要5-10分钟
- **对于即发即弃的任务，使用`hermes chat -q`** — 不需要PTY
- **对于交互式会话，使用tmux** — 原始PTY模式与prompt_toolkit存在`\r` vs `\n`问题
- **对于计划任务**，使用`cronjob`工具而不是生成进程 — 处理交付和重试

---

## 故障排除

### 语音不工作
1. 检查config.yaml中的`stt.enabled: true`
2. 验证提供商：`pip install faster-whisper`或设置API密钥
3. 在网关中：`/restart`。在CLI中：退出并重新启动。

### 工具不可用
1. `hermes tools` — 检查工具集是否在您的平台上启用
2. 某些工具需要环境变量（检查`.env`）
3. 启用工具后使用`/reset`

### 模型/提供商问题
1. `hermes doctor` — 检查配置和依赖项
2. `hermes login` — 重新认证OAuth提供商
3. 检查`.env`是否有正确的API密钥
4. **Copilot 403**：`gh auth login`令牌不适用于Copilot API。您必须通过`hermes model` → GitHub Copilot使用Copilot特定的OAuth设备代码流程。

### 更改未生效
- **工具/技能**：`/reset`启动具有更新工具集的新会话
- **配置更改**：在网关中：`/restart`。在CLI中：退出并重新启动。
- **代码更改**：重启CLI或网关进程

### 技能未显示
1. `hermes skills list` — 验证是否已安装
2. `hermes skills config` — 检查平台启用状态
3. 显式加载：`/skill name`或`hermes -s name`

### 网关问题
首先检查日志：
```bash
grep -i "failed to send\|error" ~/.hermes/logs/gateway.log | tail -20
```

常见的网关问题：
- **网关在SSH注销时死亡**：启用linger：`sudo loginctl enable-linger $USER`
- **网关在WSL2关闭时死亡**：WSL2需要在`/etc/wsl.conf`中设置`systemd=true`才能使systemd服务正常工作。没有它，网关会回退到`nohup`（会话关闭时死亡）。
- **网关崩溃循环**：重置失败状态：`systemctl --user reset-failed hermes-gateway`

### 平台特定问题
- **Discord机器人静默**：必须在Bot → Privileged Gateway Intents中启用**Message Content Intent**。
- **Slack机器人仅在DM中工作**：必须订阅`message.channels`事件。没有它，机器人会忽略公共频道。
- **Windows HTTP 400 "No models provided"**：配置文件编码问题（BOM）。确保`config.yaml`保存为UTF-8 without BOM。

### 辅助模型不工作
如果`auxiliary`任务（vision、compression、session_search）静默失败，`auto`提供商找不到后端。要么设置`OPENROUTER_API_KEY`或`GOOGLE_API_KEY`，要么显式配置每个辅助任务的提供商：
```bash
hermes config set auxiliary.vision.provider <your_provider>
hermes config set auxiliary.vision.model <model_name>
```

---

## 查找内容的位置

| 查找... | 位置 |
|----------------|----------|
| 配置选项 | `hermes config edit`或[配置文档](https://hermes-agent.nousresearch.com/docs/user-guide/configuration) |
| 可用工具 | `hermes tools list`或[工具参考](https://hermes-agent.nousresearch.com/docs/reference/tools-reference) |
| 斜杠命令 | `/help`在会话中或[斜杠命令参考](https://hermes-agent.nousresearch.com/docs/reference/slash-commands) |
| 技能目录 | `hermes skills browse`或[技能目录](https://hermes-agent.nousresearch.com/docs/reference/skills-catalog) |
| 提供商设置 | `hermes model`或[提供商指南](https://hermes-agent.nousresearch.com/docs/integrations/providers) |
| 平台设置 | `hermes gateway setup`或[消息文档](https://hermes-agent.nousresearch.com/docs/user-guide/messaging/) |
| MCP服务器 | `hermes mcp list`或[MCP指南](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp) |
| 配置文件 | `hermes profile list`或[配置文件文档](https://hermes-agent.nousresearch.com/docs/user-guide/profiles) |
| Cron作业 | `hermes cron list`或[Cron文档](https://hermes-agent.nousresearch.com/docs/user-guide/features/cron) |
| 内存 | `hermes memory status`或[内存文档](https://hermes-agent.nousresearch.com/docs/user-guide/features/memory) |
| 环境变量 | `hermes config env-path`或[环境变量参考](https://hermes-agent.nousresearch.com/docs/reference/environment-variables) |
| CLI命令 | `hermes --help`或[CLI参考](https://hermes-agent.nousresearch.com/docs/reference/cli-commands) |
| 网关日志 | `~/.hermes/logs/gateway.log` |
| 会话文件 | `~/.hermes/sessions/`或`hermes sessions browse` |
| 源代码 | `~/.hermes/hermes-agent/` |

---

## 贡献者快速参考

适用于偶尔的贡献者和PR作者。完整开发者文档：https://hermes-agent.nousresearch.com/docs/developer-guide/

### 项目布局

```
hermes-agent/
├── run_agent.py          # AIAgent — 核心对话循环
├── model_tools.py        # 工具发现和分发
├── toolsets.py           # 工具集定义
├── cli.py                # 交互式CLI（HermesCLI）
├── hermes_state.py       # SQLite会话存储
├── agent/                # 提示构建器、上下文压缩、内存、模型路由、凭证池、技能分发
├── hermes_cli/           # CLI子命令、配置、设置、命令
│   ├── commands.py       # 斜杠命令注册表（CommandDef）
│   ├── config.py         # DEFAULT_CONFIG、环境变量定义
│   └── main.py           # CLI入口点和argparse
├── tools/                # 每个工具一个文件
│   └── registry.py       # 中央工具注册表
├── gateway/              # 消息网关
│   └── platforms/        # 平台适配器（telegram、discord等）
├── cron/                 # 作业调度器
├── tests/                # ~3000个pytest测试
└── website/              # Docusaurus文档站点
```

配置：`~/.hermes/config.yaml`（设置）、`~/.hermes/.env`（API密钥）。

### 添加工具（3个文件）

**1. 创建`tools/your_tool.py`：**
```python
import json, os
from tools.registry import registry

def check_requirements() -> bool:
    return bool(os.getenv("EXAMPLE_API_KEY"))

def example_tool(param: str, task_id: str = None) -> str:
    return json.dumps({"success": True, "data": "..."})

registry.register(
    name="example_tool",
    toolset="example",
    schema={"name": "example_tool", "description": "...", "parameters": {...}},
    handler=lambda args, **kw: example_tool(
        param=args.get("param", ""), task_id=kw.get("task_id")),
    check_fn=check_requirements,
    requires_env=["EXAMPLE_API_KEY"],
)
```

**2. 添加到`toolsets.py`** → `_HERMES_CORE_TOOLS`列表。

自动发现：任何具有顶层`registry.register()`调用的`tools/*.py`文件都会自动导入——无需手动列表。

所有处理程序必须返回JSON字符串。使用`get_hermes_home()`处理路径，永远不要硬编码`~/.hermes`。

### 添加斜杠命令

1. 将`CommandDef`添加到`hermes_cli/commands.py`中的`COMMAND_REGISTRY`
2. 在`cli.py` → `process_command()`中添加处理程序
3. （可选）在`gateway/run.py`中添加网关处理程序

所有消费者（帮助文本、自动补全、Telegram菜单、Slack映射）都自动从中央注册表派生。

### 代理循环（高级）

```
run_conversation():
  1. 构建系统提示
  2. 当迭代次数 < 最大值时循环：
     a. 调用LLM（OpenAI格式的消息 + 工具模式）
     b. 如果tool_calls → 通过handle_function_call()分发每个 → 追加结果 → 继续
     c. 如果文本响应 → 返回
  3. 在接近令牌限制时自动触发上下文压缩
```

### 测试

```bash
python -m pytest tests/ -o 'addopts=' -q   # 完整套件
python -m pytest tests/tools/ -q            # 特定区域
```

- 测试自动重定向`HERMES_HOME`到临时目录——从不接触真实的`~/.hermes/`
- 推送任何更改前运行完整套件
- 使用`-o 'addopts='`清除任何内置的pytest标志

### 提交约定

```
type: 简洁的主题行

可选正文。
```

类型：`fix:`、`feat:`、`refactor:`、`docs:`、`chore:`

### 关键规则

- **永远不要破坏提示缓存** — 不要在对话中途更改上下文、工具或系统提示
- **消息角色交替** — 永远不要连续两个助手或两个用户消息
- 对所有路径使用`hermes_constants`中的`get_hermes_home()`（配置文件安全）
- 配置值放在`config.yaml`中，密钥放在`.env`中
- 新工具需要`check_fn`，以便仅在满足要求时出现