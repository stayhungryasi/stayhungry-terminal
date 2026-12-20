#!/usr/bin/env python3
"""
Research library builder for stayhungryasi.com

  python _source/research.py <outdir> [base_url]

Reads every _source/research/<slug>/ folder:
  meta.json   title / dek / key number / 3 points / tags / checkpoints in 4 languages (en, ko, es, ja)
  body.html   the report itself (Korean original), already cleaned            -- kind "doc"
  app.html    an interactive report (dashboard, charts) served as-is in a frame -- kind "page"
  datasets.json, other files are copied next to the page

Writes into <outdir>:
  r/<slug>/index.html   one page per report (4-language brief + full Korean original)
  r/<slug>/<lang>/      the full report in English / Spanish / Japanese when body.<lang>.html (or app.<lang>.html) exists
                        (translations: see _source/rxtools/TRANSLATE.md; the Korean page sends readers who prefer a
                        translated language there, search engines get hreflang links)
  r/index.html          static library index (for search engines and no-JS readers)
  r/feed.xml            RSS feed, newest first
  data/research.json    open data: every report's metadata + upcoming checkpoints
and prints the report URLs (build.py adds them to sitemap.xml).

Publishing rule: pure research only. No employer, real name, PB/client or internal-review content,
no direct buy/sell/allocation instructions. check() refuses to build if any of that slips in.
stayhungryasi.com
"""
import html, json, os, re, shutil, sys, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'research')
LANGS = ['en', 'ko', 'es', 'ja']
HTML_LANG = {'en': 'en', 'ko': 'ko', 'es': 'es-MX', 'ja': 'ja'}
CAT = {
    'macro': {'en': 'Macro', 'ko': '거시', 'es': 'Macro', 'ja': 'マクロ'},
    'ai': {'en': 'AI infrastructure', 'ko': 'AI 인프라', 'es': 'Infraestructura IA', 'ja': 'AIインフラ'},
    'sector': {'en': 'Sectors', 'ko': '섹터', 'es': 'Sectores', 'ja': 'セクター'},
    'crypto': {'en': 'Crypto', 'ko': '크립토', 'es': 'Cripto', 'ja': 'クリプト'},
    'masters': {'en': 'Investors', 'ko': '투자 거장', 'es': 'Inversionistas', 'ja': '投資家'},
}
# series shown on top of the categories (meta.json "series"); precedent cards come from rxtools/precedent.py
SERIES = {
    'precedent': {'en': 'Precedent cards', 'ko': '선례 카드', 'es': 'Tarjetas de precedentes', 'ja': '先例カード'},
    'seasonality': {'en': 'Seasonality checks', 'ko': '계절성 팩트체크', 'es': 'Verificación estacional', 'ja': '季節性ファクトチェック'},
}


def eyebrow(m, c):
    if m.get('series') == 'precedent':
        one = {'en': 'PRECEDENT CARD', 'ko': '선례 카드', 'es': 'TARJETA DE PRECEDENTES', 'ja': '先例カード'}[c]
        return f'{one} #{m["precedent"]["no"]} · {m["precedent"]["event_date"]}'
    if m.get('series') == 'seasonality':
        one = {'en': 'SEASONALITY CHECK', 'ko': '계절성 팩트체크', 'es': 'VERIFICACIÓN ESTACIONAL', 'ja': '季節性ファクトチェック'}[c]
        return f'{one} #{m["seasonality"]["no"]} · {m["seasonality"]["event_date"]}'
    return 'RESEARCH'


TR = {
    'en': dict(orig='TRANSLATED FROM KOREAN', note='This is a translation of the Korean original. If anything differs, the Korean original prevails.', link='Read the Korean original →'),
    'es': dict(orig='TRADUCIDO DEL COREANO', note='Esta es una traducción del original en coreano. Si algo difiere, prevalece el original.', link='Leer el original en coreano →'),
    'ja': dict(orig='韓国語原文からの翻訳', note='この記事は韓国語原文の翻訳です。内容に差異がある場合は韓国語原文が優先されます。', link='韓国語の原文を読む →'),
}
# Korean names in meta.json "tickers" / "asof" shown on translated briefs
NAME_TR = {
    '펩트론': ('Peptron', 'ペプトロン'), '한화에어로스페이스': ('Hanwha Aerospace', 'ハンファ・エアロスペース'),
    'HD현대중공업': ('HD Hyundai Heavy Industries', 'HD現代重工業'), '한화오션': ('Hanwha Ocean', 'ハンファオーシャン'),
    '알테오젠': ('Alteogen', 'アルテオジェン'), '에이피알': ('APR', 'APR'), '안랩': ('AhnLab', 'アンラボ'),
    '엔비디아': ('Nvidia', 'エヌビディア'), '아마존': ('Amazon', 'アマゾン'), '알파벳(GOOG)': ('Alphabet (GOOG)', 'アルファベット(GOOG)'),
    'SK하이닉스': ('SK hynix', 'SKハイニックス'), '삼성전자': ('Samsung Electronics', 'サムスン電子'),
}
ASOF_TR = {'종가': {'en': 'close', 'es': 'cierre', 'ja': '終値'}}


def name_tr(t, c):
    if c == 'ko' or not re.search(r'[\uac00-\ud7a3]', t):
        return t
    if t in NAME_TR:
        return NAME_TR[t][1 if c == 'ja' else 0]
    return None                     # unknown Korean name: leave it off the translated brief


def asof_tr(a, c):
    if c != 'ko':
        for k, v in ASOF_TR.items():
            a = a.replace(k, v[c])
    return a


