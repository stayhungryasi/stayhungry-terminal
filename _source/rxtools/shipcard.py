#!/usr/bin/env python3
"""
Starship reuse scorecard (D-088): one data file -> the research-library page in 4 languages.

  python3 -B _source/rxtools/shipcard.py

Reads   _source/research/starship-reuse-scorecard/flights.json   (the only file to edit after a flight)
Writes  _source/research/starship-reuse-scorecard/body.html, body.en.html, body.es.html, body.ja.html
meta.json is written by hand; the script warns when its key number no longer matches.

After each flight: add a row to "flights" (outcomes from the Launch Library record: tower = back on the launch-site
tower, sea = controlled splashdown, lost = landing failed or vehicle lost, null = not known yet), move "asof" and "next".
When a vehicle flies again add it to booster_reflights / ship_reflights ({"v", "from", "to"} = the two launch dates).
After a 10-Q/10-K update "rnd" (Space segment R&D and flights in the same months). Record facts only, no buy/sell wording.
stayhungryasi.com
"""
import html, json, os, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(os.path.dirname(HERE), 'research', 'starship-reuse-scorecard')
LANGS = ['ko', 'en', 'es', 'ja']
E = html.escape
COL = {'tower': '#2EA87A', 'sea': '#2F8FDD', 'lost': '#E5484D', None: '#8D95A8'}
MON = {'en': 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(), 'es': 'ene. feb. mar. abr. may. jun. jul. ago. sep. oct. nov. dic.'.split()}
T = json.load(open(os.path.join(HERE, 'shipcard_text.json'), encoding='utf-8'))
LL2 = 'https://ll.thespacedevs.com/2.4.0/launches/{}/'


def D8(s):
    return date.fromisoformat(s)


def day(s, c):
    y, m, d = map(int, s.split('-'))
    return s if c in ('ko', 'ja') else f'{MON["en"][m - 1]} {d}, {y}' if c == 'en' else f'{d} {MON["es"][m - 1]} {y}'


def month(s, c):
    y, m = map(int, s.split('-'))
    return f'{y}년 {m}월' if c == 'ko' else f'{y}年{m}月' if c == 'ja' else f'{MON[c][m - 1]} {y}'


def money(musd, c):
    """$ millions -> text: 1080 -> $10.8억 / $1.08B / 1,080 millones USD / 10.8億ドル"""
    return f'${musd / 100:.3g}억' if c == 'ko' else f'{musd / 100:.3g}億ドル' if c == 'ja' else (f'${musd / 1000:.3g}B' if musd >= 1000 else f'${musd:.0f}M') if c == 'en' else f'{musd:,.0f} millones USD'


def stats(M):
    f = M['flights']
    ships = [x['ship_back'] for x in f if x['s'] == 'tower']
    y = M['asof'][:4]
    return dict(
        asof=M['asof'], year=y, n_year=sum(x['date'][:4] == y for x in f), goal_year=M['targets']['flights_per_year'],
        b_catch=len(M['catches_before_2026']) + sum(x['b'] == 'tower' for x in f), s_catch=len(ships),
        both=sum(x['b'] == 'tower' and x['s'] == 'tower' for x in f),
        b_re=len(M['booster_reflights']), s_re=len(M['ship_reflights']), goal_re=M['targets']['ship_reflights'],
        d_booster=(D8(M['booster_reflights'][0]['to']) - D8(M['catches_before_2026'][0])).days,
        d_falcon=(D8(M['falcon9']['first_reflight']) - D8(M['falcon9']['first_landing'])).days,
        d_ship=((D8(M['ship_reflights'][0]['to']) if M['ship_reflights'] else D8(M['asof'])) - D8(ships[0])).days,
        rnd=M['rnd']['musd'] / M['rnd']['flights'], next_n=M['next']['n'])


def bars(s, c, done):
    """Days from the first recovery to the first reflight; the Ship bar is hatched while still counting."""
    t = T[c]
    rows = [(t['bar_falcon'], s['d_falcon'], '#8D95A8', False), (t['bar_booster'], s['d_booster'], '#2F8FDD', False), (t['bar_ship'], s['d_ship'], '#F26522', not done)]
    mx, o = max(r[1] for r in rows), []
    for i, (lab, v, col, open_) in enumerate(rows):
        y, w = 26 + i * 62, max(6, 500 * v / mx)
        o.append(f'<text x="0" y="{y - 8}" font-size="15" fill="#C3C9D6">{E(lab)}</text>'
                 f'<rect x="0" y="{y}" width="{w:.0f}" height="24" rx="4" fill="{"url(#shc)" if open_ else col}"/>'
                 f'<text x="{w + 10:.0f}" y="{y + 18}" font-size="17" font-weight="800" fill="#EEF0F5">{E((t["counting"] if open_ else t["days"]).format(v=v))}</text>')
    return ('<div style="overflow-x:auto"><svg viewBox="0 0 680 184" role="img" aria-label="' + E(t['h_bar']) + '" style="width:100%;min-width:520px;max-width:680px;height:auto;display:block;margin:10px 0;font-family:\'Noto Sans KR\',system-ui,sans-serif">'
            '<defs><pattern id="shc" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#2A3040"/><rect width="4" height="8" fill="#F26522"/></pattern></defs>'
            + ''.join(o) + '</svg></div>')


