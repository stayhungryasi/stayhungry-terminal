#!/usr/bin/env python3
"""English / Spanish / Japanese editions of the dashboard, made from the built Korean page.

  python3 translate6.py ../../../p/ai-models/index.html            # writes en/ es/ ja/ next to it, and adds the language bar to the Korean page
  python3 translate6.py ../../../p/ai-models/index.html --missing  # only list Korean text that has no translation yet (exit 1 if any)

How it works: seg6.py finds every piece of Korean text in the page (HTML text, attributes, JS strings; code-heavy JS templates
are cut into small pieces), tr6.json maps each piece to {en, es, ja}. Numbers, model names and code are never touched.
A piece with no translation stops the build and is listed: add it to tr6.json (same numbers, same ${...} expressions) and run again.
Monthly update: run build6.py first, then this; only the sentences that changed need new entries. stayhungryasi.com
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from seg6 import units, HG  # noqa: E402

LANGS = ['en', 'es', 'ja']
HTML_LANG = {'ko': 'ko', 'en': 'en', 'es': 'es', 'ja': 'ja'}
NAME = {'ko': '한국어', 'en': 'English', 'es': 'Español', 'ja': '日本語'}
URL = 'https://stayhungryasi.com/p/ai-models/'
WHOLE = ('기준 설정인 ', '1위는 ', ': 가장 낮은 단계에서')       # sentence templates translated as a whole (word order)
PIECE = re.compile(r'(?:[^<>`"{}$]|\$(?!\{))*[가-힣](?:[^<>`"{}$]|\$(?!\{))*')
MARK = '<!--langbar-->'


def pieces(s):
    """[(start, end, key)]: every span to replace, key = stripped Korean text."""
    out = []
    for a, b, k, t in units(s):
        if k == 'j`' and not any(h in t for h in WHOLE):
            for m in PIECE.finditer(t):
                out.append((a + m.start(), a + m.end()))
        else:
            out.append((a, b))
    res = []
    for a, b in out:
        t = s[a:b]
        l, r = len(t) - len(t.lstrip()), len(t) - len(t.rstrip())
        res.append((a + l, b - r, t.strip()))
    return res


LEVELS = {'낮음': ('Low', 'bajo', '低'), '중간': ('Medium', 'medio', '中'), '높음': ('High', 'alto', '高'), '엑스트라': ('Extra', 'extra alto', 'エクストラ'), '최대': ('Max', 'máximo', '最大')}
NUM = re.compile(r'\d+(?:\.\d+)*')
_LV = '|'.join(LEVELS)
# Sentences build6.py writes from a formula: (pattern, en, es, ja). {n} = group n, a level name in a group is translated.
RULES = [(re.compile(p), t) for p, *t in [
    (r'최고점\((.+?) (' + _LV + r'), ([\d.]+)\)의 (\d+)%를 과제당 (\$[\d.]+)로\.', '{4}% of the best score ({1} {2}, {3}) at {5} per task.', '{4}% de la mejor puntuación ({1} {2}, {3}) a {5} por tarea.', '最高点（{1} {2}、{3}）の{4}%をタスク当たり{5}で。'),
    (r'최고점의 (\d+)%를 과제당 ([\d.]+)분에\.', '{1}% of the best score in {2} minutes per task.', '{1}% de la mejor puntuación en {2} minutos por tarea.', '最高点の{1}%をタスク当たり{2}分で。'),
    (r'업무 점수 1위\(([\d.]+)\)\. 과제당 (\$[\d.]+), ([\d.]+)분\.', 'No. 1 work score ({1}). {2} and {3} minutes per task.', 'N.º 1 en puntuación por área ({1}). {2} y {3} minutos por tarea.', '業務スコア1位（{1}）。タスク当たり{2}、{3}分。'),
    (r'업무 점수 1위\(([\d.]+)\)\. 과제당 (\$[\d.]+), 미측정\.', 'No. 1 work score ({1}). {2} per task, time not measured yet.', 'N.º 1 en puntuación por área ({1}). {2} por tarea, tiempo aún sin medir.', '業務スコア1位（{1}）。タスク当たり{2}、時間は未測定。'),
    (r'왼쪽이 같거나 높음\((\d)개 우위·(\d)개 동급\), 비용 ([\d.]+)배 → 대체 가능', 'Left is equal or higher (ahead in {1}, on par in {2}), cost ×{3} → can replace', 'La izquierda iguala o supera (gana en {1}, empata en {2}), costo ×{3} → puede sustituir', '左が同等以上（{1}つで優位・{2}つで同等）、コスト{3}倍 → 置き換え可能'),
    (r'왼쪽이 같거나 높음\((\d)개 우위·(\d)개 동급\), 비용 ([\d.]+)배 → 비싸지만 더 좋음', 'Left is equal or higher (ahead in {1}, on par in {2}), cost ×{3} → pricier but better', 'La izquierda iguala o supera (gana en {1}, empata en {2}), costo ×{3} → más cara, pero mejor', '左が同等以上（{1}つで優位・{2}つで同等）、コスト{3}倍 → 高いがより良い'),
    (r'오른쪽이 같거나 높음\((\d)개 우위·(\d)개 동급\), 비용 비 ([\d.]+) → 왼쪽이 싸면 절약용', 'Right is equal or higher (ahead in {1}, on par in {2}), cost ratio {3} → left is the saver', 'La derecha iguala o supera (gana en {1}, empata en {2}), razón de costo {3} → la izquierda sirve para ahorrar', '右が同等以上（{1}つで優位・{2}つで同等）、コスト比{3} → 左は節約用'),
    (r'오른쪽이 같거나 높음\((\d)개 우위·(\d)개 동급\), 비용 비 ([\d.]+) → 오른쪽 유지', 'Right is equal or higher (ahead in {1}, on par in {2}), cost ratio {3} → keep right', 'La derecha iguala o supera (gana en {1}, empata en {2}), razón de costo {3} → quédate con la derecha', '右が同等以上（{1}つで優位・{2}つで同等）、コスト比{3} → 右を維持'),
    (r'(\d)개 우위·(\d)개 동급·(\d)개 열위, 비용 ([\d.]+)배 → 업무별로 갈림', 'Ahead in {1}, on par in {2}, behind in {3}, cost ×{4} → depends on the work area', 'Gana en {1}, empata en {2}, pierde en {3}, costo ×{4} → depende del área', '{1}つで優位・{2}つで同等・{3}つで劣位、コスト{4}倍 → 業務によって分かれる'),
    (r'(.+) 모델 페이지', '{1} model page', 'Página del modelo {1}', '{1} モデルページ'),
    (r'실측 #([\d–·#]+)', 'Tests #{1}', 'Pruebas #{1}', '実測 #{1}'),
]]


def by_rule(k, TR):
    """Translation of a formula sentence, also when a hand-written sentence follows it. None = no rule fits."""
    for pat, tpl in RULES:
        m = pat.match(k)
        if not m or re.search(r'[가-힣]', ''.join(g for g in m.groups() if g not in LEVELS)):
            continue
        rest = k[m.end():].strip()
        tail = resolve(rest, TR) if rest else {c: '' for c in LANGS}
        if tail is None:
            continue
        out = {}
        for i, c in enumerate(LANGS):
            t = re.sub(r'\{(\d)\}', lambda g: LEVELS[m.group(int(g.group(1)))][i] if m.group(int(g.group(1))) in LEVELS else m.group(int(g.group(1))), tpl[i])
            out[c] = t + ('' if not rest else tail[c] if c == 'ja' else ' ' + tail[c])
        return out
    return None


def by_numbers(k, TR):
    """A known sentence where only the numbers changed. Used only when every number can be swapped without doubt."""
    new = NUM.findall(k)
    if not new:
        return None
    for old_k, tr in SKELETON(TR).get(NUM.sub('#', k), []):
        old, swap = NUM.findall(old_k), {}
        if any(swap.setdefault(a, b) != b for a, b in zip(old, new)):
            continue      # the same old number would need two different new ones
        if all(tr.get(c) and set(NUM.findall(tr[c])) == set(old) for c in LANGS):
            return {c: NUM.sub(lambda m: swap[m.group(0)], tr[c]) for c in LANGS}
    return None


_sk = {}
def SKELETON(TR):
    if not _sk:
        for k, v in TR.items():
            _sk.setdefault(NUM.sub('#', k), []).append((k, v))
    return _sk


def resolve(k, TR):
    if k in TR and all(TR[k].get(c) for c in LANGS):
        return TR[k]
    return by_rule(k, TR) or by_numbers(k, TR)


def strip_bar(s):
    return re.sub(re.escape(MARK) + r'.*?' + re.escape(MARK), '', s, flags=re.S)


def bar(cur):
    links = ''.join(f'<a href="{URL}{"" if c == "ko" else c + "/"}{"?ko" if c == "ko" else ""}" data-lg="{c}" hreflang="{HTML_LANG[c]}"{" class=on" if c == cur else ""}>{NAME[c]}</a>' for c in ['en', 'ko', 'es', 'ja'])
    css = ('<style>.lgbar{display:flex;gap:6px;justify-content:flex-end;margin:0 0 10px;flex-wrap:wrap}.lgbar a{font-size:12.5px;line-height:1;padding:7px 11px;border-radius:999px;'
           'border:1px solid var(--line,#2a2f3a);color:var(--ink-2,#c3c9d6);text-decoration:none}.lgbar a.on{background:var(--ink,#fff);color:var(--bg,#0A0B0F);border-color:var(--ink,#fff);font-weight:600}'
           + ('body,button,input,select,textarea{font-family:"IBM Plex Sans KR","Noto Sans JP",system-ui,sans-serif}' if cur == 'ja' else '') + '</style>')
    js = ('<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest(".lgbar a");if(a){try{localStorage.setItem("sha-lang",JSON.stringify(a.getAttribute("data-lg")))}catch(x){}}});</script>')
    return f'{MARK}{css}<nav class="lgbar" aria-label="Language">{links}</nav>{js}{MARK}'


def head_bits(cur):
    alt = ''.join(f'<link rel="alternate" hreflang="{HTML_LANG[c]}" href="{URL}{"" if c == "ko" else c + "/"}">' for c in ['ko'] + LANGS)
    alt += f'<link rel="alternate" hreflang="x-default" href="{URL}en/">'
    redir = ''
    if cur == 'ko':   # same rule as the research pages: a reader whose language is en/es/ja goes to that edition, ?ko pins Korean
        redir = ('<script>(function(){var L=["en","es","ja"],p=null;try{p=JSON.parse(localStorage.getItem("sha-lang"))}catch(e){}'
                 'if(["en","ko","es","ja"].indexOf(p)<0){var n=(navigator.language||"en").toLowerCase().slice(0,2);p=["ko","es","ja"].indexOf(n)>=0?n:"en"}'
                 'if(L.indexOf(p)>=0&&!/[?&]ko\\b/.test(location.search)&&!/bot|crawl|spider|slurp|preview/i.test(navigator.userAgent))location.replace("' + URL.replace('https://stayhungryasi.com', '') + '"+p+"/"+location.hash)})();</script>')
    font = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&display=swap">' if cur == 'ja' else ''
    return f'{MARK}{alt}{redir}{font}{MARK}'


def dress(s, cur):
    s = strip_bar(s)
    s = s.replace('</head>', head_bits(cur) + '</head>', 1)
    s = s.replace('<header class="brandbar">', bar(cur) + '<header class="brandbar">', 1)
    return s


def main():
    src = sys.argv[1]
    only_missing = '--missing' in sys.argv
    ko = strip_bar(open(src, encoding='utf-8').read())
    TR = json.load(open(os.path.join(HERE, 'tr6.json'), encoding='utf-8'))
    P = pieces(ko)
    done = {k: resolve(k, TR) for k in {k for a, b, k in P}}
    miss = sorted(k for k, v in done.items() if v is None)
    if miss:
        print(f'{len(miss)} Korean text piece(s) have no translation in tr6.json:')
        for k in miss:
            print('  ', json.dumps(k, ensure_ascii=False))
        sys.exit(1)
    if only_missing:
        print('all', len({k for a, b, k in P}), 'pieces translated'); return
    for c in LANGS:
        out, pos = [], 0
        for a, b, k in P:
            out.append(ko[pos:a]); out.append(done[k][c]); pos = b
        out.append(ko[pos:])
        t = ''.join(out)
        t = t.replace('<html lang="ko">', f'<html lang="{HTML_LANG[c]}">', 1)
        t = t.replace(f'<link rel="canonical" href="{URL}">', f'<link rel="canonical" href="{URL}{c}/">').replace(f'<meta property="og:url" content="{URL}">', f'<meta property="og:url" content="{URL}{c}/">')
        t = dress(t, c)
        left = [m.group(0) for m in re.finditer(r'[^\n]{0,30}[가-힣]+[^\n]{0,30}', strip_bar(t))]
        if left:
            print(c, 'Korean left:', left[:5]); sys.exit(1)
        d = os.path.join(os.path.dirname(os.path.abspath(src)), c)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(t)
        print('wrote', os.path.relpath(os.path.join(d, 'index.html')))
    open(src, 'w', encoding='utf-8').write(dress(ko, 'ko'))
    print('language bar added to', os.path.relpath(src))


if __name__ == '__main__':
    main()