UI = {
    'en': dict(back='← Research library', orig='ORIGINAL IN KOREAN', brief='BRIEF', key='KEY NUMBER', checks='CHECKPOINTS', related='MORE RESEARCH', read='Read the full report ↓', minutes='{n} min read', sources='{n} sources', asof='Data as of {d}', date='Published {d}', open='Open the interactive report in a new tab ↗', note='AI-assisted research from stayhungryasi.com. Written on the date shown; numbers may have changed since. Not investment advice.'),
    'ko': dict(back='← 리서치 라이브러리', orig='원문 한국어', brief='요약', key='핵심 숫자', checks='검증 일정', related='다른 리서치', read='원문 전체 읽기 ↓', minutes='{n}분 분량', sources='출처 {n}개', asof='데이터 기준 {d}', date='작성 {d}', open='인터랙티브 리포트 새 창으로 열기 ↗', note='AI 도움을 받아 작성한 stayhungryasi.com 리서치입니다. 작성일 기준이며 이후 숫자가 바뀌었을 수 있습니다. 투자 권유가 아닙니다.'),
    'es': dict(back='← Biblioteca de investigación', orig='ORIGINAL EN COREANO', brief='RESUMEN', key='CIFRA CLAVE', checks='PUNTOS DE CONTROL', related='MÁS INVESTIGACIÓN', read='Leer el informe completo ↓', minutes='{n} min de lectura', sources='{n} fuentes', asof='Datos al {d}', date='Publicado {d}', open='Abrir el informe interactivo en otra pestaña ↗', note='Investigación asistida por IA de stayhungryasi.com. Vigente a la fecha indicada; las cifras pueden haber cambiado. No es asesoría de inversión.'),
    'ja': dict(back='← リサーチライブラリ', orig='原文は韓国語', brief='要約', key='重要な数字', checks='検証スケジュール', related='ほかのリサーチ', read='全文を読む ↓', minutes='{n}分で読める', sources='出典{n}件', asof='データ基準 {d}', date='作成 {d}', open='インタラクティブ版を新しいタブで開く ↗', note='AIの支援を受けて作成したstayhungryasi.comのリサーチです。作成日時点の内容で、その後数値が変わっている可能性があります。投資助言ではありません。'),
}
FORBIDDEN = re.compile(r'하나증권|Centerfield|김광모|광모|대표님|필승|PB 활용|고객 설명|고객용|고객 성향|내부 투자검토|투자위원회|등록 투자자문|Investment Committee|예시 비중|분할 매수|매수할 기회|분할로 사면')
FAV = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230D111D'/%3E"
       "%3Cpath d='M8 11l6 5-6 5' stroke='%23E9B7A2' stroke-width='2.6' fill='none' stroke-linecap='round'/%3E%3Cpath d='M16 22h8' stroke='%23E9B7A2' stroke-width='2.6' stroke-linecap='round'/%3E%3C/svg%3E")
E = html.escape


def text_of(h):
    h = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', h, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()


def check(slug, *texts):
    for t in texts:
        m = FORBIDDEN.search(t)
        if m:
            sys.exit(f'research/{slug}: refusing to publish, found "{m.group(0)}" (pure research only)')


def load():
    out = []
    for slug in sorted(os.listdir(SRC)):
        d = os.path.join(SRC, slug)
        if not os.path.isdir(d) or not os.path.exists(os.path.join(d, 'meta.json')):
            continue
        m = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8'))
        m['slug'] = slug
        m['kind'] = 'page' if os.path.exists(os.path.join(d, 'app.html')) else 'doc'
        body = open(os.path.join(d, 'body.html' if m['kind'] == 'doc' else 'app.html'), encoding='utf-8').read()
        if m['kind'] == 'page' and os.path.exists(os.path.join(d, 'datasets.json')):
            body_text = text_of(body) + ' ' + open(os.path.join(d, 'datasets.json'), encoding='utf-8').read()
        else:
            body_text = text_of(body)
        check(slug, body_text, json.dumps(m, ensure_ascii=False))
        m['_body'] = body
        m['_dir'] = d
        m['_tr'] = {}
        for c in ('en', 'es', 'ja'):
            p = os.path.join(d, ('body' if m['kind'] == 'doc' else 'app') + f'.{c}.html')
            if os.path.exists(p):
                tb = open(p, encoding='utf-8').read()
                check(slug, text_of(tb))
                m['_tr'][c] = tb
        m['langs'] = ['ko'] + list(m['_tr'])
        chars = len(re.sub(r'\s', '', body_text))
        m['minutes'] = max(2, round(chars / 600))          # ~600 Korean characters a minute
        extra = open(os.path.join(d, 'datasets.json'), encoding='utf-8').read() if os.path.exists(os.path.join(d, 'datasets.json')) else ''
        m['sources'] = len(set(re.findall(r'href="(https?://[^"]+)"', body)) | set(re.findall(r'"(https?://[^"\s]+)"', extra)))
        out.append(m)
    out.sort(key=lambda m: (m['date'], m['slug']), reverse=True)
    return out


