---
name: llm-wiki
description: "Karpathy的LLM维基——构建和维护一个持久化、相互链接的Markdown知识库。摄入来源、查询编译知识，并检查一致性。"
version: 2.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [wiki, knowledge-base, research, notes, markdown, rag-alternative]
    category: research
    related_skills: [obsidian, arxiv, agentic-research-ideas]
---

# Karpathy的LLM维基

构建和维护一个持久化、复合增长的知识库，作为相互链接的Markdown文件。
基于[Andrej Karpathy的LLM维基模式](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)。

与传统RAG（每次查询都从头重新发现知识）不同，维基
一次性编译知识并保持更新。交叉引用已经存在。
矛盾已经标记。综合反映了所有摄入的内容。

**分工：** 人类策划来源并指导分析。智能体
总结、交叉引用、归档并维护一致性。

## 何时激活此技能

在以下情况下使用此技能：
- 用户要求创建、构建或启动维基或知识库
- 用户要求摄入、添加或处理来源到他们的维基中
- 用户提出问题且配置路径下存在现有维基
- 用户要求检查、审计或健康检查他们的维基
- 在研究上下文中提及他们的维基、知识库或"笔记"

## 维基位置

**位置：** 通过`WIKI_PATH`环境变量设置（例如在`~/.hermes/.env`中）。

如果未设置，默认为`~/wiki`。

```bash
WIKI="${WIKI_PATH:-$HOME/wiki}"
```

维基只是一个Markdown文件的目录——在Obsidian、VS Code或
任何编辑器中打开。无需数据库，无需特殊工具。

## 架构：三层结构

```
wiki/
├── SCHEMA.md           # 约定、结构规则、领域配置
├── index.md            # 分节内容目录，包含一行摘要
├── log.md              # 按时间顺序的操作日志（仅追加，每年轮换）
├── raw/                # 第1层：不可变的原始材料
│   ├── articles/       # 网络文章、剪报
│   ├── papers/         # PDF、arxiv论文
│   ├── transcripts/    # 会议记录、访谈
│   └── assets/         # 来源引用的图片、图表
├── entities/           # 第2层：实体页面（人物、组织、产品、模型）
├── concepts/           # 第2层：概念/主题页面
├── comparisons/        # 第2层：并排分析
└── queries/            # 第2层：值得保存的归档查询结果
```

**第1层——原始来源：** 不可变。智能体读取但从不修改这些。
**第2层——维基：** 智能体拥有的Markdown文件。由智能体创建、更新和
交叉引用。
**第3层——模式：** `SCHEMA.md`定义结构、约定和标签分类法。

## 恢复现有维基（关键——每次会话都要执行）

当用户有现有维基时，**在执行任何操作前始终先定位自己**：

① **阅读`SCHEMA.md`**——了解领域、约定和标签分类法。
② **阅读`index.md`**——了解存在哪些页面及其摘要。
③ **扫描最近的`log.md`**——阅读最后20-30条条目以了解最近活动。

```bash
WIKI="${WIKI_PATH:-$HOME/wiki}"
# 会话开始时的定位读取
read_file "$WIKI/SCHEMA.md"
read_file "$WIKI/index.md"
read_file "$WIKI/log.md" offset=<last 30 lines>
```

只有在定位之后才应该摄入、查询或检查。这可以防止：
- 为已存在的实体创建重复页面
- 错过与现有内容的交叉引用
- 违反模式的约定
- 重复已记录的工作

对于大型维基（100+页面），在创建任何新内容之前，
也快速运行`search_files`搜索相关主题。

## 初始化新维基

当用户要求创建或启动维基时：

1. 确定维基路径（从`$WIKI_PATH`环境变量，或询问用户；默认`~/wiki`）
2. 创建上述目录结构
3. 询问用户维基涵盖的领域——要具体
4. 编写针对领域定制的`SCHEMA.md`（见下方模板）
5. 编写初始`index.md`，包含分节标题
6. 编写初始`log.md`，包含创建条目
7. 确认维基已就绪，并建议首批要摄入的来源

### SCHEMA.md模板

适应用户的领域。模式约束智能体行为并确保一致性：

