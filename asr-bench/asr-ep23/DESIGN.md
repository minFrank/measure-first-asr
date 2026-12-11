# asr-ep23 中英双语基准 · 期设计（v1 待评审）

> 状态：**待评审**（2026-12-06）
> 依据：DESIGN.md（总设计 v2）+ SCORING.md（口径已冻结：wer@1/cer@1/rtf@1/punct@1/der@1）
> 角色：**基准定盘期**——后续 11 期全部与本期可比

---

## 一、期定位与卖点

- **主题**：中英双语基准——「ASR 引擎的公平起跑线」
- **作用**：定盘基准（样本量/口径/统计功效在此期验证），后续期锚定本期分数可比
- **标题候选**（过广告法红线，无「最/第一」）：
  1. `语音转文字谁准：8 引擎 × 10 小时中英基准实测`
  2. `ASR 中英双语基准：CER/RTF 双口径，数据全公开可复跑`
  3. `别再猜哪个语音识别好了：中英基准 8 引擎同台实测`
- **三评分**：稀缺 ★★ / 难度 ★★ / 价值 ★★★★（基准地基，价值在可比性）

## 二、判据（冻结口径，引用 SCORING.md）

| 指标 | 本期用法 |
|---|---|
| **CER**（中文榜） | AISHELL-1 test + 锚点中文（主指标） |
| **WER**（英文榜） | LibriSpeech test-other + 锚点英文（主指标） |
| **RTF** | 主口径：batch=1/排除首段预热/逐段中位；敏感性口径另报 |
| **标点 F1** | ep23 **人工标注标点子集 ≥50 句双标**（公开集无标点，禁自动加标） |
| 静音虚报 | 保留静音子集（≥10 分钟）测幻觉虚报率 |

- **双语出分冻结**：中文 CER 榜 + 英文 WER 榜，**不合并**
- **金样例**：SCORING.md §十 12 道已全过（本期待跑前再回归一次）

## 三、样本设计

| 集 | 内容 | n/时长 | 许可 | 角色 |
|---|---|---|---|---|
| **公开集·中文** | AISHELL-1 test | **10.03 小时（实测）**/7176 句/20 人 | Apache-2.0（OpenSLR SLR33 实证） | 与业界可比 |
| **公开集·英文** | LibriSpeech **test-other**（难子集） | ~5 小时/2939 句 | CC-BY 4.0 | 与业界可比 |
| **锚点集·中文** | 自采（≥30 说话人/多口音/多设备） | ≥2 小时/≥500 句 | 自有 | **headline 主榜** |
| **锚点集·英文** | 自采/合成（≥30 说话人） | ≥2 小时/≥500 句 | 自有 | headline 主榜 |
| 静音子集 | 纯静音/背景噪声 | ≥10 分钟 | 自造 | 虚报测试 |
| 标点子集 | 人工标标点 | ≥50 句双标 | 自有 | 标点 F1 |

- **样本量门槛**（SCORING.md §五）：每条件 ≥500 句/≥5h/≥30 说话人——公开集达标；锚点集不足则只作案例不排名
- **抽样**：固定 seed（写死 `asr-ep23.json`）；说话人 disjoint；分层（性别/年龄/口音/设备/时长）
- **登记**：samples_registry（源/许可/时长/SNR/设备/说话人/同意书/sha256）

## 四、引擎阵容（E2E-ASR 可测子集 · 8 个）

| 引擎 | 版本 pin | 语种榜 | 选它的理由 |
|---|---|---|---|
| Whisper large-v3 | 冻结权重哈希 | 中+英 | 基准锚（业界参照） |
| Whisper turbo | 同上 | 中+英 | 轻量对照 |
| FunASR-Paraformer | 同上 | 中 | 国产主力 |
| SenseVoice | 同上 | 中+英 | 国产情感/多语 |
| WeNet | 同上 | 中 | 国产流式 |
| Parakeet TDT 0.6B v3 | 同上 | 英 | 英文开源强 |
| MMS | 同上 | 中+英 | Meta 多语种 |
| faster-whisper（large-v3 同权重） | 同上 | 中+英 | 部署加速对照（同权重测加速） |

- **8 个全 E2E-ASR**（音频 LLM 不进本期，单列后续期）
- 每引擎：版本+权重哈希+license+冒烟状态记 `EPISODE.json`
- **解码协议**：language/task 强制、temperature 0、beam 冻结、16kHz 重采样

## 五·A、目录与数据规划（2026-12-07 定）

### 磁盘布局（ASR 实测仓独立，不借别的仓）