CSS = '''
:root{--bg:#0A0C10;--card:#12161E;--line:#1D2330;--line2:#2E3445;--ink:#EEF0F5;--ink2:#C3C9D6;--mute:#8D95A8;--or:#F26522;--mono:"IBM Plex Mono",ui-monospace,monospace}
*{box-sizing:border-box}[hidden]{display:none!important}html{scroll-padding-top:64px}
body{margin:0;background:var(--bg);color:var(--ink2);font:16px/1.75 "Noto Sans KR",system-ui,sans-serif}
a{color:var(--or)}
.top{position:sticky;top:0;z-index:5;background:#0A0C10ee;backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.top .in{max-width:980px;margin:0 auto;padding:12px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px}
.brand{font-family:var(--mono);font-size:13px;letter-spacing:.2em;color:var(--ink);text-decoration:none;font-weight:600;white-space:nowrap}
.brand i{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--or);margin-right:10px;vertical-align:1px}
.top a.back{margin-left:auto}.top a.devb{font-family:var(--mono);font-size:12px;color:var(--or);text-decoration:none;border:1px solid var(--line2);border-radius:8px;padding:6px 9px;white-space:nowrap;flex:none}.top a.devb:hover{border-color:var(--or)}@media(max-width:560px){.top a.devb{display:none}}
.top a.back{font-family:var(--mono);font-size:12.5px;color:var(--or);text-decoration:none;white-space:nowrap;min-width:0;overflow:hidden;text-overflow:ellipsis}
main{max-width:980px;margin:0 auto;padding:30px 20px 60px}
.eb{font-family:var(--mono);font-size:12.5px;letter-spacing:.18em;color:var(--or);text-transform:uppercase}
h1.t{color:var(--ink);font-size:clamp(28px,4.6vw,46px);line-height:1.2;font-weight:900;margin:.3em 0 .35em;letter-spacing:-.01em}
.meta{font-family:var(--mono);font-size:12.5px;color:var(--mute);display:flex;flex-wrap:wrap;gap:6px 16px}
.brief{margin:26px 0 30px;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px 24px}
.lt{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:14px}
.lt button{font:600 12.5px var(--mono);letter-spacing:.06em;color:var(--ink2);background:none;border:1px solid var(--line2);border-radius:999px;padding:6px 12px;cursor:pointer}
.lt button.on{background:var(--or);border-color:var(--or);color:#0A0C10}
.bp[hidden]{display:none}
.dek{color:var(--ink);font-size:clamp(19px,2.3vw,24px);font-weight:800;line-height:1.45;margin:0 0 16px}
.kg{display:grid;grid-template-columns:minmax(0,220px) minmax(0,1fr);gap:20px;align-items:start}
.kv b{display:block;font-size:clamp(34px,5vw,52px);font-weight:900;color:var(--or);line-height:1.05;letter-spacing:-.02em;word-break:keep-all}
.kv small,.lbl{display:block;font-family:var(--mono);font-size:11.5px;letter-spacing:.14em;color:var(--mute);margin:6px 0}
.pts{margin:0;padding-left:20px}.pts li{margin:4px 0}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:14px}.chips span{font-family:var(--mono);font-size:12px;border:1px solid var(--line2);border-radius:999px;padding:3px 10px;color:var(--ink2)}
.ck{margin:12px 0 0;padding:0;list-style:none}.ck li{font-size:14.5px;margin:3px 0}.ck time{font-family:var(--mono);color:var(--or);margin-right:8px}
.note{font-size:13px;color:var(--mute);border:1px dashed var(--line2);border-radius:10px;padding:10px 14px;margin:18px 0 0;line-height:1.6}
.doc h2{color:var(--ink);font-size:clamp(21px,2.6vw,27px);font-weight:900;margin:2em 0 .5em;padding-top:.6em;border-top:1px solid var(--line);line-height:1.35}
.doc h3{color:var(--ink);font-size:19px;font-weight:800;margin:1.5em 0 .4em}
.doc b{color:var(--ink)}.doc li p{margin:.2em 0}
.doc ul.check{list-style:none;padding-left:4px}.doc ul.check li:before{content:"☐ ";color:var(--or)}
.doc blockquote{margin:16px 0;border-left:3px solid var(--or);padding:4px 16px;color:var(--ink2)}
.doc hr{border:0;border-top:1px solid var(--line);margin:24px 0}
.tw{overflow-x:auto;margin:14px 0;border:1px solid var(--line);border-radius:12px}
table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.55}
th,td{text-align:left;vertical-align:top;padding:8px 11px;border-bottom:1px solid var(--line)}
th{background:var(--card);color:var(--ink);font-weight:700}th p,td p{margin:0}
figure.fig{margin:20px 0;background:#fcfcfb;border-radius:12px;padding:12px;overflow-x:auto}
figure.fig svg{width:100%;height:auto;min-width:560px;display:block;
 --cds-text-primary:#141413;--cds-text-secondary:#5E5D59;--cds-chart-axis:#9A988F;--cds-chart-muted:#C9C7BD;--cds-chart-reference:#7B7A73;--cds-chart-categorical-1:#D9480F;--cds-chart-reference-tint:#F0EEE6;--cds-chart-grid:#E6E4DC;--cds-chart-status-good:#2EA87A;--cds-chart-status-critical:#E5484D;--cds-chart-status-warning:#E3A008}
figure.fig figcaption{font-size:12.5px;color:#5E5D59;margin-top:6px}
.frame{width:100%;border:1px solid var(--line);border-radius:14px;background:#0A0C10;min-height:80vh;display:block}
.wide{max-width:1240px}body.w .top .in,body.w footer{max-width:1240px}
.rel{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;margin-top:12px}
.rel a{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;text-decoration:none;color:var(--ink2)}
.rel a:hover{border-color:var(--or)}.rel b{display:block;color:var(--ink);font-size:16px;line-height:1.4}.rel small{font-family:var(--mono);font-size:11.5px;color:var(--mute)}
footer{max-width:980px;margin:0 auto;padding:20px;border-top:1px solid var(--line);font-family:var(--mono);font-size:12.5px;color:var(--mute);display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
footer a{color:var(--mute);text-decoration:none}
footer .fr{display:flex;flex-direction:column;align-items:flex-end;gap:8px}.soc{display:flex;gap:6px;flex-wrap:wrap}footer a.soci{width:34px;height:34px;border:1px solid var(--line);border-radius:50%;display:grid;place-items:center;color:var(--mute)}footer a.soci:hover{color:var(--or,#F26522);border-color:var(--or,#F26522)}@media(max-width:640px){footer .fr{align-items:flex-start}}
@media (max-width:640px){.kg{grid-template-columns:1fr}.brief{padding:16px}main{padding:22px 16px 48px}}
'''

LANG_JS = '''<script>
(function(){var L=['en','ko','es','ja'],H=document.documentElement,fix=H.getAttribute('data-fix'),av=(H.getAttribute('data-langs')||'ko').split(','),home=H.getAttribute('data-home')||'',p=null;
try{p=JSON.parse(localStorage.getItem('sha-lang'))}catch(e){}
if(L.indexOf(p)<0){var n=(navigator.language||'en').toLowerCase().slice(0,2);p=L.indexOf(n)>=0?n:'en'}
if(!fix&&home&&p!=='ko'&&av.indexOf(p)>=0&&!/[?&]ko\b/.test(location.search)&&!/bot|crawl|spider|slurp|preview/i.test(navigator.userAgent)){location.replace(home+p+'/'+location.hash);return;}
if(fix)p=fix;
function go(c){if(!home||av.indexOf(c)<0||c===(fix||'ko'))return false;location.href=c==='ko'?home+'?ko':home+c+'/';return true;}
function set(c){document.querySelectorAll('[data-l]').forEach(function(e){e.hidden=e.getAttribute('data-l')!==c});
document.querySelectorAll('.lt button').forEach(function(b){b.classList.toggle('on',b.getAttribute('data-set')===c)});
document.querySelectorAll('a[data-lib]').forEach(function(a){a.href='/'+c+'/#library'});}
document.addEventListener('click',function(e){var b=e.target.closest('[data-set]');if(b){var c=b.getAttribute('data-set');try{localStorage.setItem('sha-lang',JSON.stringify(c))}catch(x){}if(!go(c))set(c);}});
set(p);})();
</script>'''
ESC_JS = r'''<script>
/* Esc (or the DEV button) opens the hub's developer view on the research library, like every hub page does. */
(function(){function go(){var b=document.querySelector('.top a.back:not([hidden])'),h=b?b.getAttribute('href'):'/#library';try{localStorage.setItem('sha-file','"library"')}catch(e){}location.href=h.replace(/#.*$/,'')+'#dev'}
document.addEventListener('keydown',function(e){if(e.key!=='Escape'||e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey)return;var t=e.target,lb=document.querySelector('.lb');
if((lb&&!lb.hidden)||(t&&/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))||(t&&t.isContentEditable))return;e.preventDefault();go()});
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('[data-dev]');if(a){e.preventDefault();go()}})})();
</script>'''
LANG_JS += ESC_JS