```markdown
# 维基模式

## 领域
[此维基涵盖的内容——例如，"AI/ML研究"、"个人健康"、"创业情报"]

## 约定
- 文件名：小写，连字符，无空格（例如`transformer-architecture.md`）
- 每个维基页面以YAML frontmatter开头（见下文）
- 使用`[[wikilinks]]`在页面之间链接（每个页面至少2个出站链接）
- 更新页面时，始终更新`updated`日期
- 每个新页面必须添加到`index.md`的正确部分下
- 每个操作必须追加到`log.md`

## Frontmatter
  ```yaml
  ---
  title: 页面标题
  created: YYYY-MM-DD
  updated: YYYY-MM-DD
  type: entity | concept | comparison | query | summary
  tags: [来自下方分类法]
  sources: [raw/articles/来源名称.md]
  ---
  ```

## 标签分类法
[为领域定义10-20个顶级标签。在使用前在此处添加新标签。]

AI/ML示例：
- 模型：model, architecture, benchmark, training
- 人物/组织：person, company, lab, open-source
- 技术：optimization, fine-tuning, inference, alignment, data
- 元：comparison, timeline, controversy, prediction

规则：页面上的每个标签必须出现在此分类法中。如果需要新标签，
先在此处添加，然后使用。这可以防止标签蔓延。

## 页面阈值
- **创建页面**：当实体/概念出现在2+个来源中，或是一个来源的核心内容时
- **添加到现有页面**：当来源提及已涵盖的内容时
- **不要创建页面**：对于提及、次要细节或领域外内容
- **拆分页面**：当超过约200行时——分解为子主题并交叉链接
- **归档页面**：当内容完全被取代时——移动到`_archive/`，从索引中移除

## 实体页面
每个重要实体一个页面。包括：
- 概述/是什么
- 关键事实和日期
- 与其他实体的关系（[[wikilinks]]）
- 来源引用

## 概念页面
每个概念或主题一个页面。包括：
- 定义/解释
- 当前知识状态
- 开放问题或辩论
- 相关概念（[[wikilinks]]）

## 比较页面
并排分析。包括：
- 比较内容和原因
- 比较维度（首选表格格式）
- 结论或综合
- 来源

## 更新策略
当新信息与现有内容冲突时：
1. 检查日期——较新的来源通常取代较旧的
2. 如果确实矛盾，用日期和来源注明两种立场
3. 在frontmatter中标记矛盾：`contradictions: [页面名称]`
4. 在检查报告中标记供用户审查
```

### index.md模板

索引按类型分节。每个条目是一行：wikilink + 摘要。

```markdown
# 维基索引

> 内容目录。每个维基页面按其类型列出，并附有一行摘要。
> 首先阅读此文件以查找任何查询的相关页面。
> 最后更新：YYYY-MM-DD | 总页面数：N

## 实体
<!-- 在部分内按字母顺序排列 -->

## 概念

## 比较

## 查询
```

**扩展规则：** 当任何部分超过50个条目时，按首字母或子领域拆分为子部分。
当索引总条目超过200个时，创建`_meta/topic-map.md`，按主题分组页面以便更快导航。

### log.md模板

```markdown
# 维基日志

> 所有维基操作的时间顺序记录。仅追加。
> 格式：`## [YYYY-MM-DD] 操作 | 主题`
> 操作：ingest, update, query, lint, create, archive, delete
> 当此文件超过500个条目时，轮换：重命名为log-YYYY.md，重新开始。

