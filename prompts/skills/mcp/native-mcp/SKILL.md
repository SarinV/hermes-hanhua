---
name: native-mcp
description: 内置的MCP（模型上下文协议）客户端，可连接到外部MCP服务器，发现其工具，并将它们注册为Hermes Agent的原生工具。支持stdio和HTTP传输，具有自动重连、安全过滤和零配置工具注入功能。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [MCP, Tools, Integrations]
    related_skills: [mcporter]
---

# 原生MCP客户端

Hermes Agent内置了一个MCP客户端，可在启动时连接到MCP服务器，发现其工具，并将它们作为一等工具供代理直接调用。无需桥接CLI——来自MCP服务器的工具会与内置工具（如`terminal`、`read_file`等）一同出现。

## 何时使用

在以下情况下使用此功能：
- 连接到MCP服务器并从Hermes Agent内部使用其工具
- 通过MCP添加外部能力（文件系统访问、GitHub、数据库、API）
- 运行本地基于stdio的MCP服务器（npx、uvx或任何命令）
- 连接到远程HTTP/StreamableHTTP MCP服务器
- 让MCP工具自动发现并在每次对话中可用

对于临时、一次性的MCP工具调用（无需配置任何内容），请改用`mcporter`技能。

## 先决条件

- **mcp Python包**——可选依赖项；使用`pip install mcp`安装。如果未安装，MCP支持将静默禁用。
- **Node.js**——基于`npx`的MCP服务器（大多数社区服务器）所需
- **uv**——基于`uvx`的MCP服务器（基于Python的服务器）所需

安装MCP SDK：

```bash
pip install mcp
# 或者，如果使用uv：
uv pip install mcp
```

## 快速开始

将MCP服务器添加到`~/.hermes/config.yaml`中的`mcp_servers`键下：

```yaml
mcp_servers:
  time:
    command: "uvx"
    args: ["mcp-server-time"]
```

重启Hermes Agent。启动时它将：
1. 连接到服务器
2. 发现可用工具
3. 使用前缀`mcp_time_*`注册它们
4. 将它们注入所有平台工具集

然后您就可以自然地使用这些工具——只需让代理获取当前时间。

## 配置参考

`mcp_servers`下的每个条目都是一个服务器名称到其配置的映射。有两种传输类型：**stdio**（基于命令）和**HTTP**（基于URL）。

### Stdio传输（command + args）

```yaml
mcp_servers:
  server_name:
    command: "npx"             # （必需）要运行的可执行文件
    args: ["-y", "pkg-name"]   # （可选）命令参数，默认：[]
    env:                       # （可选）子进程的环境变量
      SOME_API_KEY: "value"
    timeout: 120               # （可选）每次工具调用的超时时间（秒），默认：120
    connect_timeout: 60        # （可选）初始连接超时时间（秒），默认：60
```

### HTTP传输（url）

```yaml
mcp_servers:
  server_name:
    url: "https://my-server.example.com/mcp"   # （必需）服务器URL
    headers:                                     # （可选）HTTP头
      Authorization: "Bearer sk-..."
    timeout: 180               # （可选）每次工具调用的超时时间（秒），默认：120
    connect_timeout: 60        # （可选）初始连接超时时间（秒），默认：60
```

### 所有配置选项

| 选项            | 类型   | 默认值 | 描述                                       |
|-------------------|--------|---------|---------------------------------------------------|
| `command`         | string | --      | 要运行的可执行文件（stdio传输，必需）     |
| `args`            | list   | `[]`    | 传递给命令的参数                   |
| `env`             | dict   | `{}`    | 子进程的额外环境变量    |
| `url`             | string | --      | 服务器URL（HTTP传输，必需）             |
| `headers`         | dict   | `{}`    | 每次请求发送的HTTP头              |
| `timeout`         | int    | `120`   | 每次工具调用的超时时间（秒）                  |
| `connect_timeout` | int    | `60`    | 初始连接和发现的超时时间      |

注意：服务器配置必须包含`command`（stdio）或`url`（HTTP）之一，不能同时包含两者。

## 工作原理

### 启动时发现