SHARE_CSS = '''
.rsres{margin:14px 0 4px;background:var(--card);border:1px solid var(--line2);border-left:4px solid var(--or);border-radius:12px;padding:12px 16px}.rsres[hidden]{display:none}
.rsres p{margin:0;font-size:15px;line-height:1.55;color:var(--ink2)}.rsres p+p{margin-top:8px}.rsres b{color:var(--ink)}.rsres small{display:block;font:600 11.5px var(--mono);letter-spacing:.08em;color:var(--or);margin-bottom:4px}
.rsres a{color:var(--mute);font-size:13px}
.shr{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:14px 0 4px}.shr span{font:600 12px var(--mono);letter-spacing:.08em;color:var(--mute);margin-right:2px}
.shr button,.shr a{font-size:13px;font-weight:600;line-height:1;font-family:inherit;color:var(--ink2);background:var(--card);border:1px solid var(--line2);border-radius:999px;padding:9px 14px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:6px}
.shr button:hover,.shr a:hover{color:#fff;border-color:var(--or)}.shr .pri{background:var(--or);border-color:var(--or);color:#fff}
.lb{position:fixed;inset:0;z-index:200;background:#06080c;display:flex;flex-direction:column}.lb[hidden]{display:none}
.lbh{display:flex;align-items:center;gap:8px;padding:10px 14px;flex:none}.lbh b{font:600 14px var(--mono);color:var(--ink2);margin-right:auto}
.lbh button{font-size:13px;font-weight:600;line-height:1;font-family:inherit;color:var(--ink);background:#161b25;border:1px solid var(--line2);border-radius:999px;padding:9px 13px;cursor:pointer}.lbh button:hover{border-color:var(--or)}.lbh .pri{background:var(--or);border-color:var(--or);color:#fff}
.lbt{flex:1;min-height:0;display:flex;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior:contain}.lbt::-webkit-scrollbar{display:none}
.lbt div{flex:0 0 100%;scroll-snap-align:center;scroll-snap-stop:always;display:grid;place-items:center;padding:4px 10px 14px;min-width:0}
.lbt img{max-width:100%;max-height:calc(100vh - 84px);max-height:calc(100dvh - 84px);width:auto;height:auto;object-fit:contain;border-radius:10px;margin:0}
.lbn{position:absolute;top:50%;transform:translateY(-50%);width:46px;height:46px;border-radius:50%;border:1px solid var(--line2);background:rgba(18,22,30,.85);color:#fff;font-size:22px;cursor:pointer}.lbn.p{left:14px}.lbn.n{right:14px}.lbn[disabled]{opacity:.25;cursor:default}
@media(max-width:700px){.lbn{display:none}.lbh{padding:8px 10px;gap:6px}.lbh button{padding:9px 11px}}
.tst{position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:300;background:#fff;color:#0A0C10;font-size:14px;font-weight:700;line-height:1;padding:12px 18px;border-radius:999px;box-shadow:0 6px 24px rgba(0,0,0,.4)}
'''

