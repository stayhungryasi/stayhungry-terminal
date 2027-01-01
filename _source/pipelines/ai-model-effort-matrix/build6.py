"""Assemble v6 dashboard: data6.json + text (X) + template (old CSS head + body6.html)."""
import datetime, json, re, sys
d = json.load(open("data6.json", encoding="utf-8"))
C, R, T = d["cells"], d["rows"], [t["id"] for t in d["tasks"]]
TN = {t["id"]: t["name"] for t in d["tasks"]}
LVK = {"low": "낮음", "medium": "중간", "high": "높음", "xhigh": "엑스트라", "max": "최대"}
LAB = {m["id"]: m["label"].replace("Claude ", "") for m in d["models"]}
def s(m, l, t): return C[m][l]["s"][t]
def cost(m, l): return C[m][l]["cost"]
def tm(m, l): return C[m][l]["time"]
def money(v): return f"${v:.2f}"
def mins(v): return "미측정" if v is None else f"{v/60:.1f}분" if v / 60 < 10 else f"{round(v/60)}분"
def nm(m, l): return f"{LAB[m]} {LVK[l]}"
def pct(a, b): return round(a / b * 100)
def wins(a, b):
    w = sum(1 for t in T if s(*a, t) - s(*b, t) >= 0.2); tie = sum(1 for t in T if abs(s(*a, t) - s(*b, t)) < 0.2)
    return w, tie, 5 - w - tie

# ---------------- hero: computed in compute_v6.py (REF)
hero = d["hero"]; RULER = d["ruler"]

f52 = R["fable52"]; o56 = R["opus56"]; s56 = R["sonnet56"]; o55 = R["opus55"]; s55 = R["sonnet55"]; a63 = R["astra63"]; neo = R["neon"]; hel = R["helium"]
k32 = R["kimi32f"]["max"]; k31 = R["kimi"]["max"]; e11 = R["ember11"]
gl = R["glimmer"]["xhigh"]; lg = R["ling-3-3-flash"]["max"]
ds = R["deepseek"]
kf = R["kimi32f"]; glmA = R["glm54"]; qw = R["qwen4"]["max"]; mi4 = R["mistral"]["high"]
xg = R["xing4-1-flash"]["max"]; m5n = R["mistral5n"]["max"]; gk = R["grok"]
g5 = R["grok-5"]
bigShift = (f"<span><b>12/31판 이후 바뀐 것.</b> xAI의 <b>Grok 5</b>(12/31 베타 출시)가 새로 들어왔습니다. 높음 단계가 지수 {g5['high']['ii']}·과제당 {money(g5['high']['cost'])}·{mins(g5['high']['time'])}으로, Anthropic 밖에서는 GPT-6.3 Astra 최대({a63['max']['ii']}) 다음입니다. "
            f"전 벤더 기준 속도 추천이 기업분석·리서치·게임 개발 3개 업무에서 Grok 5로 바뀌었습니다. 다만 베타 동안 API는 일부 기업만 쓸 수 있습니다. "
            f"지수 1위(Opus 5.6 최대, {o56['max']['ii']})와 최고품질·가성비 추천은 모두 그대로입니다.</span>")

# ---------------- reasons per pick
def why(scope, tid, k):
    r = d["recs"][scope][tid]; m, l = r[k]; top = r["top"]; tc = r["topCombo"]
    base = f"최고점({nm(*tc)}, {top:.1f})의 {pct(s(m,l,tid), top)}%를 과제당 {money(cost(m,l))}로." if [m, l] != list(tc) else f"업무 점수 1위({top:.1f}). 과제당 {money(cost(m,l))}, {mins(tm(m,l))}."
    if k == "speed": base = f"최고점의 {pct(s(m,l,tid), top)}%를 과제당 {mins(tm(m,l))}에."
    return base
def topof(tid): return d["recs"]["claude"][tid]["top"]
EXTRA = {
 "t1": {"quality": f"FrontierCode 2.0 {o56['xhigh']['fc']}%·Terminal-Bench 4.1 {o56['xhigh']['tb4']}%. 최대로 올리면 비용이 ×{o56['max']['cost']/o56['xhigh']['cost']:.1f}가 됩니다.",
        "value": f"Opus 5.6은 낮음에서도 FrontierCode 2.0 {o56['low']['fc']}%로 측정 조합 중 가장 높습니다."},
 "t2": {"quality": f"업무 점수 1위는 Fable 5.2 최대지만, Opus 5.6 최대가 거의 같은 점수를 {pct(o56['max']['cost'], f52['max']['cost'])}% 비용에 냅니다. 환각 억제(AA-Omniscience)도 {o56['max']['omni']}로 가장 높습니다.",
        "value": f"환각 억제가 낮음에서도 {o56['low']['omni']}로 Fable 5.2 엑스트라({f52['xhigh']['omni']})와 같습니다."},
 "t3": {"quality": f"HLE-Diamond는 Fable 5.2 최대({f52['max']['hled']}%)가 Opus 5.6 최대({o56['max']['hled']}%)보다 높습니다. 최고 난도 지식 문제가 핵심이면 Fable 5.2가 여전히 앞섭니다.",
        "value": f"HLE-Diamond {o56['high']['hled']}%로 Fable 5.2 높음({f52['high']['hled']}%)과 비슷한데 비용은 {pct(o56['high']['cost'], f52['high']['cost'])}%입니다."},
 "t4": {"quality": "직접 대응 벤치가 없어 근거가 가장 약한 업무입니다(FrontierCode 비중 45%).",
        "value": f"GPT-6.3 Astra 중간({money(a63['medium']['cost'])})이 조금 더 싸지만 가성비 기준선(최고점의 90%)에 못 미칩니다."},
 "t5": {"quality": f"엑스트라 이후로는 점수가 거의 안 오릅니다(엑스트라 {s('opus56','xhigh','t5'):.1f} → 최대 {s('opus56','max','t5'):.1f}, 비용 ×{o56['max']['cost']/o56['xhigh']['cost']:.1f}).",
        "value": f"더 싸게 쓰려면 Sonnet 5.6 중간({money(s56['medium']['cost'])})이 최고점의 {pct(s('sonnet56','medium','t5'), topof('t5'))}%를 냅니다."},
}
reasons = {}
for tid in T:
    reasons[tid] = {k: why("claude", tid, k) + (" " + EXTRA[tid][k] if k in EXTRA[tid] else "") for k in ("quality", "value", "speed")}
    reasons[tid]["allValue"] = (why("all", tid, "value") + " " + EXTRA[tid].get("allValue", "")).strip()

