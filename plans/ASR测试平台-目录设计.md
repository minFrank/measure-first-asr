# ASR 测试平台 · 本地目录设计

版本 v1.0（2026-12-02）· 变更记录见文末
架构：两仓制（照 measure-first-open-ocr / measure-first-xcr 成例）

---

## 一、平台仓 `measure-first-asr`（已建骨架）

```
measure-first-asr/
├── README.md                   # 定位/边界/快速接入/判据口径
├── .gitignore                  # data/ kb/ 不进仓（实测仓同步拉取）
├── serve.py                    # 单命令启动（python serve.py → 8880）
│
├── app/                        # FastAPI 后端（只读优先）
│   ├── main.py                 # 路由：14 只读 API + admin 写路径 + 三同步状态接口
│   ├── readers.py              # 只读数据层（samples/cells/leaderboard/engines）
│   ├── admin_io.py             # 写路径 W1-W5（入库/登记/归一化规则）
│   ├── db.py                   # SQLite 过程态（asr.db，gitignore）
│   └── models.py               # Pydantic 模型
│
├── web/                        # Vue 3 前端（dist 进仓免构建）
│   └── src/views/              # 六 Tab：
│       ├── Overview.vue        # 概览（三榜速览+版本状态）
│       ├── Samples.vue         # 语音样本库（列表+详情：播放器/错误对照）
│       ├── Leaderboard.vue     # 跨期分榜（序列/诊断/关键值/分桶 四视图）
│       ├── Engines.vue         # 档案（引擎档案|期数据 seg 切换）
│       ├── DataMgmt.vue        # 数据管理（入库/归一化规则库/三同步状态）
│       └── Settings.vue        # 设置（口径/闸门/文档索引）
│
├── tests/
│   ├── test_contract.py        # 契约测试（API 返回结构）
│   └── test_admin.py           # 写防线测试（红线拒收/成对校验/去重）
│
├── scripts/
│   ├── score_asr.py            # ★ 判分（asr-metrics-v1 + asr-tn-v1 + jiWER；池化口径）
│   ├── rescore.py              # 换口径重打分（不重跑推理——raw 输出在 cells）
│   ├── check_engine_updates.py # 引擎版本同步（HF/PyPI/GitHub vs kb/engines 基线）
│   ├── sync_sources.py         # 样本同步（探测源新增/版本/许可变更 → 补抓/降级告警）
│   ├── sync_episodes.py        # 期数同步（状态机+掉跑断点续跑）
│   ├── acceptance.py           # 十项验收
│   └── doc_audit.py            # 文档体检（数字动态口径短语）
│
├── kb/                         # 知识库事实源（文件即库）
│   ├── engines/                # 引擎档案 20+（version/upstream_kind/upstream_url/commit 基线/许可存证）
│   ├── criteria/
│   │   └── asr-metrics-v1.md   # 指标定义（三层：序列/诊断/关键值 + RTF + 分桶 + 池化口径）
│   ├── tn/
│   │   └── asr-tn-v1.md        # ★ 归一化规则（数字/标点/口语/大小写/复合词——独立版本化）
│   ├── sources.json            # 样本源登记（三态许可：ready/reference_only/pending_license）
│   ├── episodes.json           # 期数登记（状态机：备料/跑测中/成稿/已发）
│   ├── candidates.json         # 候选池（引擎+样本源）
│   ├── engine-updates.json     # 引擎版本检查快照
│   ├── sources-sync.json       # 样本同步快照
│   └── leaderboard.json        # 三榜锚（cells 重算为准）
│
└── plans/                      # 设计文档（改动升版本+变更记录）
    ├── ASR测试平台-方案设计-20261202.html
    ├── ASR测试平台-产品需求-PRD-v1.0.html
    ├── ASR测试平台-高保真设计-v1.0.html
    └── ASR测试平台-目录设计.md（本文件）
```

## 二、实测仓 `measure-first-asr-evals`（后续建）

```
measure-first-asr-evals/
├── README.md                   # 边界（平台在 measure-first-asr）
├── scripts/
│   ├── fetch_aishell.py        # 抓取管线（许可四校验+SHA-256 去重+真值抽检标记）
│   ├── fetch_commonvoice.py
│   ├── fetch_*.py              # 各源一个
│   ├── smoke_asr.py            # 冒烟（样本→推理→判分全链）
│   └── run_batch.py            # ★ 跑测（断点续跑；JSONL 存 raw 输出）
│
├── asr-bench/
│   ├── samples/<sid>/          # ★ 样本五件套（vs OCR 三件套 +2 标注）
│   │   ├── audio.wav           # 音频（16k 单声道为默认规格，meta 记原始规格）
│   │   ├── gt.txt              # 人工转写真值（按转写规范写）
│   │   ├── meta.json           # 场景/信噪比档/口音/说话人数/时长/领域/语言/许可/来源
│   │   ├── keywords.json       # 关键词标注（KER 用：词表+出现位置）
│   │   └── entities.json       # 实体标注（CTEM 用：类型+规范写法）
│   └── episodes/ep1-asr/
│       ├── EPISODE.json        # 期元数据（主题/样本集/口径版本）
│       └── cells/*.json        # ★ 逐格（engine/config/repeat/wer/cer_mer/er_*/ker/ctem/rtf/raw_text）
│
├── data/                       # 过程态（gitignore）
│   ├── reference_samples/      # 跑测副本（不入开源库：MDPBench 式/受限许可源）
│   └── results/                # 跑测日志/状态文件（PILOT_STATUS.md 续接用）
│
└── plans/
    └── epN-样本来源说明.md      # 每期来源核验（源/许可/抽样口径/存疑注记）
```

## 三、与 OCR 平台的设计差异（为什么这么设计）

| 点 | OCR | ASR | 理由 |
|---|---|---|---|
| 样本件数 | 三件套（img+gt+meta） | **五件套**（+keywords+entities） | KER/CTEM 指标要有标注才有数 |
| 判据文件 | cer-v1 一个 | **metrics 与 tn 分两个文件** | 归一化是 ASR 命根子（不同归一化差 25%），独立版本化 |
| cells 字段 | cer/status | + raw_text **必存** | 换口径不重跑推理（HF 榜实践），rescore.py 直接重算 |
| 逐格指标 | 单指标 | 三层 9 指标（wer/cer_mer/er_lex/er_num/er_ent/er_punc/ker/ctem/rtf） | 三层指标体系（方案决策 B） |
| 前端核心屏 | 样本对照 | **播放器 + 三栏错误高亮**（替换/删除/插入） | 听错在哪，是选型决策的核心证据 |
| 三同步 | 只有引擎版本检查 | 引擎版本 + 样本 + 期数 | 样本源会更新、期数会滚动（多期系列） |
| 判分陷阱 | — | **中文去空格**（jiWER 默认把空格算字符） | 业界实测 4.6% 能被算成 38.5% |

## 四、不变量（照搬 OCR 红线）

- 无许可不入库（黑名单 casefold）；三态管理（ready/reference_only/pending_license）
- 音频+真值成对才入库，缺 GT 标 gt_missing 不进榜
- SHA-256 去重；真值抽样人工核查
- 事实源只读（kb/ asr-bench/ 零写入，写只允许 data/ 与 admin 写路径）
- git 提交攒着，等用户验收点头后分组交付

## 变更记录

| 版本 | 日期 | 变更 |
|---|---|---|
| v1.0 | 2026-12-02 | 初版（两仓制/五件套/判据双文件/三同步） |