```
D:/work/measure-first-asr/                    # ASR 线专属仓（Apache-2.0 开源时只推源码/文档）
├── DESIGN.md                                 # 总设计（12 期）
├── SCORING.md                                # 判据冻结（wer@1/cer@1/rtf@1/punct@1/der@1）
└── asr-bench/asr-ep23/
    ├── DESIGN.md                             # 本期设计（本文件）
    ├── EPISODE.json                           # 引擎版本 pin/权重哈希/解码参数/seed/硬件
    ├── data/                                  # ★ 原始数据（不入 git）
    │   ├── aishell-1/
    │   │   ├── _raw/                          # 下载的压缩包（解压完即删，省 15GB）
    │   │   └── extracted/data_aishell/
    │   │       ├── wav/test/                  # ★ 只用 test（7176 句 / 10.03h / 20 人 / 实测）
    │   │       └── transcript/aishell_transcript_v0.8.txt
    │   ├── librispeech/test-other/            # ✅ 已就绪（2939 句 / 5h / 657MB）
    │   └── anchor/                             # 自采锚点集（audio/ + meta.json）
    ├── samples/                                # ★ 抽样清单（跑什么由这里定）
    │   ├── asr-ep23.json                       # 本期抽样（固定 seed=42，说话人 disjoint）
    │   └── samples_registry.json               # 登记：源/许可/时长/SNR/设备/说话人/同意书/sha256
    ├── audio/                                  # 统一 16kHz 单声道缓存（可随时重建，跑完可删）
    ├── cells/                                  # ★ 事实源：逐句判分 json（engine__utt.json）
    ├── merged_scores.json                      # 中文 CER 榜 + 英文 WER 榜（分列不合并）
    ├── summary.json                            # 中位/均值/CI/胜率/RTF
    ├── scripts/
    │   ├── asr-ep23-batch.py                   # ✅ 已写（含金样例门禁）
    │   ├── asr-ep23-score.py                   # ✅ 已写（12 道金样例内嵌）
    │   ├── asr-ep23-assets.py                  # 配图（待写）
    │   └── asr-ep23-upload.py                  # CDN 上传（待写）
    ├── assets/                                 # 图 HTML 模板 + 截图
    └── article_draft.md
```

### 数据来源与体量

| 数据 | 来源 | 许可 | 体量 | 用途 |
|---|---|---|---|---|
| AISHELL-1 **test** | OpenSLR **SLR33**（data_aishell.tgz，15GB 含训练集） | **Apache-2.0** | 7176 句 / **10.03h（实测）** / 20 说话人 | 中文 CER 榜（业界可比） |
| LibriSpeech **test-other** | OpenSLR SLR12（已解压） | CC-BY 4.0 | 2939 句 / 5h / 657MB | 英文 WER 榜（业界可比） |
| 锚点集 | 自采 | 自有（同意书） | ≥30 说话人 / ≥2h | headline 主榜 |

**下载纪律**：
- 只取 `test` 子集，训练集不落盘（解压时用 `--wildcards '*/test/*'` 或解压后立即删）
- 压缩包放 `_raw/`，解压验证 sha256 后删除（省 15GB）
- **D 盘现状**：可用 363GB（732G 总 / 369G 已用）——下 AISHELL 完整包+解压峰值 ~33GB，净占 18GB，**下完剩 ~345GB**，无空间风险

### 命名与不变量

- `cells/{engine}__{utt_id}.json`（双下划线分隔，与 OCR 线一致）
- `audio/{corpus}/{utt_id}.wav`（统一 16kHz 单声道，PCM16）
- 抽样清单一旦生成 **不再改动**（改抽样 = 换期）；seed 写死在 `samples/asr-ep23.json`
- 事实源只读规则：`cells/`、`samples_registry.json` 生成后只读；重跑必须显式清格

### 与 OCR / 语音线的隔离

| 线 | 仓 | 环境 |
|---|---|---|
| OCR 实测 | `D:/work/ocr-realtest`（`.venv-mf16`） | paddle/torch/transformers 4.45.2 |
| 声音克隆 | `D:/work/measure-first-voice`（VoiceStudio venv） | faster-whisper/funasr |
| **ASR 实测** | **`D:/work/measure-first-asr`（本期新建 `.venv`）** | 待建（复用 VoiceStudio 的 faster-whisper/funasr） |

> **教训（2026-12-07）**：OCR 线曾借用 xor-agent 的 venv，导致依赖耦合、复现困难。ASR 线**从第一天起就独立**——脚本、数据、环境全在本仓。

## 五、目录设计（脚本视角）

