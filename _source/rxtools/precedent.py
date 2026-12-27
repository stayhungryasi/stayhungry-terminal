#!/usr/bin/env python3
"""
Pre-event precedent cards ("이벤트 전 선례 카드", D-014): one data file -> a research-library report in 4 languages
with 1-3 card-news images per language.

  python3 _source/rxtools/precedent.py <slug> [--no-cards]

Reads   _source/research/<slug>/precedent.json   (the only file a person or the hub director edits)
Writes  _source/research/<slug>/meta.json         (research.py metadata; series "precedent", linked schedule event ids)
        _source/research/<slug>/body.html          Korean original  + body.en.html / body.es.html / body.ja.html
        _source/research/<slug>/card-0N.webp       1080x1350 cards (ko) + card-0N.<lang>.webp, og.jpg via og.py
then the normal build (build.py -> research.py) publishes /r/<slug>/ and lists it in the library's PRECEDENT series.
The hub's key-dates screen links every schedule event whose id is in "events" to the card ("선례 보기").

precedent.json (every text field is {"ko","en","es","ja"}):
{
  "no": 1,                               # series number, never reused
  "events": ["spcx-lock180"],            # ids in live/schedule.json this card is about
  "event_date": "2026-12-09",            # first trading day / KST date of the event
  "date": "2026-12-06", "asof": "2026-12-04 종가", "category": "sector",
  "kind": {...},                         # short event type: "락업 해제", "FOMC" ...
  "title": {...}, "dek": {...},
  "verdict": {...},                      # 💡 one-line conclusion
  "key": {"value": "5/8", "label": {...}},
  "points": {"ko": [3 lines], ...},
  "table": {"title": {...}, "cols": {"ko": [...], ...}, "rows": [[cell, ...]], "next": [cell, ...] | null,
            "summary": {...}},           # cell: "text" | {"ko":..,"en":..,"es":..,"ja":..} | {"p": -1.23} (signed %, coloured)
  "counter": {"ko": ["...", "..."], ...},  # cases that went the other way
  "limit": {...},                        # one-line limitation
  "notes": {"ko": ["paragraph", ...], ...},   # optional: how to read the table
  "sources": [{"t": "name", "u": "https://..."}],
  "tickers": [], "tags": {...}, "checkpoints": [],
  "series": "seasonality",               # optional (D-078): the "seasonality fact-check" series, same format, own numbering
  "chart": {"title": {...}, "col": 2, "label_col": 0, "ref": {"v": 0.33, "label": {...}}}   # optional bar chart of a {"p"} column
}
Rules: every number must come from a source listed in "sources" (or be computed from one, said so in notes);
past records only, no buy/sell wording (research.py refuses forbidden terms). Credit: stayhungryasi.com.
"""
import html, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESEARCH = os.path.join(os.path.dirname(HERE), 'research')
LANGS = ['ko', 'en', 'es', 'ja']
E = html.escape
UP = {'ko': '#FF4438', 'en': '#2EA87A', 'es': '#2EA87A', 'ja': '#2EA87A'}
DN = {'ko': '#2F8FDD', 'en': '#FF4438', 'es': '#FF4438', 'ja': '#FF4438'}
FONT = {'ko': '"Noto Sans CJK KR","Noto Sans KR"', 'ja': '"Noto Sans CJK JP","Noto Sans JP"', 'en': '"Noto Sans CJK KR","Noto Sans KR"', 'es': '"Noto Sans CJK KR","Noto Sans KR"'}
H = {
    'ko': dict(now='📌 이번', series='선례 카드', verdict='💡 한 줄 결론', table='과거 사례', counter='반대 사례', limit='한계', notes='읽는 법', sources='출처',
               past='과거 기록일 뿐입니다. 앞으로도 같다는 뜻이 아니며 투자 권유가 아닙니다.', label='카드뉴스', d0='당일', key='핵심 숫자'),
    'en': dict(now='📌 This time', series='PRECEDENT CARD', verdict='💡 The one-line answer', table='Past cases', counter='Cases that went the other way', limit='Limit', notes='How to read it', sources='Sources',
               past='Past records only. They do not say it will happen again, and this is not investment advice.', label='Cards', d0='Day', key='Key number'),
    'es': dict(now='📌 Esta vez', series='TARJETA DE PRECEDENTES', verdict='💡 La respuesta en una línea', table='Casos anteriores', counter='Casos en sentido contrario', limit='Límite', notes='Cómo leerlo', sources='Fuentes',
               past='Solo registros pasados. No indican que vaya a repetirse y no es asesoría de inversión.', label='Tarjetas', d0='Día', key='Cifra clave'),
    'ja': dict(now='📌 今回', series='先例カード', verdict='💡 ひと言で結論', table='過去の事例', counter='逆に動いた事例', limit='限界', notes='読み方', sources='出典',
               past='過去の記録にすぎません。今後も同じになるという意味ではなく、投資助言でもありません。', label='カードニュース', d0='当日', key='重要な数字'),
}
SERIES_TAG = {'ko': '선례 카드', 'en': 'Precedent card', 'es': 'Precedentes', 'ja': '先例カード'}
# D-078: the same 3-card format also makes the "seasonality fact-check" series (precedent.json "series": "seasonality"):
# a market saying checked against the hub's own data. Only the labels below differ from precedent cards.
SER = {
    'seasonality': dict(
        series={'ko': '계절성 팩트체크', 'en': 'SEASONALITY CHECK', 'es': 'VERIFICACIÓN ESTACIONAL', 'ja': '季節性ファクトチェック'},
        counter={'ko': '통설과 반대로 간 해', 'en': 'Years that went against the saying', 'es': 'Años que contradijeron el dicho', 'ja': '通説と逆になった年'},
        label={'ko': '카드뉴스', 'en': 'Cards', 'es': 'Tarjetas', 'ja': 'カードニュース'},
        tag={'ko': '계절성 팩트체크', 'en': 'Seasonality check', 'es': 'Verificación estacional', 'ja': '季節性ファクトチェック'}),
}


