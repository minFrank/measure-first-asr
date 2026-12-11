#!/bin/bash
# 补跑 3 个新引擎（whisper-large-v3/turbo via faster-whisper + MMS），双语各 800
cd /d/work/measure-first-asr/asr-bench/asr-ep23
PY=/d/work/measure-first-asr/.venv/Scripts/python.exe
for ds in aishell librispeech; do
  echo "=== dataset=$ds ==="
  "$PY" scripts/asr-ep23-batch.py --engines mms,whisper_turbo,faster-whisper --dataset "$ds" --limit 800
done
echo "=== 全部补跑完成 ==="