SHARE_JS = r'''<script>
(function(){var H=document.documentElement,lg=H.getAttribute('data-fix')||'ko',
T={ko:{lbl:'공유',sh:'공유하기',cp:'링크 복사',ok:'링크를 복사했습니다',sv:'저장',all:'전체 공유',one:'이 장 공유',x:'닫기',fail:'이 기기에서는 이미지 공유가 안 됩니다. 저장을 눌러 주세요'},
en:{lbl:'SHARE',sh:'Share',cp:'Copy link',ok:'Link copied',sv:'Save',all:'Share all',one:'Share card',x:'Close',fail:'Image sharing is not available on this device. Use Save'},
es:{lbl:'COMPARTIR',sh:'Compartir',cp:'Copiar enlace',ok:'Enlace copiado',sv:'Guardar',all:'Compartir todo',one:'Compartir tarjeta',x:'Cerrar',fail:'Este dispositivo no permite compartir imágenes. Usa Guardar'},
ja:{lbl:'共有',sh:'共有する',cp:'リンクをコピー',ok:'リンクをコピーしました',sv:'保存',all:'すべて共有',one:'この1枚を共有',x:'閉じる',fail:'この端末では画像を共有できません。保存をお使いください'}}[lg],
url=location.origin+location.pathname,h1=document.querySelector('h1'),title=(h1?h1.textContent.trim():document.title)+' · Stayhungry.ASI',enc=encodeURIComponent;
function toast(s){var t=document.createElement('div');t.className='tst';t.textContent=s;document.body.appendChild(t);setTimeout(function(){t.remove()},2200)}
function copy(){function ok(){toast(T.ok)}if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(url).then(ok,fb)}else fb();
function fb(){var a=document.createElement('textarea');a.value=url;a.style.cssText='position:fixed;opacity:0';document.body.appendChild(a);a.select();try{document.execCommand('copy');ok()}catch(e){}a.remove()}}
document.querySelectorAll('.shr').forEach(function(b){var h='<span>'+T.lbl+'</span>';
if(navigator.share)h+='<button type="button" class="pri" data-sh="native">'+T.sh+'</button>';
h+='<a href="https://twitter.com/intent/tweet?text='+enc(title)+'&url='+enc(url)+'" target="_blank" rel="noopener">X</a>'
+'<a href="https://t.me/share/url?url='+enc(url)+'&text='+enc(title)+'" target="_blank" rel="noopener">Telegram</a>'
+(lg==='ja'?'<a href="https://social-plugins.line.me/lineit/share?url='+enc(url)+'" target="_blank" rel="noopener">LINE</a>':'')
+'<button type="button" data-sh="copy">'+T.cp+'</button>';b.innerHTML=h});
document.addEventListener('click',function(e){var b=e.target.closest('[data-sh]');if(!b)return;
if(b.getAttribute('data-sh')==='copy')copy();else navigator.share({title:title,url:url}).catch(function(){})});
/* card viewer: image links that sit together become one swipeable set */
var links=[].slice.call(document.querySelectorAll('main a[href]')).filter(function(a){return /\.(webp|png|jpe?g)(\?|$)/i.test(a.getAttribute('href'))&&a.querySelector('img')});
if(!links.length)return;
var sets=[],lone=[];links.forEach(function(a){var p=a.parentNode,n=[].filter.call(p.children,function(c){return links.indexOf(c)>=0}).length;
if(n>1){var s=sets.filter(function(x){return x.p===p})[0];if(!s){s={p:p,a:[]};sets.push(s)}s.a.push(a);a._set=s.a}else{lone.push(a);a._set=lone}});
var lb=document.createElement('div');lb.className='lb';lb.hidden=true;lb.setAttribute('role','dialog');lb.setAttribute('aria-modal','true');
lb.innerHTML='<div class="lbh"><b></b><button type="button" class="pri" data-lb="one">'+T.one+'</button><button type="button" data-lb="all">'+T.all+'</button><button type="button" data-lb="save">'+T.sv+'</button><button type="button" data-lb="x" aria-label="'+T.x+'">✕</button></div><div class="lbt"></div><button type="button" class="lbn p" data-lb="p" aria-label="prev">‹</button><button type="button" class="lbn n" data-lb="n" aria-label="next">›</button>';
document.body.appendChild(lb);
var tr=lb.querySelector('.lbt'),cnt=lb.querySelector('b'),cur=[],i=0,pushed=false;
var canFiles=false;try{canFiles=!!(navigator.canShare&&navigator.canShare({files:[new File([''],'a.jpg',{type:'image/jpeg'})]}))}catch(e){}
lb.querySelector('[data-lb=one]').hidden=!canFiles;lb.querySelector('[data-lb=all]').hidden=!canFiles;
function upd(){i=Math.max(0,Math.min(cur.length-1,Math.round(tr.scrollLeft/Math.max(1,tr.clientWidth))));cnt.textContent=(i+1)+' / '+cur.length;
lb.querySelector('.p').disabled=i===0;lb.querySelector('.n').disabled=i===cur.length-1;lb.querySelector('[data-lb=all]').style.display=cur.length>1?'':'none'}
function go(k,smooth){tr.scrollTo({left:k*tr.clientWidth,behavior:smooth?'smooth':'auto'})}
function open(set,k){cur=set;tr.innerHTML=set.map(function(a){var m=a.querySelector('img');return '<div><img src="'+a.href+'" alt="'+(m.alt||'').replace(/"/g,'&quot;')+'" decoding="async"></div>'}).join('');
lb.hidden=false;document.body.style.overflow='hidden';go(k);i=k;upd();try{history.pushState({lb:1},'');pushed=true}catch(e){}}
function close(fromPop){if(lb.hidden)return;lb.hidden=true;document.body.style.overflow='';tr.innerHTML='';if(pushed&&!fromPop){pushed=false;history.back()}pushed=false}
function jpg(src){return new Promise(function(ok,no){var m=new Image();m.onload=function(){var c=document.createElement('canvas');c.width=m.naturalWidth;c.height=m.naturalHeight;c.getContext('2d').drawImage(m,0,0);c.toBlob(function(b){b?ok(b):no()},'image/jpeg',.93)};m.onerror=no;m.src=src})}
function name(k){var s=(location.pathname.match(/\/r\/([^\/]+)/)||[0,'stayhungryasi'])[1];return s+'-'+('0'+(k+1)).slice(-2)+'.jpg'}
function shareFiles(ks){Promise.all(ks.map(function(k){return jpg(cur[k].href).then(function(b){return new File([b],name(k),{type:'image/jpeg'})})})).then(function(fs){
if(navigator.canShare&&navigator.canShare({files:fs}))return navigator.share({files:fs,title:title,text:title+'\n'+url});toast(T.fail)}).catch(function(e){if(!e||e.name!=='AbortError')toast(T.fail)})}
function save(k){jpg(cur[k].href).then(function(b){var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name(k);document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},4000)})}
links.forEach(function(a){a.addEventListener('click',function(e){if(e.ctrlKey||e.metaKey||e.shiftKey||e.button)return;e.preventDefault();open(a._set,a._set.indexOf(a))})});
var raf;tr.addEventListener('scroll',function(){cancelAnimationFrame(raf);raf=requestAnimationFrame(upd)});
lb.addEventListener('click',function(e){var b=e.target.closest('[data-lb]');if(!b){if(e.target===tr||e.target.parentNode===tr)close();return}var k=b.getAttribute('data-lb');
if(k==='x')close();else if(k==='p')go(i-1,1);else if(k==='n')go(i+1,1);else if(k==='save')save(i);else if(k==='one')shareFiles([i]);else if(k==='all')shareFiles(cur.map(function(_,j){return j}))});
document.addEventListener('keydown',function(e){if(lb.hidden)return;if(e.key==='Escape')close();else if(e.key==='ArrowLeft')go(i-1,1);else if(e.key==='ArrowRight')go(i+1,1)});
window.addEventListener('popstate',function(){close(true)});window.addEventListener('resize',function(){if(!lb.hidden)go(i)});
})();
</script>'''


RESULT_JS = r'''<script>
/* D-066: research tied to key dates (meta.json "events") shows the one-line result as soon as the hub calendar (live/schedule.json) has it. */
(function(){var box=document.querySelector('.rsres');if(!box)return;var ids=(box.getAttribute('data-ev')||'').split(',').filter(Boolean);if(!ids.length)return;
var H=document.documentElement,fix=H.getAttribute('data-fix'),
T={ko:{h:'결과 나왔음',go:'일정 화면에서 보기 →'},en:{h:'RESULT IS IN',go:'See it on the key dates page →'},es:{h:'YA HAY RESULTADO',go:'Verlo en la página de fechas clave →'},ja:{h:'結果が出ました',go:'日程画面で見る →'}};
fetch('/live/schedule.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(S){
var today=new Date(Date.now()+9*3600e3).toISOString().slice(0,10),ev=(S.events||[]).filter(function(e){return ids.indexOf(e.id)>=0&&e.result&&e.date<=today});
if(!ev.length)return;var cur=fix||((document.querySelector('.lt button.on')||{}).getAttribute?document.querySelector('.lt button.on').getAttribute('data-set'):'ko');
(fix?[fix]:['en','ko','es','ja']).forEach(function(c){var d=document.createElement('div');d.setAttribute('data-l',c);d.hidden=c!==cur;
var sm=document.createElement('small');sm.textContent='📌 '+T[c].h;d.appendChild(sm);
ev.forEach(function(e){var tr=(e.i18n||{})[c]||{},p=document.createElement('p'),b=document.createElement('b');b.textContent=e.date.slice(5).replace('-','/')+' '+(c==='ko'?e.title:(tr.t||e.title))+' — ';p.appendChild(b);p.appendChild(document.createTextNode(c==='ko'?e.result:(tr.r||e.result)));d.appendChild(p)});
var a=document.createElement('a');a.href='/'+c+'/#schedule';a.textContent=T[c].go;var q=document.createElement('p');q.appendChild(a);d.appendChild(q);box.appendChild(d)});
box.hidden=false}).catch(function(){})})();
</script>'''


