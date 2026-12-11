"""asr-ep23 charts：中文CER榜 / 英文WER榜 / 双语象限 / RTF速度。
复用 mf-ep16-charts-v3 的三层品牌规范与设计令牌，只换数据与文案。"""
import subprocess
from pathlib import Path

OUT = Path(r"D:/work/measure-first-asr/asr-bench/asr-ep23/charts")
OUT.mkdir(exist_ok=True)
CHROME = r"C:/Users/Frank/AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe"

# ── 设计令牌（V1，与 mf-ep16-charts-v3 一致）──
PAPER="#faf9f5"; INK="#1a1a1a"; INK_2="#5c5c5c"; MUTED="#8b8276"; LINE="#e5e2da"
A="#2c5c9c"; B="#d97706"; WARN="#c2410c"
SERIF='"Georgia","Noto Serif CJK SC","Noto Serif SC",serif'
SANS='"Segoe UI","Noto Sans CJK SC","Noto Sans SC",sans-serif'
LOGO = '''<svg width="14" height="14" viewBox="0 0 100 100" fill="none" stroke="currentColor"
  stroke-width="10" stroke-linecap="round" style="flex:0 0 auto">
  <path d="M6 34 V18 Q6 6 18 6 H34"/><path d="M66 6 H82 Q94 6 94 18 V34"/>
  <path d="M94 66 V82 Q94 94 82 94 H66"/><path d="M34 94 H18 Q6 94 6 82 V66"/>
  <line x1="28" y1="50" x2="72" y2="50" stroke-width="9"/></svg>'''

def page(body, height, h1, sub, foot, hi=""):
    hi_html = f'<span style="color:{B}">{hi}</span>' if hi else ""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{height:100%}}
