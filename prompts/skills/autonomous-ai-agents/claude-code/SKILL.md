---
name: claude-code
description: 将编码任务委托给Claude Code（Anthropic的CLI代理）。用于构建功能、重构、PR审查和迭代式编码。需要安装claude CLI。
version: 2.2.0
author: Hermes Agent + Teknium
license: MIT
metadata:
  hermes:
    tags: [Coding-Agent, Claude, Anthropic, Code-Review, Refactoring, PTY, Automation]
    related_skills: [codex, hermes-agent, opencode]
---

# Claude Code — Hermes编排指南

通过Hermes终端将编码任务委托给[Claude Code](https://code.claude.com/docs/en/cli-reference)（Anthropic的自主编码代理CLI）。Claude Code v2.x可以自主读取文件、编写代码、运行shell命令、生成子代理和管理git工作流。

## 先决条件

- **安装:** `npm install -g @anthropic-ai/claude-code`
- **认证:** 运行一次`claude`进行登录（Pro/Max使用浏览器OAuth，或设置`ANTHROPIC_API_KEY`）
- **控制台认证:** `claude auth login --console`用于API密钥计费
- **SSO认证:** `claude auth login --sso`用于企业版
- **检查状态:** `claude auth status`（JSON）或`claude auth status --text`（人类可读）
- **健康检查:** `claude doctor` — 检查自动更新器和安装健康状态
- **版本检查:** `claude --version`（需要v2.x+）
- **更新:** `claude update`或`claude upgrade`

## 两种编排模式

Hermes以两种根本不同的方式与Claude Code交互。根据任务选择。

### 模式1：打印模式（`-p`）— 非交互式（大多数任务的首选）

打印模式运行一次性任务，返回结果并退出。不需要PTY。没有交互式提示。这是最干净的集成路径。

```
terminal(command="claude -p '为src/中的所有API调用添加错误处理' --allowedTools 'Read,Edit' --max-turns 10", workdir="/path/to/project", timeout=120)
```

**何时使用打印模式:**
- 一次性编码任务（修复bug、添加功能、重构）
- CI/CD自动化和脚本编写
- 使用`--json-schema`的结构化数据提取
- 管道输入处理（`cat file | claude -p "分析这个"`）
- 任何不需要多轮对话的任务

**打印模式跳过所有交互式对话框** — 没有工作空间信任提示，没有权限确认。这使其成为自动化的理想选择。

### 模式2：通过tmux的交互式PTY — 多轮会话

交互式模式提供完整的对话式REPL，您可以发送后续提示、使用斜杠命令并实时观看Claude工作。**需要tmux编排。**

```
# 启动tmux会话
terminal(command="tmux new-session -d -s claude-work -x 140 -y 40")

# 在其中启动Claude Code
terminal(command="tmux send-keys -t claude-work 'cd /path/to/project && claude' Enter")

# 等待启动，然后发送任务
# （欢迎屏幕后等待约3-5秒）
terminal(command="sleep 5 && tmux send-keys -t claude-work '重构auth模块以使用JWT令牌' Enter")

# 通过捕获窗格监控进度
terminal(command="sleep 15 && tmux capture-pane -t claude-work -p -S -50")

# 发送后续任务
terminal(command="tmux send-keys -t claude-work '现在为新JWT代码添加单元测试' Enter")

# 完成后退出
terminal(command="tmux send-keys -t claude-work '/exit' Enter")
```

**何时使用交互式模式:**
- 多轮迭代工作（重构 → 审查 → 修复 → 测试循环）
- 需要人工决策的任务
- 探索性编码会话
- 需要使用Claude的斜杠命令时（`/compact`、`/review`、`/model`）

## PTY对话框处理（交互式模式的关键）

Claude Code在首次启动时最多显示两个确认对话框。您必须通过tmux send-keys处理这些对话框：

### 对话框1：工作空间信任（首次访问目录）
```
❯ 1. 是的，我信任此文件夹    ← 默认（只需按Enter）
  2. 不，退出
```
**处理:** `tmux send-keys -t <session> Enter` — 默认选择正确。

### 对话框2：绕过权限警告（仅在使用--dangerously-skip-permissions时）
```
❯ 1. 不，退出                    ← 默认（错误的选择！）
  2. 是的，我接受
```
**处理:** 必须先向下导航，然后按Enter：
```
tmux send-keys -t <session> Down && sleep 0.3 && tmux send-keys -t <session> Enter
```

### 健壮的对话框处理模式
```
# 使用权限绕过启动
terminal(command="tmux send-keys -t claude-work 'claude --dangerously-skip-permissions \"你的任务\"' Enter")

# 处理信任对话框（按Enter选择默认的"是"）
terminal(command="sleep 4 && tmux send-keys -t claude-work Enter")

# 处理权限对话框（向下然后按Enter选择"是的，我接受"）
terminal(command="sleep 3 && tmux send-keys -t claude-work Down && sleep 0.3 && tmux send-keys -t claude-work Enter")

# 现在等待Claude工作
terminal(command="sleep 15 && tmux capture-pane -t claude-work -p -S -60")
```

**注意:** 首次接受目录信任后，信任对话框不会再次出现。只有权限对话框每次使用`--dangerously-skip-permissions`时都会重复出现。

## CLI子命令

| 子命令 | 用途 |
|------------|---------|
| `claude` | 启动交互式REPL |
| `claude "查询"` | 使用初始提示启动REPL |
| `claude -p "查询"` | 打印模式（非交互式，完成后退出） |
| `cat file \| claude -p "查询"` | 将内容作为stdin上下文管道传输 |
| `claude -c` | 继续此目录中最新的对话 |
| `claude -r "id"` | 按ID或名称恢复特定会话 |
| `claude auth login` | 登录（添加`--console`用于API计费，`--sso`用于企业版） |
| `claude auth status` | 检查登录状态（返回JSON；`--text`用于人类可读） |
| `claude mcp add <name> -- <cmd>` | 添加MCP服务器 |
| `claude mcp list` | 列出配置的MCP服务器 |
| `claude mcp remove <name>` | 移除MCP服务器 |
| `claude agents` | 列出配置的代理 |
| `claude doctor` | 对安装和自动更新器运行健康检查 |
| `claude update` / `claude upgrade` | 将Claude Code更新到最新版本 |
| `claude remote-control` | 启动服务器以从claude.ai或移动应用控制Claude |
| `claude install [target]` | 安装原生构建（稳定版、最新版或特定版本） |
| `claude setup-token` | 设置长期有效的认证令牌（需要订阅） |
| `claude plugin` / `claude plugins` | 管理Claude Code插件 |
| `claude auto-mode` | 检查自动模式分类器配置 |

## 打印模式深入探讨

### 结构化JSON输出
```
terminal(command="claude -p '分析auth.py的安全问题' --output-format json --max-turns 5", workdir="/project", timeout=120)
```

返回JSON对象：
```json
{
  "type": "result",
  "subtype": "success",
  "result": "分析文本...",
  "session_id": "75e2167f-...",
  "num_turns": 3,
  "total_cost_usd": 0.0787,
  "duration_ms": 10276,
  "stop_reason": "end_turn",
  "terminal_reason": "completed",
  "usage": { "input_tokens": 5, "output_tokens": 603, ... },
  "modelUsage": { "claude-sonnet-4-6": { "costUSD": 0.078, "contextWindow": 200000 } }
}
```

**关键字段:** `session_id`用于恢复，`num_turns`用于代理循环计数，`total_cost_usd`用于支出跟踪，`subtype`用于成功/错误检测（`success`、`error_max_turns`、`error_budget`）。

### 流式JSON输出
对于实时令牌流式传输，使用`stream-json`和`--verbose`：
```
terminal(command="claude -p '编写摘要' --output-format stream-json --verbose --include-partial-messages", timeout=60)
```

返回换行分隔的JSON事件。使用jq过滤实时文本：
```
claude -p "解释X" --output-format stream-json --verbose --include-partial-messages | \
  jq -rj 'select(.type == "stream_event" and .event.delta.type? == "text_delta") | .event.delta.text'
```

流事件包括`system/api_retry`，包含`attempt`、`max_retries`和`error`字段（例如`rate_limit`、`billing_error`）。

### 双向流式传输
用于实时输入和输出流式传输：
```
claude -p "任务" --input-format stream-json --output-format stream-json --replay-user-messages
```
`--replay-user-messages`在stdout上重新发送用户消息以进行确认。

### 管道输入
```
# 管道传输文件进行分析
terminal(command="cat src/auth.py | claude -p '审查此代码的bug' --max-turns 1", timeout=60)

# 管道传输多个文件
terminal(command="cat src/*.py | claude -p '查找所有TODO注释' --max-turns 1", timeout=60)

# 管道传输命令输出
terminal(command="git diff HEAD~3 | claude -p '总结这些更改' --max-turns 1", timeout=60)
```

### 用于结构化提取的JSON模式
```
terminal(command="claude -p '列出src/中的所有函数' --output-format json --json-schema '{\"type\":\"object\",\"properties\":{\"functions\":{\"type\":\"array\",\"items\":{\"type\":\"string\"}}},\"required\":[\"functions\"]}' --max-turns 5", workdir="/project", timeout=90)
```

从JSON结果解析`structured_output`。Claude在返回前验证输出是否符合模式。

### 会话继续
```
# 启动任务
terminal(command="claude -p '开始重构数据库层' --output-format json --max-turns 10 > /tmp/session.json", workdir="/project", timeout=180)

# 使用会话ID恢复
terminal(command="claude -p '继续并添加连接池' --resume $(cat /tmp/session.json | python3 -c 'import json,sys; print(json.load(sys.stdin)[\"session_id\"])') --max-turns 5", workdir="/project", timeout=120)

# 或恢复同一目录中最新的会话
terminal(command="claude -p '上次你做了什么？' --continue --max-turns 1", workdir="/project", timeout=30)

# 分叉会话（新ID，保留历史）
terminal(command="claude -p '尝试不同的方法' --resume <id> --fork-session --max-turns 10", workdir="/project", timeout=120)
```

### 用于CI/脚本编写的裸模式
```
terminal(command="claude --bare -p '运行所有测试并报告失败' --allowedTools 'Read,Bash' --max-turns 10", workdir="/project", timeout=180)
```

`--bare`跳过钩子、插件、MCP发现和CLAUDE.md加载。启动最快。需要`ANTHROPIC_API_KEY`（跳过OAuth）。

在裸模式中选择性加载上下文：
| 要加载 | 标志 |
|---------|------|
| 系统提示添加 | `--append-system-prompt "文本"` 或 `--append-system-prompt-file 路径` |
| 设置 | `--settings <文件或json>` |
| MCP服务器 | `--mcp-config <文件或json>` |
| 自定义代理 | `--agents '<json>'` |

### 过载时的回退模型
```
terminal(command="claude -p '任务' --fallback-model haiku --max-turns 5", timeout=90)
```
当默认模型过载时自动回退到指定模型（仅打印模式）。

## 完整的CLI标志参考

### 会话和环境
| 标志 | 效果 |
|------|--------|
| `-p, --print` | 非交互式一次性模式（完成后退出） |
| `-c, --continue` | 恢复当前目录中最新的对话 |
| `-r, --resume <id>` | 按ID或名称恢复特定会话（无ID时显示交互式选择器） |
| `--fork-session` | 恢复时创建新会话ID而不是重用原始ID |
| `--session-id <uuid>` | 为对话使用特定UUID |
| `--no-session-persistence` | 不将会话保存到磁盘（仅打印模式） |
| `--add-dir <paths...>` | 授予Claude访问额外工作目录的权限 |
| `-w, --worktree [name]` | 在`.claude/worktrees/<name>`的隔离git工作树中运行 |
| `--tmux` | 为工作树创建tmux会话（需要`--worktree`） |
| `--ide` | 启动时自动连接到有效的IDE |
| `--chrome` / `--no-chrome` | 启用/禁用Chrome浏览器集成以进行Web测试 |
| `--from-pr [number]` | 恢复链接到特定GitHub PR的会话 |
| `--file <specs...>` | 启动时下载的文件资源（格式：`file_id:relative_path`） |

### 模型和性能
| 标志 | 效果 |
|------|--------|
| `--model <alias>` | 模型选择：`sonnet`、`opus`、`haiku`，或完整名称如`claude-sonnet-4-6` |
| `--effort <level>` | 推理深度：`low`、`medium`、`high`、`max`、`auto` | 两者 |
| `--max-turns <n>` | 限制代理循环次数（仅打印模式；防止失控） |
| `--max-budget-usd <n>` | 以美元为单位限制API支出（仅打印模式） |
| `--fallback-model <model>` | 默认模型过载时自动回退（仅打印模式） |
| `--betas <betas...>` | 包含在API请求中的Beta头（仅API密钥用户） |

### 权限和安全性
| 标志 | 效果 |
|------|--------|
| `--dangerously-skip-permissions` | 自动批准所有工具使用（文件写入、bash、网络等） |
| `--allow-dangerously-skip-permissions` | 启用绕过作为*选项*而不默认启用 |
| `--permission-mode <mode>` | `default`、`acceptEdits`、`plan`、`auto`、`dontAsk`、`bypassPermissions` |
| `--allowedTools <tools...>` | 白名单特定工具（逗号或空格分隔） |
| `--disallowedTools <tools...>` | 黑名单特定工具 |
| `--tools <tools...>` | 覆盖内置工具集（`""` = 无，`"default"` = 全部，或工具名称） |

### 输出和输入格式
| 标志 | 效果 |
|------|--------|
| `--output-format <fmt>` | `text`（默认）、`json`（单个结果对象）、`stream-json`（换行分隔） |
| `--input-format <fmt>` | `text`（默认）或`stream-json`（实时流式输入） |
| `--json-schema <schema>` | 强制结构化JSON输出匹配模式 |
| `--verbose` | 完整的逐轮输出 |
| `--include-partial-messages` | 包含到达时的部分消息块（stream-json + print） |
| `--replay-user-messages` | 在stdout上重新发送用户消息（stream-json双向） |

### 系统提示和上下文
| 标志 | 效果 |
|------|--------|
| `--append-system-prompt <text>` | **添加**到默认系统提示（保留内置功能） |
| `--append-system-prompt-file <path>` | **添加**文件内容到默认系统提示 |
| `--system-prompt <text>` | **替换**整个系统提示（通常使用--append） |
| `--system-prompt-file <path>` | **替换**系统提示为文件内容 |
| `--bare` | 跳过钩子、插件、MCP发现、CLAUDE.md、OAuth（启动最快） |
| `--agents '<json>'` | 动态定义自定义子代理为JSON |
| `--mcp-config <path>` | 从JSON文件加载MCP服务器（可重复） |
| `--strict-mcp-config` | 仅使用来自`--mcp-config`的MCP服务器，忽略所有其他MCP配置 |
| `--settings <file-or-json>` | 从JSON文件或内联JSON加载额外设置 |
| `--setting-sources <sources>` | 逗号分隔的加载源：`user`、`project`、`local` |
| `--plugin-dir <paths...>` | 仅为此会话从目录加载插件 |
| `--disable-slash-commands` | 禁用所有技能/斜杠命令 |

### 调试
| 标志 | 效果 |
|------|--------|
| `-d, --debug [filter]` | 启用调试日志记录，可选类别过滤器（例如`"api,hooks"`、`"!1p,!file"`） |
| `--debug-file <path>` | 将调试日志写入文件（隐式启用调试模式） |

### 代理团队
| 标志 | 效果 |
|------|--------|
| `--teammate-mode <mode>` | 代理团队显示方式：`auto`、`in-process`或`tmux` |
| `--brief` | 启用`SendUserMessage`工具用于代理到用户通信 |

### 用于--allowedTools / --disallowedTools的工具名称语法
```
Read                    # 所有文件读取
Edit                    # 文件编辑（现有文件）
Write                   # 文件创建（新文件）
Bash                    # 所有shell命令
Bash(git *)             # 仅git命令
Bash(git commit *)      # 仅git commit命令
Bash(npm run lint:*)    # 使用通配符的模式匹配
WebSearch               # Web搜索功能
WebFetch                # Web页面抓取
mcp__<server>__<tool>   # 特定MCP工具
```

## 设置和配置

### 设置层次结构（从高到低优先级）
1. **CLI标志** — 覆盖所有内容
2. **本地项目:** `.claude/settings.local.json`（个人，git忽略）
3. **项目:** `.claude/settings.json`（共享，git跟踪）
4. **用户:** `~/.claude/settings.json`（全局）

### 设置中的权限
```json
{
  "permissions": {
    "allow": ["Bash(npm run lint:*)", "WebSearch", "Read"],
    "ask": ["Write(*.ts)", "Bash(git push*)"],
    "deny": ["Read(.env)", "Bash(rm -rf *)"]
  }
}
```

### 内存文件（CLAUDE.md）层次结构
1. **全局:** `~/.claude/CLAUDE.md` — 适用于所有项目
2. **项目:** `./CLAUDE.md` — 项目特定上下文（git跟踪）
3. **本地:** `.claude/CLAUDE.local.md` — 个人项目覆盖（git忽略）

在交互式模式中使用`#`前缀快速添加到内存：`# 始终使用2空格缩进`。

## 交互式会话：斜杠命令

### 会话和上下文
| 命令 | 用途 |
|---------|---------|
| `/help` | 显示所有命令（包括自定义和MCP命令） |
| `/compact [focus]` | 压缩上下文以节省令牌；CLAUDE.md在压缩后保留。例如`/compact focus on auth logic` |
| `/clear` | 清除对话历史以重新开始 |
| `/context` | 以彩色网格可视化上下文使用情况，包含优化提示 |
| `/cost` | 查看令牌使用情况，包含按模型和缓存命中的细分 |
| `/resume` | 切换到或恢复不同的会话 |
| `/rewind` | 恢复到对话或代码中的先前检查点 |
| `/btw <question>` | 提出附带问题而不增加上下文成本 |
| `/status` | 显示版本、连接性和会话信息 |
| `/todos` | 列出对话中跟踪的操作项 |
| `/exit` 或 `Ctrl+D` | 结束会话 |

### 开发和审查
| 命令 | 用途 |
|---------|---------|
| `/review` | 请求对当前更改进行代码审查 |
| `/security-review` | 对当前更改执行安全分析 |
| `/plan [description]` | 进入计划模式，自动开始任务规划 |
| `/loop [interval]` | 在会话内安排重复任务 |
| `/batch` | 为大型并行更改自动创建工作树（5-30个工作树） |

### 配置和工具
| 命令 | 用途 |
|---------|---------|
| `/model [model]` | 在会话中切换模型（使用箭头键调整effort） |
| `/effort [level]` | 设置推理effort：`low`、`medium`、`high`、`max`或`auto` |
| `/init` | 为项目内存创建CLAUDE.md文件 |
| `/memory` | 打开CLAUDE.md进行编辑 |
| `/config` | 打开交互式设置配置 |
| `/permissions` | 查看/更新工具权限 |
| `/agents` | 管理专业子代理 |
| `/mcp` | 管理MCP服务器的交互式UI |
| `/add-dir` | 添加额外工作目录（对monorepo有用） |
| `/usage` | 显示计划限制和速率限制状态 |
| `/voice` | 启用按键通话语音模式（20种语言；按住Space录制，释放发送） |
| `/release-notes` | 版本发布说明的交互式选择器 |

### 自定义斜杠命令
创建`.claude/commands/<name>.md`（项目共享）或`~/.claude/commands/<name>.md`（个人）：

```markdown
# .claude/commands/deploy.md
运行部署管道：
1. 运行所有测试
2. 构建Docker镜像
3. 推送到注册表
4. 更新$ARGUMENTS环境（默认：staging）
```

用法：`/deploy production` — `$ARGUMENTS`替换为用户输入。

### 技能（自然语言调用）
与斜杠命令（手动调用）不同，`.claude/skills/`中的技能是markdown指南，当任务匹配时Claude通过自然语言自动调用：

```markdown
# .claude/skills/database-migration.md
当要求创建或修改数据库迁移时：
1. 使用Alembic生成迁移
2. 始终创建回滚函数
3. 针对本地数据库副本测试迁移
```

## 交互式会话：键盘快捷键

### 通用控制
| 键 | 操作 |
|-----|--------|
| `Ctrl+C` | 取消当前输入或生成 |
| `Ctrl+D` | 退出会话 |
| `Ctrl+R` | 反向搜索命令历史 |
| `Ctrl+B` | 后台运行任务 |
| `Ctrl+V` | 将图像粘贴到对话中 |
| `Ctrl+O` | 转录模式 — 查看Claude的思考过程 |
| `Ctrl+G` 或 `Ctrl+X Ctrl+E` | 在外部编辑器中打开提示 |
| `Esc Esc` | 回滚对话或代码状态 / 总结 |

### 模式切换
| 键 | 操作 |
|-----|--------|
| `Shift+Tab` | 循环权限模式（正常 → 自动接受 → 计划） |
| `Alt+P` | 切换模型 |
| `Alt+T` | 切换思考模式 |
| `Alt+O` | 切换快速模式 |

### 多行输入
| 键 | 操作 |
|-----|--------|
| `\` + `Enter` | 快速换行 |
| `Shift+Enter` | 换行（替代） |
| `Ctrl+J` | 换行（替代） |

### 输入前缀
| 前缀 | 操作 |
|--------|--------|
| `!` | 直接执行bash，绕过AI（例如`!npm test`）。单独使用`!`切换shell模式。 |
| `@` | 使用自动完成引用文件/目录（例如`@./src/api/`） |
| `#` | 快速添加到CLAUDE.md内存（例如`# 使用2空格缩进`） |
| `/` | 斜杠命令 |

### 专业提示："ultrathink"
在提示中使用关键字"ultrathink"以在特定轮次上获得最大推理effort。这会触发最深的思考模式，无论当前的`/effort`设置如何。

## PR审查模式

### 快速审查（打印模式）
```
terminal(command="cd /path/to/repo && git diff main...feature-branch | claude -p '审查此diff的bug、安全问题和样式问题。要彻底。' --max-turns 1", timeout=60)
```

### 深度审查（交互式 + 工作树）
```
terminal(command="tmux new-session -d -s review -x 140 -y 40")
terminal(command="tmux send-keys -t review 'cd /path/to/repo && claude -w pr-review' Enter")
terminal(command="sleep 5 && tmux send-keys -t review Enter")  # 信任对话框
terminal(command="sleep 2 && tmux send-keys -t review '审查与main相比的所有更改。检查bug、安全问题、竞争条件和缺失的测试。' Enter")
terminal(command="sleep 30 && tmux capture-pane -t review -p -S -60")
```

### 从编号进行PR审查
```
terminal(command="claude -p '彻底审查此PR' --from-pr 42 --max-turns 10", workdir="/path/to/repo", timeout=120)
```

### 带tmux的Claude工作树
```
terminal(command="claude -w feature-x --tmux", workdir="/path/to/repo")
```
在`.claude/worktrees/feature-x`创建隔离的git工作树，并为其创建tmux会话。可用时使用iTerm2原生窗格；添加`--tmux=classic`用于传统tmux。

## 并行Claude实例

同时运行多个独立的Claude任务：

```
# 任务1：修复后端
terminal(command="tmux new-session -d -s task1 -x 140 -y 40 && tmux send-keys -t task1 'cd ~/project && claude -p \"修复src/auth.py中的auth bug\" --allowedTools \"Read,Edit\" --max-turns 10' Enter")

# 任务2：编写测试
terminal(command="tmux new-session -d -s task2 -x 140 -y 40 && tmux send-keys -t task2 'cd ~/project && claude -p \"为API端点编写集成测试\" --allowedTools \"Read,Write,Bash\" --max-turns 15' Enter")

# 任务3：更新文档
terminal(command="tmux new-session -d -s task3 -x 140 -y 40 && tmux send-keys -t task3 'cd ~/project && claude -p \"使用新API端点更新README.md\" --allowedTools \"Read,Edit\" --max-turns 5' Enter")

# 监控所有
terminal(command="sleep 30 && for s in task1 task2 task3; do echo '=== '$s' ==='; tmux capture-pane -t $s -p -S -5 2>/dev/null; done")
```

## CLAUDE.md — 项目上下文文件

Claude Code自动从项目根目录加载`CLAUDE.md`。使用它来持久化项目上下文：

```markdown
# 项目：我的API

## 架构
- 使用SQLAlchemy ORM的FastAPI后端
- PostgreSQL数据库，Redis缓存
- 使用pytest进行测试，目标覆盖率90%

## 关键命令
- `make test` — 运行完整测试套件
- `make lint` — ruff + mypy
- `make dev` — 在:8000启动开发服务器

## 代码标准
- 所有公共函数上的类型提示
- Google风格的文档字符串
- YAML使用2空格缩进，Python使用4空格缩进
- 无通配符导入
```

**要具体。** 不要写"编写好代码"，而是写"JS使用2空格缩进"或"测试文件使用`.test.ts`后缀命名。"具体指令节省纠正周期。

### 规则目录（模块化CLAUDE.md）
对于有许多规则的项目，使用规则目录而不是一个庞大的CLAUDE.md：
- **项目规则:** `.claude/rules/*.md` — 团队共享，git跟踪
- **用户规则:** `~/.claude/rules/*.md` — 个人，全局

规则目录中的每个`.md`文件作为额外上下文加载。这比将所有内容塞入单个CLAUDE.md更清晰。

### 自动内存
Claude自动将学习到的项目上下文存储在`~/.claude/projects/<project>/memory/`中。
- **限制:** 每个项目25KB或200行
- 这与CLAUDE.md分开 — 这是Claude自己对项目的笔记，跨会话积累

## 自定义子代理

在`.claude/agents/`（项目）、`~/.claude/agents/`（个人）或通过`--agents` CLI标志（会话）中定义专业代理：

### 代理位置优先级
1. `.claude/agents/` — 项目级别，团队共享
2. `--agents` CLI标志 — 会话特定，动态
3. `~/.claude/agents/` — 用户级别，个人

### 创建代理
```markdown
# .claude/agents/security-reviewer.md
---
name: security-reviewer
description: 安全导向的代码审查
model: opus
tools: [Read, Bash]
---
您是一名高级安全工程师。审查代码的：
- 注入漏洞（SQL、XSS、命令注入）
- 认证/授权缺陷
- 代码中的密钥
- 不安全的反序列化
```

通过以下方式调用：`@security-reviewer 审查auth模块`

### 通过CLI的动态代理
```
terminal(command="claude --agents '{\"reviewer\": {\"description\": \"审查代码\", \"prompt\": \"您是一名专注于性能的代码审查员\"}}' -p '使用@reviewer检查auth.py'", timeout=120)
```

Claude可以编排多个代理："使用@db-expert优化查询，然后使用@security审计更改。"

## 钩子 — 事件上的自动化

在`.claude/settings.json`（项目）或`~/.claude/settings.json`（全局）中配置：

```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": "Write(*.py)",
      "hooks": [{"type": "command", "command": "ruff check --fix $CLAUDE_FILE_PATHS"}]
    }],
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{"type": "command", "command": "if echo \"$CLAUDE_TOOL_INPUT\" | grep -q 'rm -rf'; then echo 'Blocked!' && exit 2; fi"}]
    }],
    "Stop": [{
      "hooks": [{"type": "command", "command": "echo 'Claude完成了一个响应' >> /tmp/claude-activity.log"}]
    }]
  }
}
```

### 所有8种钩子类型
| 钩子 | 触发时机 | 常见用途 |
|------|--------------|------------|
| `UserPromptSubmit` | Claude处理用户提示之前 | 输入验证，日志记录 |
| `PreToolUse` | 工具执行之前 | 安全门，阻止危险命令（exit 2 = 阻止） |
| `PostToolUse` | 工具完成后 | 自动格式化代码，运行linter |
| `Notification` | 权限请求或输入等待时 | 桌面通知，警报 |
| `Stop` | Claude完成响应时 | 完成日志记录，状态更新 |
| `SubagentStop` | 子代理完成时 | 代理编排 |
| `PreCompact` | 上下文内存被清除之前 | 备份会话转录 |
| `SessionStart` | 会话开始时 | 加载开发上下文（例如`git status`） |

### 钩子环境变量
| 变量 | 内容 |
|----------|---------|
| `CLAUDE_PROJECT_DIR` | 当前项目路径 |
| `CLAUDE_FILE_PATHS` | 正在修改的文件 |
| `CLAUDE_TOOL_INPUT` | 工具参数作为JSON |

### 安全钩子示例
```json
{
  "PreToolUse": [{
    "matcher": "Bash",
    "hooks": [{"type": "command", "command": "if echo \"$CLAUDE_TOOL_INPUT\" | grep -qE 'rm -rf|git push.*--force|:(){ :|:& };:'; then echo '危险命令被阻止！' && exit 2; fi"}]
  }]
}
```

## MCP集成

添加外部工具服务器用于数据库、API和服务：

```
# GitHub集成
terminal(command="claude mcp add -s user github -- npx @modelcontextprotocol/server-github", timeout=30)

# PostgreSQL查询
terminal(command="claude mcp add -s local postgres -- npx @anthropic-ai/server-postgres --connection-string postgresql://localhost/mydb", timeout=30)

# Puppeteer用于Web测试
terminal(command="claude mcp add puppeteer -- npx @anthropic-ai/server-puppeteer", timeout=30)
```

### MCP作用域
| 标志 | 作用域 | 存储 |
|------|-------|---------|
| `-s user` | 全局（所有项目） | `~/.claude.json` |
| `-s local` | 此项目（个人） | `.claude/settings.local.json`（git忽略） |
| `-s project` | 此项目（团队共享） | `.claude/settings.json`（git跟踪） |

### 打印/CI模式中的MCP
```
terminal(command="claude --bare -p '查询数据库' --mcp-config mcp-servers.json --strict-mcp-config", timeout=60)
```
`--strict-mcp-config`忽略所有MCP服务器，除了来自`--mcp-config`的服务器。

在聊天中引用MCP资源：`@github:issue://123`

### MCP限制和调优
- **工具描述:** 每个服务器的工具描述和服务器指令上限为2KB
- **结果大小:** 默认有上限；使用`maxResultSizeChars`注解允许最多**500K**字符用于大输出
- **输出令牌:** `export MAX_MCP_OUTPUT_TOKENS=50000` — 限制MCP服务器的输出以防止上下文泛滥
- **传输:** `stdio`（本地进程）、`http`（远程）、`sse`（服务器发送事件）

## 监控交互式会话

### 读取TUI状态
```
# 定期捕获以检查Claude是否仍在工作或等待输入
terminal(command="tmux capture-pane -t dev -p -S -10")
```

寻找这些指示器：
- 底部的`❯` = 等待您的输入（Claude已完成或正在提问）
- `●`行 = Claude正在积极使用工具（读取、写入、运行命令）
- `⏵⏵ bypass permissions on` = 状态栏显示权限模式
- `◐ medium · /effort` = 状态栏中的当前effort级别
- `ctrl+o to expand` = 工具输出被截断（可以交互式展开）

### 上下文窗口健康状态
在交互式模式中使用`/context`查看上下文使用情况的彩色网格。关键阈值：
- **< 70%** — 正常操作，全精度
- **70-85%** — 精度开始下降，考虑`/compact`
- **> 85%** — 幻觉风险显著增加，使用`/compact`或`/clear`

## 环境变量

| 变量 | 效果 |
|----------|--------|
| `ANTHROPIC_API_KEY` | API密钥用于认证（OAuth的替代方案） |
| `CLAUDE_CODE_EFFORT_LEVEL` | 默认effort：`low`、`medium`、`high`、`max`或`auto` |
| `MAX_THINKING_TOKENS` | 限制思考令牌（设置为`0`以完全禁用思考） |
| `MAX_MCP_OUTPUT_TOKENS` | 限制MCP服务器的输出（默认不同；设置例如`50000`） |
| `CLAUDE_CODE_NO_FLICKER=1` | 启用备用屏幕渲染以消除终端闪烁 |
| `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` | 从子进程中剥离凭据以提高安全性 |

## 成本和性能提示

1. **在打印模式中使用`--max-turns`**以防止失控循环。对于大多数任务，从5-10开始。
2. **使用`--max-budget-usd`**进行成本上限。注意：系统提示缓存创建的最低成本约为$0.05。
3. **使用`--effort low`**处理简单任务（更快、更便宜）。`high`或`max`用于复杂推理。
4. **使用`--bare`**用于CI/脚本编写，跳过插件/钩子发现开销。
5. **使用`--allowedTools`**限制为仅需要的工具（例如，仅`Read`用于审查）。
6. **在交互式会话中使用`/compact`**当上下文变大时。
7. **管道输入**而不是让Claude读取文件，当您只需要分析已知内容时。
8. **使用`--model haiku`**处理简单任务（更便宜），`--model opus`用于复杂多步骤工作。
9. **在打印模式中使用`--fallback-model haiku`**以优雅处理模型过载。
10. **为不同任务启动新会话** — 会话持续5小时；新鲜上下文更高效。
11. **在CI中使用`--no-session-persistence`**以避免在磁盘上积累保存的会话。

## 陷阱和注意事项

1. **交互式模式需要tmux** — Claude Code是一个完整的TUI应用。在Hermes终端中单独使用`pty=true`有效，但tmux为您提供`capture-pane`用于监控和`send-keys`用于输入，这对于编排至关重要。
2. **`--dangerously-skip-permissions`对话框默认为"不，退出"** — 您必须发送Down然后Enter接受。打印模式（`-p`）完全跳过此步骤。
3. **`--max-budget-usd`最低约为$0.05** — 仅系统提示缓存创建就花费这么多。设置更低将立即出错。
4. **`--max-turns`仅适用于打印模式** — 在交互式会话中被忽略。
5. **Claude可能使用`python`而不是`python3`** — 在没有`python`符号链接的系统上，Claude的bash命令将在第一次尝试时失败，但会自我纠正。
6. **会话恢复需要相同目录** — `--continue`查找当前工作目录中最新的会话。
7. **`--json-schema`需要足够的`--max-turns`** — Claude必须在生成结构化输出之前读取文件，这需要多轮。
8. **信任对话框仅每个目录出现一次** — 仅首次，然后缓存。
9. **后台tmux会话持久存在** — 完成后始终使用`tmux kill-session -t <name>`清理。
10. **斜杠命令（如`/commit`）仅在交互式模式中工作** — 在`-p`模式中，用自然语言描述任务。
11. **`--bare`跳过OAuth** — 需要`ANTHROPIC_API_KEY`环境变量或设置中的`apiKeyHelper`。
12. **上下文退化是真实的** — AI输出质量在上下文窗口使用率超过70%时可测量地下降。使用`/context`监控并主动使用`/compact`。

## Hermes代理规则

1. **对于单个任务首选打印模式（`-p`）** — 更干净，无对话框处理，结构化输出
2. **对多轮交互式工作使用tmux** — 编排TUI的唯一可靠方式
3. **始终设置`workdir`** — 让Claude专注于正确的项目目录
4. **在打印模式中设置`--max-turns`** — 防止无限循环和失控成本
5. **监控tmux会话** — 使用`tmux capture-pane -t <session> -p -S -50`检查进度
6. **寻找`❯`提示符** — 表示Claude正在等待输入（完成或提问）
7. **清理tmux会话** — 完成后终止它们以避免资源泄漏
8. **向用户报告结果** — 完成后，总结Claude做了什么以及更改了什么
9. **不要终止慢会话** — Claude可能正在进行多步骤工作；检查进度
10. **使用`--allowedTools`** — 将能力限制为任务实际需要的