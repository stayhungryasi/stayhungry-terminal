#!/usr/bin/env python3
"""Card news for musk-ai-compute-curves-2026-12: 10 cards x 4 languages, drawn natively per language.
  python3 -B _source/rxtools/specs/musk-ai-compute-curves-2026-12/cards.py
Writes card-NN.webp (ko) and card-NN.<lang>.webp into _source/research/musk-ai-compute-curves-2026-12/."""
import html, io, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'research', 'musk-ai-compute-curves-2026-12')
LANGS = ['ko', 'en', 'es', 'ja']
FONT = {'ko': '"Noto Sans CJK KR"', 'ja': '"Noto Sans CJK JP"', 'en': '"Noto Sans CJK KR"', 'es': '"Noto Sans CJK KR"'}
DATE = '2026.12.09'
N = 10

CSS = '''*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1350px;background:#101a27;color:#EEF4FB;font-family:%(f)s,system-ui,sans-serif}
.cd{width:1080px;height:1350px;padding:76px 84px 60px;display:flex;flex-direction:column;overflow:hidden}
.top{display:flex;justify-content:space-between;font:700 24px "JetBrains Mono",monospace;letter-spacing:.08em;color:#8FA0BD}
.top b{color:#F26422}
.bar{width:96px;height:6px;background:#F26422;margin-top:34px}
.tag{margin-top:30px;display:flex;align-items:center;gap:16px;font-size:28px;font-weight:700;color:#F2A27A}
.tag i{font-style:normal;background:#2a2340;color:#F2A27A;border-radius:8px;padding:6px 16px;font-size:26px}
.eb{margin-top:calc(150px*var(--s)*var(--s)*var(--s));font-size:30px;font-weight:800;color:#F26422;letter-spacing:.02em}
h1{margin-top:20px;font-size:calc(%(h1)spx*var(--s));line-height:1.16;font-weight:900;letter-spacing:-.02em;word-break:keep-all}
h1 em,h2 em{font-style:normal;color:#F26422}
h2{margin-top:18px;font-size:calc(%(h2)spx*var(--s));line-height:1.2;font-weight:900;letter-spacing:-.015em;word-break:keep-all}
.sub{margin-top:30px;font-size:calc(33px*var(--s));line-height:1.55;color:#D3DDEB;font-weight:500;word-break:keep-all}
.big{margin-top:30px;display:flex;align-items:baseline;gap:18px}
.big b{font-size:calc(%(big)spx*var(--s));line-height:1;font-weight:900;color:#F26422;letter-spacing:-.04em;white-space:nowrap}
.big span{font-size:46px;font-weight:800;color:#D3DDEB}
.cap{margin-top:14px;font-size:calc(30px*var(--s));line-height:1.5;color:#D3DDEB;font-weight:600;word-break:keep-all}
.bx{margin-top:22px;background:#15213b;border:1px solid #24345a;border-radius:20px;padding:26px 32px;font-size:calc(%(bx)spx*var(--s));line-height:1.55;color:#D3DDEB;word-break:keep-all}
.bx b{color:#fff;font-weight:800}
.bx small{display:block;font-size:24px;color:#8FA0BD;font-weight:700;margin-bottom:6px}
.bx .n{display:inline-block;color:#F26422;font-weight:900;margin-right:12px}
.two{display:flex;gap:22px;margin-top:40px}.two .bx{flex:1;margin-top:0}
.two .bx h3{font-size:calc(34px*var(--s));font-weight:900;color:#fff;margin:4px 0 10px;line-height:1.3;word-break:keep-all}
.bars{margin-top:34px}
.br{display:flex;align-items:center;gap:18px;margin-bottom:calc(%(bg)spx*var(--s));font-size:calc(28px*var(--s))}
.br .nm{width:%(nw)spx;color:#D3DDEB;font-weight:700;white-space:nowrap;overflow:hidden}
.br .tr{flex:1;height:30px;background:#15213b;border-radius:6px;overflow:hidden}
.br .tr div{height:100%%;background:#3E5C8A;border-radius:6px}
.br.hi .tr div{background:#F26422}.br.hi .nm,.br.hi .v{color:#fff}
.br .v{width:150px;text-align:right;font:800 28px "JetBrains Mono",monospace;color:#D3DDEB;white-space:nowrap}
table{margin-top:30px;width:100%%;border-collapse:collapse;font-size:calc(30px*var(--s))}
th{text-align:left;color:#8FA0BD;font-size:24px;font-weight:700;padding:0 10px 14px;border-bottom:2px solid #24345a}
td{padding:22px 10px;border-bottom:1px solid #1c2a45;color:#D3DDEB;font-weight:600;white-space:nowrap}
td b{color:#F26422;font-weight:900}
.sp{flex:1}
.ft{display:flex;justify-content:space-between;border-top:1px solid #24345a;padding-top:22px;margin-top:24px;font:700 24px "JetBrains Mono",monospace;color:#8FA0BD;letter-spacing:.02em}
.ft b{color:#EEF4FB}
html[lang=ja] *{word-break:normal!important;line-break:strict}
'''