# ---------------- findings
kimi = R["kimi"]["max"]; em = R["ember11"]["max"]; hk = R["haiku55"]; hy = R["hydrogen"]; ds = R["deepseek"]["max"]; glm = R["glm54"]["max"]; sol = R["sol62"]; ter = R["terra61"]; m5 = R["mistral5f"]["max"]
w_son = wins(("sonnet56", "high"), ("fable52", "medium"))
w_em = wins(("ember11", "max"), ("haiku55", "max"))
LVS = lambda r, k: " → ".join(str(r[l][k]) for l in ["low","medium","high","xhigh","max"] if l in r)
LVC = lambda r: " → ".join(money(r[l]["cost"]) for l in ["low","medium","high","xhigh","max"] if l in r)
findings = [
 ["v", "검증", f"Claude Opus 5.6(12/21): 토큰 단가 $4/$20로 Opus 5.5와 같고, 5단계 지원, API 기본 중간. AA 지수 {LVS(o56,'ii')}, 과제당 {LVC(o56)}. 낮음부터 엑스트라까지 지수 차이가 {o56['xhigh']['ii']-o56['low']['ii']}점뿐이라, 낮은 단계로 써도 손해가 작습니다."],
 ["v", "검증", f"Opus 5.5 → 5.6(같은 단계, 같은 단가): 지수가 낮음 {o55['low']['ii']} → {o56['low']['ii']}, 중간 {o55['medium']['ii']} → {o56['medium']['ii']}, 최대 {o55['max']['ii']} → {o56['max']['ii']}. 중간 단계의 과제당 비용은 {money(o55['medium']['cost'])} → {money(o56['medium']['cost'])}로 오히려 내렸습니다."],
 ["v", "검증", f"Opus 5.6과 Fable 5.2의 강점 차이(둘 다 최대). Opus 5.6이 앞서는 곳: Terminal-Bench 4.1 {o56['max']['tb4']}% vs {f52['max']['tb4']}%, AutomationBench {o56['max']['auto']}% vs {f52['max']['auto']}%, FrontierCode 2.0 {o56['max']['fc']}% vs {f52['max']['fc']}%, 환각 억제 {o56['max']['omni']} vs {f52['max']['omni']}. Fable 5.2가 앞서는 곳: HLE-Diamond {f52['max']['hled']}% vs {o56['max']['hled']}%, AA-Briefcase {f52['max']['brief']} vs {o56['max']['brief']}, GDP.pdf {f52['max']['gdppdf']}% vs {o56['max']['gdppdf']}%."],
 ["v", "검증", f"Claude Sonnet 5.6(12/21, $2/$10): AA 지수 {LVS(s56,'ii')}. 높음({s56['high']['ii']}, {money(s56['high']['cost'])})이 Fable 5.2 중간({f52['medium']['ii']}, {money(f52['medium']['cost'])})과 지수가 같고 비용은 {pct(s56['high']['cost'], f52['medium']['cost'])}%입니다. 업무 점수는 {w_son[0]}개 우위·{w_son[1]}개 동급·{w_son[2]}개 열위."],
 ["v", "검증", f"GPT-6.3 Astra는 최대 지수 {a63['max']['ii']}·{money(a63['max']['cost'])}로 Anthropic 밖 1위입니다. Terminal-Bench-Science {a63['max']['tbsci']}%와 FrontierPhysics {a63['max']['phys']}%는 측정 모델 중 최고라 과학 계산 작업에서는 Opus 5.6보다 앞섭니다."],
 ["v", "검증", f"Grok 5(12/31 베타, $2/$6): AA 지수 {LVS(g5,'ii')}(낮음·중간·높음·최대), 과제당 {LVC(g5)}. Grok 4.7 엑스트라({gk['xhigh']['ii']}, {money(gk['xhigh']['cost'])})보다 높음이 {g5['high']['ii']-gk['xhigh']['ii']}점 높고 비용은 {pct(g5['high']['cost'], gk['xhigh']['cost'])}%입니다. AA-Briefcase는 최대가 {g5['max']['brief']}로 측정 조합 중 1위입니다. 약한 곳은 환각 억제(높음 {g5['high']['omni']}, Opus 5.6 높음 {o56['high']['omni']})와 FrontierPhysics({g5['high']['phys']}% vs {o56['high']['phys']}%)입니다."],
 ["v", "검증", "Grok 5를 쓸 수 있는 범위: xAI 문서(검색 결과로 확인)에 따르면 베타 동안 API는 선정된 기업 팀만 쓸 수 있고, 단가는 정가의 절반($1/$3, 프롬프트 25.6만 토큰 미만)입니다. 이 페이지의 과제당 비용은 AA가 정가 $2/$6으로 표시한 모델의 값입니다. 앱의 기본 노력 단계는 확인하지 못했습니다."],
 ["v", "검증", f"구글 신작 Gemini Helium(12/18, $1.50/$7.50): 엑스트라 지수 {hel['xhigh']['ii']}·과제당 {money(hel['xhigh']['cost'])}로 같은 단가의 Gemini 4 Hydrogen({hy['xhigh']['ii']}, {money(hy['xhigh']['cost'])})보다 높습니다. 구글 최상위는 여전히 Gemini 4 Neon({neo['xhigh']['ii']}, {money(neo['xhigh']['cost'])})."],
 ["v", "검증", f"과제당 1달러대: Opus 5.6 낮음({money(o56['low']['cost'])})과 중간({money(o56['medium']['cost'])})이 지수 {o56['low']['ii']}로 가장 높고, 그다음이 Grok 5 중간({g5['medium']['ii']}, {money(g5['medium']['cost'])}), 그 뒤가 지수 {sol['max']['ii']}인 GPT-6.2 Sol 최대({money(sol['max']['cost'])})·GPT-6.3 Astra 중간({money(a63['medium']['cost'])})·Sonnet 5.6 높음({money(s56['high']['cost'])})입니다. 1달러 아래에서는 GPT-6.2 Sol 엑스트라({sol['xhigh']['ii']}, {money(sol['xhigh']['cost'])})가 1위입니다."],
 ["v", "검증", f"경량급: Meta Muse Ember 1.1($0.07/$0.35)이 지수 {em['ii']}·과제당 {money(em['cost'])}로 Claude Haiku 5.5 최대({hk['max']['ii']}, {money(hk['max']['cost'])})보다 지수가 높고 비용은 {pct(em['cost'], hk['max']['cost'])}%입니다. 업무 점수는 {w_em[0]}개 우위·{w_em[1]}개 동급·{w_em[2]}개 열위."],
 ["v", "검증", f"오픈 웨이트 1위는 Kimi K3.1 Pro(지수 {kimi['ii']}, {money(kimi['cost'])}), 그다음은 Ling 3.3 Flash({lg['ii']}, {money(lg['cost'])}), DeepSeek V4.1 Flash({ds['ii']}, {money(ds['cost'])}), Mistral 5 Flash({m5['ii']}, {money(m5['cost'])}), GLM-5.4({glm['ii']}, {money(glm['cost'])})입니다. GLM-5.4는 상업 이용에 조건이 있습니다. Kimi는 GDP.pdf {kimi['gdppdf']}%로 전체 1위지만 과제당 {mins(kimi['time'])}이 걸립니다."],
 ["v", "검증", f"속도: 지수 55 이상 조합 중 과제당 시간이 가장 짧은 것은 Grok 5 중간({mins(g5['medium']['time'])}, 지수 {g5['medium']['ii']})이고, Opus 5.6 낮음({mins(o56['low']['time'])}, {o56['low']['ii']})과 Grok 5 높음({mins(g5['high']['time'])}, {g5['high']['ii']})이 뒤를 잇습니다. 최대로 올리면 Opus 5.6은 {mins(o56['max']['time'])}, Grok 5는 {mins(g5['max']['time'])}이 걸립니다."],
 ["x", "정정", "12/31판까지 지수 55 이상에서 가장 빠른 조합은 Opus 5.6 낮음이라고 썼지만, Grok 5가 들어오면서 Grok 5 중간으로 바뀌었습니다. 지금 누구나 API로 쓸 수 있는 모델만 보면 여전히 Opus 5.6 낮음입니다."],
 ["v", "검증", f"Ling 3.3 Flash(12/25, 오픈 웨이트, MIT, $0.35/$1.40): 지수 {lg['ii']}로 DeepSeek V4.1 Flash 최대({ds['ii']})보다 {lg['ii']-ds['ii']}점 높습니다. 환각 억제 {lg['omni']} vs {ds['omni']}, Terminal-Bench 4.1 {lg['tb4']}% vs {ds['tb4']}%, AutomationBench {lg['auto']}% vs {ds['auto']}%는 앞서고, FrontierCode 2.0 {lg['fc']}% vs {ds['fc']}%, Terminal-Bench-Science {lg['tbsci']}% vs {ds['tbsci']}%는 뒤집니다. 전체 파라미터는 5,600억 개, 한 번에 쓰는 것은 250억 개입니다. 과제당 {mins(lg['time'])}으로 DeepSeek 최대({mins(ds['time'])})보다 빠르지만, 비용은 {money(lg['cost'])} vs {money(ds['cost'])}로 훨씬 비쌉니다. AA 내역을 보면 Ling 비용의 94%가 입력 쪽(캐시 포함)에서 나옵니다."],
 ["v", "검증", f"Xing4.1-Flash(12/30, 차이나텔레콤 AI, 오픈 웨이트, Apache 2.0): 지수 {xg['ii']}으로 Mistral 5 Nano({m5n['ii']})보다 {m5n['ii']-xg['ii']}점 낮습니다. Terminal-Bench 4.1 {xg['tb4']}% vs {m5n['tb4']}%, Terminal-Bench-Science {xg['tbsci']}% vs {m5n['tbsci']}%, 환각 억제 {xg['omni']} vs {m5n['omni']}은 앞서고, FrontierCode 2.0 {xg['fc']}% vs {m5n['fc']}%, GDP.pdf {xg['gdppdf']}% vs {m5n['gdppdf']}%, HLE-Diamond {xg['hled']}% vs {m5n['hled']}%, AA-Briefcase {xg['brief']} vs {m5n['brief']}은 뒤집니다. 전체 파라미터는 2,850억 개, 한 번에 쓰는 것은 170억 개입니다. AA에 공개 API가 없는 것으로 나와 단가·과제당 비용·시간은 미측정입니다. 회사의 별도 출시 발표문은 확인하지 못했습니다."],
 ["v", "검증", f"Kimi K3.2 Flash(12/21, $0.30/$1.20): AA 지수 {LVS(kf,'ii')}(낮음 → 최대), 과제당 {LVC(kf)}. 최대는 Kimi K3.1 Pro({k31['ii']}, {money(k31['cost'])})보다 지수가 {k32['ii']-k31['ii']}점 높고 비용은 {pct(k32['cost'], k31['cost'])}%입니다. 다만 환각 억제는 {k32['omni']} vs {k31['omni']}, Terminal-Bench 4.1은 {k32['tb4']}% vs {k31['tb4']}%로 뒤집니다. 출력 토큰이 과제당 {k32['out']}k로 많아 초당 {k32['speed']}토큰의 속도에도 {mins(k32['time'])}이 걸립니다. 가중치는 아직 공개 전입니다."],
 ["v", "검증", f"AA가 바꾼 과제당 비용(12/26판 이후): Gemini 4 Neon 중간 $2.18 → {money(neo['medium']['cost'])}, 엑스트라 $7.54 → {money(neo['xhigh']['cost'])}. GLM-5.4 낮음 $3.43 → {money(glmA['low']['cost'])}, 최대 $6.57 → {money(glmA['max']['cost'])}. Qwen4 Max $3.65 → {money(qw['cost'])}. Mistral Large 4 $2.77 → {money(mi4['cost'])}. Gemini Helium 낮음 $0.21 → {money(hel['low']['cost'])}. 12/31판에서는 Kimi K3.2 Flash 최대 $1.64 → {money(k32['cost'])}, Grok 4.7 높음 $13.13 → {money(gk['high']['cost'])}, GPT-6.3 Astra 최대 $8.71 → {money(a63['max']['cost'])}도 바뀌었습니다. 토큰 단가와 출력 토큰 수는 그대로라 입력 쪽 비용이 바뀐 것으로 보입니다(추정). AA가 밝힌 이유는 확인하지 못했습니다."],
 ["v", "검증", f"Muse Glimmer 1.5(12/18, 오픈 웨이트, $0.30/$1.20): 지수 {gl['ii']}에 과제당 {money(gl['cost'])}, {mins(gl['time'])}입니다. 같은 Meta의 Muse Ember 1.1 최대({em['ii']}, {money(em['cost'])}, {mins(em['time'])})가 지수와 비용에서 크게 앞서고 시간은 비슷합니다."],
 ["x", "정정", f"12/23판에서 Muse Glimmer 1.5를 과제당 249분으로 가장 느린 모델이라고 썼지만, 지금 AA 값은 {mins(gl['time'])}(출력 초당 {gl['speed']}토큰)입니다. 12/24판에서는 17분, 12/26판에서는 11분이었습니다. AA의 속도와 시간은 실시간 값이라 제공사에 따라 크게 달라집니다. 지금 가장 오래 걸리는 조합은 Fable 5.2 최대({mins(f52['max']['time'])})입니다."],
 ["x", "정정", "12/22 첫 판의 속도 추천(Fable 5.2 낮음·중간)은 Opus 5.6과 Sonnet 5.6의 시간이 측정되기 전 결과라 모두 바뀌었습니다."],
 ["x", "정정", f"12/16판의 추천은 대부분 바뀌었습니다. 전 벤더 기준 최고품질 추천이 코딩 3개 업무는 GPT-6.3 Astra에서, 기업분석·리서치는 Fable 5.2에서 모두 Opus 5.6으로 넘어왔습니다. 기업분석·리서치의 업무 점수 1위는 여전히 Fable 5.2 최대지만 차이는 0.1점 이내입니다."],
 ["x", "정정", f"AA가 새 기준({RULER})으로 다시 재지 않은 4종은 뺐습니다: Claude Fable 5.1, Claude Opus 5, Gemini 4 Argon, MiniMax-M3.1-Flash. 옛 기준 점수와 섞으면 비교가 틀리기 때문입니다."],
]
uncert = [
 ["Opus 5.6·Sonnet 5.6은 출시 직후 측정값입니다", "12월 21일 출시 직후의 AA 값입니다. 과제당 시간은 12월 22일에 처음 나왔고, AA의 시간·속도는 실시간 값이라 속도 추천은 앞으로 바뀔 수 있습니다.", "실측 #1–10"],
 ["구독 사용량은 API 비용과 다릅니다", "과제당 비용은 AA가 API로 잰 값입니다. 앱에서 쓰면 구독 주간 한도로 소모되고, 그 소모 속도는 API 비용과 비례한다는 보장이 없습니다.", "실측 #1–10 (사용량 체감 칸)"],
 ["업무 매핑은 제 판단입니다", "AA v5의 9개 벤치를 5대 업무에 가중합했습니다. 게임 개발은 직접 대응 벤치가 없어 가장 약하고, 한국어·국내 종목 맥락은 어느 벤치도 재지 않습니다.", "실측 #2·#3·#7·#8·#11·#12"],
 ["리서치 점수의 15%는 새 벤치입니다", f"빠진 CritPt v2 자리를 FrontierPhysics로 그대로 바꿨습니다(가중치 동일). 최고 모델도 {a63['max']['phys']}%에 그치는 어려운 시험이라 모델 간 차이가 크게 벌어집니다. 물리 연구 능력이 일반 리서치를 얼마나 대표하는지는 추정입니다.", "실측 #3·#8·#12"],
]
# ---------------- crossover pairs
PAIRS_RAW = [
 (("opus56", "high"), ("fable52", "high"), "Fable 5.2 높음을 Opus 5.6으로 대체할 수 있나"),
 (("opus56", "max"), ("fable52", "max"), "새 1위 vs 이전 1위"),
 (("opus56", "low"), ("opus55", "xhigh"), "Opus 5.6 최저가 Opus 5.5 엑스트라를 대체하나"),
 (("opus56", "medium"), ("fable52", "medium"), "같은 중간 단계끼리: Opus 5.6 vs Fable 5.2"),
 (("sonnet56", "high"), ("opus56", "low"), "Sonnet을 올릴까, Opus를 낮출까"),
 (("sonnet56", "medium"), ("sonnet55", "xhigh"), "Sonnet 새 기본값 vs 이전 엑스트라"),
 (("opus56", "max"), ("astra63", "max"), "Claude 1위 vs GPT 1위"),
 (("opus56", "medium"), ("astra63", "medium"), "기본값 대 기본값: Opus 5.6 vs Astra"),
 (("neon", "xhigh"), ("opus56", "xhigh"), "구글 1위 vs Opus 5.6 엑스트라"),
 (("grok-5", "medium"), ("opus56", "low"), "빠른 모델끼리: Grok 5 중간 vs Opus 5.6 최저"),
 (("grok-5", "high"), ("astra63", "high"), "Anthropic 밖 경쟁: Grok 5 vs Astra"),
 (("sol62", "max"), ("opus56", "low"), "GPT 가성비 vs Opus 5.6 최저"),
 (("kimi", "max"), ("sonnet56", "low"), "오픈 웨이트 1위 vs Sonnet 5.6 최저"),
 (("ember11", "max"), ("haiku55", "max"), "경량급: Meta vs Anthropic"),
]
pairs = []
for a, b, q in PAIRS_RAW:
    if a[0] not in C or b[0] not in C: continue
    w, tie, l = wins(a, b); r = cost(*a) / cost(*b)
    if l == 0 and w >= 1: v = f"왼쪽이 같거나 높음({w}개 우위·{tie}개 동급), 비용 {r:.2f}배" + (" → 대체 가능" if r <= 1.1 else " → 비싸지만 더 좋음")
    elif w == 0 and l >= 1: v = f"오른쪽이 같거나 높음({l}개 우위·{tie}개 동급), 비용 비 {r:.2f}" + (" → 왼쪽이 싸면 절약용" if r < 0.9 else " → 오른쪽 유지")
    elif w == 0 and l == 0: v = f"5개 업무 모두 동급, 비용 {r:.2f}배"
    else: v = f"{w}개 우위·{tie}개 동급·{l}개 열위, 비용 {r:.2f}배 → 업무별로 갈림"
    pairs.append([list(a), list(b), q, v])