def result_box(m):
    ev = [e for e in m.get('events') or [] if isinstance(e, str)]
    return f'<div class="rsres" data-ev="{E(",".join(ev))}" hidden></div>' if ev else ''

SHR = '<div class="shr"></div>'

FRAME_JS = '''<script>
(function(){var f=document.getElementById('app');function fit(){try{var d=f.contentDocument;if(d&&d.body){f.style.height=Math.max(600,d.documentElement.scrollHeight)+'px'}}catch(e){}}
f.addEventListener('load',function(){fit();try{new ResizeObserver(fit).observe(f.contentDocument.body)}catch(e){setInterval(fit,1000)}});})();
</script>'''


def og_tags(m, base, c='ko'):
    """Link-preview image (og.jpg / og.<lang>.jpg, made by rxtools/og.py from the first card) when the report has one."""
    for f in ([f'og.{c}.jpg'] if c != 'ko' else []) + ['og.jpg']:
        if os.path.exists(os.path.join(m['_dir'], f)):
            u = f'{base}r/{m["slug"]}/{f}'
            return f'<meta property="og:image" content="{u}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:image" content="{u}">'
    return ''


def head(title, desc, url, lang='ko', extra='', hattr=''):
    if 'og:image' in extra:
        extra += '<meta name="twitter:card" content="summary_large_image">'
    return f'''<!doctype html>
<html lang="{lang}"{hattr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
{"" if "summary_large_image" in extra else '<meta name="twitter:card" content="summary">'}<meta name="twitter:site" content="@shaferwineX">
<meta name="theme-color" content="#0A0C10"><link rel="icon" href="{FAV}">
<link rel="alternate" type="application/rss+xml" title="Stayhungry.ASI research" href="/r/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=Noto+Sans+KR:wght@400;700;900&display=swap" rel="stylesheet">
<style>{CSS}{SHARE_CSS}</style>{extra}
</head>
<body>
'''


def topbar(cur='en'):
    return ('<header class="top"><div class="in"><a class="brand" href="/"><i></i>STAY HUNGRY.ASI</a>'
            + ''.join(f'<a class="back" data-l="{c}" data-lib href="/{c}/#library"{"" if c == cur else " hidden"}>{E(UI[c]["back"])}</a>' for c in LANGS)
            + '<a class="devb" href="/#dev" data-dev title="Esc">&lt;/&gt; DEV</a></div></header>')


SOC = [('YouTube', '@futurefieldtrip', 'https://www.youtube.com/@futurefieldtrip', '<path d="M8.5 5.5v13l10.5-6.5z" fill="currentColor"/>'),
       ('Instagram', '@stayhungryasi', 'https://www.instagram.com/stayhungryasi/', '<path d="M3.8 8.6h3.4l1.7-2.6h6.2l1.7 2.6h3.4v10.2H3.8z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><circle cx="12" cy="13.4" r="3.1" fill="none" stroke="currentColor" stroke-width="1.7"/>'),
       ('X', '@shaferwineX', 'https://x.com/shaferwineX', '<path d="M6.5 5.5l11 13M17.5 5.5l-11 13" stroke="currentColor" stroke-width="2.1" stroke-linecap="round"/>'),
       ('Threads', '@stayhungryasi', 'https://www.threads.com/@stayhungryasi', '<text x="12" y="17.2" text-anchor="middle" font-size="16.5" font-weight="700" fill="currentColor" font-family="Inter,system-ui,sans-serif">@</text>'),
       ('TikTok', '@shaferwinex', 'https://www.tiktok.com/@shaferwinex', '<path d="M10 17.2V5.2l8-1.6v11.6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><ellipse cx="7.6" cy="17.4" rx="2.6" ry="2" fill="currentColor"/><ellipse cx="15.6" cy="15.6" rx="2.6" ry="2" fill="currentColor"/>'),
       ('Telegram', '@stayhungryasi', 'https://t.me/stayhungryasi', '<path d="M3.6 11.4L20.2 4.6l-2.9 14.6-5.4-4.3-3 2.9v-4.9l8.3-6.3-10 5z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>')]
SOC_ROW = '<span class="soc">' + ''.join(
    f'<a class="soci" href="{u}" target="_blank" rel="noopener" title="{n} {h}" aria-label="{n} {h}"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">{p}</svg></a>'
    for n, h, u, p in SOC) + '</span>'
FOOT = ('<footer><span>Not investment advice. 투자 권유 아님.</span>'
        '<span class="fr">' + SOC_ROW + '<a href="https://stayhungryasi.com/" target="_blank" rel="noopener">stayhungryasi.com</a></span></footer>')


def brief(m, cur='en'):
    tabs = '<div class="lt" role="tablist">' + ''.join(
        f'<button data-set="{c}" class="{"on" if c == cur else ""}">{ {"en": "EN", "ko": "한국어", "es": "ES", "ja": "日本語"}[c] }</button>' for c in LANGS) + '</div>'
    panes = []
    for c in LANGS:
        u = UI[c]
        ck = ''
        if m.get('checkpoints'):
            ck = f'<p class="lbl">{E(u["checks"])}</p><ul class="ck">' + ''.join(
                f'<li><time datetime="{E(x["date"])}">{E(x["date"])}</time>{E(x["text"][c])}</li>' for x in m['checkpoints']) + '</ul>'
        tags = m.get('tags', {}).get(c, [])
        chips = ''.join(f'<span>{E(t)}</span>' for t in dict.fromkeys([x for x in (name_tr(t, c) for t in m.get('tickers', [])[:10]) if x] + tags))
        panes.append(f'''<div class="bp" data-l="{c}"{"" if c == cur else " hidden"}>
<p class="dek">{E(m["dek"][c])}</p>
<div class="kg"><div class="kv"><small>{E(u["key"])}</small><b>{E(m["key"]["value"])}</b><small style="letter-spacing:.04em;text-transform:none">{E(m["key"]["label"][c])}</small></div>
<div><p class="lbl">{E(u["brief"])}</p><ul class="pts">{"".join(f"<li>{E(p)}</li>" for p in m["points"][c])}</ul>{ck}</div></div>
<div class="chips">{chips}</div>{cards_html(m, c)}
<p class="note">{E(u["note"])}</p></div>''')
    return '<section class="brief">' + tabs + ''.join(panes) + '</section>'


