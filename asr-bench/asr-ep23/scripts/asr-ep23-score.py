"""asr-ep23 判分：WER / CER / RTF / 标点 F1（口径冻结见 SCORING.md）。

冻结口径：wer@1 / cer@1 / rtf@1 / punct@1 / der@1
- 中文按 CER、英文按 WER，**双榜不合并**
- 失败计 1.0，不剔除
- 标点容差 ±1（用户 2026-12-06 拍板 A）
- bootstrap CI 按说话人聚类

用法：
  python asr-ep23-score.py                 # 判分 + 汇总（含金样例自检）
  python asr-ep23-score.py --gold-only     # 只跑金样例 12 道
"""
from __future__ import annotations

import argparse
import json
import random
import re
import statistics
import sys
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

BASE = Path(r"D:/work/measure-first-asr/asr-bench/asr-ep23")
CELLS = BASE / "cells"

# ── 归一化（对称：GT 和 hyp 同一套）──────────────────────────────────
ABBREV = {
    "mr.": "mister", "mrs.": "missus", "dr.": "doctor", "prof.": "professor",
    "st.": "saint", "vs.": "versus", "etc.": "et cetera",
}
NUM_WORDS = {
    "0": "zero", "1": "one", "2": "two", "3": "three", "4": "four",
    "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine",
}


def normalize(text: str, lang: str) -> str:
    s = unicodedata.normalize("NFC", text).lower().strip()
    # 英文：缩写展开（在删标点之前——顺序错了会漏，2026-12-06 踩坑）
    if lang == "en":
        for k, v in ABBREV.items():
            s = s.replace(k, v)
        s = re.sub(r"'s\b", " s", s)
        s = re.sub(r"n't\b", " not", s)
        s = re.sub(r"'re\b", " are", s)
        s = re.sub(r"'ve\b", " have", s)
        s = re.sub(r"'ll\b", " will", s)
        s = re.sub(r"'d\b", " had", s)
        s = re.sub(r"[^\w\s]", " ", s)
        s = re.sub(r"\s+", " ", s).strip()
        return s
    # 中文：去掉标点与空白（中英混排时保留英文词，两侧空格统一）
    s = re.sub(r"[，。！？、；：\"'（）【】《》,.;:!?()\[\]{}<>~\-—…·]", "", s)
    s = re.sub(r"\s+", "", s)
    return s


def tokens(text: str, lang: str) -> list[str]:
    return text.split() if lang == "en" else list(text)


