---
name: github-code-review
description: 通过分析git差异、在PR上留下内联评论以及执行彻底的推送前审查来审查代码变更。使用gh CLI或回退到git + GitHub REST API via curl。
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [GitHub, Code-Review, Pull-Requests, Git, Quality]
    related_skills: [github-auth, github-pr-workflow]
---

# GitHub 代码审查

在推送前审查本地变更，或审查GitHub上的开放PR。本技能大部分使用纯`git` — `gh`/`curl`分割仅影响PR级别的交互。

## 先决条件

- 已通过GitHub认证（参见`github-auth`技能）
- 在git仓库内

### 设置（用于PR交互）

```bash
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  AUTH="gh"
else
  AUTH="git"
  if [ -z "$GITHUB_TOKEN" ]; then
    if [ -f ~/.hermes/.env ] && grep -q "^GITHUB_TOKEN=" ~/.hermes/.env; then
      GITHUB_TOKEN=$(grep "^GITHUB_TOKEN=" ~/.hermes/.env | head -1 | cut -d= -f2 | tr -d '\n\r')
    elif grep -q "github.com" ~/.git-credentials 2>/dev/null; then
      GITHUB_TOKEN=$(grep "github.com" ~/.git-credentials 2>/dev/null | head -1 | sed 's|https://[^:]*:\([^@]*\)@.*|\1|')
    fi
  fi
fi

REMOTE_URL=$(git remote get-url origin)
OWNER_REPO=$(echo "$REMOTE_URL" | sed -E 's|.*github\.com[:/]||; s|\.git$||')
OWNER=$(echo "$OWNER_REPO" | cut -d/ -f1)
REPO=$(echo "$OWNER_REPO" | cut -d/ -f2)
```

---

## 1. 审查本地变更（推送前）

这是纯`git` — 随处可用，无需API。

### 获取差异

```bash
# 暂存的变更（将要提交的内容）
git diff --staged

# 与main分支的所有差异（PR将包含的内容）
git diff main...HEAD

# 仅文件名
git diff main...HEAD --name-only

# 统计摘要（每个文件的插入/删除）
git diff main...HEAD --stat
```

### 审查策略

1. **首先获取整体概览：**

```bash
git diff main...HEAD --stat
git log main..HEAD --oneline
```

2. **逐个文件审查** — 对变更的文件使用`read_file`获取完整上下文，并使用差异查看具体变更：

```bash
git diff main...HEAD -- src/auth/login.py
```

3. **检查常见问题：**

```bash
# 遗留的调试语句、TODOs、console.logs
git diff main...HEAD | grep -n "print(\|console\.log\|TODO\|FIXME\|HACK\|XXX\|debugger"

# 意外暂存的大文件
git diff main...HEAD --stat | sort -t'|' -k2 -rn | head -10

# 密钥或凭据模式
git diff main...HEAD | grep -in "password\|secret\|api_key\|token.*=\|private_key"

# 合并冲突标记
git diff main...HEAD | grep -n "<<<<<<\|>>>>>>\|======="
```

4. **向用户呈现结构化反馈**。

### 审查输出格式

审查本地变更时，按此结构呈现发现：

```
## 代码审查摘要

### 关键问题
- **src/auth.py:45** — SQL注入：用户输入直接传递给查询。
  建议：使用参数化查询。

### 警告
- **src/models/user.py:23** — 密码以明文存储。使用bcrypt或argon2。
- **src/api/routes.py:112** — 登录端点无限流限制。

### 建议
- **src/utils/helpers.py:8** — 与`src/core/utils.py:34`中的逻辑重复。合并。
- **tests/test_auth.py** — 缺少边缘情况：过期令牌测试。

### 良好之处
- 中间件层关注点分离清晰
- 主要路径测试覆盖良好
```

---

## 2. 审查GitHub上的拉取请求

### 查看PR详情

**使用gh：**

```bash
gh pr view 123
gh pr diff 123
gh pr diff 123 --name-only
```

**使用git + curl：**

```bash
PR_NUMBER=123

# 获取PR详情
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/pulls/$PR_NUMBER \
  | python3 -c "
import sys, json
pr = json.load(sys.stdin)
print(f\"Title: {pr['title']}\")
print(f\"Author: {pr['user']['login']}\")
print(f\"Branch: {pr['head']['ref']} -> {pr['base']['ref']}\")
print(f\"State: {pr['state']}\")
print(f\"Body:\n{pr['body']}\")"

# 列出变更的文件
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/pulls/$PR_NUMBER/files \
  | python3 -c "
import sys, json
for f in json.load(sys.stdin):
    print(f\"{f['status']:10} +{f['additions']:-4} -{f['deletions']:-4}  {f['filename']}\")"
```

