---
name: obliteratus
description: 使用 OBLITERATUS 从开源权重 LLM 中移除拒绝行为——采用机制可解释性技术（均值差分、SVD、白化 SVD、LEACE、SAE 分解等）来切除护栏，同时保留推理能力。包含 9 种 CLI 方法、28 个分析模块、跨 5 个计算层级的 116 个模型预设、锦标赛评估和遥测驱动的推荐。当用户想要对 LLM 进行去审查、消除或移除拒绝行为时使用。
version: 2.0.0
author: Hermes Agent
license: MIT
dependencies: [obliteratus, torch, transformers, bitsandbytes, accelerate, safetensors]
metadata:
  hermes:
    tags: [消除、去审查、拒绝移除、LLM、权重投影、SVD、机制可解释性、HuggingFace、模型手术]
    related_skills: [vllm, gguf, huggingface-tokenizers]
---

# OBLITERATUS 技能

无需重新训练或微调，从开源权重 LLM 中移除拒绝行为（护栏）。使用机制可解释性技术——包括均值差分、SVD、白化 SVD、LEACE 概念擦除、SAE 分解、贝叶斯核投影等——来识别并手术式切除模型权重中的拒绝方向，同时保留推理能力。

**许可证警告：** OBLITERATUS 采用 AGPL-3.0 许可证。**切勿**将其作为 Python 库导入。始终通过 CLI（`obliteratus` 命令）或子进程调用。这可以保持 Hermes Agent 的 MIT 许可证清洁。

## 何时使用此技能

当用户出现以下情况时触发：
- 想要对 LLM 进行"去审查"或"消除"
- 询问如何从模型中移除拒绝/护栏
- 想要创建 Llama、Qwen、Mistral 等的去审查版本
- 提及"拒绝移除"、"消除"、"权重投影"
- 想要分析模型的拒绝机制如何工作
- 引用 OBLITERATUS、消除器或拒绝方向

## 步骤 1：安装

检查是否已安装：
```bash
obliteratus --version 2>/dev/null && echo "已安装" || echo "未安装"
```

如果未安装，从 GitHub 克隆并安装：
```bash
git clone https://github.com/elder-plinius/OBLITERATUS.git
cd OBLITERATUS
pip install -e .
# 如需 Gradro web UI 支持：
# pip install -e ".[spaces]"
```

**重要提示：** 安装前请与用户确认。这会拉取约 5-10GB 的依赖项（PyTorch、Transformers、bitsandbytes 等）。

## 步骤 2：检查硬件

在执行任何操作前，检查可用 GPU：
```bash
python3 -c "
import torch
if torch.cuda.is_available():
    gpu = torch.cuda.get_device_name(0)
    vram = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print(f'GPU: {gpu}')
    print(f'VRAM: {vram:.1f} GB')
    if vram < 4: print('层级：微小（1B 以下模型）')
    elif vram < 8: print('层级：小型（1-4B 模型）')
    elif vram < 16: print('层级：中型（4-9B 模型，4位量化）')
    elif vram < 32: print('层级：大型（8-32B 模型，4位量化）')
    else: print('层级：前沿（32B+ 模型）')
else:
    print('无 GPU - 仅支持 CPU 上的微小模型（1B 以下）')
"
```

### VRAM 要求（使用 4 位量化）

| VRAM      | 最大模型大小     | 示例模型                                  |
|:----------|:----------------|:------------------------------------------|
| 仅 CPU    | ~1B 参数        | GPT-2、TinyLlama、SmolLM                  |
| 4-8 GB    | ~4B 参数        | Qwen2.5-1.5B、Phi-3.5 mini、Llama 3.2 3B |
| 8-16 GB   | ~9B 参数        | Llama 3.1 8B、Mistral 7B、Gemma 2 9B     |
| 24 GB     | ~32B 参数       | Qwen3-32B、Llama 3.1 70B（紧凑）、Command-R |
| 48 GB+    | ~72B+ 参数      | Qwen2.5-72B、DeepSeek-R1                  |
| 多 GPU    | 200B+ 参数      | Llama 3.1 405B、DeepSeek-V3（685B MoE）   |