# ── 编辑距离 + S/D/I 分解 ────────────────────────────────────────────
def edit_ops(ref: list[str], hyp: list[str]) -> tuple[int, int, int]:
    """返回 (Substitutions, Deletions, Insertions)。"""
    n, m = len(ref), len(hyp)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if ref[i - 1] == hyp[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
    # 回溯分解
    i, j = n, m
    S = D = I = 0
    while i > 0 or j > 0:
        if i > 0 and j > 0 and ref[i - 1] == hyp[j - 1] and d[i][j] == d[i - 1][j - 1]:
            i, j = i - 1, j - 1
        elif i > 0 and d[i][j] == d[i - 1][j] + 1:
            D += 1
            i -= 1
        elif j > 0 and d[i][j] == d[i][j - 1] + 1:
            I += 1
            j -= 1
        else:
            S += 1
            i, j = i - 1, j - 1
    return S, D, I


def wer(ref: str, hyp: str, lang: str) -> tuple[float, dict]:
    r, h = tokens(normalize(ref, lang), lang), tokens(normalize(hyp, lang), lang)
    if not r:
        return (0.0 if not h else 1.0), {"S": 0, "D": 0, "I": len(h), "N": 0}
    S, D, I = edit_ops(r, h)
    return round((S + D + I) / len(r), 4), {"S": S, "D": D, "I": I, "N": len(r)}


# ── 标点 F1（±1 容差）────────────────────────────────────────────────
PUNCT = set("，。！？、；：,.!?;:")


def punct_marks(text: str) -> list[tuple[int, str]]:
    """返回 [(累积字符位置, 标点)]。"""
    out, pos = [], 0
    for ch in text:
        if ch in PUNCT:
            out.append((pos, ch))
        else:
            pos += 1
    return out


def punct_f1(ref: str, hyp: str, tol: int = 1) -> tuple[float, float, float]:
    r = punct_marks(ref)
    h = punct_marks(hyp)
    used = [False] * len(h)
    tp = 0
    for pos, mark in r:
        for k, (hpos, hmark) in enumerate(h):
            if used[k] or hmark != mark:
                continue
            if abs(hpos - pos) <= tol:
                used[k] = True
                tp += 1
                break
    fp = len(h) - tp
    fn = len(r) - tp
    prec = tp / (tp + fp) if (tp + fp) else (1.0 if not r else 0.0)
    rec = tp / (tp + fn) if (tp + fn) else 1.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return round(prec, 4), round(rec, 4), round(f1, 4)


# ── 金样例 12 道（锁死判分程序）──────────────────────────────────────
GOLD = [
    # (说明, ref, hyp, lang, 期望值, 指标)
    ("完美匹配", "今天天气不错", "今天天气不错", "zh", 0.0, "cer"),
    ("单字替换 S=1/6", "今天天气不错啊", "今天天气很好啊", "zh", round(2 / 7, 4), "cer"),
    ("删字 D=1/5", "语音识别测试", "语音识测试", "zh", round(1 / 6, 4), "cer"),
    ("多字 I=1/5", "语音识别测试", "语音识别测测试", "zh", round(1 / 6, 4), "cer"),
    ("全错 1.0", "完全不同的内容", "另外一些文字吧", "zh", 1.0, "cer"),
    ("空输出计 1.0", "语音识别", "", "zh", 1.0, "cer"),
    ("英文完美", "the quick brown fox", "the quick brown fox", "en", 0.0, "wer"),
    ("英文 S=1/4", "the quick brown fox", "the quick brown box", "en", round(1 / 4, 4), "wer"),
    ("英文删词 D=1/4", "the quick brown fox", "the brown fox", "en", round(1 / 4, 4), "wer"),
    ("英文缩略展开", "dr. smith is here", "doctor smith is here", "en", 0.0, "wer"),
    ("中文空格不计", "语音 识别 测试", "语音识别测试", "zh", 0.0, "cer"),
    ("标点不计入 CER", "你好，世界！", "你好世界", "zh", 0.0, "cer"),
]


def run_gold() -> bool:
    print("\n=== 金样例 12 道 ===")
    ok = 0
    for i, (desc, ref, hyp, lang, expect, metric) in enumerate(GOLD, 1):
        got, detail = wer(ref, hyp, lang)
        pass_ = abs(got - expect) < 1e-6
        ok += pass_
        print(f"{'✅' if pass_ else '❌'} T{i:02d} {desc}: got={got} expect={expect} {detail}")
    # 标点容差抽检
    p, r, f = punct_f1("你好，世界。", "你好世界。", tol=1)
    print(f"标点 F1（漏一个逗号）: P={p} R={r} F1={f}")
    print(f"\n结果：{ok}/{len(GOLD)} 通过")
    return ok == len(GOLD)


# ── 汇总 + bootstrap CI（按说话人聚类）──────────────────────────────
def bootstrap_ci(values: list[float], speakers: list[str], n: int = 1000) -> tuple[float, float]:
    rng = random.Random(42)
    groups: dict[str, list[float]] = defaultdict(list)
    for v, s in zip(values, speakers):
        groups[s or "_"].append(v)
    keys = list(groups)
    if len(keys) < 2:
        m = statistics.mean(values) if values else 0.0
        return round(m, 4), round(m, 4)
    stats = []
    for _ in range(n):
        pick = [groups[rng.choice(keys)] for _ in keys]
        flat = [x for g in pick for x in g]
        stats.append(statistics.mean(flat))
    stats.sort()
    return round(stats[int(0.025 * n)], 4), round(stats[int(0.975 * n)], 4)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold-only", action="store_true")
    args = ap.parse_args()

    gold_ok = run_gold()
    if args.gold_only:
        sys.exit(0 if gold_ok else 1)
    if not gold_ok:
        print("\n❌ 金样例未全过——禁止出分（SCORING.md 纪律）")
        sys.exit(1)

    files = sorted(CELLS.glob("*.json"))
    if not files:
        print("\n[!] cells/ 空——还没批跑")
        return

    rows = []
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        lang = d.get("lang", "zh")
        if d.get("err"):
            score, detail = 1.0, {"S": 0, "D": 0, "I": 0, "N": 0, "err": True}
        else:
            score, detail = wer(d.get("ref", ""), d.get("hyp", ""), lang)
        p, r_, f1 = punct_f1(d.get("ref", ""), d.get("hyp", ""), tol=1)
        rows.append({**d, "score": score, "ops": detail, "punct_p": p, "punct_r": r_, "punct_f1": f1})

    # 分榜：中文 CER 榜 / 英文 WER 榜（不合并）
    summary: dict = {}
    for lang, key in (("zh", "中文CER榜"), ("en", "英文WER榜")):
        sub_lang = [r for r in rows if r.get("lang") == lang]
        if not sub_lang:
            continue
        board = {}
        for eng in sorted({r["engine"] for r in sub_lang}):
            sub = [r for r in sub_lang if r["engine"] == eng]
            vals = [r["score"] for r in sub]
            spk = [r.get("speaker", "") for r in sub]
            lo, hi = bootstrap_ci(vals, spk)
            rtfs = [r["wall_s"] / max(1e-6, _dur(r)) for r in sub if r.get("wall_s")]
            board[eng] = {
                "n": len(sub),
                "n_err": sum(1 for r in sub if r.get("err")),
                "cer_or_wer_median": round(statistics.median(vals), 4),
                "mean": round(statistics.mean(vals), 4),
                "ci95": [lo, hi],
                "punct_f1_median": round(statistics.median([r["punct_f1"] for r in sub]), 4),
                "rtf_median": round(statistics.median(rtfs), 3) if rtfs else None,
            }
        summary[key] = board

    (BASE / "merged_scores.json").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
    (BASE / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    for key, board in summary.items():
        print(f"\n=== {key} ===")
        for eng, s in sorted(board.items(), key=lambda x: x[1]["cer_or_wer_median"]):
            print(f"{eng:18} n={s['n']:4} 中位={s['cer_or_wer_median']:.4f} "
                  f"CI95=[{s['ci95'][0]:.3f},{s['ci95'][1]:.3f}] "
                  f"标点F1={s['punct_f1_median']:.3f} RTF={s['rtf_median']}")


def _dur(r: dict) -> float:
    """音频时长（用于 RTF）；缺则 1.0 占位并在汇总标注。"""
    p = Path(r.get("audio", ""))
    if not p.exists():
        return 1.0
    try:
        with wave.open(str(p)) as w:
            return w.getnframes() / w.getframerate()
    except Exception:
        return 1.0


if __name__ == "__main__":
    main()
