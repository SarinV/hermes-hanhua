---
name: jupyter-live-kernel
description: >
  通过 hamelnb 使用实时 Jupyter 内核进行有状态的、迭代式的 Python 执行。
  当任务涉及探索、迭代或检查中间结果时加载此技能——包括数据科学、机器学习实验、API 探索或逐步构建复杂代码。
  使用终端对实时 Jupyter 内核运行 CLI 命令。无需新工具。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [jupyter, notebook, repl, data-science, exploration, iterative]
    category: data-science
---

# Jupyter 实时内核 (hamelnb)

为您提供通过实时 Jupyter 内核的**有状态 Python REPL**。变量在多次执行之间保持持久性。
当您需要逐步构建状态、探索 API、检查 DataFrame 或迭代复杂代码时，请使用此技能而不是 `execute_code`。

## 何时使用此技能 vs 其他工具

| 工具 | 使用场景 |
|------|----------|
| **此技能** | 迭代式探索、跨步骤的状态保持、数据科学、机器学习、"让我试试这个并检查" |
| `execute_code` | 需要 hermes 工具访问（web_search、文件操作）的一次性脚本。无状态。 |
| `terminal` | Shell 命令、构建、安装、git、进程管理 |

**经验法则：** 如果您希望为任务使用 Jupyter notebook，请使用此技能。

## 先决条件

1. **必须安装 uv**（检查：`which uv`）
2. **必须安装 JupyterLab**：`uv tool install jupyterlab`
3. 必须运行 Jupyter 服务器（见下方设置）

## 设置

hamelnb 脚本位置：
```
SCRIPT="$HOME/.agent-skills/hamelnb/skills/jupyter-live-kernel/scripts/jupyter_live_kernel.py"
```

如果尚未克隆：
```
git clone https://github.com/hamelsmu/hamelnb.git ~/.agent-skills/hamelnb
```

### 启动 JupyterLab

检查是否已有服务器在运行：
```
uv run "$SCRIPT" servers
```

如果未找到服务器，启动一个：
```
jupyter-lab --no-browser --port=8888 --notebook-dir=$HOME/notebooks \
  --IdentityProvider.token='' --ServerApp.password='' > /tmp/jupyter.log 2>&1 &
sleep 3
```

注意：为本地代理访问禁用了令牌/密码。服务器以无头模式运行。

### 为 REPL 使用创建 Notebook

如果您只需要 REPL（没有现有的 notebook），创建一个最小的 notebook 文件：
```
mkdir -p ~/notebooks
```
编写一个包含一个空代码单元格的最小 .ipynb JSON 文件，然后通过 Jupyter REST API 启动内核会话：
```
curl -s -X POST http://127.0.0.1:8888/api/sessions \
  -H "Content-Type: application/json" \
  -d '{"path":"scratch.ipynb","type":"notebook","name":"scratch.ipynb","kernel":{"name":"python3"}}'
```

## 核心工作流程

所有命令都返回结构化 JSON。始终使用 `--compact` 以节省令牌。

### 1. 发现服务器和 notebook

```
uv run "$SCRIPT" servers --compact
uv run "$SCRIPT" notebooks --compact
```

### 2. 执行代码（主要操作）

```
uv run "$SCRIPT" execute --path <notebook.ipynb> --code '<python code>' --compact
```

状态在多次 execute 调用之间保持持久性。变量、导入、对象都会保留。

多行代码使用 $'...' 引用：
```
uv run "$SCRIPT" execute --path scratch.ipynb --code $'import os\nfiles = os.listdir(".")\nprint(f"Found {len(files)} files")' --compact
```

### 3. 检查实时变量

```
uv run "$SCRIPT" variables --path <notebook.ipynb> list --compact
uv run "$SCRIPT" variables --path <notebook.ipynb> preview --name <varname> --compact
```

### 4. 编辑 notebook 单元格

```
# 查看当前单元格
uv run "$SCRIPT" contents --path <notebook.ipynb> --compact

# 插入新单元格
uv run "$SCRIPT" edit --path <notebook.ipynb> insert \
  --at-index <N> --cell-type code --source '<code>' --compact

# 替换单元格源代码（使用 contents 输出中的 cell-id）
uv run "$SCRIPT" edit --path <notebook.ipynb> replace-source \
  --cell-id <id> --source '<new code>' --compact

# 删除单元格
uv run "$SCRIPT" edit --path <notebook.ipynb> delete --cell-id <id> --compact
```

### 5. 验证（重启 + 运行全部）

仅当用户要求进行干净验证或您需要确认 notebook 从头到尾运行时使用：

```
uv run "$SCRIPT" restart-run-all --path <notebook.ipynb> --save-outputs --compact
```

## 实践经验技巧

1. **服务器启动后的首次执行可能会超时**——内核需要一点时间来初始化。如果遇到超时，只需重试。

2. **内核的 Python 是 JupyterLab 的 Python**——包必须安装在该环境中。如果需要额外的包，请先将其安装到 JupyterLab 工具环境中。

3. **--compact 标志可显著节省令牌**——始终使用它。没有此标志时，JSON 输出可能非常冗长。

4. **对于纯 REPL 使用**，创建一个 scratch.ipynb 并且不必费心进行单元格编辑。只需重复使用 `execute`。

5. **参数顺序很重要**——像 `--path` 这样的子命令标志位于子子命令之前。例如：`variables --path nb.ipynb list` 而不是 `variables list --path nb.ipynb`。

6. **如果会话尚不存在**，您需要通过 REST API 启动一个（见设置部分）。没有实时内核会话，工具无法执行。

7. **错误以 JSON 形式返回**并包含回溯——阅读 `ename` 和 `evalue` 字段以了解出错原因。

8. **偶尔的 websocket 超时**——某些操作可能在第一次尝试时超时，尤其是在内核重启后。在升级问题之前重试一次。

## 超时默认值

脚本每个执行有 30 秒的默认超时。对于长时间运行的操作，传递 `--timeout 120`。对于初始设置或繁重计算，使用慷慨的超时时间（60+）。