# ---------------- effort notes
def gain(m, a, b): return R[m][b]["ii"] - R[m][a]["ii"]
effNotes = {
 "opus56": f"낮음에서 이미 지수 {o56['low']['ii']}이고 엑스트라까지 {gain('opus56','low','xhigh')}점만 오릅니다. 최대는 엑스트라보다 +{gain('opus56','xhigh','max')}점이지만 비용이 ×{o56['max']['cost']/o56['xhigh']['cost']:.1f}입니다.",
 "sonnet56": f"중간→높음에서 지수 +{gain('sonnet56','medium','high')}로 가장 크게 뛰고, 최대는 엑스트라보다 +{gain('sonnet56','xhigh','max')}점에 비용 ×{s56['max']['cost']/s56['xhigh']['cost']:.1f}입니다.",
 "fable52": f"지수가 가장 크게 뛰는 구간은 중간→높음(+{gain('fable52','medium','high')}, 비용 ×{f52['high']['cost']/f52['medium']['cost']:.1f})입니다.",
 "opus55": "Opus 5.6이 같은 단가로 모든 단계에서 지수가 높습니다.",
 "sonnet55": "Sonnet 5.6이 같은 단가로 모든 단계에서 지수가 높습니다.",
 "haiku55": f"최대에서도 Terminal-Bench 4.1 {hk['max']['tb4']}%라 코딩 에이전트 주력으로는 부족합니다.",
 "astra63": f"낮음→중간 구간에서 지수가 {gain('astra63','low','medium')}점 올라 가장 크게 뛰고, 최대는 엑스트라보다 비용 ×{a63['max']['cost']/a63['xhigh']['cost']:.1f}에 지수 +{gain('astra63','xhigh','max')}입니다.",
 "sol62": f"최대까지 올려도 과제당 {money(sol['max']['cost'])}입니다.",
 "terra61": f"최대에서 지수가 {ter['xhigh']['ii']} → {ter['max']['ii']}로 크게 뛰지만 비용도 ×{ter['max']['cost']/ter['xhigh']['cost']:.1f}입니다.",
 "neon": f"높음→엑스트라는 지수 +{gain('neon','high','xhigh')}에 비용 ×{neo['xhigh']['cost']/neo['high']['cost']:.1f}입니다. 높음이 가성비 지점.",
 "hydrogen": f"낮음→중간 구간에서 지수가 {gain('hydrogen','low','medium')}점 올라 가장 크게 뜁니다.",
 "ember11": f"높음에서 최대까지 지수 +{gain('ember11','high','max')}, 과제당 비용은 모두 {money(e11['max']['cost'])} 이하입니다. 과제당 시간은 높음 {mins(e11['high']['time'])}, 엑스트라 {mins(e11['xhigh']['time'])}, 최대 {mins(e11['max']['time'])}입니다.",
 "kimi32f": f"낮음→높음에서 지수가 {gain('kimi32f','low','high')}점 오르고, 엑스트라→최대는 +{gain('kimi32f','xhigh','max')}점에 비용 ×{k32['cost']/kf['xhigh']['cost']:.1f}입니다. 환각 억제는 최대({k32['omni']})에서만 0을 넘습니다.",
 "deepseek": f"낮음에서 최대까지 지수 +{gain('deepseek','low','max')}, 비용 ×{R['deepseek']['max']['cost']/R['deepseek']['low']['cost']:.1f}입니다. 과제당 시간은 낮음 {mins(R['deepseek']['low']['time'])}, 높음 {mins(R['deepseek']['high']['time'])}, 최대 {mins(R['deepseek']['max']['time'])}입니다.",
 "grok-5": f"낮음→높음에서 지수가 {gain('grok-5','low','high')}점 오릅니다. 최대는 높음과 지수가 같고({g5['max']['ii']}) 비용만 ×{g5['max']['cost']/g5['high']['cost']:.1f}이며, 5개 업무 점수는 모두 높음보다 낮습니다.",
 "helium": f"낮음→중간 구간에서 지수가 {gain('helium','low','medium')}점 올라 가장 크게 뛰고, 엑스트라까지 꾸준히 오릅니다.",
}
AAM = "https://artificialanalysis.ai/models/"
# computed: the 12 newest listed models. The first figure is the token price, then the AA index and cost at the best level.
def rel_row(m):
    b = max(R[m["id"]], key=lambda l: R[m["id"]][l]["ii"]); r = R[m["id"]][b]
    price = f"${m['price'][0]:g}/${m['price'][1]:g}, " if m["price"] else ""
    return [m["release"], m["label"], f"{price}AA {r['ii']}" + (f" · {money(r['cost'])}" if r["cost"] else ""), AAM + m["slug"]]