E = html.escape


def bars(rows, nw=230, mx=None):
    mx = mx or max(r[1] for r in rows)
    out = []
    for nm, v, lab, hi in rows:
        out.append(f'<div class="br{" hi" if hi else ""}"><span class="nm">{nm}</span><span class="tr"><div style="width:{max(2, 100 * v / mx):.1f}%"></div></span><span class="v">{lab}</span></div>')
    return '<div class="bars">' + ''.join(out) + '</div>'


# ---------------------------------------------------------------- text
T = {
 'ko': dict(
  sec=['COVER', 'CLAIM', 'SOURCE', 'SPACEX', 'VERDICT', 'UNIT MATH', 'BIG TECH', 'DISRUPTION', 'RED TEAM', 'SCENARIOS'],
  c1=('ELON MUSK × AI COMPUTE · 전수 검증', '곡선은 더<br>가팔라질까', '머스크와 2029년<br>컴퓨트 차트',
      '머스크가 "기울기가 훨씬 더 가팔라진다"고 답한 차트를 회사 공시·실적콜·Epoch AI 자료로 하나씩 대조했습니다.',
      ('원 발언', 'X 답글', '12월 8일 · 조회 6.1만'), ('교차 검증', '실적콜 · S-1 · Epoch AI', 'SpaceX 3분기 실적콜, JP모건, SemiAnalysis')),
  c2=('원문', '차트가 말하는 2029년', '누가 AI 컴퓨트를', '지배할 것인가',
      ['SpaceX', '구글', '마이크로소프트', '아마존', '메타', '오라클', '코어위브', '바이트댄스', '알리바바', '텐센트'],
      '"The slope of these curves will be much steeper"<br>일론 머스크, 12월 8일'),
  c3=('출처', '판정 · 미확인', '연구기관 자료가 아니라', '익명 계정의 편집 이미지', [
      '<b>Edit by @SmokeAwayyy.</b> 원본(APOSTRUCTURA)은 검색으로 찾지 못했습니다.',
      'X가 게시물에 <b>\'AI로 제작됨\'</b> 라벨을 붙였습니다.',
      '<b>2028~2029년 출처 칸이 비어 있습니다.</b> 끝점은 제작자의 외삽입니다.',
      '<b>GW 정의가 없습니다.</b> IT 전력, 시설 전력, 명판 용량이 섞일 수 있습니다.']),
  c4=('SpaceX', '회사 발표', '지금까지는 약속한', '속도를 지켰다', '13', 'GW',
      '2027년 말 머스크 가이던스: "13 GW 미만이면 놀랄 것"',
      [('6월 30일', 1.4, '1.4'), ('9월 30일', 1.7, '1.7'), ('10월 말', 2.2, '2.2'), ('2026년 말 목표', 2.75, '2.5~3'), ('2027년 말 목표', 13, '13+')]),
  c5=('판정 · 근사', '차트 판독 vs 가이던스', '차트의 SpaceX 선은', '머스크 가이던스 그 자체',
      ('시점', '차트(판독)', '가이던스'), [('2026년 말', '약 4.7', '2.5~3'), ('2027년 말', '약 14', '13 이상'), ('2028년 말 (\'2029\' 눈금)', '22.5', '약 23')],
      '그래서 "훨씬 더 가파르다"는 <b>가이던스 이상</b>을 말합니다. 2027년 20 GW 추가(머스크: "어렵지만 불가능하진 않다")와 차트에 없는 <b>궤도 컴퓨트</b>입니다.'),
  c6=('단가 산수', '작성자 계산', '회수 1년 미만,', '산수는 맞는다', '$50', '/W · 연',
      '구글이 GPU당 시간당 약 $11.46 지불 → 연 와트당 약 $50',
      ['구축비 <b>$30~35/W</b>(단일 출처)라면 회수 기간은 <b>1년 미만</b>입니다.',
       '2027년 10 GW에는 <b>$3,000억~3,500억</b>이 필요합니다. 현재 투자 속도는 연 환산 <b>$1,400억~1,600억</b>입니다.']),
  c7=('빅테크', '작성자 추산', '다른 곡선도', '더 가파를 수 있다', '$1.27조', '',
      'JP모건 추정, 빅테크 5사 2027년 설비투자(+58%)',
      ['두 해 투자의 70%를 AI 시설에 쓰면 2027~2028년에만 <b>약 38~47 GW</b> 추가. 차트의 5사 합계는 <b>67.2 GW</b>입니다.',
       '<b>구글 20 GW</b>가 가장 보수적으로 보입니다. JP모건의 2027년 설비투자 추정은 $3,530억입니다.']),
  c8=('파괴적 해석', '작성자 해석', '기울기를 바꾸는', '세 가지 힘', [
      ('효율', '같은 1 GW에서 나오는 연산량이 칩 세대마다 커집니다. GW가 그대로여도 연산량 곡선은 더 가파릅니다.'),
      ('번식', '회수 1년 미만이면 번 돈으로 이듬해 또 짓습니다. 상한은 수요가 아니라 터빈·변압기·HBM입니다.'),
      ('임대', '차트 2위 구글이 1위 SpaceX의 고객입니다. 진짜 질문은 "누가 임대 가격을 정하나"입니다.')]),
  c9=('레드팀', '반대 근거', '기울기가 꺾일', '네 지점', [
      '<b>90일 해지 조항.</b> 구글·앤트로픽 임대 계약 모두에 있습니다(S-1).',
      '<b>임대가 하락 신호.</b> 5,000칩 미만 블록 가격이 약해지는 중입니다.',
      '<b>자금 공백.</b> 2027년 목표까지 연 $1,500억~2,000억이 모자랍니다.',
      '<b>전력.</b> 사우스헤이븐 임시 터빈은 2027년 7월까지 철거해야 합니다.']),
  c10=('시나리오', '확률은 작성자 판단', 'SpaceX 2029년 말,', '세 갈래 길',
       ('시나리오', '지상 용량', '확률'), [('감속(차트 이하)', '15~22 GW', '40%'), ('가이던스 경로', '23~33 GW', '45%'), ('머스크 상단', '40 GW+ · 궤도', '15%')],
       '<small>확인할 지표</small>2026년 말 2.5~3 GW 달성 · GB300 임대료 · 90일 계약 갱신 · 2027년 설비투자 조달'),
 ),
 'en': dict(
  sec=['COVER', 'CLAIM', 'SOURCE', 'SPACEX', 'VERDICT', 'UNIT MATH', 'BIG TECH', 'DISRUPTION', 'RED TEAM', 'SCENARIOS'],
  c1=('ELON MUSK × AI COMPUTE · FACT CHECK', 'Will the curves<br>get steeper?', 'Musk and the<br>2029 compute chart',
      'Musk replied that "the slope of these curves will be much steeper." We checked the chart line by line against filings, earnings calls and Epoch AI data.',
      ('Original remark', 'Reply on X', 'Dec 8 · 61K views'), ('Cross-checked with', 'Calls · S-1 · Epoch AI', 'SpaceX Q3 call, JPMorgan, SemiAnalysis')),
  c2=('Claim', 'What the chart says for 2029', 'Who will own', 'the AI compute?',
      ['SpaceX', 'Google', 'Microsoft', 'Amazon', 'Meta', 'Oracle', 'CoreWeave', 'ByteDance', 'Alibaba', 'Tencent'],
      '"The slope of these curves will be much steeper"<br>Elon Musk, Dec 8'),
  c3=('Source', 'Verdict · unverified', 'Not research data:', 'an edited image from an anonymous account', [
      '<b>Edit by @SmokeAwayyy.</b> We could not find the original (APOSTRUCTURA).',
      'X labeled the post <b>"Made with AI."</b>',
      '<b>The source line is blank for 2028-2029.</b> The end points are the maker\'s extrapolation.',
      '<b>GW is not defined.</b> IT power, facility power and nameplate capacity may be mixed.']),
  c4=('SpaceX', 'Company figures', 'So far it has kept', 'the promised pace', '13', 'GW',
      'Musk\'s end-2027 guidance: "I would be surprised if we brought on less than 13 GW"',
      [('Jun 30', 1.4, '1.4'), ('Sep 30', 1.7, '1.7'), ('End of Oct', 2.2, '2.2'), ('End-2026 target', 2.75, '2.5-3'), ('End-2027 target', 13, '13+')]),
  c5=('Verdict · close', 'Chart reading vs guidance', 'The chart\'s SpaceX line', 'is Musk\'s own guidance',
      ('Point', 'Chart (read)', 'Guidance'), [('End-2026', 'about 4.7', '2.5-3'), ('End-2027', 'about 14', '13 or more'), ('End-2028 ("2029" tick)', '22.5', 'about 23')],
      'So "much steeper" means <b>beyond guidance</b>: 20 GW added in 2027 (Musk: "difficult but not impossible") plus <b>orbital compute</b>, which the chart leaves out.'),
  c6=('Unit math', 'Author\'s calculation', 'Payback under a year:', 'the math works', '$50', '/W · yr',
      'Google pays about $11.46 per GPU-hour → about $50 per watt a year',
      ['With a build cost of <b>$30-35/W</b> (single source), payback is <b>under a year</b>.',
       '10 GW in 2027 needs <b>$300-350 billion</b>. The current pace is <b>$140-160 billion</b> a year, annualized.']),
  c7=('Big Tech', 'Author\'s estimate', 'The other curves', 'may be steeper too', '$1.27T', '',
      'JPMorgan estimate: 2027 capex of the five Big Tech companies (+58%)',
      ['If 70% of two years of capex goes to AI sites, 2027-2028 alone add <b>about 38-47 GW</b>. The chart\'s five-company total is <b>67.2 GW</b>.',
       '<b>Google\'s 20 GW</b> looks the most conservative. JPMorgan estimates its 2027 capex at $353 billion.']),
  c8=('Disruption', 'Author\'s reading', 'Three forces that', 'change the slope', [
      ('Efficiency', 'Each chip generation gets more compute out of the same 1 GW. Even at flat GW, the compute curve is steeper.'),
      ('Compounding', 'With payback under a year, this year\'s earnings build next year\'s capacity. The limit becomes turbines, transformers and HBM, not demand.'),
      ('Renting', 'Google, No. 2 on the chart, is a customer of No. 1, SpaceX. The real question is who sets the rental price.')]),
  c9=('Red team', 'The case against', 'Four places where', 'the slope could bend', [
      '<b>90-day termination clauses</b> in both the Google and Anthropic leases (S-1).',
      '<b>Signs of softer rents</b> for blocks under 5,000 chips.',
      '<b>Funding gap</b> of $150-200 billion a year to reach the 2027 goal.',
      '<b>Power.</b> Temporary turbines in Southaven must go by July 2027.']),
  c10=('Scenarios', 'Probabilities are the author\'s judgment', 'SpaceX at end-2029:', 'three paths',
       ('Scenario', 'Ground capacity', 'Odds'), [('Slowdown (below chart)', '15-22 GW', '40%'), ('Guidance path', '23-33 GW', '45%'), ('Musk upside', '40 GW+ · orbit', '15%')],
       '<small>Signals to watch</small>2.5-3 GW by end-2026 · GB300 rental price · renewal of 90-day leases · 2027 capex funding'),
 ),
 'es': dict(
  sec=['PORTADA', 'AFIRMACIÓN', 'FUENTE', 'SPACEX', 'VEREDICTO', 'CÁLCULO', 'BIG TECH', 'DISRUPCIÓN', 'EQUIPO ROJO', 'ESCENARIOS'],
  c1=('ELON MUSK × CÓMPUTO DE IA · VERIFICACIÓN', '¿Se harán más<br>empinadas las curvas?', 'Musk y la gráfica<br>de cómputo 2029',
      'Musk respondió que "la pendiente de estas curvas será mucho más pronunciada". Contrastamos la gráfica punto por punto con reportes, llamadas de resultados y datos de Epoch AI.',
      ('Comentario original', 'Respuesta en X', '8 de dic. · 61 mil vistas'), ('Contrastado con', 'Llamadas · S-1 · Epoch AI', 'Llamada del 3T de SpaceX, JPMorgan, SemiAnalysis')),
  c2=('Afirmación', 'Lo que dice la gráfica para 2029', '¿Quién será dueño', 'del cómputo de IA?',
      ['SpaceX', 'Google', 'Microsoft', 'Amazon', 'Meta', 'Oracle', 'CoreWeave', 'ByteDance', 'Alibaba', 'Tencent'],
      '"The slope of these curves will be much steeper"<br>Elon Musk, 8 de diciembre'),
  c3=('Fuente', 'Veredicto · sin confirmar', 'No son datos de investigación:', 'una imagen editada por una cuenta anónima', [
      '<b>Edit by @SmokeAwayyy.</b> No encontramos el original (APOSTRUCTURA).',
      'X etiquetó la publicación como <b>"Hecho con IA"</b>.',
      '<b>La línea de fuentes está vacía para 2028-2029.</b> Los puntos finales son una extrapolación del autor.',
      '<b>No se define el GW.</b> Pueden mezclarse potencia de TI, de instalación y capacidad nominal.']),
  c4=('SpaceX', 'Cifras de la empresa', 'Hasta ahora ha cumplido', 'el ritmo prometido', '13', 'GW',
      'Guía de Musk para fines de 2027: "me sorprendería si sumamos menos de 13 GW"',
      [('30 de jun.', 1.4, '1.4'), ('30 de sep.', 1.7, '1.7'), ('Fines de oct.', 2.2, '2.2'), ('Meta fin 2026', 2.75, '2.5-3'), ('Meta fin 2027', 13, '13+')]),
  c5=('Veredicto · aproximado', 'Lectura de la gráfica vs guía', 'La línea de SpaceX', 'es la propia guía de Musk',
      ('Punto', 'Gráfica (lectura)', 'Guía'), [('Fin de 2026', 'aprox. 4.7', '2.5-3'), ('Fin de 2027', 'aprox. 14', '13 o más'), ('Fin de 2028 ("2029")', '22.5', 'aprox. 23')],
      'Así, "mucho más pronunciada" significa <b>más allá de la guía</b>: 20 GW añadidos en 2027 (Musk: "difícil pero no imposible") y el <b>cómputo orbital</b>, que la gráfica omite.'),
  c6=('Cálculo unitario', 'Cálculo del autor', 'Recuperación en menos de un año:', 'las cuentas cuadran', '$50', '/W · año',
      'Google paga unos $11.46 por GPU-hora → unos $50 por watt al año',
      ['Con un costo de construcción de <b>$30-35/W</b> (fuente única), la recuperación tarda <b>menos de un año</b>.',
       '10 GW en 2027 requieren <b>$300 mil millones-$350 mil millones</b>. El ritmo actual es de <b>$140 mil millones-$160 mil millones</b> al año, anualizado.']),
  c7=('Big Tech', 'Estimación del autor', 'Las otras curvas', 'también pueden empinarse', '$1.27', 'billones',
      'Estimación de JPMorgan: inversión de capital 2027 de las cinco Big Tech (+58%)',
      ['Si el 70% de dos años de inversión va a centros de IA, solo 2027-2028 suman <b>unos 38-47 GW</b>. El total de las cinco en la gráfica es <b>67.2 GW</b>.',
       '<b>Los 20 GW de Google</b> parecen los más conservadores. JPMorgan estima su inversión 2027 en $353 mil millones.']),
  c8=('Disrupción', 'Lectura del autor', 'Tres fuerzas que', 'cambian la pendiente', [
      ('Eficiencia', 'Cada generación de chips saca más cómputo del mismo 1 GW. Aun con GW planos, la curva de cómputo es más empinada.'),
      ('Reinversión', 'Con recuperación en menos de un año, lo ganado este año construye la capacidad del siguiente. El límite pasa a ser turbinas, transformadores y HBM, no la demanda.'),
      ('Renta', 'Google, n.º 2 en la gráfica, es cliente del n.º 1, SpaceX. La verdadera pregunta es quién fija el precio de renta.')]),
  c9=('Equipo rojo', 'Argumentos en contra', 'Cuatro puntos donde', 'la pendiente podría doblarse', [
      '<b>Cláusulas de terminación a 90 días</b> en los contratos con Google y Anthropic (S-1).',
      '<b>Señales de rentas más débiles</b> en bloques de menos de 5,000 chips.',
      '<b>Brecha de financiamiento</b> de $150 mil millones-$200 mil millones al año para la meta 2027.',
      '<b>Energía.</b> Las turbinas temporales de Southaven deben retirarse antes de julio de 2027.']),
  c10=('Escenarios', 'Probabilidades: juicio del autor', 'SpaceX a fines de 2029:', 'tres caminos',
       ('Escenario', 'Capacidad en tierra', 'Prob.'), [('Desaceleración', '15-22 GW', '40%'), ('Ruta de la guía', '23-33 GW', '45%'), ('Alza de Musk', '40 GW+ · órbita', '15%')],
       '<small>Señales a vigilar</small>2.5-3 GW a fines de 2026 · renta del GB300 · renovación de contratos a 90 días · financiamiento de la inversión 2027'),
 ),
 'ja': dict(
  sec=['COVER', 'CLAIM', 'SOURCE', 'SPACEX', 'VERDICT', 'UNIT MATH', 'BIG TECH', 'DISRUPTION', 'RED TEAM', 'SCENARIOS'],
  c1=('ELON MUSK × AIコンピュート · 全数検証', '曲線はさらに<br>急になるのか', 'マスクと2029年<br>コンピュートの図',
      'マスクが「傾きははるかに急になる」と返信した図を、会社の開示・決算説明会・Epoch AIのデータと一つずつ照合した。',
      ('元の発言', 'Xへの返信', '12月8日 · 閲覧6.1万'), ('照合先', '決算説明会 · S-1 · Epoch AI', 'SpaceX 7-9月期説明会、JPモルガン、SemiAnalysis')),
  c2=('原文', '図が示す2029年', '誰がAIコンピュートを', '支配するのか',
      ['SpaceX', 'グーグル', 'マイクロソフト', 'アマゾン', 'メタ', 'オラクル', 'コアウィーブ', 'バイトダンス', 'アリババ', 'テンセント'],
      '"The slope of these curves will be much steeper"<br>イーロン・マスク、12月8日'),
  c3=('出典', '判定 · 未確認', '研究機関の資料ではなく', '匿名アカウントの編集画像', [
      '<b>Edit by @SmokeAwayyy。</b>原本(APOSTRUCTURA)は検索で見つからなかった。',
      'Xが投稿に<b>「AIで作成」</b>ラベルを付けた。',
      '<b>2028~2029年の出典欄が空白。</b>終点は作成者の外挿だ。',
      '<b>GWの定義がない。</b>IT電力・施設電力・定格容量が混在しうる。']),
  c4=('SpaceX', '会社発表', 'これまでは約束した', 'ペースを守った', '13', 'GW',
      '2027年末のマスクのガイダンス:「13 GWを下回れば驚く」',
      [('6月30日', 1.4, '1.4'), ('9月30日', 1.7, '1.7'), ('10月末', 2.2, '2.2'), ('2026年末目標', 2.75, '2.5~3'), ('2027年末目標', 13, '13+')]),
  c5=('判定 · 近似', '図の読み取り vs ガイダンス', '図のSpaceXの線は', 'マスクのガイダンスそのもの',
      ('時点', '図(読み取り)', 'ガイダンス'), [('2026年末', '約4.7', '2.5~3'), ('2027年末', '約14', '13以上'), ('2028年末(「2029」目盛)', '22.5', '約23')],
      'つまり「はるかに急」は<b>ガイダンス以上</b>を指す。2027年に20 GW追加(マスク:「難しいが不可能ではない」)と、図にない<b>軌道コンピュート</b>だ。'),
  c6=('単価の計算', '筆者の計算', '回収1年未満、', '計算は合う', '$50', '/W · 年',
      'グーグルはGPU1個あたり1時間約$11.46を支払う → 年1Wあたり約$50',
      ['建設費が<b>$30~35/W</b>(単一の出典)なら、回収期間は<b>1年未満</b>だ。',
       '2027年の10 GWには<b>$3,000億~3,500億</b>が必要だ。現在の投資ペースは年換算<b>$1,400億~1,600億</b>だ。']),
  c7=('ビッグテック', '筆者の推計', 'ほかの曲線も', 'さらに急になりうる', '$1.27兆', '',
      'JPモルガン推計、ビッグテック5社の2027年設備投資(+58%)',
      ['2年分の投資の70%をAI施設に充てれば、2027~2028年だけで<b>約38~47 GW</b>増える。図の5社合計は<b>67.2 GW</b>だ。',
       '<b>グーグルの20 GW</b>が最も保守的に見える。JPモルガンの2027年設備投資推計は$3,530億だ。']),
  c8=('破壊的解釈', '筆者の解釈', '傾きを変える', '三つの力', [
      ('効率', '同じ1 GWから得られる演算量はチップの世代ごとに増える。GWが同じでも演算量の曲線はより急だ。'),
      ('自己増殖', '回収1年未満なら、稼いだ資金で翌年また建てる。上限は需要ではなく、タービン・変圧器・HBMになる。'),
      ('賃貸', '図で2位のグーグルは1位SpaceXの顧客だ。本当の問いは「誰が賃貸価格を決めるのか」だ。')]),
  c9=('レッドチーム', '反対の根拠', '傾きが折れうる', '四つの地点', [
      '<b>90日解約条項。</b>グーグル・アンソロピックの賃貸契約の両方にある(S-1)。',
      '<b>賃料低下の兆し。</b>5,000チップ未満のブロック価格が弱含んでいる。',
      '<b>資金の空白。</b>2027年目標まで年$1,500億~2,000億が足りない。',
      '<b>電力。</b>サウスヘイブンの仮設タービンは2027年7月までに撤去が必要だ。']),
  c10=('シナリオ', '確率は筆者の判断', 'SpaceX 2029年末、', '三つの道',
       ('シナリオ', '地上容量', '確率'), [('減速(図以下)', '15~22 GW', '40%'), ('ガイダンス通り', '23~33 GW', '45%'), ('マスクの上振れ', '40 GW+ · 軌道', '15%')],
       '<small>確認する指標</small>2026年末に2.5~3 GW達成 · GB300賃料 · 90日契約の更新 · 2027年設備投資の調達'),
 ),
}

