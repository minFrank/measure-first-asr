#!/bin/bash
# 只补缺口：whisper_turbo + faster-whisper（MMS 已 1600/1600，跳过）
cd /d/work/measure-first-asr/asr-bench/asr-ep23
PY=/d/work/measure-first-asr/.venv/Scripts/python.exe
for ds in aishell librispeech; do
  echo "=== dataset=$ds ==="
  "$PY" scripts/asr-ep23-batch.py --engines whisper_turbo,faster-whisper --dataset "$ds" --limit 800
done
echo "=== 补缺完成（whisper_turbo + faster-whisper）==="
