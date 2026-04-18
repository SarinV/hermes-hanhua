# Unsloth - Llms-Txt

**页数:** 136

---

## !pip install huggingface_hub hf_transfer

**URL:** llms-txt#!pip-install-huggingface_hub-hf_transfer

```python
import os
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "1"
from huggingface_hub import snapshot_download
snapshot_download(
    repo_id = "unsloth/Llama-4-Scout-17B-16E-Instruct-GGUF",
    local_dir = "unsloth/Llama-4-Scout-17B-16E-Instruct-GGUF",
    allow_patterns = ["*IQ2_XXS*"],
)
```

```bash
./llama.cpp/llama-cli \
    --model unsloth/Llama-4-Scout-17B-16E-Instruct-GGUF/Llama-4-Scout-17B-16E-Instruct-UD-IQ2_XXS.gguf \
    --threads 32 \
    --ctx-size 16384 \
    --n-gpu-layers 99 \
    -ot ".ffn_.*_exps.=CPU" \
    --seed 3407 \
    --prio 3 \
    --temp 0.6 \
    --min-p 0.01 \
    --top-p 0.9 \
    -no-cnv \
    --prompt "<|header_start|>user<|header_end|>\n\nCreate a Flappy Bird game.<|eot|><|header_start|>assistant<|header_end|>\n\n"
```

{% hint style="success" %}
阅读更多关于运行Llama 4的信息：<https://docs.unsloth.ai/basics/tutorial-how-to-run-and-fine-tune-llama-4>
{% endhint %}

**示例:**

示例 1 (未知):
```unknown
让我们进行推理！

{% code overflow="wrap" %}
```

---

## 首先卸载之前库安装的xformers

**URL:** llms-txt#first-uninstall-xformers-installed-by-previous-libraries

```bash
pip uninstall xformers -y
```

---

## (1) 保存到GGUF / 合并到16位用于vLLM

**URL:** llms-txt#(1)-saving-to-gguf-/-merging-to-16bit-for-vllm

---

## Qwen3-Coder: 如何本地运行

**URL:** llms-txt#qwen3-coder:-how-to-run-locally

**内容:**
- 🖥️ **运行Qwen3-Coder**
  - :gear: 推荐设置
  - 运行Qwen3-Coder-30B-A3B-Instruct:

使用Unsloth动态量化在本地运行Qwen3-Coder-30B-A3B-Instruct和480B-A35B。