newest = sorted(d["models"], key=lambda m: m["release"], reverse=True)[:12]
newRel = [rel_row(m) for m in newest]
verdicts = [
 ["Claude Opus 5.5", "없음", f"Opus 5.6이 같은 단가($4/$20)로 같은 단계 5개 전부에서 AA 지수가 높음({', '.join(f'{LVK[l]} {o55[l][chr(105)+chr(105)]}→{o56[l][chr(105)+chr(105)]}' for l in ['low','medium','high','xhigh','max'])})."],
 ["Claude Sonnet 5.5", "거의 없음", f"Sonnet 5.6이 같은 단가($2/$10)로 같은 단계 5개 전부에서 지수가 높음({', '.join(f'{LVK[l]} {s55[l][chr(105)+chr(105)]}→{s56[l][chr(105)+chr(105)]}' for l in ['low','medium','high','xhigh','max'])}). 최대 단계의 AA-Briefcase({s55['max']['brief']} vs {s56['max']['brief']}), Terminal-Bench 4.1({s55['max']['tb4']}% vs {s56['max']['tb4']}%), GDP.pdf({s55['max']['gdppdf']}% vs {s56['max']['gdppdf']}%)만 5.5가 앞섬."],
 ["Claude Fable 5.1", "없음", f"{RULER} 지수 미측정. 옛 기준(v5.0.2)에서 Fable 5.2가 같은 단계 5개 전부 높았고, 토큰 단가도 20% 낮음."],
 ["Claude Opus 5 · 4.8 · 4.7 · 4.6", "없음", f"{RULER} 지수 미측정. 토큰 단가도 $5/$25로 Opus 5.6($4/$20)보다 비쌈."],
 ["Claude Sonnet 5 · Sonnet 4.6", "없음", f"{RULER} 지수 미측정. Sonnet 5는 Sonnet 5.6과 단가가 같고, Sonnet 4.6은 $3/$15로 더 비쌈."],
 ["Claude Haiku 4.5", "없음", "Haiku 5.5가 토큰 단가 90% 저렴($0.10/$0.50, 10만 토큰 이하)."],
]
support = [
 ["Fable 5.2", ["low","medium","high","xhigh","max"], "높음", "중간", "$8 / $40"],
 ["Opus 5.6", ["low","medium","high","xhigh","max"], "중간", "미확인", "$4 / $20"],
 ["Sonnet 5.6", ["low","medium","high","xhigh","max"], "중간", "미확인", "$2 / $10"],
 ["Haiku 5.5", ["low","medium","high","xhigh","max"], "중간", "미확인", "$0.10 / $0.50"],
 ["Opus 5.5", ["low","medium","high","xhigh","max"], "중간", "미확인", "$4 / $20"],
 ["Sonnet 5.5", ["low","medium","high","xhigh","max"], "높음", "중간", "$2 / $10"],
 ["Opus 4.6 · Sonnet 4.6", ["low","medium","high","max"], "높음", "—", "$5/$25 · $3/$15"],
 ["Haiku 4.5", [], "노력 미지원", "—", "$1 / $5"],
]
supportNote = "API 기본값은 Anthropic 노력 문서(12/22 확인), 앱 기본값은 각 모델 발표문 기준. Claude 앱에서 Opus 5.6·Sonnet 5.6은 모든 유료 요금제에서 쓸 수 있고, 무료 사용자의 기본 모델은 Sonnet 5.6입니다(Anthropic 발표). 단계명은 영문 도움말 ‘Extra high (xhigh)’, 한국어 도움말 ‘매우 높음(xhigh)’, 앱 화면은 ‘엑스트라’입니다."
formula = [
 "벤치 원점수를 백분율로 통일: AA-Briefcase Elo는 (Elo − 500) ÷ 20, AA-Omniscience 음수는 0.",
 "벤치마다 측정된 모든 모델·노력 조합 중 최고값을 10으로 정규화.",
 "업무 점수 = 정규화 점수의 업무별 가중합(가중치는 위 표).",
 f"모든 점수는 AA Intelligence Index {RULER} 기준으로 그 모델·노력 조합을 직접 잰 값에서만 나옵니다. 다른 모델 곡선을 빌리거나 보간한 값은 없습니다.",
 "추천: 최고품질 = 최고점의 97% 이상 중 과제당 비용 최소, 가성비 = 90% 이상 중 비용 최소, 속도 = 75% 이상 중 과제당 시간 최소. ‘Claude’ 추천은 Claude 모델만, ‘전 벤더’는 전부를 후보로 씁니다.",
 "과제당 비용·시간은 AA가 지수 전체 과제를 돌릴 때의 평균입니다. 구독 앱의 사용량 소모와 비례한다는 보장은 없습니다.",
 "GPT-6.3 Astra의 Persistent 모드는 노력 단계가 아니라서 뺐습니다. Claude Opus 5.5·Sonnet 5.5와 Grok 4.7은 AA 순위표에서 빠졌지만(후속 모델로 대체) 모델 페이지에 값이 있어 비교용으로 실었습니다. 과제당 비용과 시간이 없는 모델(Muse Wonder Full, Xing4.1-Flash)은 점수만 싣고 비용·속도 추천에서 뺐습니다.",
]
v5note = ("<span><b>왜 12/16판과 숫자가 다른가.</b> Artificial Analysis가 12월에 지수를 v5.0.2에서 v5.1로, 다시 v5.1.1로 바꿨습니다. "
          "빠진 벤치: CritPt v2(Hard). 새로 들어온 벤치: FrontierPhysics(같은 가중치 10%). 새 버전으로 다시 잰 벤치: AutomationBench-AA v1.0.6 → v1.5, GDP.pdf v1.0 → v1.1. v5.1.1(12/23)에서는 Terminal-Bench 4.1과 Terminal-Bench-Science 0.1을 mini-swe-agent 3.1.0(긴 작업 기록을 요약하는 기능 포함)으로 돌리고, FrontierPhysics는 도구 실행 중 20시간 제한에 걸린 시도도 채점합니다. 가중치는 그대로입니다. "
          "AA는 v5.0.2 점수와 직접 비교할 수 없다고 밝혔습니다. 이 대시보드의 업무 매핑은 CritPt v2 자리에 FrontierPhysics를 같은 가중치로 넣은 것 말고는 바꾸지 않았습니다.</span>")
