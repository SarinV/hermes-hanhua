---
name: popular-web-designs
description: >
  从真实网站提取的54个生产级设计系统。加载模板以生成与Stripe、Linear、Vercel、Notion、Airbnb等网站视觉标识匹配的HTML/CSS。每个模板包含颜色、排版、组件、布局规则和可直接使用的CSS值。
version: 1.0.0
author: Hermes Agent + Teknium (设计系统源自VoltAgent/awesome-design-md)
license: MIT
tags: [design, css, html, ui, web-development, design-systems, templates]
triggers:
  - build a page that looks like
  - make it look like stripe
  - design like linear
  - vercel style
  - create a UI
  - web design
  - landing page
  - dashboard design
  - website styled like
---

# 流行网页设计

54个真实世界的设计系统，在生成HTML/CSS时可直接使用。每个模板捕捉了网站的完整视觉语言：调色板、排版层次、组件样式、间距系统、阴影、响应式行为，以及带有精确CSS值的实用智能体提示。

## 使用方法

1. 从下面的目录中选择一个设计
2. 加载它：`skill_view(name="popular-web-designs", file_path="templates/<site>.md")`
3. 在生成HTML时使用设计令牌和组件规范
4. 与`generative-widgets`技能配对，通过cloudflared隧道提供结果

每个模板在顶部包含一个**Hermes实现说明**块：
- CDN字体替代品和Google Fonts `<link>`标签（可直接粘贴）
- 主要字体和等宽字体的CSS font-family堆栈
- 使用`write_file`创建HTML和使用`browser_vision`进行验证的提醒

## HTML生成模式

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>页面标题</title>
  <!-- 从模板的Hermes说明中粘贴Google Fonts <link> -->
  <link href="https://fonts.googleapis.com/css2?family=..." rel="stylesheet">
  <style>
    /* 将模板的调色板应用为CSS自定义属性 */
    :root {
      --color-bg: #ffffff;
      --color-text: #171717;
      --color-accent: #533afd;
      /* ... 更多来自模板第2节 */
    }
    /* 应用模板第3节的排版 */
    body {
      font-family: 'Inter', system-ui, sans-serif;
      color: var(--color-text);
      background: var(--color-bg);
    }
    /* 应用模板第4节的组件样式 */
    /* 应用模板第5节的布局 */
    /* 应用模板第6节的阴影 */
  </style>
</head>
<body>
  <!-- 使用模板中的组件规范构建 -->
