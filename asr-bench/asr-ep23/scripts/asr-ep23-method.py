"""asr-ep23 实测逻辑图（四步流程，三层品牌）"""
import subprocess
from pathlib import Path
OUT = Path(r"D:/work/measure-first-asr/asr-bench/asr-ep23/charts"); OUT.mkdir(exist_ok=True)
CHROME = r"C:/Users/Frank/AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe"
PAPER="#faf9f5"; INK="#1a1a1a"; INK_2="#5c5c5c"; MUTED="#8b8276"; LINE="#e5e2da"
A="#2c5c9c"; B="#d97706"
SERIF='"Georgia","Noto Serif CJK SC","Noto Serif SC",serif'
SANS='"Segoe UI","Noto Sans CJK SC","Noto Sans SC",sans-serif'
LOGO = '''<svg width="14" height="14" viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="10" stroke-linecap="round" style="flex:0 0 auto"><path d="M6 34 V18 Q6 6 18 6 H34"/><path d="M66 6 H82 Q94 6 94 18 V34"/><path d="M94 66 V82 Q94 94 82 94 H66"/><path d="M34 94 H18 Q6 94 6 82 V66"/><line x1="28" y1="50" x2="72" y2="50" stroke-width="9"/></svg>'''
steps = [("① 音频输入","AISHELL-1 中文 + LibriSpeech 英文\n各抽 800 句同基准"),("② 5 引擎转写","paraformer / SenseVoice / Whisper-turbo\nWhisper large-v3 / MMS"),("③ 判分","CER=(S+D+I)/N（中文）· WER（英文）\n标点不计入 · 金样例 12 道全过"),("④ 出榜归因","中文 CER 榜 + 英文 WER 榜（不合并）\n败例归因 · 双语象限")]
def flow():
    cells=[]
    for i,(t,d) in enumerate(steps):
        arrow = f'<div style="width:34px;display:flex;align-items:center;justify-content:center;color:{B};font-size:22px">→</div>' if i<len(steps)-1 else ''
        cells.append(f'<div style="flex:1;background:#fff;border:1px solid {LINE};border-radius:6px;padding:16px 14px"><div style="font-family:{SANS};font-size:13px;font-weight:600;color:{A};margin-bottom:6px">{t}</div><div style="font-family:{SANS};font-size:10.5px;color:{INK_2};line-height:1.65;white-space:pre-line">{d}</div></div>{arrow}')
    return f'<div style="display:flex;align-items:stretch;gap:0">{"".join(cells)}</div>'
body = flow()+f'<div style="margin-top:22px;font-family:{SANS};font-size:10.5px;color:{MUTED};letter-spacing:.3px">口径先冻结 · 金样例锁判分 · 数据可复跑（samples/cells/判分脚本随本期开源）</div>'
h=430
html=f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{height:100%}}
body{{width:900px;background:{PAPER};font-family:{SANS};-webkit-font-smoothing:antialiased;color:{INK}}}
.wrap{{display:flex;flex-direction:column;min-height:{h}px;padding:0 64px}}
.head{{padding:24px 0 12px;border-bottom:1px solid {LINE};display:flex;align-items:center;gap:8px;color:{INK_2}}}
.head .mark{{font-size:10.5px;font-weight:500;letter-spacing:1.2px;text-transform:uppercase;color:{A}}}
.head .date{{margin-left:auto;font-size:10.5px;letter-spacing:.6px;color:{MUTED}}}
.body{{padding:52px 0 0;flex:1}} h1{{font-family:{SERIF};font-size:34px;font-weight:400;letter-spacing:-.2px;line-height:1.28}}
.sub{{font-family:{SERIF};font-size:14.5px;color:{INK_2};margin-top:14px;line-height:1.65;font-style:italic}}
.content{{margin-top:48px;flex:1}}
footer{{padding:22px 0 26px;border-top:1px solid {LINE};display:flex;align-items:baseline}}
footer .src{{font-size:9.5px;color:{MUTED};letter-spacing:.5px;text-transform:uppercase}}
footer .num{{margin-left:auto;font-family:{SERIF};font-style:italic;font-size:11px;color:{MUTED}}}
</style></head><body><div class="wrap">
<div class="head">{LOGO}<span class="mark">先测 · ASR 实测 · asr-ep23</span><span class="date">2026-12</span></div>
<div class="body"><h1>实测逻辑</h1><div class="sub">音频 → 引擎转写 → 双口径判分 → 出榜归因</div><div class="content">{body}</div></div>
<footer><span class="src">method · 800 句/语 · 判据先冻结</span><span class="num">先实测，再理论</span></footer>
</div></body></html>"""
p=OUT/"method.html"; p.write_text(html,encoding="utf-8")
png=OUT/"method.png"
subprocess.run([CHROME,"--headless","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=2",f"--window-size=900,{h}",f"--screenshot={png}",p.as_uri()],capture_output=True,timeout=90)
print("✅ method.png", png.stat().st_size//1024,"KB")
