#!/bin/bash
# ASR 一条龙：faster-whisper 补齐 → librispeech 4 引擎 → 判分
# 用法：bash asr-ep23-run-all.sh
set -e
PY=/d/work/measure-first-asr/.venv/Scripts/python.exe
cd /d/work/measure-first-asr/asr-bench/asr-ep23

echo "=== [1/3] faster-whisper 补齐 aishell 1500 句 ==="
$PY scripts/asr-ep23-batch.py --dataset aishell --engines faster-whisper --limit 1500

echo ""
echo "=== [2/3] librispeech 4 引擎 1500 句 ==="
$PY scripts/asr-ep23-batch.py --dataset librispeech --engines faster-whisper,whisper_hf,paraformer,sensevoice --limit 1500

echo ""
echo "=== [3/3] 判分（WER/CER/RTF）==="
$PY scripts/asr-ep23-score.py 2>&1 | tail -60

echo ""
echo "=== 全部完成 ==="
echo "cells 总数：$(ls cells/*.json 2>/dev/null | wc -l)"
