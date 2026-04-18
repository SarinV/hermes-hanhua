---
name: openhue
description: 通过 OpenHue CLI 控制飞利浦 Hue 灯具、房间和场景。开关灯、调整亮度、颜色、色温，并激活场景。
version: 1.0.0
author: community
license: MIT
metadata:
  hermes:
    tags: [智能家居, Hue, 灯光, 物联网, 自动化]
    homepage: https://www.openhue.io/cli
prerequisites:
  commands: [openhue]
---

# OpenHue CLI

通过终端从 Hue Bridge 控制飞利浦 Hue 灯具和场景。

## 前提条件

```bash
# Linux (预编译二进制文件)
curl -sL https://github.com/openhue/openhue-cli/releases/latest/download/openhue-linux-amd64 -o ~/.local/bin/openhue && chmod +x ~/.local/bin/openhue

# macOS
brew install openhue/cli/openhue-cli
```

首次运行需要按下 Hue Bridge 上的按钮进行配对。桥接器必须与运行 Hermes 的机器在同一本地网络中。

## 使用场景

- "开/关灯"
- "调暗客厅灯光"
- "设置场景" 或 "电影模式"
- 控制特定的 Hue 房间、区域或单个灯泡
- 调整亮度、颜色或色温

## 常用命令

### 列出资源

```bash
openhue get light       # 列出所有灯具
openhue get room        # 列出所有房间
openhue get scene       # 列出所有场景
```

### 控制灯具

```bash
# 开/关
openhue set light "卧室台灯" --on
openhue set light "卧室台灯" --off

# 亮度 (0-100)
openhue set light "卧室台灯" --on --brightness 50

# 色温 (暖到冷: 153-500 mirek)
openhue set light "卧室台灯" --on --temperature 300

# 颜色 (按名称或十六进制)
openhue set light "卧室台灯" --on --color red
openhue set light "卧室台灯" --on --rgb "#FF5500"
```

### 控制房间

```bash
# 关闭整个房间
openhue set room "卧室" --off

# 设置房间亮度
openhue set room "卧室" --on --brightness 30
```

### 场景

```bash
openhue set scene "放松" --room "卧室"
openhue set scene "专注" --room "办公室"
```

## 快速预设

```bash
# 睡前模式 (昏暗温暖)
openhue set room "卧室" --on --brightness 20 --temperature 450

# 工作模式 (明亮冷色)
openhue set room "办公室" --on --brightness 100 --temperature 250

# 电影模式 (昏暗)
openhue set room "客厅" --on --brightness 10

# 全部关闭
openhue set room "卧室" --off
openhue set room "办公室" --off
openhue set room "客厅" --off
```

## 注意事项

- 桥接器必须与运行 Hermes 的机器在同一本地网络中
- 首次运行需要物理按下 Hue Bridge 上的按钮进行授权
- 颜色功能仅适用于支持颜色的灯泡 (不适用于纯白色型号)
- 灯具和房间名称区分大小写 — 使用 `openhue get light` 检查确切名称
- 非常适合与 cron 作业配合使用，实现定时灯光控制 (例如：睡前调暗、起床时调亮)