当Hermes Agent启动时，`discover_mcp_tools()`在工具初始化期间被调用：

1. 从`~/.hermes/config.yaml`读取`mcp_servers`
2. 对于每个服务器，在专用的后台事件循环中生成连接
3. 初始化MCP会话并调用`list_tools()`以发现可用工具
4. 在Hermes工具注册表中注册每个工具

### 工具命名约定

MCP工具使用以下命名模式注册：

```
mcp_{server_name}_{tool_name}
```

名称中的连字符和点号被替换为下划线，以兼容LLM API。

示例：
- 服务器`filesystem`，工具`read_file` → `mcp_filesystem_read_file`
- 服务器`github`，工具`list-issues` → `mcp_github_list_issues`
- 服务器`my-api`，工具`fetch.data` → `mcp_my_api_fetch_data`

### 自动注入

发现后，MCP工具会自动注入所有`hermes-*`平台工具集（CLI、Discord、Telegram等）。这意味着MCP工具无需任何额外配置即可在每次对话中使用。

### 连接生命周期

- 每个服务器作为长期运行的asyncio任务在后台守护线程中运行
- 连接在代理进程的整个生命周期内持续存在
- 如果连接断开，会自动进行指数退避重连（最多5次重试，最大退避60秒）
- 代理关闭时，所有连接都会优雅关闭

### 幂等性

`discover_mcp_tools()`是幂等的——多次调用只会连接到尚未连接的服务器。失败的服务器在后续调用中会重试。

## 传输类型

### Stdio传输

最常见的传输方式。Hermes将MCP服务器作为子进程启动，并通过stdin/stdout进行通信。

```yaml
mcp_servers:
  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/home/user/projects"]
```

子进程继承**过滤后**的环境（见下文安全部分）加上您在`env`中指定的任何变量。

### HTTP / StreamableHTTP传输

用于远程或共享的MCP服务器。需要`mcp`包包含HTTP客户端支持（`mcp.client.streamable_http`）。

```yaml
mcp_servers:
  remote_api:
    url: "https://mcp.example.com/mcp"
    headers:
      Authorization: "Bearer sk-..."
```

如果您的`mcp`版本中没有HTTP支持，服务器将因ImportError而失败，其他服务器将继续正常运行。

## 安全性

### 环境变量过滤

对于stdio服务器，Hermes**不会**将完整的shell环境传递给MCP子进程。只继承安全的基础变量：

- `PATH`、`HOME`、`USER`、`LANG`、`LC_ALL`、`TERM`、`SHELL`、`TMPDIR`
- 任何`XDG_*`变量

所有其他环境变量（API密钥、令牌、密钥）都被排除，除非您通过`env`配置键显式添加它们。这可以防止凭据意外泄漏给不受信任的MCP服务器。

```yaml
mcp_servers:
  github:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-github"]
    env:
      # 只有此令牌会传递给子进程
      GITHUB_PERSONAL_ACCESS_TOKEN: "ghp_..."
```

### 错误消息中的凭据脱敏

如果MCP工具调用失败，错误消息中的任何类似凭据的模式都会在显示给LLM之前自动脱敏。这包括：

- GitHub PAT（`ghp_...`）
- OpenAI风格密钥（`sk-...`）
- Bearer令牌
- 通用`token=`、`key=`、`API_KEY=`、`password=`、`secret=`模式

## 故障排除

### "MCP SDK不可用——跳过MCP工具发现"

未安装`mcp` Python包。安装它：

```bash
pip install mcp
```

### "未配置MCP服务器"

`~/.hermes/config.yaml`中没有`mcp_servers`键，或为空。至少添加一个服务器。

### "无法连接到MCP服务器'X'"

常见原因：
- **命令未找到**：`command`二进制文件不在PATH上。确保安装了`npx`、`uvx`或相关命令。
- **包未找到**：对于npx服务器，npm包可能不存在或可能需要`-y`参数来自动安装。
- **超时**：服务器启动时间过长。增加`connect_timeout`。
- **端口冲突**：对于HTTP服务器，URL可能无法访问。

### "MCP服务器'X'需要HTTP传输，但mcp.client.streamable_http不可用"

