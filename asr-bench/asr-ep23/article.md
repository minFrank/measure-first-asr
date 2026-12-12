---
title: 语音识别实测：paraformer、Whisper-turbo、SenseVoice 等五引擎，中英双语谁更准
digest: 五引擎 ASR 中英双语实测：paraformer 中文最准、Whisper-turbo 英文最准、SenseVoice 双语最稳，CER/WER/RTF 同基准对比
cover: ./cover.png
series: ASR 实测
brand: 先测
author: 先测
---

# 语音识别实测：五个引擎，中英双语谁更准

大家好，这里是AI积木师。

五个 ASR 引擎、中英双语各 800 句测完。先说结论：**没有双语通吃的引擎**——中文最准的是 paraformer（字错率 1.7%），英文最准的是 Whisper-turbo（词错率 5.8%）；要一个模型双语都稳，是 SenseVoice（中文 3.0% / 英文 7.9%）。

## 速览

**中文** paraformer 一骑绝尘（CER 1.7%），**英文** Whisper-turbo 登顶（WER 5.8%）。但 paraformer 英文掉到 24%、Whisper-turbo 中文只有 9%——**各有所长，没有全能冠军**。

**要双语均衡**选 SenseVoice，**要实时**选 SenseVoice/paraformer（RTF<1）；**Whisper 系慢一个量级**（RTF 10–13），而且不输出中文标点。

## 术语说明

先统一几个关键词（定义取自行业标准口径，不自造）：

- **CER**（字错率，Character Error Rate）：(替换 S + 删除 D + 插入 I) ÷ 标准答案字数 N，**越低越好**。中文语音识别的行业标准指标，只看字、不看对错顺序之外的格式。
- **WER**（词错率，Word Error Rate）：同 CER，但按「词」算，**越低越好**。英文语音识别的行业标准指标。
- **RTF**（实时率，Real-Time Factor）：处理耗时 ÷ 音频时长。**<1 = 快于实时**（能做直播字幕/实时转写），>1 = 慢于实时（只能离线批处理）。
- **中位 / 均值 / 95% CI**：中位＝把分数排序取中间那个（少数极端值不容易带偏）；均值＝平均；95% CI＝均值的置信区间（范围越窄越稳）。本期中位多落在 0（过半样本全对），**所以榜里比的是均值 + 95% CI，不是中位**。

## 测试样本与方法

**测什么**：5 个引擎、中英双语各 800 句——

![样本构成脑图](./charts/samplemap.png)

AISHELL-1 中文 800（**Apache-2.0**，OpenSLR SLR33）＋ LibriSpeech 英文 800（test-other，**CC-BY 4.0**）。paraformer / SenseVoice 实跑 1500 句、其余 800 句，**榜按共同 800 句口径**，n 不同已在表中标注。

**怎么测**：16kHz 重采样、language/task 强制、温度 0，转写后统一判分——

![实测逻辑](./charts/method.png)

5 个引擎分三来源（全 E2E-ASR，端到端＝一步从音频出文字）：

![五引擎三来源脑图](./charts/engines.png)

**判分从严**：中文 CER =(S+D+I)/N、英文 WER 同理，标点不计入；判分器金样例 12 道全过。

**榜单不能证明**：只测了 5 个引擎（设计 8 个，WeNet/Parakeet 未跑）；只对测过版本负责；没测噪声/口音/远场。**系列呼应**：本文是 ASR 实测线首期，沿用与 OCR 实测同一套方法论——同基准、判据先冻结、金样例锁判分、数据可复跑。

## 一、中文：paraformer 一骑绝尘

![中文 CER 榜](./charts/cer-cn.png)

五个引擎在 AISHELL-1 中文测试集上的字错率（CER，越低越好）：

| 引擎 | CER 均值 | 95% CI | n | 速度 RTF |
|---|---|---|---|---|
| **paraformer** | **1.7%** | 1.6–1.8% | 1500 | 0.65 快 |
| SenseVoice | 3.0% | 2.6–3.4% | 1500 | 0.39 快 |
| Whisper large-v3 | 8.4% | 4.9–9.0% | 800 | 13.2 慢 |
| Whisper-turbo | 9.2% | 6.2–10.0% | 800 | 10.6 慢 |
| MMS | 30.3% | 27.6–30.6% | 800 | 1.9 |