def cards_html(m, c):
    """Optional per-language card strip in the brief (meta.json "cards": {lang: {"label", "files": [[thumb, full, alt], ...]}})."""
    cg = m.get('cards', {}).get(c)
    if not cg:
        return ''
    cells = ''.join(f'<a href="{E(full)}" target="_blank" rel="noopener"><img src="{E(th)}" alt="{E(alt)}" loading="lazy" width="1080" height="1350" style="width:100%;height:auto;border-radius:10px;display:block"></a>'
                    for th, full, alt in cg['files'])
    return (f'<p class="lbl" style="margin-top:28px">{E(cg["label"])}</p>'
            f'<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:10px 0 6px">{cells}</div>')


def meta_line(m, cur='en'):
    out = []
    for c in LANGS:
        u = UI[c]
        bits = [CAT[m['category']][c], u['date'].format(d=m['date']), u['asof'].format(d=asof_tr(m['asof'], c)), u['minutes'].format(n=m['minutes'])]
        if m['sources']:
            bits.append(u['sources'].format(n=m['sources']))
        out.append(f'<div class="meta" data-l="{c}"{"" if c == cur else " hidden"}>' + ''.join(f'<span>{E(b)}</span>' for b in bits) + '</div>')
    return ''.join(out)


def rlink(x, c):
    return f'/r/{x["slug"]}/' + (f'{c}/' if c != 'ko' and c in x['_tr'] else '')


def related(m, allm, cur='en'):
    others = [x for x in allm if x['slug'] != m['slug']]
    same = [x for x in others if x['category'] == m['category']]
    pick = (same + [x for x in others if x not in same])[:3]
    blocks = []
    for c in LANGS:
        blocks.append(f'<div data-l="{c}"{"" if c == cur else " hidden"}><p class="lbl" style="margin-top:40px">{E(UI[c]["related"])}</p><div class="rel">' + ''.join(
            f'<a href="{rlink(x, c)}"><small>{E(CAT[x["category"]][c])} · {E(x["date"])}</small><b>{E(x["title"][c])}</b></a>' for x in pick) + '</div></div>')
    return ''.join(blocks)


def alternates(m, base):
    home = f'{base}r/{m["slug"]}/'
    out = f'<link rel="alternate" hreflang="ko" href="{home}">'
    for c in m['_tr']:
        out += f'<link rel="alternate" hreflang="{HTML_LANG[c]}" href="{home}{c}/">'
    if 'en' in m['_tr']:
        out += f'<link rel="alternate" hreflang="x-default" href="{home}en/">'
    return out


def img_links(h):
    """A link wrapped around an image opens that same (localized) image, not the Korean original."""
    return re.sub(r'(<a\b[^>]*\bhref=")[^"]+\.(?:webp|jpe?g|png)("[^>]*>\s*<img\b[^>]*\bsrc="([^"]+)")', r'\1\3\2', h)


def rel_up(h, links=True):
    """Relative src/href in a translated body point one folder up (the files live next to the Korean page)."""
    if links:
        h = img_links(h)
    return re.sub(r'\b(src|href)="(?!https?:|//|/|#|mailto:|data:|javascript:)([^"]+)"', r'\1="../\2"', h)


def page_tr(m, allm, base, c):
    home = f'/r/{m["slug"]}/'
    url = f'{base}r/{m["slug"]}/{c}/'
    title = f'{m["title"][c]} · Stayhungry.ASI'
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": m['title'][c], "inLanguage": HTML_LANG[c],
          "datePublished": m['date'], "description": m['dek'][c], "url": url, "translationOfWork": {"@type": "Article", "url": f'{base}r/{m["slug"]}/', "inLanguage": "ko"},
          "author": {"@type": "Organization", "name": "Stayhungry.ASI", "url": base},
          "publisher": {"@type": "Organization", "name": "Stayhungry.ASI", "url": base}}
    extra = alternates(m, base) + og_tags(m, base, c) + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    hattr = f' data-fix="{c}" data-langs="{",".join(m["langs"])}" data-home="{home}"'
    eb = f'<p class="eb">{E(eyebrow(m, c))} · {E(CAT[m["category"]][c])} · {E(TR[c]["orig"])}</p>'
    trn = f'<p class="note" style="margin:0 0 26px">{E(TR[c]["note"])} <a href="{home}?ko" hreflang="ko">{E(TR[c]["link"])}</a></p>'
    if m['kind'] == 'doc':
        body = f'<article class="doc" id="full" lang="{HTML_LANG[c]}">{rel_up(m["_tr"][c])}</article>'
        wide = ''
    else:
        body = (f'<p id="full"><a href="../app.{c}.html" target="_blank" rel="noopener">{E(UI[c]["open"])}</a></p>'
                f'<iframe id="app" class="frame" src="../app.{c}.html" title="{E(m["title"][c])}" loading="lazy"></iframe>{FRAME_JS}')
        wide = ' class="wide"'
    return (head(title, m['dek'][c], url, HTML_LANG[c], extra, hattr).replace('<body>', '<body class="w">' if wide else '<body>') + topbar(c) + f'<main{wide}>' + eb
            + f'<h1 class="t">{E(m["title"][c])}</h1>'
            + f'<p class="meta" style="font-size:15px;color:var(--ink2);font-family:inherit" lang="ko">{E(m["title"]["ko"])}</p>'
            + meta_line(m, c) + result_box(m) + SHR + rel_up(brief(m, c), links=False) + trn + body + SHR + related(m, allm, c) + '</main>' + FOOT + LANG_JS + SHARE_JS + (RESULT_JS if result_box(m) else '') + '</body></html>\n')


