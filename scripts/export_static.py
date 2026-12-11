#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
静态导出脚本：把动态平台的数据导出成 GitHub Pages 可发的静态站。
用法：python scripts/export_static.py
产出：docs/index.html + docs/data/*.json（GitHub Pages 从 docs/ 发布）

双轨部署（2026-12-02 定案）：
- 动态版（本机 serve.py）：管理/跑测/质检闸门——自己用
- 静态版（docs/ → GitHub Pages）：榜单/样本预览/期报告——给读者看
同步链路：每次跑测完 / 期报告定稿 → 跑本脚本 → git push → Pages 自动更新
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "kb"
DOCS = ROOT / "docs"
DATA_OUT = DOCS / "data"


def export_json() -> int:
    """把 kb/ 的事实源导出成 Pages 用的 JSON（只读快照）。"""
    DATA_OUT.mkdir(parents=True, exist_ok=True)
    n = 0
    for name in ("leaderboard.json", "engines", "episodes.json", "sources.json"):
        src = KB / name
        if src.is_file():
            (DATA_OUT / name).write_text(
                json.dumps(json.loads(src.read_text(encoding="utf-8")),
                           ensure_ascii=False, indent=2),
                encoding="utf-8")
            n += 1
        elif src.is_dir():
            files = sorted(src.glob("*.json"))
            merged = [json.loads(f.read_text(encoding="utf-8")) for f in files]
            (DATA_OUT / (src.name + ".json")).write_text(
                json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
            n += 1
    return n


INDEX_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>语音转文字测试平台 · 公开榜单</title>
<style>
  body { font-family:"Noto Sans SC",sans-serif; background:#070b16; color:#e2e8f0;
         max-width:960px; margin:0 auto; padding:32px 18px 80px; }
  h1 { font-size:24px; background:linear-gradient(135deg,#e0f2fe,#7dd3fc);
       -webkit-background-clip:text; background-clip:text; color:transparent; }
  .muted { color:#64748b; font-size:12.5px; }
  table { width:100%; border-collapse:collapse; margin:16px 0; font-size:13px; }
  th { color:#7dd3fc; text-align:left; padding:10px; border-bottom:1px solid rgba(56,189,248,.25); }
  td { padding:10px; border-bottom:1px solid rgba(148,163,184,.12); }
  .bar { height:9px; border-radius:5px; background:rgba(148,163,184,.15); min-width:80px; }
  .bar i { display:block; height:100%; border-radius:5px; background:linear-gradient(90deg,#0ea5e9,#22d3ee); }
</style>
</head>
<body>
  <h1>语音转文字测试平台 · 公开榜单</h1>
  <p class="muted">AI 积木师 · measure-first-asr · 口径 asr-metrics-v1 / asr-tn-v1 · 静态快照（跑测后同步）</p>
  <div id="board"><p class="muted">榜单数据加载中（data/leaderboard.json）…</p></div>
  <p class="muted">样本、逐格明细与复现脚本见开源仓（可复现三件套：样本/判分/逐格全开源）。</p>
  <script>
  fetch('data/leaderboard.json').then(r => r.json()).then(d => {
    const el = document.getElementById('board');
    if (!d || !d.entries) { el.innerHTML = '<p class="muted">暂无数据（先跑一期再同步）</p>'; return; }
    let html = '<table><tr><th>#</th><th>引擎</th><th>CER/MER</th><th></th><th>KER</th><th>RTF</th></tr>';
    d.entries.forEach((e, i) => {
      html += `<tr><td>${i+1}</td><td>${e.engine}</td><td>${e.cer}</td>` +
        `<td><div class="bar"><i style="width:${Math.min(100, parseFloat(e.cer)*6)}%"></i></div></td>` +
        `<td>${e.ker}</td><td>${e.rtf}</td></tr>`;
    });
    el.innerHTML = html + '</table>';
  }).catch(() => { document.getElementById('board').innerHTML = '<p class="muted">暂无数据</p>'; });
  </script>
</body>
</html>
"""


def main() -> int:
    DOCS.mkdir(exist_ok=True)
    (DOCS / "index.html").write_text(INDEX_HTML, encoding="utf-8")
    n = export_json()
    print(f"export_static: docs/index.html + {n} data files -> push to GitHub Pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