</body>
</html>
```

使用`write_file`写入文件，通过`generative-widgets`工作流（cloudflared隧道）提供服务，并使用`browser_vision`验证结果以确认视觉准确性。

## 字体替代参考

大多数网站使用无法通过CDN获取的专有字体。每个模板映射到一个Google Fonts替代品，以保留设计的特性。常见映射：

| 专有字体 | CDN替代品 | 特性 |
|---|---|---|
| Geist / Geist Sans | Geist (在Google Fonts上) | 几何形状，压缩字距 |
| Geist Mono | Geist Mono (在Google Fonts上) | 简洁等宽字体，连字 |
| sohne-var (Stripe) | Source Sans 3 | 轻量级优雅 |
| Berkeley Mono | JetBrains Mono | 技术等宽字体 |
| Airbnb Cereal VF | DM Sans | 圆润，友好的几何形状 |
| Circular (Spotify) | DM Sans | 几何形状，温暖 |
| figmaSans | Inter | 简洁的人文主义字体 |
| Pin Sans (Pinterest) | DM Sans | 友好，圆润 |
| NVIDIA-EMEA | Inter (或Arial系统字体) | 工业感，简洁 |
| CoinbaseDisplay/Sans | DM Sans | 几何形状，值得信赖 |
| UberMove | DM Sans | 粗体，紧凑 |
| HashiCorp Sans | Inter | 企业级，中性 |
| waldenburgNormal (Sanity) | Space Grotesk | 几何形状，略微紧缩 |
| IBM Plex Sans/Mono | IBM Plex Sans/Mono | 在Google Fonts上可用 |
| Rubik (Sentry) | Rubik | 在Google Fonts上可用 |

当模板的CDN字体与原始字体匹配时（Inter、IBM Plex、Rubik、Geist），不会发生替代损失。当使用替代品时（DM Sans替代Circular，Source Sans 3替代sohne-var），请密切遵循模板的字重、大小和字距值——这些比特定字体面更能体现视觉特性。

## 设计目录

### AI与机器学习

| 模板 | 网站 | 风格 |
|---|---|---|
| `claude.md` | Anthropic Claude | 温暖的赤陶色点缀，简洁的编辑布局 |
| `cohere.md` | Cohere | 鲜艳的渐变，数据丰富的仪表板美学 |
| `elevenlabs.md` | ElevenLabs | 暗色电影感UI，音频波形美学 |
| `minimax.md` | Minimax | 粗体暗色界面，霓虹色点缀 |
| `mistral.ai.md` | Mistral AI | 法国工程极简主义，紫色调 |
| `ollama.md` | Ollama | 终端优先，单色简洁 |
| `opencode.ai.md` | OpenCode AI | 开发者为中心的暗色主题，全等宽字体 |
| `replicate.md` | Replicate | 简洁的白色画布，代码优先 |
| `runwayml.md` | RunwayML | 电影感暗色UI，媒体丰富的布局 |
| `together.ai.md` | Together AI | 技术感，蓝图风格设计 |
| `voltagent.md` | VoltAgent | 虚空黑色画布，翡翠色点缀，终端原生 |
| `x.ai.md` | xAI | 鲜明单色，未来主义极简主义，全等宽字体 |

### 开发者工具与平台

| 模板 | 网站 | 风格 |
|---|---|---|
| `cursor.md` | Cursor | 时尚暗色界面，渐变点缀 |
| `expo.md` | Expo | 暗色主题，紧凑字距，代码为中心 |
| `linear.app.md` | Linear | 超极简暗色模式，精确，紫色点缀 |
| `lovable.md` | Lovable | 活泼渐变，友好的开发者美学 |
| `mintlify.md` | Mintlify | 简洁，绿色点缀，阅读优化 |
| `posthog.md` | PostHog | 活泼品牌，开发者友好的暗色UI |
| `raycast.md` | Raycast | 时尚暗色铬合金，鲜艳渐变点缀 |
| `resend.md` | Resend | 极简暗色主题，等宽字体点缀 |
| `sentry.md` | Sentry | 暗色仪表板，数据密集，粉紫色点缀 |
| `supabase.md` | Supabase | 暗翡翠主题，代码优先的开发者工具 |
| `superhuman.md` | Superhuman | 高级暗色UI，键盘优先，紫色发光效果 |
| `vercel.md` | Vercel | 黑白精确，Geist字体系统 |
| `warp.md` | Warp | 暗色IDE风格界面，基于块的命令UI |
| `zapier.md` | Zapier | 温暖橙色，友好的插图驱动 |

### 基础设施与云

| 模板 | 网站 | 风格 |
|---|---|---|
| `clickhouse.md` | ClickHouse | 黄色点缀，技术文档风格 |
| `composio.md` | Composio | 现代暗色，多彩集成图标 |
| `hashicorp.md` | HashiCorp | 企业级简洁，黑白配色 |
| `mongodb.md` | MongoDB | 绿色叶子品牌，开发者文档重点 |
| `sanity.md` | Sanity | 红色点缀，内容优先的编辑布局 |
| `stripe.md` | Stripe | 标志性紫色渐变，字重300的优雅 |

### 设计与生产力

| 模板 | 网站 | 风格 |
|---|---|---|
| `airtable.md` | Airtable | 多彩，友好，结构化数据美学 |
| `cal.md` | Cal.com | 简洁中性UI，开发者导向的简洁性 |
| `clay.md` | Clay | 有机形状，柔和渐变，艺术指导布局 |
| `figma.md` | Figma | 鲜艳多彩，活泼而专业 |
| `framer.md` | Framer | 粗体黑蓝配色，动效优先，设计导向 |
| `intercom.md` | Intercom | 友好蓝色调色板，对话式UI模式 |
| `miro.md` | Miro | 亮黄色点缀，无限画布美学 |
| `notion.md` | Notion | 温暖极简主义，衬线标题，柔和表面 |
| `pinterest.md` | Pinterest | 红色点缀，瀑布流网格，图像优先布局 |
| `webflow.md` | Webflow | 蓝色点缀，精致的营销网站美学 |

### 金融科技与加密货币

| 模板 | 网站 | 风格 |
|---|---|---|
| `coinbase.md` | Coinbase | 简洁蓝色标识，信任为重点，机构感 |
| `kraken.md` | Kraken | 紫色点缀暗色UI，数据密集仪表板 |
| `revolut.md` | Revolut | 时尚暗色界面，渐变卡片，金融科技精确性 |
| `wise.md` | Wise | 亮绿色点缀，友好清晰 |

### 企业与消费者

| 模板 | 网站 | 风格 |
|---|---|---|
| `airbnb.md` | Airbnb | 温暖珊瑚色点缀，摄影驱动，圆润UI |
| `apple.md` | Apple | 高级留白，SF Pro字体，电影感图像 |
| `bmw.md` | BMW | 暗色高级表面，精确工程美学 |
| `ibm.md` | IBM | Carbon设计系统，结构化蓝色调色板 |
| `nvidia.md` | NVIDIA | 绿黑色能量，技术力量美学 |
| `spacex.md` | SpaceX | 鲜明黑白，全出血图像，未来主义 |
| `spotify.md` | Spotify | 暗色背景上的鲜艳绿色，粗体字体，专辑封面驱动 |
| `uber.md` | Uber | 粗体黑白，紧凑字体，都市能量 |

## 选择设计

根据内容匹配设计：

- **开发者工具/仪表板：** Linear、Vercel、Supabase、Raycast、Sentry
- **文档/内容网站：** Mintlify、Notion、Sanity、MongoDB
- **营销/落地页：** Stripe、Framer、Apple、SpaceX
- **暗色模式UI：** Linear、Cursor、ElevenLabs、Warp、Superhuman
- **亮色/简洁UI：** Vercel、Stripe、Notion、Cal.com、Replicate
- **活泼/友好：** PostHog、Figma、Lovable、Zapier、Miro
- **高级/奢华：** Apple、BMW、Stripe、Superhuman、Revolut
- **数据密集/仪表板：** Sentry、Kraken、Cohere、ClickHouse
- **等宽字体/终端美学：** Ollama、OpenCode、x.ai、VoltAgent