def page(m, allm, base):
    url = f'{base}r/{m["slug"]}/'
    title = f'{m["title"]["ko"]} · {m["title"]["en"]} · Stayhungry.ASI'
    desc = f'{m["dek"]["en"]} {m["dek"]["ko"]}'
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": m['title']['en'], "alternativeHeadline": m['title']['ko'],
          "inLanguage": "ko", "datePublished": m['date'], "description": m['dek']['en'], "url": url,
          "author": {"@type": "Organization", "name": "Stayhungry.ASI", "url": base},
          "publisher": {"@type": "Organization", "name": "Stayhungry.ASI", "url": base}}
    extra = alternates(m, base) + og_tags(m, base) + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    hattr = f' data-langs="{",".join(m["langs"])}" data-home="/r/{m["slug"]}/"'
    eb = ''.join(f'<p class="eb" data-l="{c}"{"" if c == "en" else " hidden"}>{E(eyebrow(m, c))} · {E(CAT[m["category"]][c])} · {E(UI[c]["orig"])}</p>' for c in LANGS)
    if m['kind'] == 'doc':
        body = f'<article class="doc" id="full" lang="ko">{m["_body"]}</article>'
        wide = ''
    else:
        body = (f'<p id="full"><a href="app.html" target="_blank" rel="noopener">{E(UI["ko"]["open"])}</a></p>'
                f'<iframe id="app" class="frame" src="app.html" title="{E(m["title"]["ko"])}" loading="lazy"></iframe>{FRAME_JS}')
        wide = ' class="wide"'
    return (head(title, desc, url, 'ko', extra, hattr).replace('<body>', '<body class="w">' if wide else '<body>') + topbar() + f'<main{wide}>' + eb
            + f'<h1 class="t" lang="ko">{E(m["title"]["ko"])}</h1>'
            + ''.join(f'<p class="meta" data-l="{c}" style="font-size:15px;color:var(--ink2);font-family:inherit"{"" if c == "en" else " hidden"} lang="{HTML_LANG[c]}">{E(m["title"][c])}</p>' for c in LANGS if c != 'ko')
            + meta_line(m) + result_box(m) + SHR + brief(m) + body + SHR + related(m, allm) + '</main>' + FOOT + LANG_JS + SHARE_JS + (RESULT_JS if result_box(m) else '') + '</body></html>\n')


def index_page(allm, base):
    url = f'{base}r/'
    rows = ''.join(f'''<a href="{rlink(m, 'en')}"><small>{E(CAT[m["category"]]["en"])} · {E(m["date"])}</small><b>{E(m["title"]["en"])}</b><span lang="ko">{E(m["title"]["ko"])}</span><p>{E(m["dek"]["en"])}</p></a>''' for m in allm)
    css = '<style>.rel a span{display:block;font-size:14px;color:var(--ink2);margin-top:2px}.rel a p{margin:8px 0 0;font-size:14px;color:var(--mute);line-height:1.55}</style>'
    return (head('Research library · Stayhungry.ASI', f'{len(allm)} research reports on stayhungryasi.com: AI infrastructure, macro, sectors, crypto, great investors. Korean originals with briefs in 4 languages.', url, 'en', css)
            + topbar() + f'<main><p class="eb">RESEARCH LIBRARY · {len(allm)}</p><h1 class="t">Research, in full.</h1>'
            + '<p>Every report is hosted here in its Korean original with full translations in English, Spanish and Japanese where available, and a brief in all four languages. Interactive version: <a href="/en/#library">open the library</a> · RSS: <a href="/r/feed.xml">/r/feed.xml</a> · JSON: <a href="/data/research.json">/data/research.json</a></p>'
            + f'<div class="rel">{rows}</div></main>' + FOOT + ESC_JS + '</body></html>\n')


def rss(allm, base):
    def d(s):
        return datetime.datetime.strptime(s, '%Y-%m-%d').strftime('%a, %d %b %Y 00:00:00 +0900')
    items = ''.join(f'''<item><title>{E(m["title"]["en"])} · {E(m["title"]["ko"])}</title><link>{base.rstrip("/")}{rlink(m, "en")}</link><guid>{base}r/{m["slug"]}/</guid><pubDate>{d(m["date"])}</pubDate><description>{E(m["dek"]["en"] + " " + m["dek"]["ko"])}</description></item>''' for m in allm)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Stayhungry.ASI research</title><link>{base}r/</link><description>Research from https://stayhungryasi.com. Not investment advice.</description>{items}</channel></rss>
'''


def build(out, base='https://stayhungryasi.com/'):
    allm = load()
    os.makedirs(os.path.join(out, 'r'), exist_ok=True)
    os.makedirs(os.path.join(out, 'data'), exist_ok=True)
    urls = []
    for m in allm:
        d = os.path.join(out, 'r', m['slug'])
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(m['_dir']):
            if f != 'meta.json' and not re.fullmatch(r'body(\.\w\w)?\.html', f):
                shutil.copy(os.path.join(m['_dir'], f), os.path.join(d, f))
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page(m, allm, base))
        urls.append(f'{base}r/{m["slug"]}/')
        for c in m['_tr']:
            os.makedirs(os.path.join(d, c), exist_ok=True)
            open(os.path.join(d, c, 'index.html'), 'w', encoding='utf-8').write(page_tr(m, allm, base, c))
            urls.append(f'{base}r/{m["slug"]}/{c}/')
    open(os.path.join(out, 'r', 'index.html'), 'w', encoding='utf-8').write(index_page(allm, base))
    open(os.path.join(out, 'r', 'feed.xml'), 'w', encoding='utf-8').write(rss(allm, base))
    today = datetime.date.today().isoformat()
    pub = [{k: v for k, v in m.items() if not k.startswith('_')} | {'url': f'{base}r/{m["slug"]}/', 'urls': {c: f'{base.rstrip("/")}{rlink(m, c)}' for c in m['langs']}} for m in allm]
    upcoming = sorted([dict(c, slug=m['slug']) for m in allm for c in m.get('checkpoints', []) if c['date'] >= today], key=lambda c: c['date'])
    doc = {'name': 'Stayhungry.ASI research library', 'updated': today, 'count': len(pub), 'feed': f'{base}r/feed.xml',
           'rule': 'Pure research only: no affiliation, client or internal-review content, no buy/sell instructions. Korean originals (full translations in en/es/ja where listed in langs); briefs in 4 languages. Not investment advice.',
           'credit': 'stayhungryasi.com', 'categories': CAT, 'series': SERIES, 'reports': pub, 'upcoming_checkpoints': upcoming}
    open(os.path.join(out, 'data', 'research.json'), 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1) + '\n')
    urls.append(f'{base}r/')
    return urls


if __name__ == '__main__':
    out = sys.argv[1]
    base = (sys.argv[2].rstrip('/') + '/') if len(sys.argv) > 2 else 'https://stayhungryasi.com/'
    for u in build(out, base):
        print(u)
