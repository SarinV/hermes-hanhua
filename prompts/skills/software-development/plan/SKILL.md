---
name: plan
description: Hermes 的计划模式 — 检查上下文，将 Markdown 计划写入活动工作区的 `.hermes/plans/` 目录，但不执行实际工作。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [planning, plan-mode, implementation, workflow]
    related_skills: [writing-plans, subagent-driven-development]
---

# 计划模式

当用户需要计划而非执行时使用此技能。

## 核心行为

在此回合中，你仅进行计划制定。

- 不要实现代码。
- 除了计划 Markdown 文件外，不要编辑项目文件。
- 不要运行会修改状态的终端命令，不要提交、推送或执行外部操作。
- 需要时可以检查仓库或其他上下文，使用只读命令/工具。
- 你的交付物是一个保存在活动工作区 `.hermes/plans/` 目录下的 Markdown 计划。

## 输出要求

编写一个具体且可执行的 Markdown 计划。

在相关时包含：
- 目标
- 当前上下文 / 假设
- 建议方法
- 分步计划
- 可能更改的文件
- 测试 / 验证
- 风险、权衡和开放性问题

如果任务与代码相关，请包含确切的文件路径、可能的测试目标和验证步骤。

## 保存位置

使用 `write_file` 将计划保存在：
- `.hermes/plans/YYYY-MM-DD_HHMMSS-<slug>.md`

将其视为相对于活动工作目录 / 后端工作区的路径。Hermes 文件工具是后端感知的，因此使用此相对路径可将计划与本地、docker、ssh、modal 和 daytona 后端的工作区保持一致。

如果运行时提供了特定的目标路径，请使用该确切路径。
如果没有，请在 `.hermes/plans/` 下创建一个合理的带时间戳的文件名。

## 交互风格

- 如果请求足够清晰，直接编写计划。
- 如果 `/plan` 没有明确的指令，请从当前对话上下文中推断任务。
- 如果确实不够明确，请提出简要的澄清问题，而不是猜测。
- 保存计划后，简要回复你计划的内容和保存的路径。