Qwen3-Coder是Qwen的新系列编码代理模型，提供30B（**Qwen3-Coder-Flash**）和480B参数版本。**Qwen3-480B-A35B-Instruct**在编码性能上达到SOTA水平，可与Claude Sonnet-4、GPT-4.1和[Kimi K2](https://docs.unsloth.ai/models/tutorials-how-to-fine-tune-and-run-llms/kimi-k2-how-to-run-locally)相媲美，在Aider Polygot上达到61.8%，并支持256K（可扩展到1M）token上下文。

我们还上传了通过YaRN扩展的具有原生<mark style="background-color:purple;">**1M上下文长度**</mark>的Qwen3-Coder以及全精度8位和16位版本。[Unsloth](https://github.com/unslothai/unsloth)现在还支持Qwen3-Coder的微调和[RL](https://docs.unsloth.ai/get-started/reinforcement-learning-rl-guide)。

{% hint style="success" %}
[**更新：** 我们修复了Qwen3-Coder的工具调用功能！](#tool-calling-fixes)您现在可以在llama.cpp、Ollama、LMStudio、Open WebUI、Jan等中无缝使用工具调用。这个问题是普遍存在的，影响了所有上传（不仅仅是Unsloth），我们已经与Qwen团队沟通了我们的修复！[阅读更多](#tool-calling-fixes)
{% endhint %}

<a href="#run-qwen3-coder-30b-a3b-instruct" class="button secondary">运行30B-A3B</a><a href="#run-qwen3-coder-480b-a35b-instruct" class="button secondary">运行480B-A35B</a>

{% hint style="success" %}
[**Unsloth动态量化**](https://docs.unsloth.ai/basics/unsloth-dynamic-2.0-ggufs) **有效吗？** 是的，效果很好。在Aider Polyglot基准测试的第三方测试中，**UD-Q4\_K\_XL（276GB）**动态量化几乎与**完整bf16（960GB）** Qwen3-coder模型相匹配，得分60.9% vs 61.8%。[更多细节在此。](https://huggingface.co/unsloth/Qwen3-Coder-480B-A35B-Instruct-GGUF/discussions/8)
{% endhint %}

#### **Qwen3 Coder - Unsloth动态2.0 GGUFs**:

| 动态2.0 GGUF（用于运行）                                                                                                                                                                                                     | 1M上下文动态2.0 GGUF                                                                                                                                                                                                         |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| <ul><li><a href="https://huggingface.co/unsloth/Qwen3-Coder-30B-A3B-Instruct-GGUF">30B-A3B-Instruct</a></li><li><a href="https://huggingface.co/unsloth/Qwen3-Coder-480B-A35B-Instruct-GGUF">480B-A35B-Instruct</a></li></ul> | <ul><li><a href="https://huggingface.co/unsloth/Qwen3-Coder-30B-A3B-Instruct-1M-GGUF">30B-A3B-Instruct</a></li><li><a href="https://huggingface.co/unsloth/Qwen3-Coder-480B-A35B-Instruct-1M-GGUF">480B-A35B-Instruct</a></li></ul> |

## 🖥️ **运行Qwen3-Coder**

以下是[**30B-A3B**](#run-qwen3-coder-30b-a3b-instruct)和[**480B-A35B**](#run-qwen3-coder-480b-a35b-instruct)模型变体的指南。

### :gear: 推荐设置

Qwen为两个模型推荐以下推理设置：

`temperature=0.7`, `top_p=0.8`, `top_k=20`, `repetition_penalty=1.05`

* <mark style="background-color:green;">**温度0.7**</mark>
* Top_K 20
* Min_P 0.00（可选，但0.01效果很好，llama.cpp默认是0.1）
* Top_P 0.8
* <mark style="background-color:green;">**重复惩罚1.05**</mark>
* 聊天模板：&#x20;

{% code overflow="wrap" %}

{% endcode %}
* 推荐上下文输出：65,536 tokens（可以增加）。详细信息在此。

**聊天模板/提示格式（换行符未渲染）**

{% code overflow="wrap" %}

<mark style="background-color:yellow;">**工具调用的聊天模板**</mark>（获取旧金山当前温度）。工具调用格式的更多细节在此。

{% hint style="info" %}
提醒：此模型仅支持非思考模式，不会在输出中生成`<think></think>`块。同时，不再需要指定`enable_thinking=False`。
{% endhint %}

### 运行Qwen3-Coder-30B-A3B-Instruct:

要实现我们的动态4位量化的6+ tokens/秒推理速度，至少需要**18GB统一内存**（VRAM和RAM组合）或**18GB系统RAM**。作为经验法则，可用内存应匹配或超过您使用的模型大小。例如，UD\_Q8\_K\_XL量化（全精度）为32.5GB，将需要至少**33GB统一内存**（VRAM + RAM）或**33GB RAM**以获得最佳性能。

**注意：** 模型可以在少于其总大小的内存上运行，但这会减慢推理速度。最大内存仅用于最快速度。

由于这是一个非思考模型，无需设置`thinking=False`，模型不会生成`<think> </think>`块。

{% hint style="info" %}
遵循[**上面的最佳实践**](#recommended-settings)。它们与480B模型相同。
{% endhint %}

#### 🦙 Ollama: 运行Qwen3-Coder-30B-A3B-Instruct教程

1. 如果尚未安装`ollama`，请安装！您只能运行最大32B大小的模型。

2. 运行模型！注意如果失败，可以在另一个终端调用`ollama serve`！我们在Hugging Face上传的`params`中包含所有修复和建议参数（温度等）！

#### :sparkles: Llama.cpp: 运行Qwen3-Coder-30B-A3B-Instruct教程

1. 从[GitHub此处](https://github.com/ggml-org/llama.cpp)获取最新的`llama.cpp`。您也可以按照下面的构建说明。如果没有GPU或只想CPU推理，将`-DGGML_CUDA=ON`改为`-DGGML_CUDA=OFF`。

2. 您可以直接从HuggingFace拉取：

3. 通过以下方式下载模型（安装`pip install huggingface_hub hf_transfer`后）。您可以选择UD\_Q4\_K\_XL或其他量化版本。

**示例:**

示例 1 (未知):
```unknown
<|im_start|>user
  Hey there!<|im_end|>
  <|im_start|>assistant
  What is 1+1?<|im_end|>
  <|im_start|>user
  2<|im_end|>
  <|im_start|>assistant
```

示例 2 (未知):
```unknown
<|im_start|>user\nHey there!<|im_end|>\n<|im_start|>assistant\nWhat is 1+1?<|im_end|>\n<|im_start|>user\n2<|im_end|>\n<|im_start|>assistant\n
```

示例 3 (未知):
```unknown
<|im_start|>user
What's the temperature in San Francisco now? How about tomorrow?<|im_end|>
<|im_start|>assistant
<tool_call>\n<function=get_current_temperature>\n<parameter=location>\nSan Francisco, CA, USA
</parameter>\n</function>\n</tool_call><|im_end|>
<|im_start|>user
<tool_response>
{"temperature": 26.1, "location": "San Francisco, CA, USA", "unit": "celsius"}
</tool_response>\n<|im_end|>
```

示例 4 (bash):
```bash
apt-get update
apt-get install pciutils -y
curl -fsSL https://ollama.com/install.sh | sh
```

---

## 确保所有音频采样率为24 kHz（Orpheus的预期速率）

**URL:** llms-txt#ensure-all-audio-is-at-24-khz-sampling-rate-(orpheus’s-expected-rate)

**内容:**
  - 使用Unsloth微调TTS

```python
dataset = dataset.cast_column("audio", Audio(sampling_rate=24000))
```

```
filename,text
  0001.wav,Hello there!
  0002.wav,<sigh> I am very tired.
```

```python
from datasets import Audio
dataset = load_dataset("csv", data_files="mydata.csv", split="train")
dataset = dataset.cast_column("filename", Audio(sampling_rate=24000))
```

```python
from unsloth import FastLanguageModel
import torch
dtype = None # None用于自动检测。Tesla T4、V100用Float16，Ampere+用Bfloat16
load_in_4bit = False # 使用4位量化减少内存使用。可以是False。

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/orpheus-3b-0.1-ft",
    max_seq_length= 2048, # 长上下文可选择任意值！
    dtype = dtype,
    load_in_4bit = load_in_4bit,
    #token = "hf_...", # 如果使用gated模型如meta-llama/Llama-2-7b-hf，请使用一个
)

from datasets import load_dataset
dataset = load_dataset("MrDragonFox/Elise", split = "train")
```

**示例:**

示例 1 (未知):
```unknown
这将下载数据集（约328 MB，约1.2k样本）。`dataset`中的每个项目至少包含：

* `"audio"`：音频片段（波形数组和元数据如采样率）
* `"text"`：转录字符串

Orpheus支持标签如`<laugh>`、`<chuckle>`、`<sigh>`、`<cough>`、`<sniffle>`、`<groan>`、`<yawn>`、`<gasp>`等。例如：`"I missed you <laugh> so much!"`。这些标签用尖括号括起来，将被模型视为特殊token（它们匹配[Orpheus的预期标签](https://github.com/canopyai/Orpheus-TTS)如`<laugh>`和`<sigh>`）。在训练期间，模型将学习将这些标签与相应的音频模式关联。带有标签的Elise数据集已经包含了许多这些标签（例如，336次"laughs"，156次"sighs"等，如其卡片所列）。如果您的数据集缺少此类标签但想要包含它们，可以在音频包含这些表达的地方手动注释转录。

**选项2：准备自定义数据集** - 如果您有自己的音频文件和转录：

* 在文件夹中组织音频剪辑（WAV/FLAC文件）。
* 创建包含文件路径和转录列的CSV或TSV文件。例如：
```

示例 2 (未知):
```unknown
* 使用`load_dataset("csv", data_files="mydata.csv", split="train")`加载它。您可能需要告诉数据集加载器如何处理音频路径。另一种方法是使用`datasets.Audio`功能动态加载音频数据：
```

示例 3 (未知):
```unknown
然后`dataset[i]["audio"]`将包含音频数组。
* **确保转录已规范化**（没有tokenizer可能不知道的不寻常字符，除非使用情感标签）。还要确保所有音频具有一致的采样率（必要时重新采样到模型预期的目标速率，例如Orpheus为24kHz）。

总结，对于**数据集准备**：

* 您需要**（音频，文本）对列表**。
* 使用HF `datasets`库处理加载和可选预处理（如重采样）。
* 在文本中包含任何**特殊标签**，您希望模型学习（确保它们采用`<angle_brackets>`格式，以便模型将它们视为不同的token）。
* （可选）如果多说话人，可以在文本中包含说话人ID token或使用单独的说话人嵌入方法，但这超出了本基本指南的范围（Elise是单说话人）。

### 使用Unsloth微调TTS

现在，让我们开始微调！我们将使用Python代码说明（您可以在Jupyter notebook、Colab等中运行）。

**步骤1：加载模型和数据集**

在我们所有的TTS notebook中，我们启用LoRA（16位）训练并禁用QLoRA（4位）训练：`load_in_4bit = False`。这是为了让模型通常能更好地学习您的数据集并具有更高的准确性。
```

示例 4 (未知):
```unknown
{% hint style="info" %}
如果内存非常有限或数据集很大，您可以流式传输或分块加载。这里，3小时的音频很容易放入RAM。如果使用自己的数据集CSV，类似地加载它。
{% endhint %}

**步骤2：高级 - 为训练预处理数据（可选）**

我们需要为Trainer准备输入。对于文本到语音，一种方法是以因果方式训练模型：将文本和音频token ID连接为目标序列。然而，由于Orpheus是仅解码器的LLM，输出音频，我们可以将文本作为输入（上下文），并将音频token ID作为标签。实际上，如果模型的配置将其识别为文本到语音，Unsloth的集成可能会自动执行此操作。如果没有，我们可以这样做：
```

---

## 所有我们的模型

**URL:** llms-txt#all-our-models

**内容:**
  - 新&推荐模型
  - DeepSeek模型
  - Llama模型
  - Gemma模型
  - Qwen模型
  - Mistral模型
  - Phi模型
  - 其他（GLM、Orpheus、Smol、Llava等）模型

Unsloth模型目录，包含我们在Hugging Face上的所有[动态](https://docs.unsloth.ai/basics/unsloth-dynamic-2.0-ggufs)GGUF、4位、16位模型。

{% tabs %}
{% tab title="• GGUF + 4-bit" %} <a href="#deepseek-models" class="button secondary">DeepSeek</a><a href="#llama-models" class="button secondary">Llama</a><a href="#gemma-models" class="button secondary">Gemma</a><a href="#qwen-models" class="button secondary">Qwen</a><a href="#mistral-models" class="button secondary">Mistral</a><a href="#phi-models" class="button secondary">Phi</a>

**GGUFs** 让您可以在Ollama、Open WebUI和llama.cpp等工具中运行模型。\
**Instruct（4位）** safetensors可用于推理或微调。

### 新&推荐模型：

| 模型                                                                                      | 变体                | GGUF                                                                            | Instruct（4位）                                                                            |
| ------------------------------------------------------------------------------------------ | ---------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| [**gpt-oss** ](https://docs.unsloth.ai/models/gpt-oss-how-to-run-and-fine-tune)            | 120b                   | [链接](https://huggingface.co/unsloth/gpt-oss-120b-GGUF)                        | [链接](https://huggingface.co/unsloth/gpt-oss-120b-unsloth-bnb-4bit)                        |
|                                                                                            | 20b                    | [链接](https://huggingface.co/unsloth/gpt-oss-20b-GGUF)                         | [链接](https://huggingface.co/unsloth/gpt-oss-20b-unsloth-bnb-4bit)                         |
| [**DeepSeek-V3.1**](https://docs.unsloth.ai/models/deepseek-v3.1-how-to-run-locally)       | Terminus               | [链接](https://huggingface.co/unsloth/DeepSeek-V3.1-Terminus-GGUF)              | —                                                                                           |
|                                                                                            | V3.1                   | [链接](https://huggingface.co/unsloth/DeepSeek-V3.1-GGUF)                       | —                                                                                           |
| [**Qwen3-VL**](https://docs.unsloth.ai/models/qwen3-vl-how-to-run-and-fine-tune)           | 2B-Instruct            | [链接](https://huggingface.co/unsloth/Qwen3-VL-2B-Instruct-GGUF)                | [链接](https://huggingface.co/unsloth/Qwen3-VL-2B-Instruct-unsloth-bnb-4bit)                |
|                                                                                            | 2B-Thinking            | [链接](https://huggingface.co/unsloth/Qwen3-VL-2B-Thinking-GGUF)                | [链接](https://huggingface.co/unsloth/Qwen3-VL-2B-Thinking-unsloth-bnb-4bit)                |
|                                                                                            | 4B-Instruct            | [链接](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF)                | [链接](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-unsloth-bnb-4bit)                |
|                                                                                            | 4B-Thinking            | [链接](https://huggingface.co/unsloth/Qwen3-VL-4B-Thinking-GGUF)                | [链接](https://huggingface.co/unsloth/Qwen3-VL-4B-Thinking-unsloth-bnb-4bit)                |
|                                                                                            | 8B-Instruct            | [链接](https://huggingface.co/unsloth/Qwen3-VL-8B-Instruct-GGUF)                | [链接](https://huggingface.co/unsloth/Qwen3-VL-8B-Instruct-unsloth-bnb-4bit)                |
|                                                                                            | 8B-Thinking            | [链接](https://huggingface.co/unsloth/Qwen3-VL-8B-Thinking-GGUF)                | [链接](https://huggingface.co/unsloth/Qwen3-VL-8B-Thinking-unsloth-bnb-4bit)                |
|                                                                                            | 30B-A3B-Instruct       | [链接](https://huggingface.co/unsloth/Qwen3-VL-30B-A3B-Instruct-GGUF)           | —                                                                                           |
|                                                                                            | 30B-A3B-Thinking       | [链接](https://huggingface.co/unsloth/Qwen3-VL-30B-A3B-Thinking-GGUF)           | —                                                                                           |
|                                                                                            | 32B-Instruct           | [链接](https://huggingface.co/unsloth/Qwen3-VL-32B-Instruct-GGUF)               | [链接](https://huggingface.co/unsloth/Qwen3-VL-32B-Instruct-unsloth-bnb-4bit)               |
|                                                                                            | 32B-Thinking           | [链接](https://huggingface.co/unsloth/Qwen3-VL-32B-Thinking-GGUF)               | [链接](https://huggingface.co/unsloth/Qwen3-VL-32B-Thinking-unsloth-bnb-4bit)               |
|                                                                                            | 235B-A22B-Instruct     | [链接](https://huggingface.co/unsloth/Qwen3-VL-235B-A22B-Instruct-GGUF)         | —                                                                                           |
|                                                                                            | 235B-A22B-Thinking     | [链接](https://huggingface.co/unsloth/Qwen3-VL-235B-A22B-Thinking-GGUF)         | —                                                                                           |

*注意：由于文件大小限制，此处仅显示部分模型表格。完整表格请参考原始文档。*

{% endtab %}

{% tab title="• Instruct 16-bit" %}
16位和8位Instruct模型用于推理或微调：

| 模型                | 变体                | Instruct（16位）                                                          |
| -------------------- | ---------------------- | -------------------------------------------------------------------------- |
| **gpt-oss**（新）    | 20b                    | [链接](https://huggingface.co/unsloth/gpt-oss-20b)                         |
|                      | 120b                   | [链接](https://huggingface.co/unsloth/gpt-oss-120b)                        |
| **Gemma 3n**         | E2B                    | [链接](https://huggingface.co/unsloth/gemma-3n-E4B-it)                     |
|                      | E4B                    | [链接](https://huggingface.co/unsloth/gemma-3n-E2B-it)                     |
| **DeepSeek-R1-0528** | R1-0528-Qwen3-8B       | [链接](https://huggingface.co/unsloth/DeepSeek-R1-0528-Qwen3-8B)           |
|                      | R1-0528                | [链接](https://huggingface.co/unsloth/DeepSeek-R1-0528)                    |

*注意：由于文件大小限制，此处仅显示部分模型表格。完整表格请参考原始文档。*

{% endtab %}

{% tab title="• Base 4 + 16-bit" %}
Base模型通常用于微调目的：

| 模型        | 变体           | Base（16位）                                                    | Base（4位）                                                                           |
| ------------ | ----------------- | ---------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| **Gemma 3n** | E2B               | [链接](https://huggingface.co/unsloth/gemma-3n-E2B)              | [链接](https://huggingface.co/unsloth/gemma-3n-E2B-unsloth-bnb-4bit)                   |
|              | E4B               | [链接](https://huggingface.co/unsloth/gemma-3n-E4B)              | [链接](https://huggingface.co/unsloth/gemma-3n-E4B-unsloth-bnb-4bit)                   |
| **Qwen 3**   | 0.6 B             | [链接](https://huggingface.co/unsloth/Qwen3-0.6B-Base)           | [链接](https://huggingface.co/unsloth/Qwen3-0.6B-Base-unsloth-bnb-4bit)                |
|              | 1.7 B             | [链接](https://huggingface.co/unsloth/Qwen3-1.7B-Base)           | [链接](https://huggingface.co/unsloth/Qwen3-1.7B-Base-unsloth-bnb-4bit)                |
|              | 4 B               | [链接](https://huggingface.co/unsloth/Qwen3-4B-Base)             | [链接](https://huggingface.co/unsloth/Qwen3-4B-Base-unsloth-bnb-4bit)                  |
|              | 8 B               | [链接](https://huggingface.co/unsloth/Qwen3-8B-Base)             | [链接](https://huggingface.co/unsloth/Qwen3-8B-Base-unsloth-bnb-4bit)                  |
|              | 14 B              | [链接](https://huggingface.co/unsloth/Qwen3-14B-Base)            | [链接](https://huggingface.co/unsloth/Qwen3-14B-Base-unsloth-bnb-4bit)                 |
|              | 30B-A3B           | [链接](https://huggingface.co/unsloth/Qwen3-30B-A3B-Base)        | [链接](https://huggingface.co/unsloth/Qwen3-30B-A3B-Base-bnb-4bit)                     |

*注意：由于文件大小限制，此处仅显示部分模型表格。完整表格请参考原始文档。*

{% endtab %}
{% endtabs %}

---