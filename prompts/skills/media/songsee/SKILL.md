---
name: songsee
description: 通过CLI从音频文件生成频谱图和多面板音频特征可视化（梅尔频谱、色度、MFCC、节奏图等）。适用于音频分析、音乐制作调试和视觉文档记录。
version: 1.0.0
author: community
license: MIT
metadata:
  hermes:
    tags: [音频, 可视化, 频谱图, 音乐, 分析]
    homepage: https://github.com/steipete/songsee
prerequisites:
  commands: [songsee]
---

# songsee

从音频文件生成频谱图和多面板音频特征可视化。

## 先决条件

需要安装 [Go](https://go.dev/doc/install)：
```bash
go install github.com/steipete/songsee/cmd/songsee@latest
```

可选：`ffmpeg` 用于支持WAV/MP3以外的格式。

## 快速开始

```bash
# 基本频谱图
songsee track.mp3

# 保存到指定文件
songsee track.mp3 -o spectrogram.png

# 多面板可视化网格
songsee track.mp3 --viz spectrogram,mel,chroma,hpss,selfsim,loudness,tempogram,mfcc,flux

# 时间切片（从12.5秒开始，持续8秒）
songsee track.mp3 --start 12.5 --duration 8 -o slice.jpg

# 从标准输入
cat track.mp3 | songsee - --format png -o out.png
```

## 可视化类型

使用 `--viz` 参数，以逗号分隔值：

| 类型 | 描述 |
|------|-------------|
| `spectrogram` | 标准频率频谱图 |
| `mel` | 梅尔尺度频谱图 |
| `chroma` | 音高类别分布 |
| `hpss` | 谐波/打击乐分离 |
| `selfsim` | 自相似性矩阵 |
| `loudness` | 随时间变化的响度 |
| `tempogram` | 节奏估计 |
| `mfcc` | 梅尔频率倒谱系数 |
| `flux` | 频谱通量（起始点检测） |

多个 `--viz` 类型会渲染为单个图像中的网格。

## 常用标志

| 标志 | 描述 |
|------|-------------|
| `--viz` | 可视化类型（逗号分隔） |
| `--style` | 调色板：`classic`, `magma`, `inferno`, `viridis`, `gray` |
| `--width` / `--height` | 输出图像尺寸 |
| `--window` / `--hop` | FFT窗口和跳跃大小 |
| `--min-freq` / `--max-freq` | 频率范围过滤器 |
| `--start` / `--duration` | 音频的时间切片 |
| `--format` | 输出格式：`jpg` 或 `png` |
| `-o` | 输出文件路径 |

## 注意事项

- WAV和MP3格式原生支持解码；其他格式需要 `ffmpeg`
- 输出图像可以使用 `vision_analyze` 进行检查以进行自动化音频分析
- 适用于比较音频输出、调试合成或记录音频处理管道