### 本地检出PR进行完整审查

这适用于纯`git` — 无需`gh`：

```bash
# 获取PR分支并检出
git fetch origin pull/123/head:pr-123
git checkout pr-123

# 现在可以使用read_file、search_files、运行测试等

# 查看与基础分支的差异
git diff main...pr-123
```

**使用gh（快捷方式）：**

```bash
gh pr checkout 123
```

### 在PR上留下评论

**通用PR评论 — 使用gh：**

```bash
gh pr comment 123 --body "整体看起来不错，下面有一些建议。"
```

**通用PR评论 — 使用curl：**

```bash
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/issues/$PR_NUMBER/comments \
  -d '{"body": "整体看起来不错，下面有一些建议。"}'
```

### 留下内联审查评论

**单个内联评论 — 使用gh（通过API）：**

```bash
HEAD_SHA=$(gh pr view 123 --json headRefOid --jq '.headRefOid')

gh api repos/$OWNER/$REPO/pulls/123/comments \
  --method POST \
  -f body="这可以通过列表推导式简化。" \
  -f path="src/auth/login.py" \
  -f commit_id="$HEAD_SHA" \
  -f line=45 \
  -f side="RIGHT"
```

**单个内联评论 — 使用curl：**

```bash
# 获取头部提交SHA
HEAD_SHA=$(curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/pulls/$PR_NUMBER \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['head']['sha'])")

curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/pulls/$PR_NUMBER/comments \
  -d "{
    \"body\": \"这可以通过列表推导式简化。\",
    \"path\": \"src/auth/login.py\",
    \"commit_id\": \"$HEAD_SHA\",
    \"line\": 45,
    \"side\": \"RIGHT\"
  }"
```

### 提交正式审查（批准/请求更改）

**使用gh：**

```bash
gh pr review 123 --approve --body "LGTM！"
gh pr review 123 --request-changes --body "请查看内联评论。"
gh pr review 123 --comment --body "一些建议，没有阻塞性问题。"
```

**使用curl — 原子性提交的多评论审查：**

```bash
HEAD_SHA=$(curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/pulls/$PR_NUMBER \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['head']['sha'])")

curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/pulls/$PR_NUMBER/reviews \
  -d "{
    \"commit_id\": \"$HEAD_SHA\",
    \"event\": \"COMMENT\",
    \"body\": \"来自Hermes Agent的代码审查\",
    \"comments\": [
      {\"path\": \"src/auth.py\", \"line\": 45, \"body\": \"使用参数化查询防止SQL注入。\"},
      {\"path\": \"src/models/user.py\", \"line\": 23, \"body\": \"存储前使用bcrypt哈希密码。\"},
      {\"path\": \"tests/test_auth.py\", \"line\": 1, \"body\": \"添加过期令牌边缘情况测试。\"}
    ]
  }"
```

事件值：`"APPROVE"`、`"REQUEST_CHANGES"`、`"COMMENT"`

`line`字段指的是文件*新*版本中的行号。对于已删除的行，使用`"side": "LEFT"`。

---

## 3. 审查清单

执行代码审查（本地或PR）时，系统性地检查：

### 正确性
- 代码是否实现了其声称的功能？
- 边缘情况是否处理（空输入、null值、大数据、并发访问）？
- 错误路径是否优雅处理？

### 安全性
- 没有硬编码的密钥、凭据或API密钥
- 用户输入有输入验证
- 没有SQL注入、XSS或路径遍历
- 需要的地方有认证/授权检查

### 代码质量
- 清晰的命名（变量、函数、类）
- 没有不必要的复杂性或过早抽象
- DRY — 没有应该提取的重复逻辑
- 函数专注（单一职责）

### 测试
- 新代码路径是否测试？
- 主要路径和错误情况是否覆盖？
- 测试是否可读且可维护？

### 性能
- 没有N+1查询或不必要的循环
- 适当的地方有缓存
- 异步代码路径中没有阻塞操作

### 文档
- 公共API有文档
- 非显而易见的逻辑有解释"为什么"的注释
- 如果行为改变，README已更新

---

## 4. 推送前审查工作流

当用户要求你"审查代码"或"推送前检查"时：

1. `git diff main...HEAD --stat` — 查看变更范围
2. `git diff main...HEAD` — 阅读完整差异
3. 对于每个变更的文件，如果需要更多上下文，使用`read_file`
4. 应用上述清单
5. 以结构化格式呈现发现（关键问题/警告/建议/良好之处）
6. 如果发现关键问题，在用户推送前提供修复建议