> 磁盘/数据布局见上一节；本节只列脚本与产物。

```
asr-bench/asr-ep23/
├── EPISODE.json              # 引擎版本/权重哈希/解码/seed/硬件
├── DESIGN.md / SCORING-REF.md
├── cells/                    # 逐句判分 json
├── merged_scores.json        # 中文 CER 榜 + 英文 WER 榜（分列）
├── summary.json              # 中位/均值/CI/胜率/RTF
├── samples_registry.json     # 样本登记（含 sha256/同意书）
├── article_draft.md
├── assets/ + cdn_urls.json
scripts/
├── asr-ep23-batch.py         # 批跑（checkpoint/RTF 埋点）
├── asr-ep23-score.py         # 判分（金样例 12 道内嵌回归）
├── asr-ep23-assets.py        # 配图（chrome headless + 波形图）
└── asr-ep23-upload.py
```

## 六、代码标准

- 类型注解/docstring（口径来源）/dataclass/常量集中（`WER_CRITERIA="wer@1"`）
- **金样例 12 道**内嵌测试（CI 跑绿才批跑）；翻车计 WER 1.0 不剔除；checkpoint 断点续跑
- **运行协议**：3 次重复报方差；batch=1；fp16/fp32 标注；峰值显存/模型体积埋点

## 七、配图与封面（品牌铁律 8 条）

| 图 | 内容 |
|---|---|
| 封面 900×383 | 品牌模板 + 主标「语音转文字谁准 / 8 引擎 · 中英基准」+ 角标（系列 1/12） |
| 方法图 | 流程（音频→重采样→引擎→转写→双轨判分） |
| **波形图** | 错误标注波形（高亮 S/D/I 区间）+ 静音幻觉波形——ASR 特色 |
| 结论图 | 双榜对比（中文 CER 榜/英文 WER 榜 + RTF 散点） |

chrome headless 精确截图；品牌卡 y=28/slogan y=64；图传 CDN；pre_publish_gate+lapis。

## 八、内容六章

| 章 | 内容 | 本期重点 |
|---|---|---|
| 一、为什么测 | 场景痛点（会议记不住/字幕错） | 读者留言 |
| 二、术语 | **WER/CER 全称+公式+白话**（比喻标注）；RTF/标点 F1 | — |
| 三、8 引擎 | 差异对比（架构：CTC/Attention/Transducer）+ 官网截图 | — |
| 四、测试方法 | 方法图+样本来源段（源/许可/口径/存疑）+代码出处 | 标点子集说明 |
| 五、结论速览 | **双榜分列** + RTF 散点 + 静音虚报 + 败例分析（错误分类学） | 波形图 |
| 六、写在最后 | 两句（去哪下+私信）+ 合集导航 | — |

**付费深度**：错误分类（漏字/同音/数字/术语/标点/幻觉）+ 部署成本表 + 选型矩阵 + 局限声明（污染标注）

## 九、流程与闸门

```
自采锚点集（≥30 人/语种+同意书）→ 装引擎+冒烟 → 金样例回归 → 批跑
→ score → 你审双榜 → 归档（kb/data+catalog 更新）→ 成稿+配图
→ pre_publish_gate + lapis → 推草稿箱（等指令）
```

**功效分析**（P0-2 要求）：批跑前算「检测 1% CER 差异需多少句」——确认 500 句够不够，不够补样。

## 十、风险

| 风险 | 对策 |
|---|---|
| 自采锚点集说话人凑不齐（≥30/语种） | 降级 case study（禁排名）并落稿 |
| 标点子集双标成本 | 50 句人工双标（工作量 1 天） |
| 公开集污染 | 双榜分列+「可能偏乐观」标注 |
| 长音频 OOM | 切段跑+拼接规则预注册 |
| 判分回归 | 金样例 12 道 CI 锁死 |

## 十一、工作量

- 自采锚点集（录音+转写+同意书）：**3-5 天**（关键路径，先行）
- 装引擎+适配器+冒烟：1 天
- 批跑（8 引擎 × 10h）：4-6 小时（后台）
- 判分+成稿+配图：1 天

## 评审清单

1. [ ] 期定位（基准定盘）+ 标题候选
2. [ ] 样本（公开 10h + 锚点 4h + 静音/标点子集）
3. [ ] 引擎 8 个（全 E2E）
4. [ ] 双榜出分 + 功效分析
5. [ ] 代码标准 + 金样例回归
6. [ ] 配图（含波形图）+ 六章
7. [ ] 风险 + 工作量（自采 3-5 天关键路径）

**点头后开工**（先自采锚点集）。
