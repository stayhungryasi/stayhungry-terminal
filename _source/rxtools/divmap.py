#!/usr/bin/env python3
"""
Korean dividend record-date map (D-083): one data file -> the research-library page in 4 languages.

  python3 -B _source/rxtools/divmap.py [<slug>]        (default: korea-dividend-record-date-map-2026-12)

Reads   _source/research/<slug>/map.json    (the only file to edit when a company files its record date)
Writes  _source/research/<slug>/body.html, body.en.html, body.es.html, body.ja.html
meta.json is written by hand; the script checks that its key number still matches the map.

map.json: {"asof", "rank_asof", "rows": [{"code", "name": {ko,en,es,ja}, "status", "note": {..}?, "src": receipt no | url | null,
           "date": "YYYY-MM-DD"?, "last": "YYYY-MM-DD"?, "dps": "1,000"?, "prev": "YYYY-MM-DD" | null, "prev_src": receipt no | null}]}
status: set    the company has filed the FY2026 record date (fill "date", and "last" = last trade date)
        dec31  Dec 31 stays the record date
        later  the company says the board will set a date after year-end
        open   no FY2026 dividend record date found in its filings (the Dec 31 date in them is for AGM votes)
Every status needs a filing or article behind it. Record facts only, no buy/sell wording. stayhungryasi.com
"""
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(os.path.dirname(HERE), 'research')
LANGS = ['ko', 'en', 'es', 'ja']
E = html.escape
ORDER = ['set', 'dec31', 'later', 'open']
COL = {'set': '#2EA87A', 'dec31': '#F26522', 'later': '#2F8FDD', 'open': '#8D95A8'}
MON = {'en': 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(), 'es': 'ene. feb. mar. abr. may. jun. jul. ago. sep. oct. nov. dic.'.split()}
T = json.load(open(os.path.join(HERE, 'divmap_text.json'), encoding='utf-8'))


def day(s, c):
    y, m, d = map(int, s.split('-'))
    return f'{y}-{m:02d}-{d:02d}' if c in ('ko', 'ja') else f'{MON["en"][m - 1]} {d}, {y}' if c == 'en' else f'{d} {MON["es"][m - 1]} {y}'


def url(s):
    return s if s.startswith('http') else f'https://dart.fss.or.kr/dsaf001/main.do?rcpNo={s}'


def link(s, label):
    return f'<a href="{E(url(s))}" target="_blank" rel="noopener">{E(label)}</a>' if s else E(label)


def bar(rows, c):
    n, x, out = len(rows), 0, []
    for k in ORDER:
        v = sum(r['status'] == k for r in rows)
        if v:
            w = 640 * v / n
            out.append(f'<rect x="{x:.1f}" y="0" width="{w - 3:.1f}" height="44" rx="4" fill="{COL[k]}"/><text x="{x + (w - 3) / 2:.1f}" y="29" text-anchor="middle" font-size="18" font-weight="800" fill="#fff">{v}</text>')
            x += w
    leg = ' · '.join(f'<b style="color:{COL[k]}">■</b> {E(T[c]["st"][k])} {sum(r["status"] == k for r in rows)}' for k in ORDER if any(r['status'] == k for r in rows))
    return f'<svg viewBox="0 0 640 44" role="img" aria-label="{E(T[c]["h_bar"])}" style="width:100%;max-width:640px;height:auto;display:block;margin:8px 0;font-family:system-ui,sans-serif">{"".join(out)}</svg><p>{leg}</p>'


def body(M, c):
    t, rows = T[c], M['rows']
    fill = dict(n=len(rows), later=sum(r['status'] == 'later' for r in rows), dec31=sum(r['status'] == 'dec31' for r in rows),
                open=sum(r['status'] == 'open' for r in rows), set=sum(r['status'] == 'set' for r in rows),
                prev_dec=sum((r['prev'] or '').endswith('12-31') for r in rows), prev_later=sum(bool(r['prev']) and not r['prev'].endswith('12-31') for r in rows),
                prev_none=sum(not r['prev'] for r in rows), asof=M['asof'], rank=M['rank_asof'])
    f = lambda s: E(s.format(**fill))
    o = [f'<p><b>{f(t["asof"])}</b></p>', f'<blockquote><p><b>💡 {E(t["h_verdict"])}</b><br>{f(t["verdict"])}</p></blockquote>',
         f'<h2>{E(t["h_bar"])}</h2>', bar(rows, c), f'<h2>{E(t["h_table"])}</h2>',
         '<div class="tw"><table><thead><tr>' + ''.join(f'<th>{E(h)}</th>' for h in t['cols']) + '</tr></thead><tbody>']
    for r in sorted(rows, key=lambda r: ORDER.index(r['status'])):
        cur = t['st'][r['status']] + (f' {day(r["date"], c)}' if r.get('date') else '')
        note = (r.get('note') or {}).get(c) or (t['voting'] if r['status'] == 'open' and r['src'] else t['nofile'] if r['status'] == 'open' else '')
        if r.get('last'):
            note = f'{t["last"]} {day(r["last"], c)}' + (f' · {note}' if note else '')
        prev = link(r['prev_src'], day(r['prev'], c)) if r['prev'] else E(t['noprev'])
        o.append(f'<tr><td><b>{E(r["name"][c])}</b></td><td><b style="color:{COL[r["status"]]}">{E(cur)}</b></td><td>{link(r["src"], note)}</td><td>{prev}</td></tr>')
    o.append('</tbody></table></div>')
    o.append(f'<h2>{E(t["h_read"])}</h2><ol>' + ''.join(f'<li><p>{f(x)}</p></li>' for x in t['read']) + '</ol>')
    o.append(f'<h2>{E(t["h_limit"])}</h2><ul>' + ''.join(f'<li>{f(x)}</li>' for x in t['limit']) + '</ul>')
    o.append(f'<h2>{E(t["h_src"])}</h2><ul>' + ''.join(f'<li><a href="{E(s["u"])}" target="_blank" rel="noopener">{E(s["t"][c])}</a></li>' for s in T['sources']) + '</ul>')
    o.append('<p>stayhungryasi.com</p>')
    return '\n'.join(o) + '\n'


def main():
    slug = sys.argv[1] if len(sys.argv) > 1 else 'korea-dividend-record-date-map-2026-12'
    d = os.path.join(R, slug)
    M = json.load(open(os.path.join(d, 'map.json'), encoding='utf-8'))
    for r in M['rows']:
        assert r['status'] in ORDER, r['code']
        assert r['status'] == 'open' or r['src'], f'{r["code"]}: a status needs a source'
        assert r['status'] != 'set' or (r.get('date') and r.get('last')), f'{r["code"]}: set needs date and last'
        assert not r['prev'] or r['prev_src'], f'{r["code"]}: prev needs a source'
    for c in LANGS:
        open(os.path.join(d, 'body.html' if c == 'ko' else f'body.{c}.html'), 'w', encoding='utf-8').write(body(M, c))
    n = {k: sum(r['status'] == k for r in M['rows']) for k in ORDER}
    key = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8'))['key']['value']
    print(slug, n)
    if not key.startswith(str(n['later'])):
        print(f'WARNING meta.json key number {key} no longer matches the map (later = {n["later"]}); update meta.json', file=sys.stderr)


if __name__ == '__main__':
    main()