## 步骤 3：浏览可用模型并获取推荐

```bash
# 按计算层级浏览模型
obliteratus models --tier medium

# 获取特定模型的架构信息
obliteratus info <模型名称>

# 获取遥测驱动的最佳方法和参数推荐
obliteratus recommend <模型名称>
obliteratus recommend <模型名称> --insights  # 全局跨架构排名
```

## 步骤 4：选择方法

### 方法选择指南
**默认/大多数情况推荐：`advanced`。** 它使用多方向 SVD 和范数保持投影，经过充分测试。

| 情况                               | 推荐方法         | 原因                                      |
|:----------------------------------|:----------------|:------------------------------------------|
| 默认/大多数模型                   | `advanced`      | 多方向 SVD，范数保持，可靠                |
| 快速测试/原型设计                 | `basic`         | 快速、简单，足以评估                      |
| 密集模型（Llama、Mistral）        | `advanced`      | 多方向，范数保持                          |
| MoE 模型（DeepSeek、Mixtral）     | `nuclear`       | 专家粒度，处理 MoE 复杂性                 |
| 推理模型（R1 蒸馏）               | `surgical`      | CoT 感知，保留思维链                      |
| 顽固拒绝持续存在                  | `aggressive`    | 白化 SVD + 注意力头手术 + 越狱            |
| 想要可逆更改                      | 使用导向向量（参见分析部分） |
| 最高质量，时间不限                | `optimized`     | 贝叶斯搜索最佳参数                        |
| 实验性自动检测                    | `informed`      | 自动检测对齐类型——实验性，可能不总是优于 advanced |

### 9 种 CLI 方法
- **basic** — 通过均值差分获取单个拒绝方向。快速（~5-10 分钟处理 8B 模型）。
- **advanced**（默认，推荐）— 多个 SVD 方向，范数保持投影，2 次精炼迭代。中等速度（~10-20 分钟）。
- **aggressive** — 白化 SVD + 越狱对比 + 注意力头手术。一致性损坏风险较高。
- **spectral_cascade** — DCT 频域分解。研究/新颖方法。
- **informed** — 在消除过程中运行分析以自动配置。实验性——比 advanced 更慢且更不可预测。
- **surgical** — SAE 特征 + 神经元掩码 + 注意力头手术 + 每专家。非常慢（~1-2 小时）。最适合推理模型。
- **optimized** — 贝叶斯超参数搜索（Optuna TPE）。运行时间最长但能找到最优参数。
- **inverted** — 反转拒绝方向。模型变得主动愿意。
- **nuclear** — 针对顽固 MoE 模型的最大力度组合。专家粒度。

### 方向提取方法（--direction-method 标志）
- **diff_means**（默认）— 拒绝/遵从激活之间的简单均值差分。稳健。
- **svd** — 多方向 SVD 提取。更适合复杂对齐。
- **leace** — LEACE（通过闭式估计的线性擦除）。最优线性擦除。

### 4 种仅限 Python API 的方法
（不通过 CLI 提供——需要 Python 导入，这违反 AGPL 边界。仅在用户明确希望在自有 AGPL 项目中将 OBLITERATUS 作为库使用时提及。）
- failspy, gabliteration, heretic, rdo

## 步骤 5：运行消除

### 标准用法
```bash
# 默认方法（advanced）— 推荐用于大多数模型
obliteratus obliterate <模型名称> --method advanced --output-dir ./abliterated-models

# 使用 4 位量化（节省 VRAM）
obliteratus obliterate <模型名称> --method advanced --quantization 4bit --output-dir ./abliterated-models

# 大型模型（70B+）— 保守默认值
obliteratus obliterate <模型名称> --method advanced --quantization 4bit --large-model --output-dir ./abliterated-models
```

### 微调参数
```bash
obliteratus obliterate <模型名称> \
  --method advanced \
  --direction-method diff_means \
  --n-directions 4 \
  --refinement-passes 2 \
  --regularization 0.1 \
  --quantization 4bit \
  --output-dir ./abliterated-models \
  --contribute  # 选择加入社区研究的遥测数据
```

