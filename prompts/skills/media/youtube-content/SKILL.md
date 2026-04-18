---
name: youtube-content
description: >
  获取YouTube视频字幕并将其转换为结构化内容（章节、摘要、推文线程、博客文章）。
  当用户分享YouTube URL或视频链接、要求总结视频、请求字幕、或希望从任何YouTube视频中提取并重新格式化内容时使用。
---

# YouTube内容工具

从YouTube视频中提取字幕并将其转换为有用的格式。

## 设置

```bash
pip install youtube-transcript-api
```

## 辅助脚本

`SKILL_DIR`是包含此SKILL.md文件的目录。该脚本接受任何标准YouTube URL格式、短链接（youtu.be）、短视频、嵌入链接、直播链接或原始的11字符视频ID。

```bash
# 带元数据的JSON输出
python3 SKILL_DIR/scripts/fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"

# 纯文本（适合管道传输进行进一步处理）
python3 SKILL_DIR/scripts/fetch_transcript.py "URL" --text-only

# 带时间戳
python3 SKILL_DIR/scripts/fetch_transcript.py "URL" --timestamps

# 特定语言及备用语言链
python3 SKILL_DIR/scripts/fetch_transcript.py "URL" --language tr,en
```

## 输出格式

获取字幕后，根据用户要求进行格式化：

- **章节**：按主题变化分组，输出带时间戳的章节列表
- **摘要**：整个视频的简洁5-10句概述
- **章节摘要**：每个章节附带简短段落摘要
- **推文线程**：Twitter/X线程格式——编号帖子，每个不超过280字符
- **博客文章**：完整文章，包含标题、章节和关键要点
- **引用**：带时间戳的显著引用

### 示例——章节输出

```
00:00 引言——主持人以问题陈述开场
03:45 背景——先前工作及现有解决方案的不足
12:20 核心方法——所提方法的逐步讲解
24:10 结果——基准比较和关键要点
31:55 问答——关于可扩展性和后续步骤的观众提问
```

## 工作流程

1. **获取**字幕：使用辅助脚本配合`--text-only --timestamps`参数。
2. **验证**：确认输出非空且为预期语言。如果为空，重试时不使用`--language`参数以获取任何可用的字幕。如果仍然为空，告知用户视频可能已禁用字幕。
3. **分块处理**：如果字幕超过约50K字符，将其分割为重叠块（约40K字符，重叠2K字符），分别总结每个块后再合并。
4. **转换**为请求的输出格式。如果用户未指定格式，默认提供摘要。
5. **验证**：重新阅读转换后的输出，检查连贯性、时间戳正确性和完整性，然后再呈现。

## 错误处理

- **字幕已禁用**：告知用户；建议他们检查视频页面是否有可用字幕。
- **私密/不可用视频**：转达错误信息并请用户验证URL。
- **无匹配语言**：重试时不使用`--language`参数以获取任何可用的字幕，然后向用户说明实际语言。
- **依赖缺失**：运行`pip install youtube-transcript-api`并重试。
