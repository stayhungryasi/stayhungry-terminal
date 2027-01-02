import sys, os, re, shutil, json, datetime
src, out, base = sys.argv[1], sys.argv[2], sys.argv[3].rstrip('/') + '/'
# <out> is wiped below (rmtree). Never let it be the repo itself: building into "." once
# meant deleting .git and _source. Build into a scratch dir, then copy (see README).
_o = os.path.abspath(out)
if (os.path.exists(os.path.join(_o, '.git')) or os.path.isdir(os.path.join(_o, '_source'))
        or os.path.abspath(src).startswith(_o + os.sep)):
    sys.exit(f'refusing to build into {_o}: build.py deletes <out> first. '
             'Build into a scratch dir (e.g. /tmp/sha-build) and copy the output into the repo.')
body = open(src, encoding='utf-8').read()
body = re.sub(r'^<title>.*?</title>\s*', '', body, count=1)
body = re.sub(r'<meta name="claude:viewport-fit-sides"[^>]*>\s*', '', body, count=1)
meta = {
 'en': ('Stayhungry.ASI Terminal — market research hub', 'Megacap earnings countdowns, crisis signals and research like SpaceX 3Q26 decoded. One personal AI research hub. Press Esc when your boss walks by.'),
 'ko': ('Stayhungry.ASI Terminal — 시장 리서치 허브', '시총 순위, 실적 카운트다운, 위기 신호를 타입스크립트로 적어 일하는 화면처럼 보입니다. 누가 지나가면 Esc.'),
 'es': ('Stayhungry.ASI Terminal — hub de investigación de mercado', 'Rankings de megacaps, cuenta regresiva de resultados y señales de crisis escritos en TypeScript para que parezca trabajo. Pulsa Esc si se acerca tu jefe.'),
 'ja': ('Stayhungry.ASI Terminal — マーケットリサーチハブ', '時価総額ランキング、決算カウントダウン、危機シグナルをTypeScriptで記述。仕事中に見えます。上司が来たら Esc。'),
}
htmllang = {'en':'en','ko':'ko','es':'es-MX','ja':'ja'}
favicon = "data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230D111D'/%3E%3Cpath d='M8 11l6 5-6 5' stroke='%23E9B7A2' stroke-width='2.6' fill='none' stroke-linecap='round'/%3E%3Cpath d='M16 22h8' stroke='%23E9B7A2' stroke-width='2.6' stroke-linecap='round'/%3E%3C/svg%3E"
today = datetime.date.today().isoformat()
# research library data, inlined so the reader page renders without a second request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import research
_RS = research.load()
_KEEP = ('slug', 'date', 'asof', 'category', 'kind', 'minutes', 'title', 'dek', 'key', 'tickers', 'tags', 'checkpoints', 'langs', 'series', 'precedent', 'seasonality', 'events')
rs_inline = json.dumps({'categories': research.CAT, 'series': research.SERIES, 'reports': [{k: m[k] for k in _KEEP if k in m} for m in _RS]},
                       ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
if os.path.exists(out): shutil.rmtree(out)
os.makedirs(out)
alts = ''.join(f'<link rel="alternate" hreflang="{htmllang[c]}" href="{base}{c}/">\n' for c in meta) + f'<link rel="alternate" hreflang="x-default" href="{base}en/">\n'
for c,(title,desc) in meta.items():
    os.makedirs(f'{out}/{c}')
    head = f'''<!doctype html>
<html lang="{htmllang[c]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{base}{c}/">
{alts}<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}{c}/">
<meta name="twitter:card" content="summary">
<meta name="twitter:site" content="@shaferwineX">
<meta name="theme-color" content="#0D111D">
<link rel="icon" href="{favicon}">
<script>window.SHA_LANG='{c}';window.SHA_PATHS=true;window.SHA_BUILD='{today}';window.SHA_RESEARCH={rs_inline};</script>
</head>
<body>
'''
    page = head + body
    if c != 'ja':   # Japanese glyphs only on the Japanese page: a smaller font stylesheet for the other three
        page = page.replace('&family=Noto+Sans+JP:wght@400;700;900', '')
    open(f'{out}/{c}/index.html','w',encoding='utf-8').write(page + '\n</body>\n</html>\n')
redirect = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Stayhungry.ASI Terminal</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
{alts}<link rel="canonical" href="{base}en/">
<script>(function(){{var L=['en','ko','es','ja'],p=null;try{{p=JSON.parse(localStorage.getItem('sha-lang'))}}catch(e){{}}
if(L.indexOf(p)<0){{var n=(navigator.language||'en').toLowerCase().slice(0,2);p=L.indexOf(n)>=0?n:'en'}}location.replace(p+'/');}})();</script>
<meta http-equiv="refresh" content="2;url=en/"></head><body style="background:#080A13;color:#A9AECB;font-family:monospace;padding:24px">
<a href="en/" style="color:#E9B7A2">Stayhungry.ASI Terminal →</a></body></html>
'''
open(f'{out}/index.html','w').write(redirect)
open(f'{out}/404.html','w').write(redirect.replace("location.replace(p+'/')", "location.replace('{0}'+p+'/')".format(base)).replace('url=en/','url='+base+'en/').replace('href="en/"','href="'+base+'en/"'))
sm = ['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for c in meta:
    sm.append(f'<url><loc>{base}{c}/</loc><lastmod>{today}</lastmod>' + ''.join(f'<xhtml:link rel="alternate" hreflang="{htmllang[x]}" href="{base}{x}/"/>' for x in meta) + '</url>')
sm.append('</urlset>')
open(f'{out}/sitemap.xml','w').write('\n'.join(sm)+'\n')
open(f'{out}/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n')
open(f'{out}/.nojekyll','w').write('')
os.makedirs(f'{out}/data')
# open data API: run apiData() from the page's <script id="sha-data"> with node
import subprocess, tempfile
m = re.search(r'<script id="sha-data">(.*?)</script>', body, re.S)
if not m: sys.exit('sha-data script not found')
with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as tf:
    tf.write(m.group(1) + '\nprocess.stdout.write(JSON.stringify(apiData(process.argv[2])));\n')
api = json.loads(subprocess.check_output(['node', tf.name, today]).decode('utf-8'))
os.unlink(tf.name)
for name, obj in api.items():
    if isinstance(obj, dict) and obj.get('built_elsewhere'):
        continue  # research.json is written by research.build() below
    if isinstance(obj, dict) and obj.get('bot_owned'):
        continue  # written by the bot (breaking_bot → data/crisis.json, data/fear.json); never overwrite it from the site build
    open(f'{out}/data/{name}', 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
open(f'{out}/data/README.md','w',encoding='utf-8').write(
"""# Stayhungry.ASI open data

Every number on the site, as JSON. Free to use; credit stayhungryasi.com. Not investment advice.
Readable list in 4 languages, with the last update of each file: https://stayhungryasi.com/en/#opendata

Base URL: https://stayhungryasi.com/data/

| file | what |
|---|---|
| index.json | list of endpoints |
| index-events.json | yearly review cycle of the major indexes (Nasdaq-100, S&P 500, Russell, KOSPI 200, MSCI) with sources; upcoming dated index events are in live/schedule.json (category 지수 + quadruple witching) |
| us-prices.json | US inflation on one page: CPI, PCE and PPI, headline and core, % change from a year earlier by month, revised months and the Fed's goal and projections |
| vix-spikes.json | every VIX spike since 1990 (close of 30 or higher until half of the peak): sessions to half, highest VIX in the next 63 sessions, S&P 500 change after 1, 3 and 6 months (from 2015), and the gap between the VIX and the realized volatility of the last 21 sessions; written by the market bot after each US session |
| spx-months.json | S&P 500 by calendar month since February 2015: years up, average, median, best and worst year, every monthly change and the month in progress (not counted); written by the market bot after each US session |
| us-jobs.json | US nonfarm payrolls by month (first, second and third estimate), unemployment rate, this site's three-month average, and three published estimates of breakeven employment growth for 2026 |
| kr-exports.json | Korean exports by month: total, semiconductors, computers (USD 100 million and % y/y, first releases), the latest customs flash, and this site's calculation of growth without chips and the chip share |
| spx-forecasts.json | year-end 2027 S&P 500 forecasts of 15 firms as recorded on 2027-01-02, their original 2026 forecasts and the actual close, with averages and misses calculated by this site (scored after the last session of 2027) |
| memory-prices.json | contract prices of DDR5 16Gb, DDR4 8Gb and NAND 128Gb chips for 13 months (US dollars), read from the Korean trade ministry's monthly export releases, with this site's monthly, yearly and quarterly changes |
| spcx-lock.json | SpaceX (SPCX) lock-up radar: next unlock, full ladder with trading dates, tradable vs locked shares (maximum eligible to sell), close series and the Telegram cards (written every morning by the lock-up bot) |
| anthropic-lock.json | Anthropic (ANT) lock-up ladder: dated and earnings-linked releases, maximum shares (up to), from a press summary of the 424(b)(4) |
| earnings.json | earnings dates of the global market-cap Top 20 from univertrix.com (calendar via Finnhub): upcoming with session, reports of the last 45 days, companies with no date yet |
| crisis.json | crisis early-warning report: score, 5 layers, 21 indicators, charts (written by the bot after each Mon/Fri Telegram report) |
| crisis-history.json | crisis proximity history as two rulers that are never joined: `recent` (the report's full 20 indicators, about three years, daily) and `weekly` (9 era-independent indicators without the credit layer, every Friday since late 2002); written weekly by the crisis bot's backfill |
| brief.json | the daily brief: three lines + checkpoints picked each morning by Claude from every live feed, with the reason (history: brief-history.json) |
| brief-history.json | every past daily brief, oldest first: date, three lines and checkpoints in 4 languages (appended each morning by the brief publisher) |
| fortune.json | Fortune Danji saju tools hub: live tools (Yeouido Jeomjip, Anchak) and the ones on the way (2027 New Year fortune, naming), in 4 languages |
| software.json | software the hub owner builds with Claude (No. 01 MoCapture): features, numbers, releases, install-safety facts and links, in 4 languages |
| games.json | Super Meju Games, the hub owner's one-person AI game studio: game list, status and copy in 4 languages (mirrors supermeju.com) |
| agent.json | SpaceX overnight research agent: run, what changed, price vs assumed value band, scenarios and probability by run, milestones by axis with progress, triggers, probability rules, latest quarter and latest report, in 4 languages (synced every 3 hours from universe-dominator/agent-research; machine-generated assumptions, not a price target) |
| berkshire.json | Berkshire Hathaway probe: run, what changed, price vs assumed value band, scenarios, 14 milestones by axis with progress, triggers, probability rules, quarterly KPIs, disruption watch, SEC filings and latest report, in 4 languages. Synced every 3 hours from univertrix.com. Machine-generated assumptions, not advice. |
| dart5.json | institutional 5% filing radar: watchlist large-holding reports sorted by transaction type with verdicts, 120 days (written by the filing bot, source OpenDART) |
| leverage.json | K-leverage monitor: fuel x fire regime with inputs, verdict and readings as codes, margin loans, forced selling, unpaid margin, deposits, KOSPI, 1-year / 60-day / 10-year series and the 60-day regime path (written by the debt bot after each run, source KOFIA FreeSIS) |
| models.json | AI models x effort matrix: every major AI model at every effort level on the Artificial Analysis Intelligence Index, top 10, five work tasks with best and value picks, cost switch and new releases (written by the AI-model pipeline, which checks for new models every day; task scores are estimates; full dashboard /p/ai-models/) |
| quote.json | STAY HUNGRY morning card: 7 weekday themes, every quote with source, story and today's order in 4 languages, rotation anchor and last Telegram send (written by the quote bot) |
| schedule.json | key dates: every public earnings, macro and IPO date with KST time, status and source, plus a one-line `result` (and `i18n.*.r`) once a past date has an official outcome (written by the schedule bot after each refresh). Calendar feeds: schedule.ics (ko), schedule.en.ics, schedule.es.ics, schedule.ja.ics |
| fear.json | Buffett Index x VIX: values, percentiles, full time series, valuation x fear quadrant (written by the bot after each Tue/Thu report) |
| spx.json | S&P 500 daily closes for about the last year (written by breaking_bot from its Yahoo ^GSPC cache; the key-dates screen shows the same-day move on past US dates) |
| vix-history.json | VIX daily closes since 1990 reduced to the highest close of each week, with summary shares and yearly peaks (static file from FRED VIXCLS; the page adds recent days from fear.json) |
| rank.json | global market-cap Top 20 from univertrix.com daily snapshots: rank and market cap per company per day since the first snapshot, names in 4 languages |
| spacex-3q26.json | SpaceX 3Q26 revenue mix and results vs consensus |
| univertrix.json | UNIVERTRIX build log: commits, pipeline runs, self-tests, legend benchmark zones |
| brains.json | BRAINS: Buffett·Munger, Jensen and Musk thinking engines, principles and verified Q&A in 4 languages |
| research.json | research library: every report's brief in 4 languages, key number, tickers, upcoming checkpoints, and the pre-event precedent card series (`series: "precedent"`, linked schedule event ids in `precedent.events`) and the seasonality fact-check series (`series: "seasonality"`, number and window in `seasonality`) (pages at /r/, RSS at /r/feed.xml) |
| status.json | feed status rules: every live feed, its file, the days it may age before it counts as late and the field holding its time (the hub page status board compares that time with now in the browser) |
| changelog.json | site changelog |

```sh
curl -s https://stayhungryasi.com/data/earnings.json
```

Generated by `_source/build.py` from the page's `<script id="sha-data">`.
""")
# D-107: every public file needs a line in the README table and in the OPEN DATA page (DATA_DOC)
_ends = api['index.json']['endpoints']
_doc = set(re.findall(r'^\| ([a-z0-9.-]+\.json) \|', open(f'{out}/data/README.md', encoding='utf-8').read(), re.M))
_page = set(re.findall(r'"([a-z0-9.-]+\.json)"', re.search(r'^const DATA_DOC=(.*);$', body, re.M).group(1))) | {'index.json'}
for _n, _have in (('data/README.md', _doc), ('DATA_DOC in page.html', _page)):
    if set(_ends) | {'index.json'} != _have:
        sys.exit(f'{_n} does not match index.json endpoints: {sorted((set(_ends) | {"index.json"}) ^ _have)}')
# research library: _source/research/<slug>/ → r/<slug>/, r/index.html, r/feed.xml, data/research.json
rurls = research.build(out, base)
sm.insert(-1, '\n'.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>' for u in rurls))
# AI model x effort dashboard (p/ai-models/, made by _source/pipelines/ai-model-effort-matrix): Korean + en/es/ja editions
sm.insert(-1, '\n'.join(f'<url><loc>{base}p/ai-models/{c}</loc><lastmod>{today}</lastmod></url>' for c in ['', 'en/', 'es/', 'ja/']))
open(f'{out}/sitemap.xml','w').write('\n'.join(sm)+'\n')
print('built', sorted(os.listdir(out)), f'+ {len(rurls)-1} research reports')