---

## 5. PR审查工作流（端到端）

当用户要求你"审查PR #N"、"查看这个PR"或给你PR URL时，遵循此流程：

### 步骤1：设置环境

```bash
source "${HERMES_HOME:-$HOME/.hermes}/skills/github/github-auth/scripts/gh-env.sh"
# 或运行本技能顶部的内联设置块
```

### 步骤2：收集PR上下文

获取PR元数据、描述和变更文件列表，以便在深入代码前了解范围。

**使用gh：**
```bash
gh pr view 123
gh pr diff 123 --name-only
gh pr checks 123
```

**使用curl：**
```bash
PR_NUMBER=123

# PR详情（标题、作者、描述、分支）
curl -s -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER

# 带行数统计的变更文件
curl -s -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/files
```

### 步骤3：本地检出PR

这让你可以完全访问`read_file`、`search_files`以及运行测试的能力。

```bash
git fetch origin pull/$PR_NUMBER/head:pr-$PR_NUMBER
git checkout pr-$PR_NUMBER
```

### 步骤4：阅读差异并理解变更

```bash
# 与基础分支的完整差异
git diff main...HEAD

# 对于大型PR，逐个文件查看
git diff main...HEAD --name-only
# 然后对每个文件：
git diff main...HEAD -- path/to/file.py
```

对于每个变更的文件，使用`read_file`查看变更周围的完整上下文 — 仅靠差异可能会错过只有在周围代码中才可见的问题。

### 步骤5：本地运行自动化检查（如适用）

```bash
# 如果有测试套件，运行测试
python -m pytest 2>&1 | tail -20
# 或：npm test, cargo test, go test ./... 等

# 如果配置了linter，运行它
ruff check . 2>&1 | head -30
# 或：eslint, clippy 等
```

### 步骤6：应用审查清单（第3节）

遍历每个类别：正确性、安全性、代码质量、测试、性能、文档。

### 步骤7：将审查发布到GitHub

收集你的发现，并作为带有内联评论的正式审查提交。

**使用gh：**
```bash
# 如果没有问题 — 批准
gh pr review $PR_NUMBER --approve --body "由Hermes Agent审查。代码看起来干净 — 测试覆盖良好，没有安全问题。"

# 如果发现问题 — 请求更改并附带内联评论
gh pr review $PR_NUMBER --request-changes --body "发现一些问题 — 请查看内联评论。"
```

**使用curl — 带有多个内联评论的原子性审查：**
```bash
HEAD_SHA=$(curl -s -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['head']['sha'])")

# 构建审查JSON — 事件是APPROVE、REQUEST_CHANGES或COMMENT
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/reviews \
  -d "{
    \"commit_id\": \"$HEAD_SHA\",
    \"event\": \"REQUEST_CHANGES\",
    \"body\": \"## Hermes Agent审查\n\n发现2个问题，1个建议。请查看内联评论。\",
    \"comments\": [
      {\"path\": \"src/auth.py\", \"line\": 45, \"body\": \"🔴 **关键问题：** 用户输入直接传递给SQL查询 — 使用参数化查询。\"},
      {\"path\": \"src/models.py\", \"line\": 23, \"body\": \"⚠️ **警告：** 密码未哈希存储。\"},
      {\"path\": \"src/utils.py\", \"line\": 8, \"body\": \"💡 **建议：** 这与core/utils.py:34中的逻辑重复。\"}
    ]
  }"
```

### 步骤8：同时发布摘要评论

除了内联评论外，留下一个顶层摘要，以便PR作者一目了然地了解全貌。使用`references/review-output-template.md`中的审查输出格式。

**使用gh：**
```bash
gh pr comment $PR_NUMBER --body "$(cat <<'EOF'
## 代码审查摘要

**结论：请求更改**（2个问题，1个建议）

### 🔴 关键问题
- **src/auth.py:45** — SQL注入漏洞

### ⚠️ 警告
- **src/models.py:23** — 明文密码存储

### 💡 建议
- **src/utils.py:8** — 重复逻辑，考虑合并

### ✅ 良好之处
- 清晰的API设计
- 中间件层错误处理良好

---
*由Hermes Agent审查*
EOF
)"
```

### 步骤9：清理

```bash
git checkout main
git branch -D pr-$PR_NUMBER
```

### 决策：批准 vs 请求更改 vs 评论

- **批准** — 没有关键或警告级别的问题，只有次要建议或全部清晰
- **请求更改** — 任何关键或警告级别的问题，应在合并前修复
- **评论** — 观察和建议，但没有阻塞性问题（当你不确定或PR是草稿时使用）