def labels(P, c):
    """H[c] with the series' own labels on top (precedent cards keep H as is)."""
    h = dict(H[c])
    s = SER.get(P.get('series', 'precedent'))
    if s:
        h.update(series=s['series'][c], counter=s['counter'][c], label=s['label'][c])
    return h


def chart_svg(P, c):
    """Optional bar chart (precedent.json "chart": {"title", "col": table column with {"p"} cells, "label_col", "ref": {"v", "label"}})."""
    C = P.get('chart')
    if not C:
        return ''
    rows = [r for r in P['table']['rows'] if isinstance(r[C['col']], dict) and r[C['col']].get('p') is not None]
    vals = [r[C['col']]['p'] for r in rows]
    ref = C.get('ref')
    lo, hi = min(vals + [0, ref['v'] if ref else 0]), max(vals + [0, ref['v'] if ref else 0])
    pad = (hi - lo) * .12 or 1
    lo, hi = lo - pad, hi + pad
    W, Hh, L, R, Tp, B = 640, 260, 44, 12, 14, 26
    y = lambda v: Tp + (hi - v) / (hi - lo) * (Hh - Tp - B)
    bw = (W - L - R) / len(rows)
    out = [f'<svg viewBox="0 0 {W} {Hh}" role="img" aria-label="{E(tx(C["title"], c))}" style="width:100%;max-width:{W}px;height:auto;display:block;margin:8px 0 4px;font-family:system-ui,sans-serif">']
    step = 1 if hi - lo < 6 else 2 if hi - lo < 24 else 10
    import math
    for g in range(math.ceil(lo / step), math.floor(hi / step) + 1):
        v = g * step
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#8D95A8" stroke-opacity="{.6 if v == 0 else .2}"/>'
                   f'<text x="{L - 6}" y="{y(v) + 4:.1f}" text-anchor="end" font-size="11" fill="#8D95A8">{"+" if v > 0 else ""}{v:g}%</text>')
    for i, (r, v) in enumerate(zip(rows, vals)):
        x = L + i * bw + bw * .18
        col = UP[c] if v > 0 else DN[c]
        out.append(f'<rect x="{x:.1f}" y="{min(y(v), y(0)):.1f}" width="{bw * .64:.1f}" height="{abs(y(v) - y(0)):.1f}" fill="{col}"><title>{E(str(tx(r[C["label_col"]], c)))} {pct(v)}</title></rect>'
                   f'<text x="{x + bw * .32:.1f}" y="{Hh - 8}" text-anchor="middle" font-size="11" fill="#8D95A8">{E(str(tx(r[C["label_col"]], c))[-2:])}</text>')
    if ref:
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(ref["v"]):.1f}" y2="{y(ref["v"]):.1f}" stroke="#F26522" stroke-width="2" stroke-dasharray="6 4"/>'
                   f'<text x="{W - R}" y="{y(ref["v"]) - 6:.1f}" text-anchor="end" font-size="12" font-weight="700" fill="#F26522">{E(tx(ref["label"], c))}</text>')
    out.append('</svg>')
    return f'<h2>{E(tx(C["title"], c))}</h2>' + ''.join(out)