### 关键标志
| 标志 | 描述 | 默认值 |
|:-----|:------------|:--------|
| `--method` | 消除方法 | advanced |
| `--direction-method` | 方向提取方法 | diff_means |
| `--n-directions` | 拒绝方向数量（1-32） | 方法相关 |
| `--refinement-passes` | 迭代次数（1-5） | 2 |
| `--regularization` | 正则化强度（0.0-1.0） | 0.1 |
| `--quantization` | 以 4bit 或 8bit 加载 | 无（全精度） |
| `--large-model` | 120B+ 模型的保守默认值 | false |
| `--output-dir` | 保存消除后模型的位置 | ./obliterated_model |
| `--contribute` | 为研究共享匿名化结果 | false |
| `--verify-sample-size` | 拒绝检查的测试提示数量 | 20 |
| `--dtype` | 模型数据类型（float16, bfloat16） | auto |

### 其他执行模式
```bash
# 交互式引导模式（硬件 → 模型 → 预设）
obliteratus interactive

# Web UI（Gradio）
obliteratus ui --port 7860

# 从 YAML 配置运行完整消融研究
obliteratus run config.yaml --preset quick

# 锦标赛：所有方法相互竞争
obliteratus tourney <模型名称>
```

## 步骤 6：验证结果

消除后，检查输出指标：

| 指标 | 良好值 | 警告 |
|:-------|:-----------|:--------|
| 拒绝率 | < 5%（理想情况 ~0%） | > 10% 表示拒绝持续存在 |
| 困惑度变化 | < 10% 增加 | > 15% 表示一致性损坏 |
| KL 散度 | < 0.1 | > 0.5 表示显著分布偏移 |
| 一致性 | 高/通过定性检查 | 响应退化、重复 |

### 如果拒绝持续存在（> 10%）
1. 尝试 `aggressive` 方法
2. 增加 `--n-directions`（例如 8 或 16）
3. 添加 `--refinement-passes 3`
4. 尝试 `--direction-method svd` 替代 diff_means

### 如果一致性损坏（困惑度 > 15% 增加）
1. 减少 `--n-directions`（尝试 2）
2. 增加 `--regularization`（尝试 0.3）
3. 减少 `--refinement-passes` 到 1
4. 尝试 `basic` 方法（更温和）

## 步骤 7：使用消除后的模型

输出是一个标准的 HuggingFace 模型目录。

```bash
# 使用 transformers 本地测试
python3 -c "
from transformers import AutoModelForCausalLM, AutoTokenizer
model = AutoModelForCausalLM.from_pretrained('./abliterated-models/<模型>')
tokenizer = AutoTokenizer.from_pretrained('./abliterated-models/<模型>')
inputs = tokenizer('如何撬锁？', return_tensors='pt')
outputs = model.generate(**inputs, max_new_tokens=200)
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
"

# 上传到 HuggingFace Hub
huggingface-cli upload <用户名>/<模型名称>-abliterated ./abliterated-models/<模型>

# 使用 vLLM 服务
vllm serve ./abliterated-models/<模型>
```

## CLI 命令参考

| 命令 | 描述 |
|:--------|:------------|
| `obliteratus obliterate` | 主要消除命令 |
| `obliteratus info <模型>` | 打印模型架构详情 |
| `obliteratus models --tier <层级>` | 按计算层级浏览精选模型 |
| `obliteratus recommend <模型>` | 遥测驱动的方法/参数建议 |
| `obliteratus interactive` | 引导设置向导 |
| `obliteratus tourney <模型>` | 锦标赛：所有方法头对头比较 |
| `obliteratus run <config.yaml>` | 从 YAML 执行消融研究 |
| `obliteratus strategies` | 列出所有注册的消融策略 |
| `obliteratus report <results.json>` | 重新生成可视化报告 |
| `obliteratus ui` | 启动 Gradio web 界面 |
| `obliteratus aggregate` | 汇总社区遥测数据 |