sources = [
 ["Anthropic", "Introducing Claude Opus 5.6 and Claude Sonnet 5.6 (2026-12-21)", "https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6"],
 ["Claude Platform Docs", "Models overview — 단가·기본 노력", "https://platform.claude.com/docs/en/about-claude/models/overview"],
 ["Claude Platform Docs", "Effort — 단계·기본값", "https://platform.claude.com/docs/en/build-with-claude/effort"],
 ["Artificial Analysis", f"방법론 — {RULER} 벤치·가중치", "https://artificialanalysis.ai/methodology/intelligence-benchmarking"],
 ["xAI", "News — Introducing Grok 5 (2026-12-31)", "https://x.ai/news"],
 ["xAI Docs", "Grok 모델·단가", "https://docs.x.ai/docs/models"],
 ["Artificial Analysis", "모델 순위표", "https://artificialanalysis.ai/leaderboards/models"],
] + [["Artificial Analysis", f"{m['label']} 모델 페이지", AAM + m["slug"]] for m in d["models"]]
prompts = {
 "t1": "첨부한 [파일명].py는 종목 스캐너 모듈이다.\n룰북의 다음 규칙 1개를 새 함수로 반영하라: [규칙 원문].\n\n조건\n- 기존 함수의 시그니처·반환형·기존 규칙 로직은 한 줄도 바꾸지 말 것\n- pytest 단위테스트 5개(정상 2, 경계 2, 예외 1)를 함께 작성\n- 변경 diff와 테스트 실행 결과만 제시",
 "t2": "첨부한 [종목] 재무데이터(최근 8분기)로 기업분석을 작성하라.\n1) 밸류에이션: PER·PBR·EV/EBITDA, 동종 3사 비교\n2) 표면 내러티브 → 숨은 의도 → 게임이론 프레이밍\n3) 가장 강력한 반론을 포함한 Bull 케이스\n4) 한 줄 결론\n\n모든 수치는 첨부 데이터에서만 인용하고 출처 행을 표시하라.",
 "t3": "웹검색으로 '2027년 HBM 공급과잉 리스크'를 리서치하라.\n- 최근 6개월 이내 1차 출처 위주\n- 모든 주장에 원문 링크\n- 반대 시나리오 포함\n- 결론은 3줄",
 "t4": "단일 HTML 파일로 우주선 슈팅 게임을 만들어라.\n- 방향키 이동, 스페이스 발사\n- 적 3종, 충돌판정\n- 점수·레벨업, 게임오버와 재시작\n- requestAnimationFrame 게임 루프\n- 외부 라이브러리 금지",
 "t5": "첨부 CSV(종목·등락률·거래대금)를 읽어 상위 20종목 표와 막대차트를 담은 A4 PDF를 WeasyPrint로 만들고, 텔레그램 봇 API로 지정 채팅에 전송하는 Python 스크립트를 작성하라.\n- 설정은 .env\n- 실패 시 재시도 3회와 로그\n- 실행 방법을 README로",
}
rubric = {
 "t1": [{"k":"run","l":"실행 성공","type":"toggle"},{"k":"keep","l":"기존 규칙·시그니처 보존","type":"slider"},{"k":"edge","l":"엣지케이스 처리","type":"slider"},{"k":"tests","l":"테스트 통과 수 (0–5)","type":"count5"}],
 "t2": [{"k":"errs","l":"수치 오류 개수 (직접 셈)","type":"errors"},{"k":"depth","l":"논리 깊이 (숨은 의도·게임이론)","type":"slider"},{"k":"counter","l":"반론의 강도","type":"slider"},{"k":"closer","l":"한 줄 클로저","type":"slider"}],
 "t3": [{"k":"cite","l":"원문이 확인되는 인용 비율 (%)","type":"pct"},{"k":"fresh","l":"소스 신선도","type":"slider"},{"k":"insight","l":"통찰","type":"slider"}],
 "t4": [{"k":"run","l":"첫 실행 작동","type":"toggle"},{"k":"bugs","l":"버그 수","type":"errors"},{"k":"feel","l":"조작감","type":"slider"},{"k":"visual","l":"비주얼","type":"slider"}],
 "t5": [{"k":"run","l":"첫 실행 성공","type":"toggle"},{"k":"req","l":"요구사항 충족률 (%)","type":"pct"},{"k":"loops","l":"디버깅 왕복 횟수","type":"errors"}],
}
plan = ([["fable52", "high", t, "기준선: Fable 5.2 높음"] for t in T] +
        [["opus56", "high", t, f"대체 후보 (비용 {pct(o56['high']['cost'], f52['high']['cost'])}%)"] for t in T] +
        [["opus56", "low", "t2", "최저 단계로 분석이 충분한가"], ["opus56", "low", "t3", "최저 단계로 리서치가 충분한가"],
         ["opus56", "xhigh", "t1", "고도화 최종본"], ["opus56", "xhigh", "t4", "게임 최종본"],
         ["sonnet56", "high", "t5", "Sonnet 높음으로 스크립트 충분한가"], ["sonnet56", "medium", "t2", "Sonnet 기본값으로 분석이 충분한가"],
         ["astra63", "medium", "t5", "GPT 기본값 교차 확인"], ["sol62", "max", "t2", "GPT 가성비 교차 확인 (API·Codex)"],
         ["haiku55", "max", "t5", "바닥선: 최저가 Claude"], ["fable52", "max", "t3", "최대까지 올릴 가치"]])