您的`mcp`包版本不包含HTTP客户端支持。升级：

```bash
pip install --upgrade mcp
```

### 工具未出现

- 检查服务器是否列在`mcp_servers`下（而不是`mcp`或`servers`）
- 确保YAML缩进正确
- 查看Hermes Agent启动日志中的连接消息
- 工具名称以`mcp_{server}_{tool}`为前缀——查找该模式

### 连接持续断开

客户端最多重试5次，采用指数退避（1秒、2秒、4秒、8秒、16秒，上限60秒）。如果服务器根本不可达，则在5次尝试后放弃。检查服务器进程和网络连接。

## 示例

### 时间服务器（uvx）

```yaml
mcp_servers:
  time:
    command: "uvx"
    args: ["mcp-server-time"]
```

注册工具如`mcp_time_get_current_time`。

### 文件系统服务器（npx）

```yaml
mcp_servers:
  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/home/user/documents"]
    timeout: 30
```

注册工具如`mcp_filesystem_read_file`、`mcp_filesystem_write_file`、`mcp_filesystem_list_directory`。

### 带身份验证的GitHub服务器

```yaml
mcp_servers:
  github:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-github"]
    env:
      GITHUB_PERSONAL_ACCESS_TOKEN: "ghp_xxxxxxxxxxxxxxxxxxxx"
    timeout: 60
```

注册工具如`mcp_github_list_issues`、`mcp_github_create_pull_request`等。

### 远程HTTP服务器

```yaml
mcp_servers:
  company_api:
    url: "https://mcp.mycompany.com/v1/mcp"
    headers:
      Authorization: "Bearer sk-xxxxxxxxxxxxxxxxxxxx"
      X-Team-Id: "engineering"
    timeout: 180
    connect_timeout: 30
```

### 多个服务器

```yaml
mcp_servers:
  time:
    command: "uvx"
    args: ["mcp-server-time"]

  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"]

  github:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-github"]
    env:
      GITHUB_PERSONAL_ACCESS_TOKEN: "ghp_xxxxxxxxxxxxxxxxxxxx"

  company_api:
    url: "https://mcp.internal.company.com/mcp"
    headers:
      Authorization: "Bearer sk-xxxxxxxxxxxxxxxxxxxx"
    timeout: 300
```

所有服务器的所有工具都同时注册并可用。每个服务器的工具都以其名称作为前缀，以避免冲突。

## 采样（服务器发起的LLM请求）

Hermes支持MCP的`sampling/createMessage`能力——MCP服务器可以在工具执行期间通过代理请求LLM补全。这实现了代理在环的工作流（数据分析、内容生成、决策制定）。

采样**默认启用**。按服务器配置：

```yaml
mcp_servers:
  my_server:
    command: "npx"
    args: ["-y", "my-mcp-server"]
    sampling:
      enabled: true           # 默认：true
      model: "gemini-3-flash" # 模型覆盖（可选）
      max_tokens_cap: 4096    # 每次请求的最大令牌数
      timeout: 30             # LLM调用超时（秒）
      max_rpm: 10             # 每分钟最大请求数
      allowed_models: []      # 模型白名单（空 = 全部）
      max_tool_rounds: 5      # 工具循环限制（0 = 禁用）
      log_level: "info"       # 审计详细程度
```

服务器还可以在采样请求中包含`tools`，以实现多轮工具增强的工作流。`max_tool_rounds`配置可防止无限工具循环。每个服务器的审计指标（请求数、错误数、令牌数、工具使用次数）通过`get_mcp_status()`跟踪。

对于不受信任的服务器，使用`sampling: { enabled: false }`禁用采样。

## 注意事项

- MCP工具从代理的角度看是同步调用的，但在专用的后台事件循环上异步运行
- 工具结果以JSON格式返回，要么是`{"result": "..."}`，要么是`{"error": "..."}`
- 原生MCP客户端独立于`mcporter`——您可以同时使用两者
- 服务器连接是持久的，并在同一代理进程中的所有对话之间共享
- 添加或删除服务器需要重启代理（目前不支持热重载）