**发现**：国产引擎（paraformer/SenseVoice）中文最强；Meta 的多语种大模型 MMS 在中文上反而最差（30%）——语种铺得太广，中文被摊薄了。

## 二、英文：Whisper-turbo 登顶

![英文 WER 榜](./charts/wer-en.png)

五个引擎在 LibriSpeech 英文测试集上的词错率（WER，越低越好）：

| 引擎 | WER 均值 | 95% CI | n | 速度 RTF |
|---|---|---|---|---|
| **Whisper-turbo** | **5.8%** | 4.5–7.0% | 800 | 10.0 慢 |
| SenseVoice | 7.9% | 6.7–9.2% | 1500 | 0.40 快 |
| MMS | 8.9% | 7.8–9.8% | 800 | 1.9 |
| Whisper large-v3 | 9.4% | 7.3–11.8% | 800 | 12.8 慢 |
| paraformer | 24.1% | 21.9–26.2% | 1500 | 0.44 快 |

**发现**：Whisper 系英文最强；**paraformer 英文掉到 24%**——它是中文模型，这一栏是「中文模型跨语种压力测试」，不是它英文做得差。

## 三、没有双语通吃

![中文英文双语象限](./charts/quadrant.png)

把中文 CER（横）和英文 WER（纵）画在一张图上，越靠左下越准：

- **paraformer** 靠左偏上——中文最好、英文最差，典型中文专精。
- **Whisper-turbo** 靠下偏右——英文最好、中文中游，英文专精。
- **SenseVoice** 在中间——双语都进前二，是唯一「一个模型管双语」的选择。

**结论：按你的语种选，别找全能冠军。**

## 四、速度：两极分化

![速度 RTF 对比](./charts/rtf.png)

RTF（处理耗时 ÷ 音频时长，**<1 = 快于实时**）：

- **实时级**：SenseVoice（0.39）、paraformer（0.65）——直播字幕、实时转写够用。
- **慢一个量级**：Whisper-turbo（10.6）、Whisper large-v3（13.2）——离线批处理，实时做不了。
- MMS（1.9）居中。

## 五、遇到的问题（bad case）

测的过程中踩到两个坑，都和「标准答案/判分口径」有关。

**① 标准答案没标点 → 标点 F1 是虚的**：AISHELL-1 / LibriSpeech 的标准答案本身没标点，所以标点 F1 在公开集上普遍虚高；Whisper 系中文标点 F1 = 0，是它压根不输出中文标点——**本期不拿标点 F1 当卖点**。

**② 中位饱和在 0，高下看均值**：过半样本全对，中位落在 0，分不出高下；所以榜里比的是**均值 + 95% CI**，不是中位。

## 六、你怎么选

| 你的场景 | 选谁 | 关键数字 |
|---|---|---|
| 中文语音转文字 | **paraformer** | CER 1.7% |
| 英文语音转文字 | **Whisper-turbo** | WER 5.8% |
| 中英双语都要 | **SenseVoice** | 中文 3.0% / 英文 7.9% |
| 实时字幕/转写 | **SenseVoice / paraformer** | RTF < 1 |
| 要中文标点 | SenseVoice / paraformer / MMS | Whisper 系中文标点 F1 = 0 |

**没有全能冠军，按语种和场景选。**

## 参考资料

**数据与判据**
- AISHELL-1（OpenSLR SLR33）：https://www.openslr.org/33/
- LibriSpeech：https://www.openslr.org/12/

**五个引擎**
- paraformer（FunASR）：https://github.com/modelscope/FunASR
- SenseVoice：https://github.com/FunAudioLLM/SenseVoice
- Whisper（turbo / large-v3）：https://github.com/openai/whisper
- MMS：https://huggingface.co/facebook/mms-1b-all

**实测代码**
- 代码库：https://github.com/minFrank/measure-first-asr/tree/main/asr-bench/asr-ep23
- 判分脚本：`asr-ep23-score.py`　批跑脚本：`asr-ep23-batch.py`