planLede = "1–10번이 가장 중요합니다. Fable 5.2 높음을 Opus 5.6 높음이 대체할 수 있는지 5개 업무 전부에서 확인하고, 사용량 체감 칸으로 구독 한도 소모도 함께 기록합니다."
genNote = "같은 노력 단계의 AA 실측끼리 비교. 단계 버튼으로 바꿔 보세요."
X = dict(hero=hero, bigShift=bigShift, reasons=reasons, findings=findings, uncert=uncert, pairs=pairs, effNotes=effNotes,
         newRel=newRel, newIds=[m["id"] for m in d["models"] if (datetime.date.fromisoformat(d["asof"]) - datetime.date.fromisoformat(m["release"])).days <= 45], verdicts=verdicts, support=support,
         supportNote=supportNote, formula=formula, v5note=v5note, sources=sources, prompts=prompts, rubric=rubric, plan=plan,
         planLede=planLede, genNote=genNote, subline=f"실무 5대 업무 기준 · 현존 주요 모델 {len(d['models'])}종 × 노력 단계 = 조합 {sum(len(v) for v in C.values())}개 · 한 잣대(AA 지수 {RULER})",
         credit="stayhungryasi.com · 정보 제공 목적.")

head = open("head6.html", encoding="utf-8").read()
body = open("body6.html", encoding="utf-8").read().replace("{{RULER}}", RULER).replace("{{ASOF}}", d["asof"])
page = head + "\n" + body
page = page.replace("/*__DATA__*/null", json.dumps(d, ensure_ascii=False, separators=(",", ":")), 1)
page = page.replace("/*__TEXT__*/null", json.dumps(X, ensure_ascii=False, separators=(",", ":")), 1)
# --overlay FILE : apply [[public, private], ...] replacements (private artifact build; overlay file is NOT in the public repo)
# --page        : full standalone document for stayhungryasi.com/p/ai-models/ (title, canonical, og)
# --hub         : (legacy) wrap as a full document for an iframe (noindex)
args = sys.argv[1:]
out = "model-effort-matrix.html"
if "--out" in args: out = args[args.index("--out") + 1]
if "--overlay" in args:
    for pub_s, priv_s in json.load(open(args[args.index("--overlay") + 1], encoding="utf-8")):
        page = page.replace(json.dumps(pub_s, ensure_ascii=False)[1:-1], json.dumps(priv_s, ensure_ascii=False)[1:-1]).replace(pub_s, priv_s)
