#!/usr/bin/env python3
"""Seasonality fact-check #2 (D-106): the January effect and the January barometer.

  python3 -B _source/rxtools/january.py <IDX_GSPC.csv> [--preview]
  python3 -B _source/rxtools/precedent.py seasonality-02-january-barometer-2027-01

Reads the daily S&P 500 closes kept by breaking_bot (data/cache/IDX_GSPC.csv) and writes precedent.json with every
hub-computed number filled in. Without --preview it stops unless the 2026-12-31 close is there. The sentences assume the
signs checked in `need` below; if one of them fails, the text has to be rewritten, not only the numbers.
"""
import csv, json, os, sys
from statistics import mean, median

SLUG = 'seasonality-02-january-barometer-2027-01'
HERE = os.path.dirname(os.path.abspath(__file__))
preview = '--preview' in sys.argv
rows = [(r['date'][:10], float(r['value'])) for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')) if r['value']]
rows = [r for r in rows if r[0] <= '2026-12-31']
asof = rows[-1][0]
if asof != '2026-12-31' and not preview:
    sys.exit(f'last close is {asof}; the 2026-12-31 close is needed (use --preview to look at a draft)')
last = {}
for d, v in rows:
    last[d[:7]] = v
ks = sorted(last)
ch = {b: (last[b] / last[a] - 1) * 100 for a, b in zip(ks, ks[1:])}
Y = range(2016, 2027)
jan = {y: ch[f'{y}-01'] for y in Y}
rest = {y: (last[f'{y}-12'] / last[f'{y}-01'] - 1) * 100 for y in Y}
hit = [y for y in Y if (jan[y] > 0) == (rest[y] > 0)]
up, dn = [y for y in Y if jan[y] > 0], [y for y in Y if jan[y] < 0]
rose = [y for y in Y if rest[y] > 0]
oth = [v for k, v in ch.items() if k[5:] != '01']
avg = {m: mean(v for k, v in ch.items() if int(k[5:]) == m) for m in range(1, 13)}
rank = sorted(avg, key=lambda m: -avg[m]).index(1) + 1
miss_dn = [y for y in dn if rest[y] > 0]
need = {'hits 7': len(hit) == 7, 'rose 9': len(rose) == 9, 'Jan up 7': len(up) == 7, 'misses': [y for y in Y if y not in hit] == [2016, 2018, 2020, 2021],
        'share close': abs(sum(v > 0 for v in oth) / len(oth) - 7 / 11) < .04}
bad = [k for k, ok in need.items() if not ok]
if bad:
    sys.exit(f'the sentences no longer hold: {bad}')
P = lambda v, n=2: ('+' if v > 0 else '−' if v < 0 else '') + f'{abs(v):.{n}f}%'
V = dict(ja=P(mean(jan.values())), jm=P(median(jan.values())), oa=P(mean(oth)), om=P(median(oth)), ou=sum(v > 0 for v in oth), on=len(oth),
         op=round(sum(v > 0 for v in oth) / len(oth) * 100), rk=rank, um=P(median(rest[y] for y in up), 1), dm=P(median(rest[y] for y in dn), 1),
         uu=sum(rest[y] > 0 for y in up), du=len(miss_dn), r16=P(rest[2016]), r20=P(rest[2020]), r21=P(rest[2021]), j16=P(jan[2016]), j20=P(jan[2020]), j21=P(jan[2021]),
         j18=P(jan[2018]), r18=P(rest[2018]), j22=P(jan[2022]), r22=P(rest[2022]), last=asof)
F = lambda o: {k: F(v) for k, v in o.items()} if isinstance(o, dict) else [F(x) for x in o] if isinstance(o, list) else o.format(**V)
yes = {'ko': '맞음', 'en': 'Yes', 'es': 'Sí', 'ja': '一致'}
no = {'ko': '틀림', 'en': 'No', 'es': 'No', 'ja': '不一致'}
T = json.load(open(os.path.join(HERE, 'january_text.json'), encoding='utf-8'))
D = {'series': 'seasonality', 'no': 2, 'events': ['us-hol-ny'], 'event_date': '2027-01-04', 'date': '2027-01-01', 'asof': f'{asof} 종가', 'category': 'macro'}
D.update(F(T['text']))
D['key'] = {'value': '7/11', 'label': F(T['key_label'])}
D['table'] = F(T['table'])
D['table']['rows'] = [[str(y), {'p': round(jan[y], 2)}, {'p': round(rest[y], 2)}, yes if y in hit else no] for y in Y]
D['table']['next'] = ['2027', {'p': None}, {'p': None}, '—']
D['chart'] = {'title': T['chart_title'], 'col': 2, 'label_col': 0}
D.update(sources=T['sources'], tickers=[], tags=T['tags'], checkpoints=T['checkpoints'])
out = os.path.join(os.path.dirname(HERE), 'research', SLUG)
os.makedirs(out, exist_ok=True)
json.dump(D, open(os.path.join(out, 'precedent.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(SLUG, asof, V)