CHART = [22.5, 20.0, 14.3, 13.8, 11.2, 7.9, 4.8, 4.1, 3.4, 3.1]


def pages(c):
    t = T[c]
    top = lambda i: f'<div class="top"><span><b>STAYHUNGRY.ASI</b> · {t["sec"][i-1]}</span><span>{i:02d}</span></div><div class="bar"></div>'
    ft = lambda i: f'<div class="sp"></div><div class="ft"><b>stayhungryasi.com</b><span>{DATE} · {i:02d}/{N:02d}</span></div>'
    tag = lambda a, b: f'<div class="tag"><i>{a}</i><span>{b}</span></div>'
    P = []
    eb, l1, l2, sub, b1, b2 = t['c1']
    box2 = lambda b: f'<div class="bx"><small>{b[0]}</small><h3>{b[1]}</h3>{b[2]}</div>'
    P.append(top(1) + f'<p class="eb">{eb}</p><h1>{l1}<br><em>{l2}</em></h1><p class="sub">{sub}</p><div class="two">{box2(b1)}{box2(b2)}</div>' + ft(1))
    a, b, l1, l2, names, cap = t['c2']
    rows = [(n, v, f'{v:.1f} GW', i == 0) for i, (n, v) in enumerate(zip(names, CHART))]
    P.append(top(2) + tag(a, b) + f'<h2>{l1}<br><em>{l2}</em></h2>' + bars(rows, nw=250) + f'<div class="bx">{cap}</div>' + ft(2))
    a, b, l1, l2, items = t['c3']
    P.append(top(3) + tag(a, b) + f'<h2>{l1}<br><em>{l2}</em></h2>' + ''.join(f'<div class="bx"><span class="n">{k}</span>{x}</div>' for k, x in enumerate(items, 1)) + ft(3))
    a, b, l1, l2, big, unit, cap, rws = t['c4']
    P.append(top(4) + tag(a, b) + f'<h2>{l1}<br><em>{l2}</em></h2><div class="big"><b>{big}</b><span>{unit}</span></div><p class="cap">{cap}</p>'
             + bars([(n, v, lab + ' GW', i == 4) for i, (n, v, lab) in enumerate(rws)], nw=270) + ft(4))
    a, b, l1, l2, hd, rws, note = t['c5']
    tb = '<table><thead><tr>' + ''.join(f'<th>{h}</th>' for h in hd) + '</tr></thead><tbody>' + ''.join(f'<tr><td>{r[0]}</td><td><b>{r[1]}</b></td><td>{r[2]}</td></tr>' for r in rws) + '</tbody></table>'
    P.append(top(5) + tag(a, b) + f'<h2>{l1}<br><em>{l2}</em></h2>' + tb + f'<div class="bx" style="margin-top:34px">{note}</div>' + ft(5))
    for i, key in ((6, 'c6'), (7, 'c7')):
        a, b, l1, l2, big, unit, cap, items = t[key]
        P.append(top(i) + tag(a, b) + f'<h2>{l1}<br><em>{l2}</em></h2><div class="big"><b>{big}</b><span>{unit}</span></div><p class="cap">{cap}</p>'
                 + ''.join(f'<div class="bx">{x}</div>' for x in items) + ft(i))
    a, b, l1, l2, items = t['c8']
    P.append(top(8) + tag(a, b) + f'<h2>{l1}<br><em>{l2}</em></h2>' + ''.join(f'<div class="bx"><span class="n">{k}</span><b>{h}</b><br>{x}</div>' for k, (h, x) in enumerate(items, 1)) + ft(8))
    a, b, l1, l2, items = t['c9']
    P.append(top(9) + tag(a, b) + f'<h2>{l1}<br><em>{l2}</em></h2>' + ''.join(f'<div class="bx"><span class="n">{k}</span>{x}</div>' for k, x in enumerate(items, 1)) + ft(9))
    a, b, l1, l2, hd, rws, note = t['c10']
    tb = '<table><thead><tr>' + ''.join(f'<th>{h}</th>' for h in hd) + '</tr></thead><tbody>' + ''.join(f'<tr><td>{r[0]}</td><td>{r[1]}</td><td><b>{r[2]}</b></td></tr>' for r in rws) + '</tbody></table>'
    P.append(top(10) + tag(a, b) + f'<h2>{l1}<br><em>{l2}</em></h2>' + tb + f'<div class="bx" style="margin-top:34px">{note}</div>' + ft(10))
    return P


