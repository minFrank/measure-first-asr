import subprocess
from pathlib import Path

OUT = Path(r"D:/work/measure-first-asr/asr-bench/asr-ep23/charts")
CHROME = r"C:/Users/Frank/AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe"
PAPER = "#ffffff"; INK = "#1a1a1a"; INK_2 = "#5c5c5c"; MUTED = "#8b8276"
LINE = "#e5e2da"; A = "#2c5c9c"
SERIF = '"Georgia","Noto Serif CJK SC","Noto Serif SC",serif'
SANS = '"Segoe UI","Noto Sans CJK SC","Noto Sans SC",sans-serif'
LOGO = '''<svg width="14" height="14" viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="10" stroke-linecap="round" style="flex:0 0 auto"><path d="M6 34 V18 Q6 6 18 6 H34"/><path d="M66 6 H82 Q94 6 94 18 V34"/><path d="M94 66 V82 Q94 94 82 94 H66"/><path d="M34 94 H18 Q6 94 6 82 V66"/><line x1="28" y1="50" x2="72" y2="50" stroke-width="9"/></svg>'''

def node(x, y, w, h, main, cnt):
    return f'''<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#f7f4ee" stroke="{LINE}"/>
<text x="{x+16}" y="{y+h/2+5}" font-family='{SANS}' font-size="15" font-weight="600" fill="{INK}">{main}<tspan font-family='{SERIF}' font-size="17" font-weight="700" fill="{A}" dx="8">{cnt}</tspan></text>'''

def leaf(x, y, txt):
    return f'<text x="{x}" y="{y}" font-family=\'{SANS}\' font-size="12.5" fill="{INK_2}">· {txt}</text>'

def wrap(svg, h1, sub, height):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{height:100%}}
body{{width:900px;background:{PAPER};font-family:{SANS};-webkit-font-smoothing:antialiased;color:{INK}}}
.wrap{{display:flex;flex-direction:column;min-height:{height}px;padding:0 64px}}
.head{{padding:22px 0 11px;border-bottom:1px solid {LINE};display:flex;align-items:center;gap:8px;color:{INK_2}}}
.head .mark{{font-size:10px;font-weight:500;letter-spacing:1.2px;text-transform:uppercase;color:{A}}}
.head .date{{margin-left:auto;font-size:10px;letter-spacing:.6px;color:{MUTED}}}
.body{{padding:36px 0 0;flex:1}}
h1{{font-family:{SERIF};font-size:30px;font-weight:400;letter-spacing:-.2px;line-height:1.28}}
.content{{margin-top:22px;flex:1}}
footer{{padding:16px 0 20px;border-top:1px solid {LINE};display:flex;align-items:baseline}}
footer .src{{font-size:9.5px;color:{MUTED};letter-spacing:.5px;text-transform:uppercase}}
footer .num{{margin-left:auto;font-family:{SERIF};font-style:italic;font-size:11px;color:{MUTED}}}
</style></head><body><div class="wrap">
<div class="head">{LOGO}<span class="mark">先测 · ASR 实测 · asr-ep23</span><span class="date">2026-12</span></div>
<div class="body"><h1>{h1}</h1><div class="content">{svg}</div></div>
<footer><span class="src">{sub}</span><span class="num">先实测，再理论</span></footer>
</div></body></html>"""

# ── 样本构成脑图（中英各 800）──
svg1 = f'''<svg width="100%" viewBox="0 0 772 360" xmlns="http://www.w3.org/2000/svg">
<rect x="6" y="110" width="182" height="58" rx="5" fill="{A}"/>
<text x="97" y="137" text-anchor="middle" font-family='{SANS}' font-size="15.5" font-weight="700" fill="#fff">中英各 800 句</text>
<text x="97" y="155" text-anchor="middle" font-family='{SANS}' font-size="10.5" fill="#cdd8ea">同基准 · 16kHz 重采样</text>
<line x1="188" y1="139" x2="222" y2="139" stroke="{LINE}" stroke-width="2"/>
<line x1="222" y1="62" x2="222" y2="202" stroke="{LINE}" stroke-width="2"/>
<line x1="222" y1="62" x2="246" y2="62" stroke="{LINE}" stroke-width="2"/>
<line x1="222" y1="202" x2="246" y2="202" stroke="{LINE}" stroke-width="2"/>
{node(246, 40, 360, 44, "AISHELL-1 中文", "800")}
{leaf(262, 106, "中文测试集（OpenSLR SLR33）")}
{leaf(262, 126, "许可 Apache-2.0")}
{node(246, 180, 360, 44, "LibriSpeech 英文", "800")}
{leaf(262, 246, "英文测试集（test-other）")}
{leaf(262, 266, "许可 CC-BY 4.0")}
<text x="6" y="322" font-family='{SANS}' font-size="12" fill="{MUTED}">注：paraformer / SenseVoice 实跑 1500 句，榜按共同 800 句口径，n 不同已在表中标注</text>
</svg>'''

# ── 引擎三来源脑图（2/2/1=5）──
svg2 = f'''<svg width="100%" viewBox="0 0 772 440" xmlns="http://www.w3.org/2000/svg">
<rect x="6" y="173" width="150" height="58" rx="5" fill="{A}"/>
<text x="81" y="200" text-anchor="middle" font-family='{SANS}' font-size="16" font-weight="700" fill="#fff">5 个引擎</text>
<text x="81" y="218" text-anchor="middle" font-family='{SANS}' font-size="10.5" fill="#cdd8ea">全 E2E-ASR · 全本地</text>
<line x1="156" y1="202" x2="192" y2="202" stroke="{LINE}" stroke-width="2"/>
<line x1="192" y1="51" x2="192" y2="353" stroke="{LINE}" stroke-width="2"/>
<line x1="192" y1="51" x2="216" y2="51" stroke="{LINE}" stroke-width="2"/>
<line x1="192" y1="202" x2="216" y2="202" stroke="{LINE}" stroke-width="2"/>
<line x1="192" y1="353" x2="216" y2="353" stroke="{LINE}" stroke-width="2"/>
{node(216, 30, 360, 42, "国产", "2")}
{leaf(232, 96, "paraformer（FunASR）· SenseVoice")}
<text x="232" y="116" font-family='{SANS}' font-size="12.5" fill="{MUTED}">中文 / 双语强 · 快（RTF<1）</text>
{node(216, 181, 360, 42, "OpenAI Whisper 系", "2")}
{leaf(232, 247, "Whisper-turbo · large-v3")}
<text x="232" y="267" font-family='{SANS}' font-size="12.5" fill="{MUTED}">英文强 · 慢（RTF 10–13）· 无中文标点</text>
{node(216, 332, 360, 42, "Meta MMS", "1")}
{leaf(232, 398, "MMS（mms-1b-all）")}
<text x="232" y="418" font-family='{SANS}' font-size="12.5" fill="{MUTED}">多语种 · 中文被摊薄（30%）</text>
</svg>'''

for name, svg, h1, sub, h in [
    ("samplemap", svg1, "样本构成 · 中英各 800 句", "AISHELL-1 · LibriSpeech · 同基准", 560),
    ("engines", svg2, "五引擎 · 三来源", "国产 ×2 · OpenAI Whisper ×2 · Meta MMS ×1", 620),
]:
    (OUT / f"{name}.html").write_text(wrap(svg, h1, sub, h), encoding="utf-8")
    png = OUT / f"{name}.png"
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=2", f"--window-size=900,{h+40}",
                    f"--screenshot={png}", (OUT / f"{name}.html").as_uri()],
                   capture_output=True, timeout=90)
    print(name, png.stat().st_size // 1024, "KB")