## [YYYY-MM-DD] create | 维基初始化
- 领域：[领域]
- 使用SCHEMA.md、index.md、log.md创建结构
```

## 核心操作

### 1. 摄入

当用户提供来源（URL、文件、粘贴）时，将其整合到维基中：

① **捕获原始来源：**
   - URL → 使用`web_extract`获取markdown，保存到`raw/articles/`
   - PDF → 使用`web_extract`（处理PDF），保存到`raw/papers/`
   - 粘贴文本 → 保存到适当的`raw/`子目录
   - 描述性命名文件：`raw/articles/karpathy-llm-wiki-2026.md`

② **与用户讨论要点**——什么有趣，对领域什么重要。
   （在自动化/cron上下文中跳过此步骤——直接继续。）

③ **检查已存在的内容**——搜索index.md并使用`search_files`查找
   提及的实体/概念的现有页面。这是增长中的维基与重复堆之间的区别。

④ **编写或更新维基页面：**
   - **新实体/概念：** 仅当满足SCHEMA.md中的页面阈值时才创建页面
     （2+个来源提及，或是一个来源的核心内容）
   - **现有页面：** 添加新信息，更新事实，更新`updated`日期。
     当新信息与现有内容矛盾时，遵循更新策略。
   - **交叉引用：** 每个新页面或更新页面必须通过`[[wikilinks]]`链接到至少2个其他
     页面。检查现有页面是否链接回来。
   - **标签：** 仅使用SCHEMA.md分类法中的标签

⑤ **更新导航：**
   - 将新页面添加到`index.md`的正确部分下，按字母顺序
   - 更新索引标题中的"总页面数"和"最后更新"日期
   - 追加到`log.md`：`## [YYYY-MM-DD] ingest | 来源标题`
   - 在日志条目中列出每个创建或更新的文件

⑥ **报告更改内容**——向用户列出每个创建或更新的文件。

单个来源可能触发5-15个维基页面的更新。这是正常的
且期望的——这是复合效应。

### 2. 查询

当用户询问关于维基领域的问题时：

① **阅读`index.md`**以识别相关页面。
② **对于100+页面的维基**，也使用`search_files`在所有`.md`文件中
   搜索关键术语——仅索引可能错过相关内容。
③ **阅读相关页面**使用`read_file`。
④ **从编译知识中综合答案**。引用你引用的维基页面：
   "基于[[页面-a]]和[[页面-b]]..."
⑤ **归档有价值的答案**——如果答案是一个实质性的比较、
   深度分析或新颖综合，在`queries/`或`comparisons/`中创建页面。
   不要归档琐碎的查找——只归档那些重新推导会很痛苦的答案。
⑥ **更新log.md**，包含查询以及是否已归档。

### 3. 检查

当用户要求检查、健康检查或审计维基时：

① **孤立页面：** 查找没有来自其他页面的入站`[[wikilinks]]`的页面。
```python
# 使用execute_code进行此操作——跨所有维基页面的程序化扫描
import os, re
from collections import defaultdict
wiki = "<WIKI_PATH>"
# 扫描entities/、concepts/、comparisons/、queries/中的所有.md文件
# 提取所有[[wikilinks]]——构建入站链接映射
# 入站链接为零的页面是孤立的
```

② **损坏的wikilinks：** 查找指向不存在的页面的`[[links]]`。

③ **索引完整性：** 每个维基页面都应出现在`index.md`中。比较
   文件系统与索引条目。

④ **Frontmatter验证：** 每个维基页面必须具有所有必需字段
   （title, created, updated, type, tags, sources）。标签必须在分类法中。

⑤ **过时内容：** `updated`日期比提及相同实体的最新来源
   早90天以上的页面。

⑥ **矛盾：** 同一主题但声称冲突的页面。查找
   共享标签/实体但陈述不同事实的页面。

⑦ **页面大小：** 标记超过200行的页面——拆分的候选。

⑧ **标签审计：** 列出所有使用中的标签，标记任何不在SCHEMA.md分类法中的标签。

⑨ **日志轮换：** 如果log.md超过500个条目，轮换它。

⑩ **报告发现**，包含具体文件路径和建议操作，按
   严重性分组（损坏链接 > 孤立页面 > 过时内容 > 样式问题）。

⑪ **追加到log.md：** `## [YYYY-MM-DD] lint | 发现N个问题`

## 使用维基

### 搜索

```bash
# 按内容查找页面
search_files "transformer" path="$WIKI" file_glob="*.md"

# 按文件名查找页面
search_files "*.md" target="files" path="$WIKI"

# 按标签查找页面
search_files "tags:.*alignment" path="$WIKI" file_glob="*.md"

# 最近活动
read_file "$WIKI/log.md" offset=<last 20 lines>
```

### 批量摄入