RENDER_JS = r"""
const {chromium}=require(process.env.PW||'playwright');const fs=require('fs');const dir=process.argv[2];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});let bad=0;
for(const f of fs.readdirSync(dir).filter(x=>x.endsWith('.html')).sort()){
  await p.goto('file://'+dir+'/'+f);let over=true;
  for(const s of [1,0.94,0.88,0.82,0.76]){
    await p.evaluate(s=>document.documentElement.style.setProperty('--s',s),s);await p.waitForTimeout(80);
    over=await p.evaluate(()=>{const d=document.querySelector('.cd');const ft=d.querySelector('.ft').getBoundingClientRect();
      return d.scrollHeight>d.clientHeight+1||ft.bottom>1292||[...d.querySelectorAll('table,.big,.br')].some(t=>t.scrollWidth>t.clientWidth+1)||d.querySelector('.sp').getBoundingClientRect().height<1});
    if(!over)break}
  if(over){bad++;console.error('WARNING overflow',f)}
  await p.screenshot({path:dir+'/'+f.replace('.html','.png'),clip:{x:0,y:0,width:1080,height:1350}})}
await b.close();console.log('rendered, overflow:',bad)})()
"""


def main():
    import subprocess, tempfile
    from PIL import Image
    tmp = tempfile.mkdtemp(prefix='cards-')
    for c in LANGS:
        css = CSS % dict(f=FONT[c], h1=104 if c in ('ko', 'ja') else 88, h2=68 if c in ('ko', 'ja') else 58, big=190, bx=31, bg=20, nw=250)
        css = re.sub(r'(\d+)px', lambda m: f'calc({m.group(1)}px*var(--s))' if False else m.group(0), css)
        for i, inner in enumerate(pages(c), 1):
            name = f'card-{i:02d}' + ('' if c == 'ko' else f'.{c}')
            open(os.path.join(tmp, name + '.html'), 'w', encoding='utf-8').write(
                f'<!doctype html><html lang="{c}" style="--s:1"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="cd">{inner}</div></body></html>')
    js = os.path.join(tmp, 'render.js')
    open(js, 'w').write(RENDER_JS)
    env = dict(os.environ, PW=os.environ.get('PW', '/home/claude/.npm-global/lib/node_modules/playwright'))
    if not os.path.exists(env['PW']):
        env['PW'] = 'playwright'
    subprocess.run(['node', js, tmp], check=True, env=env)
    for f in sorted(os.listdir(tmp)):
        if f.endswith('.png'):
            Image.open(os.path.join(tmp, f)).convert('RGB').save(os.path.join(OUT, f[:-4] + '.webp'), 'WEBP', quality=88, method=6)
    print('wrote', len([f for f in os.listdir(tmp) if f.endswith('.png')]), 'cards')


if __name__ == '__main__':
    main()