body{{width:900px;background:{PAPER};font-family:{SANS};-webkit-font-smoothing:antialiased;color:{INK}}}
.wrap{{display:flex;flex-direction:column;min-height:{height}px;padding:0 64px}}
.head{{padding:24px 0 12px;border-bottom:1px solid {LINE};display:flex;align-items:center;gap:8px;color:{INK_2}}}
.head .mark{{font-size:10.5px;font-weight:500;letter-spacing:1.2px;text-transform:uppercase;color:{A}}}
.head .date{{margin-left:auto;font-size:10.5px;letter-spacing:.6px;color:{MUTED}}}
.body{{padding:52px 0 0;flex:1}}
h1{{font-family:{SERIF};font-size:34px;font-weight:400;letter-spacing:-.2px;line-height:1.28}}
.sub{{font-family:{SERIF};font-size:14.5px;color:{INK_2};margin-top:14px;line-height:1.65;font-style:italic}}
.content{{margin-top:48px;flex:1}}
footer{{padding:22px 0 26px;border-top:1px solid {LINE};display:flex;align-items:baseline}}
footer .src{{font-size:9.5px;color:{MUTED};letter-spacing:.5px;text-transform:uppercase}}
footer .num{{margin-left:auto;font-family:{SERIF};font-style:italic;font-size:11px;color:{MUTED}}}
</style></head><body><div class="wrap">
<div class="head">{LOGO}<span class="mark">先测 · ASR 实测 · asr-ep23</span><span class="date">2026-12</span></div>
<div class="body"><h1>{h1}{hi_html}</h1><div class="sub">{sub}</div><div class="content">{body}</div></div>
<footer><span class="src">{foot}</span><span class="num">先实测，再理论</span></footer>
</div></body></html>"""

def bars(rows, maxv, unit="%", ref=None):
    """rows: [(name, value, color, note)]"""
    out = []
    if ref is not None:
        out.append(f'<div style="position:relative;height:0"><div style="position:absolute;left:{ref/maxv*100:.1f}%;top:-6px;bottom:-6px;border-left:1px dashed {B}"></div></div>')
    for name, val, color, note in rows:
        out.append(f'''<div style="display:flex;align-items:center;gap:16px;margin:14px 0">
<div style="width:150px;font-family:{SANS};font-size:13px;color:{INK};text-align:right">{name}</div>
<div style="flex:1;height:26px;background:#f0ede6;border-radius:3px;position:relative">
<div style="position:absolute;left:0;top:0;bottom:0;width:{val/maxv*100:.1f}%;background:{color};border-radius:3px"></div></div>
<div style="width:120px;font-family:{SERIF};font-size:19px;color:{color};font-variant-numeric:tabular-nums;letter-spacing:-.4px">{val:.1f}{unit}</div>
<div style="width:96px;font-family:{SANS};font-size:10.5px;color:{MUTED}">{note}</div></div>''')
    return "".join(out)

# ── 数据（summary.json 的均值）──
CN = [("paraformer",1.73,A,"最快档"),("SenseVoice",3.02,A,"最快档"),("Whisper large-v3",8.36,INK_2,"慢"),("Whisper-turbo",9.21,INK_2,"慢"),("MMS",30.34,WARN,"中文最弱")]
EN = [("Whisper-turbo",5.80,A,"英文最强"),("SenseVoice",7.88,A,"最均衡"),("MMS",8.91,INK_2,""),("Whisper large-v3",9.35,INK_2,"慢"),("paraformer",24.08,WARN,"跨语种压力")]
RT = [("SenseVoice",0.39,A,"实时级"),("paraformer",0.65,A,"实时级"),("MMS",1.93,INK_2,""),("Whisper-turbo",10.65,WARN,"慢一个量级"),("Whisper large-v3",13.20,WARN,"慢一个量级")]

# 双语象限
def quad():
    pts = [("paraformer",1.73,24.08,WARN),("SenseVoice",3.02,7.88,A),("Whisper large-v3",8.36,9.35,INK_2),("Whisper-turbo",9.21,5.80,B),("MMS",30.34,8.91,INK_2)]
    W,H=772,430; ox,oy,sx,sy=70,20,6.0,6.0  # px per %
    dots=[]
    for name,cn,en,col in pts:
        x=ox+cn*sx; y=oy+H-20-en*sy
        dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="{col}"/><div style="position:absolute;left:{x+10:.0f}px;top:{y-9:.0f}px;font-family:{SANS};font-size:12px;color:{col}">{name}</div>')
    axis=f'<div style="position:absolute;left:{ox}px;top:{oy}px;width:1px;height:{H-20}px;background:{LINE}"></div><div style="position:absolute;left:{ox}px;top:{oy+H-20}px;width:{W-ox}px;height:1px;background:{LINE}"></div>'
    xlab=f'<div style="position:absolute;left:{ox}px;top:{oy+H+2}px;font-family:{SANS};font-size:11px;color:{MUTED}">中文 CER →（越左越准）</div>'
    ylab=f'<div style="position:absolute;left:8px;top:{oy}px;font-family:{SANS};font-size:11px;color:{MUTED};writing-mode:vertical-rl">英文 WER ↑（越下越准）</div>'
    return f'<div style="position:relative;width:{W}px;height:{H+30}px">{axis}{xlab}{ylab}{"".join(dots)}</div>'

charts = [
  ("cer-cn", "中文：paraformer 一骑绝尘", "AISHELL-1 中文 · 字错率 CER（均值）· 越低越好 · 95%CI 见正文",
   bars(CN,32), 560),
  ("wer-en", "英文：Whisper-turbo 登顶", "LibriSpeech 英文 · 词错率 WER（均值）· 越低越好",
   bars(EN,26), 560),
  ("quadrant", "没有双语通吃", "横=中文 CER、纵=英文 WER · 越靠左下越准 · 无引擎占左下角",
   quad(), 820),
  ("rtf", "速度：两极分化", "RTF＝处理耗时÷音频时长 · 虚线=实时线（1.0）· 越左越快",
   bars(RT,14,unit="",ref=1.0), 560),
]
for name,h1,sub,body,h in charts:
    html = page(body,h,h1,sub,f"{name} · 800 句/语 · CER/WER 判分")
    p = OUT/f"{name}.html"; p.write_text(html,encoding="utf-8")
    png = OUT/f"{name}.png"
    subprocess.run([CHROME,"--headless","--disable-gpu","--hide-scrollbars",
        "--force-device-scale-factor=2",f"--window-size=900,{h}",
        f"--screenshot={png}",p.as_uri()],capture_output=True,timeout=90)
    print("✅", png.name, png.stat().st_size//1024, "KB")