def body(M, c):
    t, s = T[c], stats(M)
    fill = dict(s, rnd=money(s['rnd'], c), rnd_total=money(M['rnd']['musd'], c), rnd_goal=money(M['targets']['rnd_per_flight_musd'], c),
                rnd_n=M['rnd']['flights'], next_month=month(M['next']['month'], c), asof=day(M['asof'], c))
    f = lambda x: E(x.format(**fill))
    cell = lambda k, v: f'<b style="color:{COL[k]}">{E(t["st"][k or "none"])}</b> <small>{E(v)}</small>'
    o = [f'<p><b>{f(t["asof_line"])}</b></p>', f'<blockquote><p><b>💡 {E(t["h_verdict"])}</b><br>{f(t["verdict"])}</p></blockquote>',
         f'<h2>{E(t["h_score"])}</h2>', '<div class="tw"><table><thead><tr>' + ''.join(f'<th>{E(x)}</th>' for x in t['score_cols']) + '</tr></thead><tbody>']
    o += ['<tr>' + ''.join(f'<td>{"<b>" if i < 2 else ""}{f(x)}{"</b>" if i < 2 else ""}</td>' for i, x in enumerate(r)) + '</tr>' for r in t['score']]
    o += ['</tbody></table></div>', f'<h2>{E(t["h_flights"])}</h2>', '<div class="tw"><table><thead><tr>' + ''.join(f'<th>{E(x)}</th>' for x in t['flight_cols']) + '</tr></thead><tbody>']
    for x in reversed(M['flights']):
        o.append(f'<tr><td><b>{x["n"]}</b></td><td>{E(day(x["date"], c))}</td><td>{cell(x["b"], x["booster"])}</td><td>{cell(x["s"], x["ship"])}</td>'
                 f'<td><a href="{LL2.format(x["ll2"])}" target="_blank" rel="noopener">{E(t["record"])}</a></td></tr>')
    o += ['</tbody></table></div>', f'<p>{f(t["flights_note"])}</p>', f'<h2>{E(t["h_bar"])}</h2>', bars(s, c, bool(M['ship_reflights'])), f'<p>{f(t["bar_note"])}</p>',
          f'<h2>{E(t["h_re"])}</h2>', '<div class="tw"><table><thead><tr>' + ''.join(f'<th>{E(x)}</th>' for x in t['re_cols']) + '</tr></thead><tbody>']
    for r in M['booster_reflights'] + M['ship_reflights']:
        o.append(f'<tr><td><b>{E(r["v"])}</b></td><td>{E(day(r["from"], c))}</td><td>{E(day(r["to"], c))}</td><td><b>{E(t["days"].format(v=(D8(r["to"]) - D8(r["from"])).days))}</b></td></tr>')
    o.append('</tbody></table></div>')
    for h, k in (('h_limit', 'limit'),):
        o.append(f'<h2>{E(t[h])}</h2><ul>' + ''.join(f'<li>{f(x)}</li>' for x in t[k]) + '</ul>')
    o.append(f'<h2>{E(t["h_src"])}</h2><ul>' + ''.join(f'<li><a href="{E(x["u"])}" target="_blank" rel="noopener">{E(x["t"][c])}</a></li>' for x in T['sources']) + '</ul>')
    o.append('<p>stayhungryasi.com</p>')
    return '\n'.join(o) + '\n'


def main():
    M = json.load(open(os.path.join(D, 'flights.json'), encoding='utf-8'))
    for x in M['flights']:
        assert x['b'] in COL and x['s'] in COL, x['n']
        assert x['s'] != 'tower' or x.get('ship_back'), f'flight {x["n"]}: a caught Ship needs ship_back'
    for c in LANGS:
        open(os.path.join(D, 'body.html' if c == 'ko' else f'body.{c}.html'), 'w', encoding='utf-8').write(body(M, c))
    s = stats(M)
    print(s)
    key = json.load(open(os.path.join(D, 'meta.json'), encoding='utf-8'))['key']['value']
    if key != f'{s["s_re"]}/{s["goal_re"]}':
        print(f'WARNING meta.json key number {key} no longer matches ({s["s_re"]}/{s["goal_re"]}); update meta.json', file=sys.stderr)


if __name__ == '__main__':
    main()
