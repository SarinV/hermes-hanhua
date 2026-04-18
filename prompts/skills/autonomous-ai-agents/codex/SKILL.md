---
name: codex
description: 通过OpenAI Codex CLI代理委托编码任务。用于构建功能、重构、PR审查和批量问题修复。需要codex CLI和git仓库。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [Coding-Agent, Codex, OpenAI, Code-Review, Refactoring]
    related_skills: [claude-code, hermes-agent]
---

# Codex CLI

通过Hermes终端委托编码任务给[Codex](https://github.com/openai/codex)。Codex是OpenAI的自主编码代理CLI。

## 前提条件

- 已安装Codex：`npm install -g @openai/codex`
- 已配置OpenAI API密钥
- **必须在git仓库内运行** — Codex拒绝在仓库外运行
- 在终端调用中使用`pty=true` — Codex是交互式终端应用

## 一次性任务

```
terminal(command="codex exec 'Add dark mode toggle to settings'", workdir="~/project", pty=true)
```

对于临时工作（Codex需要git仓库）：
```
terminal(command="cd $(mktemp -d) && git init && codex exec 'Build a snake game in Python'", pty=true)
```

## 后台模式（长任务）

```
# 在后台启动并启用PTY
terminal(command="codex exec --full-auto 'Refactor the auth module'", workdir="~/project", background=true, pty=true)
# 返回session_id

# 监控进度
process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")

# 如果Codex询问问题，发送输入
process(action="submit", session_id="<id>", data="yes")

# 如果需要，终止进程
process(action="kill", session_id="<id>")
```

## 关键标志

| 标志 | 效果 |
|------|--------|
| `exec "prompt"` | 一次性执行，完成后退出 |
| `--full-auto` | 沙盒化但自动批准工作空间内的文件更改 |
| `--yolo` | 无沙盒，无批准（最快，最危险） |

## PR审查

克隆到临时目录进行安全审查：

```
terminal(command="REVIEW=$(mktemp -d) && git clone https://github.com/user/repo.git $REVIEW && cd $REVIEW && gh pr checkout 42 && codex review --base origin/main", pty=true)
```

## 使用工作树进行并行问题修复

```
# 创建工作树
terminal(command="git worktree add -b fix/issue-78 /tmp/issue-78 main", workdir="~/project")
terminal(command="git worktree add -b fix/issue-99 /tmp/issue-99 main", workdir="~/project")

# 在每个工作树中启动Codex
terminal(command="codex --yolo exec 'Fix issue #78: <description>. Commit when done.'", workdir="/tmp/issue-78", background=true, pty=true)
terminal(command="codex --yolo exec 'Fix issue #99: <description>. Commit when done.'", workdir="/tmp/issue-99", background=true, pty=true)

# 监控
process(action="list")

# 完成后，推送并创建PR
terminal(command="cd /tmp/issue-78 && git push -u origin fix/issue-78")
terminal(command="gh pr create --repo user/repo --head fix/issue-78 --title 'fix: ...' --body '...'")

# 清理
terminal(command="git worktree remove /tmp/issue-78", workdir="~/project")
```

## 批量PR审查

```
# 获取所有PR引用
terminal(command="git fetch origin '+refs/pull/*/head:refs/remotes/origin/pr/*'", workdir="~/project")

# 并行审查多个PR
terminal(command="codex exec 'Review PR #86. git diff origin/main...origin/pr/86'", workdir="~/project", background=true, pty=true)
terminal(command="codex exec 'Review PR #87. git diff origin/main...origin/pr/87'", workdir="~/project", background=true, pty=true)

# 发布结果
terminal(command="gh pr comment 86 --body '<review>'", workdir="~/project")
```

## 规则

1. **始终使用`pty=true`** — Codex是交互式终端应用，没有PTY会挂起
2. **需要Git仓库** — Codex不会在git目录外运行。对于临时工作，使用`mktemp -d && git init`
3. **一次性任务使用`exec`** — `codex exec "prompt"`运行并干净退出
4. **构建使用`--full-auto`** — 在沙盒内自动批准更改
5. **长任务使用后台模式** — 使用`background=true`并通过`process`工具监控
6. **不要干扰** — 使用`poll`/`log`监控，对长任务保持耐心
7. **并行运行没问题** — 对于批量工作，可以同时运行多个Codex进程
