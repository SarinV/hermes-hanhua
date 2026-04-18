---
name: writing-plans
description: 当您有需要多步骤任务的规格说明或需求时使用。创建包含小粒度任务、精确文件路径和完整代码示例的全面实施计划。
version: 1.1.0
author: Hermes Agent (adapted from obra/superpowers)
license: MIT
metadata:
  hermes:
    tags: [planning, design, implementation, workflow, documentation]
    related_skills: [subagent-driven-development, test-driven-development, requesting-code-review]
---

# 编写实施计划

## 概述

编写全面的实施计划，假设实施者对代码库零了解且品味存疑。记录他们需要的一切：要修改的文件、完整代码、测试命令、需要检查的文档、验证方法。给他们小粒度的任务。遵循DRY、YAGNI、TDD原则。频繁提交。

假设实施者是熟练的开发人员，但对工具集或问题领域几乎一无所知。假设他们不太了解良好的测试设计。

**核心原则：** 好的计划让实施变得显而易见。如果有人需要猜测，那么计划就是不完整的。

## 何时使用

**在以下情况前始终使用：**
- 实施多步骤功能
- 分解复杂需求
- 通过子代理驱动开发委派给子代理

**不要跳过的情况：**
- 功能看似简单（假设会导致错误）
- 您计划自己实施（未来的您需要指导）
- 独自工作（文档很重要）

## 小粒度任务粒度

**每个任务 = 2-5分钟的专注工作。**

每个步骤都是一个动作：
- "编写失败的测试" — 步骤
- "运行测试确保失败" — 步骤
- "实现使测试通过的最小代码" — 步骤
- "运行测试确保通过" — 步骤
- "提交" — 步骤

**太大：**
```markdown
### 任务 1: 构建认证系统
[5个文件中的50行代码]
```

**合适大小：**
```markdown
### 任务 1: 创建带email字段的User模型
[10行，1个文件]

### 任务 2: 向User添加密码哈希字段
[8行，1个文件]

### 任务 3: 创建密码哈希工具
[15行，1个文件]
```

## 计划文档结构

### 头部（必需）

每个计划必须以下列内容开头：

```markdown
# [功能名称] 实施计划

> **给Hermes的提示：** 使用子代理驱动开发技能按任务实施此计划。

**目标：** [一句话描述构建的内容]

**架构：** [2-3句话描述方法]

**技术栈：** [关键技术/库]

---
```

### 任务结构

每个任务遵循以下格式：

````markdown
### 任务 N: [描述性名称]

**目标：** 此任务完成的内容（一句话）

**文件：**
- 创建：`精确/路径/到/新文件.py`
- 修改：`精确/路径/到/现有文件.py:45-67`（如果知道行号）
- 测试：`测试/路径/到/测试文件.py`

**步骤 1: 编写失败的测试**

```python
def test_specific_behavior():
    result = function(input)
    assert result == expected
```

**步骤 2: 运行测试验证失败**

运行：`pytest tests/path/test.py::test_specific_behavior -v`
预期：失败 — "函数未定义"

**步骤 3: 编写最小实现**

```python
def function(input):
    return expected
```

**步骤 4: 运行测试验证通过**

运行：`pytest tests/path/test.py::test_specific_behavior -v`
预期：通过

**步骤 5: 提交**

```bash
git add tests/path/test.py src/path/file.py
git commit -m "feat: 添加特定功能"
```
````

## 编写流程

### 步骤 1: 理解需求

阅读并理解：
- 功能需求
- 设计文档或用户描述
- 验收标准
- 约束条件

### 步骤 2: 探索代码库

使用Hermes工具了解项目：

```python
# 了解项目结构
search_files("*.py", target="files", path="src/")

# 查看类似功能
search_files("similar_pattern", path="src/", file_glob="*.py")

# 检查现有测试
search_files("*.py", target="files", path="tests/")

# 阅读关键文件
read_file("src/app.py")
```

### 步骤 3: 设计方法

决定：
- 架构模式
- 文件组织
- 所需依赖
- 测试策略

### 步骤 4: 编写任务

按顺序创建任务：
1. 设置/基础设施
2. 核心功能（每个都使用TDD）
3. 边界情况
4. 集成
5. 清理/文档

### 步骤 5: 添加完整细节

为每个任务包含：
- **精确文件路径**（不是"配置文件"而是`src/config/settings.py`）
- **完整代码示例**（不是"添加验证"而是实际代码）
- **精确命令**及预期输出
- **验证步骤**证明任务有效

### 步骤 6: 审查计划

检查：
- [ ] 任务顺序合理且逻辑清晰
- [ ] 每个任务都是小粒度的（2-5分钟）
- [ ] 文件路径精确
- [ ] 代码示例完整（可复制粘贴）
- [ ] 命令精确且有预期输出
- [ ] 没有遗漏上下文
- [ ] 应用了DRY、YAGNI、TDD原则

### 步骤 7: 保存计划

```bash
mkdir -p docs/plans
# 将计划保存到 docs/plans/YYYY-MM-DD-功能名称.md
git add docs/plans/
git commit -m "docs: 添加[功能]的实施计划"
```

## 原则

### DRY（不要重复自己）

**不好：** 在3个地方复制粘贴验证
**好：** 提取验证函数，到处使用

### YAGNI（您不会需要它）

**不好：** 为未来需求添加"灵活性"
**好：** 只实现现在需要的

```python
# 不好 — YAGNI违规
class User:
    def __init__(self, name, email):
        self.name = name
        self.email = email
        self.preferences = {}  # 现在还不需要！
        self.metadata = {}     # 现在还不需要！

# 好 — YAGNI
class User:
    def __init__(self, name, email):
        self.name = name
        self.email = email
```

### TDD（测试驱动开发）

每个产生代码的任务都应包含完整的TDD周期：
1. 编写失败的测试
2. 运行验证失败
3. 编写最小代码
4. 运行验证通过

详情请参阅`test-driven-development`技能。

### 频繁提交

每个任务后提交：
```bash
git add [文件]
git commit -m "类型: 描述"
```

## 常见错误

### 模糊的任务

**不好：** "添加认证"
**好：** "创建带email和password_hash字段的User模型"

### 不完整的代码

**不好：** "步骤 1: 添加验证函数"
**好：** "步骤 1: 添加验证函数"后跟完整的函数代码

### 缺少验证

**不好：** "步骤 3: 测试是否有效"
**好：** "步骤 3: 运行`pytest tests/test_auth.py -v`，预期：3个通过"

### 缺少文件路径

**不好：** "创建模型文件"
**好：** "创建：`src/models/user.py`"

## 执行交接

保存计划后，提供执行方法：

**"计划已完成并保存。准备使用子代理驱动开发执行 — 我将为每个任务派遣一个新的子代理，并进行两阶段审查（规格符合性审查然后代码质量审查）。是否继续？"**

执行时，使用`subagent-driven-development`技能：
- 每个任务使用新的`delegate_task`并包含完整上下文
- 每个任务后进行规格符合性审查
- 规格通过后进行代码质量审查
- 只有两个审查都通过时才继续

## 记住

```
小粒度任务（每个2-5分钟）
精确文件路径
完整代码（可复制粘贴）
精确命令及预期输出
验证步骤
DRY、YAGNI、TDD
频繁提交
```

**好的计划让实施变得显而易见。**