当一次摄入多个来源时，批量更新：
1. 首先读取所有来源
2. 识别所有来源中的所有实体和概念
3. 检查所有现有页面（一次搜索传递，而非N次）
4. 一次传递中创建/更新页面（避免冗余更新）
5. 最后更新一次index.md
6. 编写涵盖批量的单个日志条目

### 归档

当内容完全被取代或领域范围变化时：
1. 创建`_archive/`目录（如果不存在）
2. 将页面移动到`_archive/`，保留原始路径（例如`_archive/entities/old-page.md`）
3. 从`index.md`中移除
4. 更新任何链接到它的页面——将wikilink替换为纯文本+"（已归档）"
5. 记录归档操作

### Obsidian集成

维基目录开箱即用作为Obsidian保管库：
- `[[wikilinks]]`渲染为可点击链接
- 图形视图可视化知识网络
- YAML frontmatter支持Dataview查询
- `raw/assets/`文件夹保存通过`![[image.png]]`引用的图片

最佳实践：
- 将Obsidian的附件文件夹设置为`raw/assets/`
- 在Obsidian设置中启用"Wikilinks"（通常默认开启）
- 安装Dataview插件以进行查询，如`TABLE tags FROM "entities" WHERE contains(tags, "company")`

如果同时使用Obsidian技能和此技能，将`OBSIDIAN_VAULT_PATH`设置为
与维基路径相同的目录。

### Obsidian无头模式（服务器和无头机器）

在没有显示的机器上，使用`obsidian-headless`代替桌面应用。
它通过Obsidian同步同步保管库，无需GUI——非常适合在服务器上运行的智能体，
写入维基，而Obsidian桌面在另一台设备上读取。

**设置：**
```bash
# 需要Node.js 22+
npm install -g obsidian-headless

# 登录（需要具有同步订阅的Obsidian账户）
ob login --email <email> --password '<password>'

# 为维基创建远程保管库
ob sync-create-remote --name "LLM Wiki"

# 将维基目录连接到保管库
cd ~/wiki
ob sync-setup --vault "<vault-id>"

# 初始同步
ob sync

# 连续同步（前台——使用systemd进行后台）
ob sync --continuous
```

**通过systemd连续后台同步：**
```ini
# ~/.config/systemd/user/obsidian-wiki-sync.service
[Unit]
Description=Obsidian LLM Wiki Sync
After=network-online.target
Wants=network-online.target

[Service]
ExecStart=/path/to/ob sync --continuous
WorkingDirectory=/home/user/wiki
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
```

```bash
systemctl --user daemon-reload
systemctl --user enable --now obsidian-wiki-sync
# 启用linger以便同步在注销后继续：
sudo loginctl enable-linger $USER
```

这让智能体在服务器上写入`~/wiki`，而你在笔记本电脑/手机上
在Obsidian中浏览同一保管库——更改在几秒钟内出现。

## 陷阱

- **永远不要修改`raw/`中的文件**——来源是不可变的。更正放在维基页面中。
- **始终先定位**——在新会话中执行任何操作前阅读SCHEMA + index + 最近日志。
  跳过此操作会导致重复和错过交叉引用。
- **始终更新index.md和log.md**——跳过此操作会使维基退化。这些是
  导航骨干。
- **不要为提及创建页面**——遵循SCHEMA.md中的页面阈值。一个名字
  在脚注中出现一次并不值得创建实体页面。
- **不要创建没有交叉引用的页面**——孤立的页面是不可见的。每个页面必须
  链接到至少2个其他页面。
- **Frontmatter是必需的**——它支持搜索、过滤和过时检测。
- **标签必须来自分类法**——自由格式的标签会退化为噪音。先添加新标签到SCHEMA.md
  中，然后使用它们。
- **保持页面可快速浏览**——维基页面应在30秒内可读。拆分超过
  200行的页面。将详细分析移动到专门的深度分析页面。
- **批量更新前询问**——如果摄入会触及10+个现有页面，首先
  向用户确认范围。
- **轮换日志**——当log.md超过500个条目时，将其重命名为`log-YYYY.md`并重新开始。
  智能体应在检查期间检查日志大小。
- **明确处理矛盾**——不要静默覆盖。用日期注明两种声称，
  在frontmatter中标记，标记供用户审查。