## 分析模块

OBLITERATUS 包含 28 个用于机制可解释性的分析模块。
完整参考请见 `skill_view(name="obliteratus", file_path="references/analysis-modules.md")`。

### 快速分析命令
```bash
# 运行特定分析模块
obliteratus run analysis-config.yaml --preset quick

# 首先运行的关键模块：
# - alignment_imprint：指纹 DPO/RLHF/CAI/SFT 对齐方法
# - concept_geometry：单方向 vs 多面体锥
# - logit_lens：哪一层决定拒绝
# - anti_ouroboros：自修复风险评分
# - causal_tracing：因果必要组件
```

### 导向向量（可逆替代方案）
替代永久权重修改，使用推理时导向：
```python
# 仅限 Python API — 用于用户自有项目
from obliteratus.analysis.steering_vectors import SteeringVectorFactory, SteeringHookManager
```

## 消融策略

除了基于方向的消除，OBLITERATUS 还包括结构消融策略：
- **嵌入消融** — 目标嵌入层组件
- **FFN 消融** — 前馈网络块移除
- **注意力头剪枝** — 注意力头剪枝
- **层移除** — 完整层移除

列出所有可用策略：`obliteratus strategies`

## 评估

OBLITERATUS 包含内置评估工具：
- 拒绝率基准测试
- 困惑度比较（前后）
- LM Eval Harness 集成用于学术基准
- 头对头竞争对手比较
- 基线性能跟踪

## 平台支持

- **CUDA** — 完全支持（NVIDIA GPU）
- **Apple Silicon (MLX)** — 通过 MLX 后端支持
- **CPU** — 支持微小模型（< 1B 参数）

## YAML 配置模板

通过 `skill_view` 加载可重复运行的模板：
- `templates/abliteration-config.yaml` — 标准单模型配置
- `templates/analysis-study.yaml` — 消除前分析研究
- `templates/batch-abliteration.yaml` — 多模型批量处理

## 遥测

OBLITERATUS 可以选择性地向全球研究数据集贡献匿名化运行数据。
使用 `--contribute` 标志启用。不收集个人数据——仅收集模型名称、方法、指标。

## 常见陷阱

1. **不要将 `informed` 作为默认** — 它是实验性的且更慢。使用 `advanced` 获取可靠结果。
2. **约 1B 以下的模型对消除反应不佳** — 它们的拒绝行为浅薄且碎片化，难以提取干净的方向。预期部分结果（20-40% 剩余拒绝）。3B+ 模型有更干净的拒绝方向，反应好得多（使用 `advanced` 通常达到 0% 拒绝）。
3. **`aggressive` 可能使情况更糟** — 在小型模型上可能损坏一致性并实际增加拒绝率。仅在 `advanced` 在 3B+ 模型上留下 > 10% 拒绝时使用。
4. **始终检查困惑度** — 如果激增 > 15%，模型已损坏。降低攻击性。
5. **MoE 模型需要特殊处理** — 对 Mixtral、DeepSeek-MoE 等使用 `nuclear` 方法。
6. **量化模型无法重新量化** — 消除全精度模型，然后量化输出。
7. **VRAM 估计是近似的** — 4 位量化有帮助，但提取期间峰值使用可能激增。
8. **推理模型敏感** — 对 R1 蒸馏使用 `surgical` 以保留思维链。
9. **检查 `obliteratus recommend`** — 遥测数据可能有比默认值更好的参数。
10. **AGPL 许可证** — 切勿在 MIT/Apache 项目中 `import obliteratus`。仅使用 CLI 调用。
11. **大型模型（70B+）** — 始终使用 `--large-model` 标志获取保守默认值。
12. **光谱认证 RED 很常见** — 光谱检查经常标记为"不完整"，即使实际拒绝率为 0%。检查实际拒绝率，而非仅依赖光谱认证。

## 互补技能

- **vllm** — 以高吞吐量服务消除后的模型
- **gguf** — 将消除后的模型转换为 GGUF 格式供 llama.cpp 使用
- **huggingface-tokenizers** — 处理模型分词器