def tx(v, c):
    return v.get(c) or v.get('en', '') if isinstance(v, dict) else v


def pct(v):
    return ('+' if v > 0 else '−' if v < 0 else '±') + f'{abs(v):.2f}%'


def cell(v, c, card=False):
    if isinstance(v, dict) and 'p' in v:
        p = v['p']
        if p is None:
            return '<span style="opacity:.5">—</span>'
        col = UP[c] if p > 0 else DN[c] if p < 0 else '#8D95A8'
        arrow = '▲' if p > 0 else '▼' if p < 0 else '■'
        return f'<b style="color:{col}">{arrow} {pct(p)}</b>'
    return E(str(tx(v, c)))


def table_html(P, c, card=False):
    T = P['table']
    cls = ' class="pc"' if card else ''
    out = f'<table{cls}><thead><tr>' + ''.join(f'<th>{E(h)}</th>' for h in T['cols'][c]) + '</tr></thead><tbody>'
    for r in T['rows']:
        out += '<tr>' + ''.join(f'<td>{cell(x, c, card)}</td>' for x in r) + '</tr>'
    if T.get('next'):
        out += '<tr class="nx">' + ''.join(f'<td><b>{cell(x, c, card)}</b></td>' for x in T['next']) + '</tr>'
    return out + '</tbody></table>'


def body(P, c, cards):
    h = labels(P, c)
    out = [f'<blockquote><p><b>{E(h["verdict"])}</b><br>{E(tx(P["verdict"], c))}</p></blockquote>']
    out.append(f'<h2>{E(tx(P["table"]["title"], c))}</h2>')
    out.append(f'<div class="tw">{table_html(P, c)}</div>')
    out.append(f'<p><b>{E(tx(P["table"]["summary"], c))}</b></p>')
    out.append(chart_svg(P, c))
    out.append(f'<p>⚠ {E(h["past"])}</p>')
    out.append(f'<h2>{E(h["counter"])}</h2><ul>' + ''.join(f'<li>{E(x)}</li>' for x in P['counter'][c]) + '</ul>')
    out.append(f'<h2>{E(h["limit"])}</h2><p>{E(tx(P["limit"], c))}</p>')
    if P.get('notes', {}).get(c):
        out.append(f'<h2>{E(h["notes"])}</h2>' + ''.join(f'<p>{E(x)}</p>' for x in P['notes'][c]))
    out.append(f'<h2>{E(h["sources"])}</h2><ol>' + ''.join(f'<li><a href="{E(s["u"])}" target="_blank" rel="noopener">{E(s["t"])}</a></li>' for s in P['sources']) + '</ol>')
    out.append('<p>stayhungryasi.com</p>')
    return '\n'.join(out) + '\n'


