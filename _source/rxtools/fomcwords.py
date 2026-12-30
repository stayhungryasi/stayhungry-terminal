#!/usr/bin/env python3
"""
FOMC minutes wording tracker (D-100): one data file -> the research-library page in 4 languages.

  python3 -B _source/rxtools/fomcwords.py

Reads   _source/research/fed-minutes-wording-tracker/minutes.json   (the only file to edit after each release)
Writes  _source/research/fed-minutes-wording-tracker/body.html, body.en.html, body.es.html, body.ja.html
meta.json is written by hand (title, key number, checkpoints); og images: og_title.py --force after a title change.

After each minutes release (8 a year, three weeks after the meeting) fill the last row: "w" = the word attached to
further rate increases in the paragraph "With regard to the outlook for monetary policy", then "cond" (what the sentence says), "infl" and "labor" (the word on
each risk), and move "asof". Update "text" where it names the latest meeting. Take wording only from the Fed's page; a row whose "w" is null is shown as not released yet. For the next meeting add a row with "act": "tbd" and "vote": "—"; it stays off the chart until the decision is filled in. No reading of what the Fed will do next, no buy/sell wording.
stayhungryasi.com
"""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(os.path.dirname(HERE), 'research', 'fed-minutes-wording-tracker')
LANGS = ['ko', 'en', 'es', 'ja']
E = html.escape
URL = 'https://www.federalreserve.gov/monetarypolicy/fomcminutes{}.htm'
# the usual reading order, fewest to most; the minutes give no head counts
RUNGS = ['several', 'some', 'many', 'majority', 'most', 'almost_all']


def ladder(M, c):
    """Step chart: meetings left to right, the word on further increases bottom to top."""
    W, rows = M['words'], [r for r in M['meetings'] if r['act'] != 'tbd']  # a meeting not held yet is only in the table
    x0, dx, y0, dy = 210, 100, 40, 40
    y = lambda w: y0 + (len(RUNGS) - 1 - RUNGS.index(w)) * dy
    o = []
    for w in RUNGS:
        o.append(f'<line x1="{x0 - 40}" x2="{x0 + dx * (len(rows) - 1) + 40}" y1="{y(w)}" y2="{y(w)}" stroke="#2A3142"/>'
                 f'<text x="{x0 - 54}" y="{y(w) + 5}" text-anchor="end" font-size="15" fill="#C3C9D6">{E(W[w][c])}</text>')
    pts = [(x0 + i * dx, y(r['w'])) for i, r in enumerate(rows) if r['w']]
    o.append('<polyline fill="none" stroke="#F26522" stroke-width="3" points="' + ' '.join(f'{a},{b}' for a, b in pts) + '"/>')
    bottom = y0 + len(RUNGS) * dy
    for i, r in enumerate(rows):
        x = x0 + i * dx
        if r['w']:
            o.append(f'<circle cx="{x}" cy="{y(r["w"])}" r="7" fill="#F26522"/>')
        else:
            o.append(f'<text x="{x}" y="{y0 + 2.5 * dy + 8}" text-anchor="middle" font-size="26" font-weight="800" fill="#8D95A8">?</text>')
        o.append(f'<text x="{x}" y="{bottom}" text-anchor="middle" font-size="15" fill="#EEF0F5">{E(r["short"][c])}</text>'
                 f'<text x="{x}" y="{bottom + 20}" text-anchor="middle" font-size="13" fill="#8D95A8">{E(M["act"][r["act"]][c])}</text>')
    return ('<div style="overflow-x:auto"><svg viewBox="0 0 960 310" role="img" aria-label="' + E(M['text'][c]['h_chart']) + '" style="width:100%;min-width:640px;height:auto;display:block;margin:10px 0;'
            'font-family:\'Noto Sans KR\',\'Noto Sans JP\',system-ui,sans-serif">' + ''.join(o) + '</svg></div>')


def table(cols, rows):
    return ('<div class="tw"><table><thead><tr>' + ''.join(f'<th>{E(x)}</th>' for x in cols) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows) + '</tbody></table></div>')


def body(M, c):
    t, W = M['text'][c], M['words']
    link = lambda r: f'<a href="{URL.format(r["id"])}" target="_blank" rel="noopener">{E(r["short"][c])}</a>' if r['w'] else E(r['short'][c])
    main, risk = [], []
    for r in M['meetings']:
        dec = f'{E(M["act"][r["act"]][c])}<br><small>{E(r["vote"])}</small>'
        if r['w']:
            main.append([link(r), dec, f'<b>{E(W[r["w"]][c])}</b>' + (f'<br><small>{E(W[r["w"]]["en"])}</small>' if c != 'en' else ''), E(r['cond'][c])])
            risk.append([link(r), E(r['infl'][c]), E(r['labor'][c])])
        else:
            main.append([link(r), dec, E(t['due']), '—'])
    return '\n'.join([
        f'<p><b>{E(t["asof"].format(asof=M["asof"]))}</b></p>',
        f'<blockquote><p><b>💡 {E(t["h_verdict"])}</b><br>{E(t["verdict"])}</p></blockquote>',
        f'<h2>{E(t["h_chart"])}</h2>', ladder(M, c), f'<p>{E(t["chart_note"])}</p>',
        f'<h2>{E(t["h_main"])}</h2>', table(t['main_cols'], main), f'<p>{E(t["main_note"])}</p>',
        f'<h2>{E(t["h_risk"])}</h2>', table(t['risk_cols'], risk), f'<p>{E(t["risk_note"])}</p>',
        f'<h2>{E(t["h_rule"])}</h2><ul>' + ''.join(f'<li>{E(x)}</li>' for x in t['rule']) + '</ul>',
        f'<h2>{E(t["h_limit"])}</h2><ul>' + ''.join(f'<li>{E(x)}</li>' for x in t['limit']) + '</ul>',
        f'<h2>{E(t["h_more"])}</h2><ul>' + ''.join(f'<li><a href="/r/{s}/">{E(x[c])}</a></li>' for s, x in M['more']) + '</ul>',
        f'<h2>{E(t["h_src"])}</h2><ol>' + ''.join(f'<li><a href="{E(u)}" target="_blank" rel="noopener">{E(x[c])}</a></li>' for u, x in M['sources']) + '</ol>',
        '<p>stayhungryasi.com</p>']) + '\n'


def main():
    M = json.load(open(os.path.join(D, 'minutes.json'), encoding='utf-8'))
    for r in M['meetings']:
        assert r['w'] is None or r['w'] in RUNGS, r['id']
    for c in LANGS:
        open(os.path.join(D, 'body.html' if c == 'ko' else f'body.{c}.html'), 'w', encoding='utf-8').write(body(M, c))
    print('ok:', [(r['id'], r['w']) for r in M['meetings']])


if __name__ == '__main__':
    main()