if "--page" in args:
    # standalone page for https://stayhungryasi.com/p/ai-models/ (the hub's BUILT menu, "AI models" page)
    import html as _h
    nm, nc = len(d["models"]), sum(len(v) for v in C.values())
    desc = _h.escape(f"현존 주요 AI 모델 {nm}종 × 노력 단계 = 조합 {nc}개를 Artificial Analysis 지수 {RULER} 한 잣대로 실무 5대 업무에 매핑한 대시보드. 기준일 {d['asof']}, 새 모델이 나오면 갱신.")
    url = "https://stayhungryasi.com/p/ai-models/"
    fav = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230A0B0F'/%3E%3Cpath d='M5 22c7 5 16 4 21-9' stroke='%234FE0EF' stroke-width='2.4' fill='none' stroke-linecap='round'/%3E%3Ccircle cx='26' cy='12' r='3' fill='%234FE0EF'/%3E%3C/svg%3E"
    meta = (f'<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            f'<meta name="description" content="{desc}">\n<link rel="canonical" href="{url}">\n'
            f'<meta property="og:type" content="website">\n<meta property="og:title" content="AI 모델·노력 매트릭스 · stayhungryasi.com">\n'
            f'<meta property="og:description" content="{desc}">\n<meta property="og:url" content="{url}">\n'
            f'<meta name="twitter:card" content="summary">\n<meta name="twitter:site" content="@shaferwineX">\n<meta name="theme-color" content="#0A0B0F">\n'
            f'<link rel="icon" href="{fav}">\n')
    i = page.index("</style>") + len("</style>")
    page = meta + page[:i].replace("<title>AI 모델·노력 매트릭스</title>", "<title>AI 모델·노력 매트릭스 · stayhungryasi.com</title>", 1) + "\n</head>\n<body>\n" + page[i:] + "\n</body>\n</html>\n"
elif "--hub" in args:
    page = '<!doctype html><html><head><meta name="robots" content="noindex"><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>\n' + page + "\n</body></html>\n"
open(out, "w", encoding="utf-8").write(page)
print("built", len(page), "hero", hero)