CARD_CSS = '''*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1350px;background:#0A0C10;color:#EEF0F5;font-family:%(f)s,system-ui,sans-serif}
.cd{width:1080px;height:1350px;padding:64px 72px 56px;display:flex;flex-direction:column;position:relative;overflow:hidden}
.cd:before{content:"";position:absolute;right:-180px;top:-180px;width:520px;height:520px;border-radius:50%%;background:radial-gradient(#F2652233,transparent 70%%)}
.top{display:flex;justify-content:space-between;align-items:center;font:600 24px "IBM Plex Mono",ui-monospace,monospace;letter-spacing:.14em;color:#C3C9D6}
.top i{display:inline-block;width:14px;height:14px;border-radius:50%%;background:#F26522;margin-right:14px}
.top b{color:#0A0C10;background:#F26522;border-radius:999px;padding:8px 18px;letter-spacing:.06em}
.eb{margin-top:58px;font-size:28px;font-weight:700;color:#F26522;letter-spacing:.04em}
h1{margin-top:18px;font-size:%(h1)spx;line-height:1.24;font-weight:900;letter-spacing:-.01em;word-break:keep-all}
.vd{margin-top:40px;border:2px solid #F26522;border-radius:24px;padding:28px 32px;font-size:34px;line-height:1.5;font-weight:700;word-break:keep-all;background:#F265220F}
.vd small{display:block;font-size:24px;color:#F26522;margin-bottom:10px;font-weight:700}
.kv{margin-top:auto;display:flex;align-items:flex-end;gap:30px}
.kv b{font-size:150px;line-height:.9;font-weight:900;color:#F26522;letter-spacing:-.03em;white-space:nowrap}
.kv span{font-size:30px;line-height:1.4;color:#C3C9D6;padding-bottom:8px;word-break:keep-all}
h2{margin-top:44px;font-size:46px;font-weight:900;line-height:1.25;word-break:keep-all}
table.pc{margin-top:30px;width:100%%;border-collapse:collapse;font-size:%(tf)spx;line-height:1.3}
.pc th{text-align:left;color:#8D95A8;font-weight:700;font-size:%(th)spx;padding:0 8px 14px;border-bottom:2px solid #2E3445;white-space:nowrap}
.pc td{padding:%(tp)spx 8px;border-bottom:1px solid #1D2330;color:#C3C9D6;white-space:nowrap}
.pc td b{font-weight:800}
.pc tr.nx td{background:#F265221F;color:#EEF0F5;border-bottom:none}
.pc tr.nx td:first-child{border-radius:12px 0 0 12px}.pc tr.nx td:last-child{border-radius:0 12px 12px 0}
.sm{margin-top:30px;font-size:31px;font-weight:800;line-height:1.45;color:#EEF0F5;word-break:keep-all;border-left:6px solid #F26522;padding-left:22px}
ul{margin-top:26px;list-style:none}
li{font-size:31px;line-height:1.5;color:#C3C9D6;padding-left:40px;position:relative;margin-bottom:22px;word-break:keep-all}
li:before{content:"↔";position:absolute;left:0;color:#F26522;font-weight:800}
.lm{margin-top:18px;font-size:31px;line-height:1.5;color:#C3C9D6;word-break:keep-all}
.nw{margin-top:30px;font-size:28px;line-height:1.5;color:#C3C9D6;word-break:keep-all}
.nw small,.sr small{display:block;font-size:22px;color:#8D95A8;font-weight:700;letter-spacing:.06em;margin-bottom:6px}
.sr{margin-top:40px;font-size:21px;line-height:1.55;color:#8D95A8;word-break:break-word}
.ps{margin-top:auto;font-size:25px;line-height:1.5;color:#8D95A8;border:1px dashed #2E3445;border-radius:16px;padding:18px 22px;word-break:keep-all}
.ft{margin-top:26px;display:flex;justify-content:space-between;font:600 24px "IBM Plex Mono",ui-monospace,monospace;color:#8D95A8;letter-spacing:.08em}
.ft b{color:#F26522}
html[lang=ja] *{word-break:normal!important;line-break:strict}
'''


def card_pages(P, c):
    h, n, tot = labels(P, c), P['no'], 3
    ed = P['event_date']
    top = lambda k: (f'<div class="top"><span><i></i>STAY HUNGRY.ASI</span><b>{E(h["series"])} #{n}</b></div>')
    ft = lambda k: f'<div class="ft"><span>{ed} · {E(tx(P["kind"], c))}</span><span><b>stayhungryasi.com</b> · {k}/{tot}</span></div>'
    t1 = tx(P['title'], c)
    c1 = (top(1) + f'<p class="eb">{E(tx(P["kind"], c))} · {ed}</p><h1>{E(t1)}</h1>'
          + f'<div class="vd"><small>{E(h["verdict"])}</small>{E(tx(P["verdict"], c))}</div>'
          + f'<p class="nw"><small>{E(h["now"])}</small>{E(P["points"][c][0])}</p>'
          + f'<div class="kv"><b>{E(P["key"]["value"])}</b><span>{E(tx(P["key"]["label"], c))}</span></div>' + ft(1))
    c2 = (top(2) + f'<h2>{E(tx(P["table"]["title"], c))}</h2>' + table_html(P, c, card=True)
          + f'<p class="sm">{E(tx(P["table"]["summary"], c))}</p><p class="ps">⚠ {E(h["past"])}</p>' + ft(2))
    c3 = (top(3) + f'<h2>{E(h["counter"])}</h2><ul>' + ''.join(f'<li>{E(x)}</li>' for x in P['counter'][c]) + '</ul>'
          + f'<h2>{E(h["limit"])}</h2><p class="lm">{E(tx(P["limit"], c))}</p>'
          + f'<p class="sr"><small>{E(h["sources"])}</small>' + '<br>'.join(E(x['t']) for x in P['sources']) + '</p>'
          + f'<p class="ps">⚠ {E(h["past"])}</p>' + ft(3))
    return [c1, c2, c3]


