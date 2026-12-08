#!/usr/bin/env python3
"""Link-preview images for research reports that have no cover card (D-018).

  python3 _source/rxtools/og_title.py [slug ...] [--force]
      default: every report with no card-01*.webp and no og.jpg yet

og.py crops the first card-news image; reports without cards (plain body.html or app.html) got no
og:image, so a shared link showed no picture. This draws one from meta.json instead, in the hub card
style (dark navy, orange accent): category and date, title, a two-line summary (dek) and the key number.

Writes  _source/research/<slug>/og.jpg (ko) + og.en.jpg / og.es.jpg / og.ja.jpg, 1200x630.
research.py (og_tags) then adds og:image / twitter:image to every language page. Re-run with --force
after a title or key number changes. Needs playwright + Chrome and the Noto Sans CJK fonts
(apt-get install fonts-noto-cjk), like precedent.py.
"""
import html, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
RESEARCH = os.path.join(SRC, 'research')
sys.path.insert(0, SRC)
from research import CAT  # noqa: E402  (category names in 4 languages)

LANGS = ['ko', 'en', 'es', 'ja']
E = html.escape
FONT = {'ko': '"Noto Sans CJK KR","Noto Sans KR"', 'ja': '"Noto Sans CJK JP","Noto Sans JP"',
        'en': '"Noto Sans CJK KR","Noto Sans KR"', 'es': '"Noto Sans CJK KR","Noto Sans KR"'}
KICK = {'ko': '리서치', 'en': 'RESEARCH', 'es': 'INVESTIGACIÓN', 'ja': 'リサーチ'}
KEY = {'ko': '핵심 숫자', 'en': 'KEY NUMBER', 'es': 'CIFRA CLAVE', 'ja': '重要な数字'}

CSS = '''*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1200px;height:630px;background:#0A0C10;overflow:hidden}
body{font-family:%(f)s,sans-serif;color:#EEF0F5;-webkit-font-smoothing:antialiased}
.cd{position:relative;width:1200px;height:630px;padding:46px 64px 40px 72px;display:flex;flex-direction:column;
 background-image:linear-gradient(#141923 1px,transparent 1px),linear-gradient(90deg,#141923 1px,transparent 1px);background-size:40px 40px}
.cd:before{content:"";position:absolute;left:0;top:0;bottom:0;width:10px;background:#F26522}
.top{display:flex;justify-content:space-between;font:600 19px "IBM Plex Mono","DejaVu Sans Mono",monospace;letter-spacing:.06em;color:#8D95A8}
.top b{color:#F26522;font-weight:600}
.mid{flex:1;display:flex;gap:44px;align-items:center;min-height:0}
.tx{flex:1;min-width:0;display:flex;flex-direction:column;gap:22px;max-height:450px}
.nodk p.dk{display:none}
h1{font-weight:900;line-height:1.18;letter-spacing:-.01em;font-size:%(h)dpx;word-break:%(wb)s;line-break:strict;overflow-wrap:anywhere}
p.dk{font-size:23px;line-height:1.5;color:#C3C9D6;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;word-break:keep-all}
.kv{width:330px;flex:none;border:1px solid #2E3445;background:rgba(18,22,30,.92);padding:26px 26px 28px;border-top:4px solid #F26522}
.kv small{display:block;font:600 16px "IBM Plex Mono","DejaVu Sans Mono",monospace;letter-spacing:.08em;color:#8D95A8;margin-bottom:12px}
.kv b{display:block;color:#F26522;font-weight:900;line-height:1.05;font-size:%(k)dpx;white-space:nowrap;letter-spacing:-.02em}
.kv span{display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden;margin-top:14px;font-size:18px;line-height:1.45;color:#C3C9D6;word-break:keep-all}
.ft{display:flex;justify-content:space-between;align-items:flex-end;font:600 21px "IBM Plex Mono","DejaVu Sans Mono",monospace;color:#F26522}
.ft i{font:400 15px "IBM Plex Mono","DejaVu Sans Mono",monospace;color:#5E667A;font-style:normal}'''


def tx(v, c):
    return (v.get(c) or v.get('en') or v.get('ko') or '') if isinstance(v, dict) else (v or '')


def page(m, c, h, k, dek=True):
    key = m.get('key') or {}
    kv = (f'<div class="kv"><small>{E(KEY[c])}</small><b>{E(key["value"])}</b><span>{E(tx(key.get("label"), c))}</span></div>'
          if key.get('value') else '')
    cat = tx(CAT.get(m['category'], {}), c) or m['category']
    inner = (f'<div class="top"><span><b>STAYHUNGRY.ASI</b> · {E(KICK[c])}</span><span>{E(cat)} · {E(m["date"])}</span></div>'
             f'<div class="mid"><div class="tx"><h1>{E(tx(m["title"], c))}</h1><p class="dk">{E(tx(m.get("dek"), c))}</p></div>{kv}</div>'
             f'<div class="ft"><span>stayhungryasi.com</span><i>Not investment advice</i></div>')
    css = CSS % dict(f=FONT[c], h=h, k=k, wb='normal' if c == 'ja' else 'keep-all')
    return f'<!doctype html><html lang="{c}"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="cd{"" if dek else " nodk"}">{inner}</div></body></html>'


FIT = '''(()=>{const t=document.querySelector(".tx"),h=document.querySelector("h1"),b=document.querySelector(".kv b");
const lh=parseFloat(getComputedStyle(h).lineHeight),n=Math.round(h.scrollHeight/lh);return {lines:n,title:t.scrollHeight<=452&&n<=4,
key:!b||b.scrollWidth<=b.clientWidth+1}})()'''


def render(slug, pg):
    d = os.path.join(RESEARCH, slug)
    m = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8'))
    from PIL import Image
    for c in LANGS:
        h, k, dek = 62, 64, True
        while True:                               # shrink the title, then the key number, until both fit;
            pg.set_content(page(m, c, h, k, dek))  # a four-line title drops the summary
            pg.wait_for_timeout(120)
            fit = pg.evaluate(FIT)
            if dek and fit['lines'] >= 4:
                dek = False
                continue
            if fit['title'] and fit['key']:
                break
            if not fit['title'] and h > 40:
                h -= 2
            elif not fit['key'] and k > 30:
                k -= 2
            else:
                print(f'WARNING {slug} ({c}) still overflows at h1 {h}px / key {k}px', file=sys.stderr)
                break
        png = pg.screenshot(clip={'x': 0, 'y': 0, 'width': 1200, 'height': 630})
        name = 'og.jpg' if c == 'ko' else f'og.{c}.jpg'
        Image.open(io.BytesIO(png)).convert('RGB').save(os.path.join(d, name), 'JPEG', quality=88, optimize=True)
        print('wrote', slug, name, f'(h1 {h}px, key {k}px)')


def main():
    force = '--force' in sys.argv
    slugs = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not slugs:
        for s in sorted(os.listdir(RESEARCH)):
            d = os.path.join(RESEARCH, s)
            if not os.path.exists(os.path.join(d, 'meta.json')):
                continue
            has_card = any(f.startswith(('card-01', 'card-en-01')) and f.endswith('.webp') for f in os.listdir(d))
            if not has_card and (force or not os.path.exists(os.path.join(d, 'og.jpg'))):
                slugs.append(s)
    if not slugs:
        print('og_title: nothing to do')
        return
    from playwright.sync_api import sync_playwright
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        pg = br.new_page(viewport={'width': 1200, 'height': 630})
        for s in slugs:
            render(s, pg)
        br.close()


if __name__ == '__main__':
    main()
