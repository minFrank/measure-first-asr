"""asr-ep23 批跑：中英双语基准（8 引擎 · 公开集 + 锚点集）。

口径：SCORING.md（已冻结 wer@1/cer@1/rtf@1/punct@1/der@1）
运行协议：batch=1、temperature 0、beam 冻结、16kHz 重采样、3 次重复报方差

用法：
  python asr-ep23-batch.py --engines faster_whisper --dataset librispeech --limit 20
  python asr-ep23-batch.py --engines faster_whisper,paraformer --dataset aishell
  python asr-ep23-batch.py --list-engines

产出：cells/{engine}__{utt_id}.json（逐句）+ batch_log.jsonl（RTF/耗时）
断点续跑：cells 已存在则跳过。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
import wave
from dataclasses import dataclass, asdict
from pathlib import Path

BASE = Path(r"D:/work/measure-first-asr/asr-bench/asr-ep23")
AUDIO = BASE / "audio"
CELLS = BASE / "cells"
LOG = BASE / "batch_log.jsonl"

TARGET_SR = 16000


@dataclass
class Utt:
    utt_id: str
    audio_path: str
    ref: str
    lang: str          # zh / en
    speaker: str = ""
    dur_s: float = 0.0
    corpus: str = ""   # librispeech / aishell / anchor


# ── 数据加载 ──────────────────────────────────────────────────────────
def load_librispeech(limit: int = 0) -> list[Utt]:
    """LibriSpeech test-other：trans.txt（utt_id 文本）+ speaker/chapter/*.flac。"""
    root = None
    for base in (BASE / "data", AUDIO):   # data/ 为规范位置，audio/ 兼容旧布局
        for cand in base.rglob("test-other"):
            if cand.is_dir():
                root = cand
                break
        if root:
            break
    if root is None:
        return []
    utts: list[Utt] = []
    for trans in root.rglob("*.trans.txt"):
        for line in trans.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = line.split(" ", 1)
            if len(parts) != 2:
                continue
            uid, text = parts
            spk = uid.split("-")[0]
            cand = list(trans.parent.glob(f"{uid}.flac")) + list(trans.parent.glob(f"{uid}.wav"))
            if not cand:
                continue
            utts.append(Utt(uid, str(cand[0]), text.strip(), "en", spk, corpus="librispeech"))
            if limit and len(utts) >= limit:
                return utts
    return utts


def load_aishell(limit: int = 0) -> list[Utt]:
    """AISHELL-1 test：transcript 文本 + wav/test/S0XXX/*.wav 分离结构。

    数据形态（HF shenyunhang/AISHELL-1 镜像实测）：
      data_aishell/transcript/aishell_transcript_v0.8.txt   # BAC009S0764W0121 甚 至 ...
      data_aishell/wav/test/S0764/BAC009S0764W0121.wav
    注意：utt_id 里含说话人（BAC009 + S0764 + W0121），说话人用于聚类 bootstrap。
    """
    # 挑选有效 root：必须同时有 transcript 且 wav/test 有文件
    # （目录里可能有 probe/、test_only/ 等残留同名目录——2026-12-08 踩坑）
    root = None
    for base in (BASE / "data", AUDIO):
        for cand in base.rglob("data_aishell"):
            if not cand.is_dir():
                continue
            has_trans = any(cand.rglob("aishell_transcript*.txt"))
            test_dir = cand / "wav" / "test"
            if has_trans and test_dir.exists() and any(test_dir.rglob("*.wav")):
                root = cand
                break
        if root:
            break
    if root is None:
        return []

    # transcript
    trans = None
    for cand in root.rglob("aishell_transcript*.txt"):
        trans = cand
        break
    if trans is None:
        return []

    # wav 索引：utt_id → path（优先 test 目录，没有则全量）
    wav_index: dict[str, str] = {}
    test_dir = root / "wav" / "test"
    search_root = test_dir if test_dir.exists() else root / "wav"
    for w in search_root.rglob("*.wav"):
        wav_index[w.stem] = str(w)

    utts: list[Utt] = []
    for line in trans.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.strip().split(" ", 1)
        if len(parts) != 2:
            continue
        uid, text = parts
        p = wav_index.get(uid)
        if not p:
            continue
        m = re.search(r"(S\d{4})W", uid)
        utts.append(Utt(uid, p, text.strip().replace(" ", ""), "zh",
                        m.group(1) if m else "", corpus="aishell"))
        if limit and len(utts) >= limit:
            return utts
    return utts


def load_anchor(limit: int = 0) -> list[Utt]:
    """锚点集：anchor/registry.json（自采或克隆合成，登记见 samples_registry）。"""
    reg = BASE / "samples_registry.json"
    if not reg.exists():
        return []
    utts: list[Utt] = []
    for r in json.loads(reg.read_text(encoding="utf-8")).get("utterances", []):
        utts.append(Utt(r["utt_id"], r["audio_path"], r["ref"], r["lang"],
                        r.get("speaker", ""), r.get("dur_s", 0), r.get("corpus", "anchor")))
        if limit and len(utts) >= limit:
            break
    return utts


# ── 引擎适配（统一返回 {text, wall_s, err}）──────────────────────────
_cache: dict = {}


def _cached(key: str, factory):
    if key not in _cache:
        _cache[key] = factory()
    return _cache[key]


def run_faster_whisper(u: Utt, model_size: str = "large-v3") -> dict:
    from faster_whisper import WhisperModel
    m = _cached(f"fw_{model_size}", lambda: WhisperModel(
        model_size, device="cpu", compute_type="int8", download_root="D:/cache/huggingface"))
    t0 = time.time()
    segs, _ = m.transcribe(u.audio_path, language=u.lang, beam_size=5,
                           temperature=0.0, vad_filter=False,
                           initial_prompt="以下是简体中文转写。" if u.lang == "zh" else None)
    text = "".join(s.text for s in segs).strip()
    return {"text": text, "wall_s": round(time.time() - t0, 3), "err": ""}


def run_whisper_hf(u: Utt, model_id: str = "openai/whisper-large-v3") -> dict:
    import torch
    from transformers import pipeline
    p = _cached(f"hf_{model_id}", lambda: pipeline(
        "automatic-speech-recognition", model=model_id,
        torch_dtype=torch.float32, device=-1))
    t0 = time.time()
    out = p(u.audio_path, generate_kwargs={"language": u.lang, "temperature": 0.0})["text"]
    return {"text": out.strip(), "wall_s": round(time.time() - t0, 3), "err": ""}


def run_funasr(u: Utt, model_id: str = "paraformer-zh") -> dict:
    from funasr import AutoModel
    m = _cached(f"funasr_{model_id}", lambda: AutoModel(model=model_id, disable_update=True))
    t0 = time.time()
    res = m.generate(input=u.audio_path, batch_size=1)
    text = res[0].get("text", "") if res else ""
    return {"text": text.strip(), "wall_s": round(time.time() - t0, 3), "err": ""}


def run_sensevoice(u: Utt) -> dict:
    from funasr import AutoModel
    m = _cached("sensevoice", lambda: AutoModel(model="iic/SenseVoiceSmall", disable_update=True))
    t0 = time.time()
    res = m.generate(input=u.audio_path, language="auto", use_itn=False, batch_size=1)
    text = res[0].get("text", "") if res else ""
    # SenseVoice 输出带 <|zh|><|NEUTRAL|> 等标记，剥掉
    import re
    text = re.sub(r"<\|[^|]*\|>", "", text).strip()
    return {"text": text, "wall_s": round(time.time() - t0, 3), "err": ""}


def run_whisper_turbo(u: Utt) -> dict:
    """whisper turbo（faster-whisper 加速，large-v3 的轻量对照）。"""
    return run_faster_whisper(u, model_size="turbo")


_mms_lang_cache: dict = {}


def run_mms(u: Utt, model_id: str = "facebook/mms-1b-all") -> dict:
    """Meta MMS（Wav2Vec2 CTC，多语种）——按语种加载 adapter。"""
    import numpy as np
    import soundfile as sf
    import torch
    from transformers import AutoProcessor, Wav2Vec2ForCTC

    def _load():
        proc = AutoProcessor.from_pretrained(model_id)
        model = Wav2Vec2ForCTC.from_pretrained(model_id)
        return proc, model

    proc, model = _cached(f"mms_{model_id}", _load)
    lang_code = "cmn-script_simplified" if u.lang == "zh" else "eng"
    t0 = time.time()
    if _mms_lang_cache.get(id(model)) != lang_code:
        proc.tokenizer.set_target_lang(lang_code)
        model.load_adapter(lang_code)
        _mms_lang_cache[id(model)] = lang_code
    arr, sr = sf.read(u.audio_path, dtype="float32")
    if arr.ndim > 1:
        arr = arr.mean(axis=1)
    if sr != TARGET_SR:
        import librosa
        arr = librosa.resample(arr, orig_sr=sr, target_sr=TARGET_SR)
    inputs = proc(arr, sampling_rate=TARGET_SR, return_tensors="pt")
    with torch.no_grad():
        logits = model(**inputs).logits
    ids = torch.argmax(logits, dim=-1)[0]
    text = proc.decode(ids).strip()
    return {"text": text, "wall_s": round(time.time() - t0, 3), "err": ""}


ENGINES = {
    "faster_whisper": run_faster_whisper,
    "faster-whisper": run_faster_whisper,   # 连字符别名（命令行常用）
    "whisper_hf": run_whisper_hf,
    "whisper-hf": run_whisper_hf,
    "paraformer": run_funasr,
    "sensevoice": run_sensevoice,
    "sense-voice": run_sensevoice,
    "whisper_turbo": run_whisper_turbo,
    "whisper-turbo": run_whisper_turbo,
    "mms": run_mms,
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--engines", default="faster_whisper")
    ap.add_argument("--dataset", default="librispeech", choices=["librispeech", "aishell", "anchor"])
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--list-engines", action="store_true")
    args = ap.parse_args()

    if args.list_engines:
        print("可用引擎:", ", ".join(ENGINES))
        return

    loaders = {"librispeech": load_librispeech, "aishell": load_aishell, "anchor": load_anchor}
    utts = loaders[args.dataset](args.limit)
    if not utts:
        print(f"[!] 数据集 {args.dataset} 未就绪（audio/ 下找不到）——先下载/解压")
        return

    engines = [e.strip() for e in args.engines.split(",") if e.strip()]
    CELLS.mkdir(parents=True, exist_ok=True)
    print(f"数据集 {args.dataset}: {len(utts)} 句 × 引擎 {len(engines)} = {len(utts)*len(engines)} 格", flush=True)

    with LOG.open("a", encoding="utf-8") as lg:
        n = 0
        for eng in engines:
            fn = ENGINES.get(eng)
            if fn is None:
                print(f"[!] 未知引擎 {eng}", flush=True)
                continue
            for u in utts:
                n += 1
                cell = CELLS / f"{eng}__{u.utt_id}.json"
                if cell.exists():
                    continue
                t0 = time.time()
                try:
                    r = fn(u)
                except Exception as e:
                    r = {"text": "", "wall_s": round(time.time() - t0, 3),
                         "err": f"{type(e).__name__}: {str(e)[:200]}"}
                rec = {"engine": eng, "utt_id": u.utt_id, "lang": u.lang,
                       "ref": u.ref, "hyp": r["text"], "wall_s": r["wall_s"],
                       "err": r["err"], "corpus": u.corpus, "speaker": u.speaker,
                       "audio": u.audio_path}
                cell.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
                lg.write(json.dumps(rec, ensure_ascii=False) + "\n")
                lg.flush()
                print(f"[{n}] {eng} {u.utt_id} {len(r['text'])}字 {r['wall_s']}s "
                      f"{r['err'][:50]}", flush=True)


if __name__ == "__main__":
    main()