def render_cards(P, d):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import io
    nrows = len(P['table']['rows']) + (1 if P['table'].get('next') else 0)
    tf = 27 if nrows <= 10 else 24 if nrows <= 14 else 22
    tp = 16 if nrows <= 10 else 11 if nrows <= 14 else 8
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
    out = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        pg = br.new_page(viewport={'width': 1080, 'height': 1350})
        for c in LANGS:
            files = []
            for i, inner in enumerate(card_pages(P, c), 1):
                for tpi in range(tp, 3, -2):          # long tables: tighten the rows until the card fits
                    css = CARD_CSS % dict(f=FONT[c], h1=64 if c in ('ko', 'ja') else 58, tf=tf, th=tf - 4, tp=tpi)
                    pg.set_content(f'<!doctype html><html lang="{c}"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="cd">{inner}</div></body></html>')
                    pg.wait_for_timeout(150)
                    over = pg.evaluate('(()=>{const d=document.querySelector(".cd");return d.scrollHeight>d.clientHeight+2||[...d.querySelectorAll("table")].some(t=>t.scrollWidth>d.clientWidth-140)})()')
                    if not over or i != 2:
                        break
                if over:
                    print(f'WARNING card {i} ({c}) overflows; shorten the text', file=sys.stderr)
                png = pg.screenshot(clip={'x': 0, 'y': 0, 'width': 1080, 'height': 1350})
                name = f'card-{i:02d}.webp' if c == 'ko' else f'card-{i:02d}.{c}.webp'
                Image.open(io.BytesIO(png)).convert('RGB').save(os.path.join(d, name), 'WEBP', quality=88, method=6)
                files.append(name)
            out[c] = files
        br.close()
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    slug = args[0]
    d = os.path.join(RESEARCH, slug)
    P = json.load(open(os.path.join(d, 'precedent.json'), encoding='utf-8'))
    for c in LANGS:
        for k in ('title', 'dek', 'verdict', 'kind', 'limit'):
            assert tx(P[k], c), f'{k}.{c} missing'
        assert len(P['points'][c]) == 3, f'points.{c} needs 3 lines'
        assert P['counter'][c], f'counter.{c} missing'
        assert len(P['table']['cols'][c]) == len(P['table']['rows'][0]), f'table.cols.{c} length'
    if '--no-cards' in sys.argv:
        files = {c: sorted(f for f in os.listdir(d) if f.startswith('card-') and f.endswith('.webp') and (f.count('.') == 1 if c == 'ko' else f.endswith(f'.{c}.webp'))) for c in LANGS}
    else:
        files = render_cards(P, d)
    for c in LANGS:
        fn = 'body.html' if c == 'ko' else f'body.{c}.html'
        open(os.path.join(d, fn), 'w', encoding='utf-8').write(body(P, c, files[c]))
    ser = P.get('series', 'precedent')
    stag = SER[ser]['tag'] if ser in SER else SERIES_TAG
    tags = {c: [stag[c]] + [t for t in P.get('tags', {}).get(c, []) if t != stag[c]] for c in LANGS}
    meta = {
        'slug': slug, 'date': P['date'], 'asof': P['asof'], 'category': P['category'],
        'series': ser, ser: {'no': P['no'], 'events': P['events'], 'event_date': P['event_date'], 'kind': P['kind']},
        'title': P['title'], 'dek': P['dek'], 'key': P['key'], 'points': P['points'],
        'tickers': P.get('tickers', []), 'tags': tags, 'checkpoints': P.get('checkpoints', []),
        'cards': {c: {'label': f'{labels(P, c)["label"]} · {labels(P, c)["series"]} #{P["no"]}', 'files': [[f, f, f'{tx(P["title"], c)} {i}/{len(files[c])}'] for i, f in enumerate(files[c], 1)]} for c in LANGS if files[c]},
    }
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if ser != 'precedent':
        meta['events'] = P['events']          # the key-dates screen links these ids to the report (📚)
    if files['ko']:
        subprocess.run([sys.executable, '-B', os.path.join(HERE, 'og.py'), slug], check=False)
    print(ser, slug, '->', ', '.join(sum(files.values(), [])) or 'no cards')


if __name__ == '__main__':
    main()
