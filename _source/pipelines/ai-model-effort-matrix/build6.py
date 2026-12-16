"""Assemble v6 dashboard: data6.json + text (X) + template (old CSS head + body6.html)."""
import json, re, sys
d = json.load(open("data6.json", encoding="utf-8"))
C, R, T = d["cells"], d["rows"], [t["id"] for t in d["tasks"]]
TN = {t["id"]: t["name"] for t in d["tasks"]}
LVK = {"low": "낮음", "medium": "중간", "high": "높음", "xhigh": "엑스트라", "max": "최대"}
LAB = {m["id"]: m["label"].replace("Claude ", "") for m in d["models"]}
def s(m, l, t): return C[m][l]["s"][t]
def cost(m, l): return C[m][l]["cost"]
def tm(m, l): return C[m][l]["time"]
def money(v): return f"${v:.2f}"
def mins(v): return f"{v/60:.1f}분" if v / 60 < 10 else f"{round(v/60)}분"
def nm(m, l): return f"{LAB[m]} {LVK[l]}"
def pct(a, b): return round(a / b * 100)
def wins(a, b):
    w = sum(1 for t in T if s(*a, t) - s(*b, t) >= 0.2); tie = sum(1 for t in T if abs(s(*a, t) - s(*b, t)) < 0.2)
    return w, tie, 5 - w - tie

# ---------------- hero: cheapest Claude combo that is >= current setting on every task
cur = ("fable51", "xhigh")
cands = [(m, l) for m in C for l in C[m] if d["models"][[x["id"] for x in d["models"]].index(m)]["group"] in ("claude", "claudeold")
         and all(s(m, l, t) >= s(*cur, t) for t in T) and cost(m, l) is not None]
to = min(cands, key=lambda x: cost(*x))
hero = {"from": list(cur), "to": list(to)}

f52 = R["fable52"]; o55 = R["opus55"]; f51 = R["fable51"]; a63 = R["astra63"]; neo = R["neon"]
bigShift = (f"<span><b>11/11 이후 바뀐 것 세 가지.</b> ① 12월 11일 나온 <b>GPT-6.3 Astra</b>가 AA 지수 {a63['max']['ii']}로 Fable 5.2 최대({f52['max']['ii']})에 1점 차 2위입니다. "
            f"과제당 비용은 {money(a63['max']['cost'])}로 Fable 5.2 최대({money(f52['max']['cost'])})의 {pct(a63['max']['cost'], f52['max']['cost'])}%이고, 엑스트라({a63['xhigh']['ii']}, {money(a63['xhigh']['cost'])})만으로 Fable 5.2 높음({f52['high']['ii']}, {money(f52['high']['cost'])})과 지수가 같습니다. "
            f"그래서 ‘전 벤더’ 추천에서 코딩 3개 업무(시스템 고도화·게임·프로그램)의 최고품질·가성비가 Astra로 바뀌었습니다. Claude만 놓고 본 추천은 11/11판과 같습니다. "
            f"② Gemini 4 Neon·Hydrogen, GPT-6.2 Sol, MiniMax-M4, Qwen4 Max, GLM-5.4 등 새 모델·새 버전 11종이 들어왔습니다. "
            f"③ Artificial Analysis 지수가 v5.0.1 → v5.0.2로 바뀌었습니다. 벤치 9개와 가중치는 그대로이고, Terminal-Bench 4.0이 4.1(같은 66개 과제, 채점기 교체, 기존 결과 재채점)로 바뀌고 FrontierCode 2.0이 전 모델 재채점됐습니다. "
            f"그래서 같은 모델도 두 벤치 값이 조금 달라졌습니다(예: Fable 5.2 최대 Terminal-Bench 59.6% → {f52['max']['tb4']}%).</span>")

# ---------------- reasons per pick
def why(scope, tid, k):
    r = d["recs"][scope][tid]; m, l = r[k]; top = r["top"]; tc = r["topCombo"]
    base = f"최고점({nm(*tc)}, {top:.1f})의 {pct(s(m,l,tid), top)}%를 과제당 {money(cost(m,l))}로." if [m, l] != list(tc) else f"업무 점수 1위({top:.1f}). 과제당 {money(cost(m,l))}, {mins(tm(m,l))}."
    if k == "speed": base = f"최고점의 {pct(s(m,l,tid), top)}%를 과제당 {mins(tm(m,l))}에."
    return base
def topof(tid): return d["recs"]["claude"][tid]["top"]
EXTRA = {
 "t1": {"quality": f"Fable 5.2는 높음에서 FrontierCode 2.0 {f52['high']['fc']}%·Terminal-Bench 4.1 {f52['high']['tb4']}%로 크게 뛰고, 그 위 단계는 비용만 늘어납니다.",
        "value": "가성비 기준(90%)에서도 같은 조합이 가장 쌉니다.",
        "allValue": f"GPT-6.3 Astra 중간: 과제당 {money(a63['medium']['cost'])}·{mins(a63['medium']['time'])}. Terminal-Bench-Science {a63['medium']['tbsci']}%로 Fable 5.2 최대({f52['max']['tbsci']}%)와 같습니다."},
 "t2": {"quality": f"환각 억제(AA-Omniscience) {f52['max']['omni']}로 측정 모델 중 최고. 단 GDP.pdf(긴 전문 문서)는 {f52['max']['gdppdf']}%로 GPT-6.3 Astra({min(r['gdppdf'] for r in a63.values())}–{max(r['gdppdf'] for r in a63.values())}%)·Gemini 4 Neon({min(r['gdppdf'] for r in neo.values())}–{max(r['gdppdf'] for r in neo.values())}%)보다 낮습니다.",
        "value": f"앱 기본값(중간) 그대로. 환각 억제 {f52['medium']['omni']}로 Opus 5.5 최대({o55['max']['omni']})보다 높습니다.",
        "allValue": f"GPT-6.3 Astra 엑스트라: Fable 5.2 중간({money(f52['medium']['cost'])})보다 싸고 업무 점수도 비슷합니다. 다만 환각 억제는 {a63['xhigh']['omni']}로 Fable 5.2보다 낮습니다."},
 "t3": {"quality": f"HLE-Diamond {f52['max']['hled']}%, CritPt v2 {f52['max']['crit']}%로 리서치 지표는 최대까지 계속 오릅니다.",
        "value": f"중간→높음에서 HLE-Diamond {f52['medium']['hled']}→{f52['high']['hled']}%로 가장 크게 뜁니다."},
 "t4": {"quality": "직접 대응 벤치가 없어 근거가 가장 약한 업무입니다(FrontierCode 비중 45%).",
        "value": f"Fable 5.2 중간은 최고점의 {pct(s('fable52','medium','t4'), topof('t4'))}%로 기준선 아래. 엑스트라 Opus가 Fable 5.2 높음보다 {100-pct(o55['xhigh']['cost'], f52['high']['cost'])}% 쌉니다.",
        "allValue": f"전 벤더 1위는 GPT-6.3 Astra 최대입니다. Terminal-Bench-Science가 {a63['max']['tbsci']}%로 측정 모델 중 가장 높기 때문입니다."},
 "t5": {"quality": f"높음 이후로는 점수가 거의 안 오릅니다(높음 {s('fable52','high','t5'):.1f} → 최대 {s('fable52','max','t5'):.1f}, 비용 ×{f52['max']['cost']/f52['high']['cost']:.1f}).",
        "value": f"Fable 5.2 중간은 최고점의 {pct(s('fable52','medium','t5'), topof('t5'))}%로 기준선에 못 미칩니다.",
        "allValue": f"GPT-6.3 Astra 중간: Claude 가성비 조합(Opus 5.5 엑스트라 {money(o55['xhigh']['cost'])})보다 {100-pct(a63['medium']['cost'], o55['xhigh']['cost'])}% 쌉니다. API·ChatGPT를 쓸 수 있으면 대안."},
}
reasons = {}
for tid in T:
    reasons[tid] = {k: why("claude", tid, k) + " " + EXTRA[tid].get(k, "") for k in ("quality", "value", "speed")}
    reasons[tid]["allValue"] = why("all", tid, "value") + " " + EXTRA[tid].get("allValue", "")

# ---------------- findings
cb = R["carbon"]["high"]; sol = R["sol62"]; ter = R["terra61"]; kimi = R["kimi"]["max"]; em = R["ember11"]["max"]; hk = R["haiku55"]; hy = R["hydrogen"]; ds = R["deepseek"]["max"]
w_sol = wins(("sol62", "max"), ("opus55", "medium"))
w_em = wins(("ember11", "max"), ("haiku55", "max"))
LVS = lambda r, k: " → ".join(str(r[l][k]) for l in ["low","medium","high","xhigh","max"] if l in r)
LVC = lambda r: " → ".join(money(r[l]["cost"]) for l in ["low","medium","high","xhigh","max"] if l in r)
findings = [
 ["v", "검증", f"GPT-6.3 Astra(12/11): 토큰 단가 $8/$40(Fable 5.2와 같음), 5단계 지원, API 기본 중간. AA 지수 {LVS(a63,'ii')}, 과제당 {LVC(a63)}. 같은 지수대에서 Fable 5.2보다 3–4배 싸고, 과제당 시간도 최대 기준 {mins(a63['max']['time'])} vs {mins(f52['max']['time'])}입니다."],
 ["v", "검증", f"Astra와 Fable 5.2는 강점이 갈립니다(둘 다 최대). Fable 5.2가 앞서는 곳: 환각 억제 {f52['max']['omni']} vs {a63['max']['omni']}, HLE-Diamond {f52['max']['hled']}% vs {a63['max']['hled']}%, CritPt v2 {f52['max']['crit']}% vs {a63['max']['crit']}%, AA-Briefcase {f52['max']['brief']} vs {a63['max']['brief']}. Astra가 앞서는 곳: Terminal-Bench 4.1 {a63['max']['tb4']}% vs {f52['max']['tb4']}%, Terminal-Bench-Science {a63['max']['tbsci']}% vs {f52['max']['tbsci']}%, GDP.pdf {a63['max']['gdppdf']}% vs {f52['max']['gdppdf']}%. 그래서 코딩 업무는 Astra, 기업분석·리서치는 Fable 5.2가 1위입니다."],
 ["v", "검증", f"가장 큰 격차는 여전히 환각 억제(AA-Omniscience v1.1): Fable 5.2 {f52['low']['omni']}–{f52['max']['omni']} vs Gemini 4 Neon {neo['low']['omni']}–{neo['xhigh']['omni']}, Opus 5.5 {o55['low']['omni']}–{o55['max']['omni']}, GPT-6.3 Astra {min(r['omni'] for r in a63.values())}–{max(r['omni'] for r in a63.values())}. 숫자를 다루는 기업분석·리서치에서 Fable 5.2가 앞서는 주된 이유입니다."],
 ["v", "검증", f"Fable 5.2의 약점: 긴 전문 문서(GDP.pdf)는 노력을 올릴수록 {f52['low']['gdppdf']}% → {f52['xhigh']['gdppdf']}%로 떨어지고(최대 {f52['max']['gdppdf']}%), Terminal-Bench 4.1도 최대 {f52['max']['tb4']}%로 Kimi K3.1 Pro {kimi['tb4']}%·GPT-6.3 Astra 엑스트라 {a63['xhigh']['tb4']}%·Gemini 4 Carbon 높음 {cb['tb4']}%·Sonnet 5.5 최대 {R['sonnet55']['max']['tb4']}%보다 낮습니다."],
 ["v", "검증", f"Google Gemini 4 Neon(11/18, $3/$15): 엑스트라 지수 {neo['xhigh']['ii']}·과제당 {money(neo['xhigh']['cost'])}로 Carbon 높음({cb['ii']}, {money(cb['cost'])})보다 높고 쌉니다. AutomationBench {neo['xhigh']['auto']}%는 측정 모델 중 최고. Gemini 4 Hydrogen(11/12, $1.50/$7.50)은 엑스트라 {hy['xhigh']['ii']}·{money(hy['xhigh']['cost'])}."],
 ["v", "검증", f"OpenAI 가성비: GPT-6.2 Sol 최대(11/17, 지수 {sol['max']['ii']}, {money(sol['max']['cost'])})가 Opus 5.5 중간({o55['medium']['ii']}, {money(o55['medium']['cost'])})보다 5개 업무 중 {w_sol[0]}개에서 높고 비용은 {pct(sol['max']['cost'], o55['medium']['cost'])}%입니다. GPT-6.1 Terra 최대는 {ter['max']['ii']}·{money(ter['max']['cost'])}."],
 ["v", "검증", f"경량급: Meta Muse Ember 1.1(12/8, $0.07/$0.35)이 지수 {em['ii']}·과제당 {money(em['cost'])}로 Claude Haiku 5.5 최대({hk['max']['ii']}, {money(hk['max']['cost'])})보다 지수가 높고 비용은 {pct(em['cost'], hk['max']['cost'])}%입니다. 업무 점수는 {w_em[0]}개 우위·{w_em[1]}개 동급·{w_em[2]}개 열위."],
 ["v", "검증", f"오픈 웨이트 1위는 여전히 Kimi K3.1 Pro(지수 {kimi['ii']}, {money(kimi['cost'])}). Terminal-Bench 4.1 {kimi['tb4']}%는 전체 측정 모델 중 최고지만 과제당 {mins(kimi['time'])}이 걸려 가장 느린 축입니다. DeepSeek V4.1 Flash는 1214 버전(12/14)으로 바뀌며 지수 33 → {ds['ii']}로 올랐습니다(같은 이름의 새 버전)."],
 ["v", "검증", f"Sonnet 5.5는 곡선이 가장 가파릅니다: 지수 {LVS(R['sonnet55'],'ii')}. 최대는 과제당 {money(R['sonnet55']['max']['cost'])}로 Opus 5.5 최대({money(o55['max']['cost'])})와 비슷한데 점수는 낮습니다."],
 ["x", "정정", f"11/11판의 전 벤더 가성비 1위(시스템 고도화: Gemini 4 Carbon 높음, 프로그램 개발: GPT-6 Astra 엑스트라)는 이제 GPT-6.3 Astra 중간({money(a63['medium']['cost'])})입니다. 게임·프로그램 개발의 전 벤더 1위도 Fable 5.2 최대에서 GPT-6.3 Astra 최대로 바뀌었습니다."],
 ["x", "정정", f"v5.0.2 재채점으로 같은 모델의 Terminal-Bench 값이 바뀌었습니다(Fable 5.2 최대 59.6 → {f52['max']['tb4']}%, Sonnet 5.5 최대 63.6 → {R['sonnet55']['max']['tb4']}%, Kimi K3.1 Pro 67.2 → {kimi['tb4']}%). 모델이 바뀐 게 아니라 채점기가 바뀐 것입니다. Claude Haiku 5.5는 과제당 비용이 다시 측정돼 최대 $0.41 → {money(hk['max']['cost'])}로 올랐습니다(토큰 단가는 그대로)."],
]
uncert = [
 ["Fable 5.2 우위의 상당 부분은 환각 억제 점수입니다", f"기업분석·리서치 가중치의 25–30%가 AA-Omniscience이고, 여기서 Fable 5.2({f52['low']['omni']}–{f52['max']['omni']})와 GPT-6.3 Astra({min(r['omni'] for r in a63.values())}–{max(r['omni'] for r in a63.values())})의 차이가 가장 큽니다. 코딩 3개 업무는 이미 Astra가 앞섭니다. ‘모르면 모른다고 하는 성향’이 실제 업무에서 얼마나 중요한지가 결론을 좌우합니다.", "실측 #2·#3·#7·#8·#16"],
 ["구독 사용량은 API 비용과 다릅니다", "과제당 비용은 AA가 API로 잰 값입니다. 앱에서 쓰면 구독 주간 한도로 소모되고, 그 소모 속도는 API 비용과 비례한다는 보장이 없습니다.", "실측 #1–10 (사용량 체감 칸)"],
 ["업무 매핑은 제 판단입니다", "AA v5의 9개 벤치를 5대 업무에 가중합했습니다. 게임 개발은 직접 대응 벤치가 없어 가장 약하고, 한국어·국내 종목 맥락은 어느 벤치도 재지 않습니다.", "실측 #2·#3·#7·#8·#11·#12"],
 ["새 모델은 측정 초기입니다", f"GPT-6.3 Astra(12/11)·DeepSeek V4.1 Flash 1214(12/14)는 출시 직후 측정값입니다. Astra의 ‘Persistent’ 모드(지수 63, 과제당 $18.53)는 노력 단계가 아니라서 뺐습니다. Haiku 5.5 비용이 크게 오른 이유는 AA 페이지에서 확인하지 못했습니다.", "실측 #16·#18"],
]
# ---------------- crossover pairs
PAIRS_RAW = [
 (("fable52", "low"), ("fable51", "xhigh"), "현재 설정을 대체할 수 있나"),
 (("fable52", "medium"), ("opus55", "high"), "앱 기본값 vs Opus 권장 기본"),
 (("fable52", "high"), ("opus55", "max"), "Fable 5.2 높음이 Opus 최대를 대체하나"),
 (("opus55", "xhigh"), ("fable52", "medium"), "Opus를 올릴까, Fable을 기본으로 쓸까"),
 (("sonnet55", "xhigh"), ("opus55", "high"), "Sonnet 엑스트라 vs Opus 높음"),
 (("astra63", "max"), ("fable52", "max"), "GPT 1위 vs Claude 1위"),
 (("astra63", "medium"), ("fable52", "medium"), "기본값 대 기본값: Astra vs Fable 5.2"),
 (("neon", "xhigh"), ("fable52", "high"), "구글 신작 vs Fable 5.2 높음"),
 (("sol62", "max"), ("opus55", "medium"), "GPT 가성비 vs Opus 기본값"),
 (("sol62", "max"), ("fable52", "low"), "GPT 가성비 vs Fable 5.2 최저"),
 (("kimi", "max"), ("opus55", "medium"), "오픈 웨이트 1위 vs Opus 기본값"),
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
 "fable52": f"지수가 가장 크게 뛰는 구간은 중간→높음(+{gain('fable52','medium','high')}, 비용 ×{f52['high']['cost']/f52['medium']['cost']:.1f})이고, 엑스트라는 높음과 지수가 같습니다.",
 "opus55": f"엑스트라에서 지수 +{gain('opus55','high','xhigh')}(비용 ×{o55['xhigh']['cost']/o55['high']['cost']:.1f}). Terminal-Bench 4.1은 엑스트라 {o55['xhigh']['tb4']}%에서 멈춥니다.",
 "sonnet55": "낮음·중간은 다른 모델의 낮음보다도 약해, Sonnet은 엑스트라 이상에서만 쓸 만합니다.",
 "fable51": f"최대(지수 {f51['max']['ii']})가 엑스트라({f51['xhigh']['ii']})보다 낮은 과잉사고 구간이 있습니다. CritPt v2는 {f51['xhigh']['crit']}% → {f51['max']['crit']}%로 떨어집니다.",
 "haiku55": f"최대에서도 Terminal-Bench 4.1 {hk['max']['tb4']}%라 코딩 에이전트 주력으로는 부족합니다.",
 "astra63": f"낮음→중간 구간에서 지수가 {gain('astra63','low','medium')}점 올라 가장 크게 뛰고, 최대는 엑스트라보다 비용 ×{a63['max']['cost']/a63['xhigh']['cost']:.1f}에 지수 +{gain('astra63','xhigh','max')}뿐입니다.",
 "sol62": f"최대(과제당 {money(sol['max']['cost'])})까지 올려도 Claude Opus 5.5 중간({money(o55['medium']['cost'])})보다 쌉니다.",
 "terra61": f"최대에서 지수가 {ter['xhigh']['ii']} → {ter['max']['ii']}로 크게 뛰지만 비용도 ×{ter['max']['cost']/ter['xhigh']['cost']:.1f}입니다.",
 "neon": f"높음→엑스트라는 지수 +{gain('neon','high','xhigh')}에 비용 ×{neo['xhigh']['cost']/neo['high']['cost']:.1f}입니다. 높음이 가성비 지점.",
 "hydrogen": f"중간→높음 구간에서 지수가 {gain('hydrogen','medium','high')}점 올라 가장 크게 뜁니다.",
 "minimax4": f"낮음~엑스트라는 지수 {R['minimax4']['low']['ii']}–{R['minimax4']['xhigh']['ii']}로 거의 같고 최대에서만 {R['minimax4']['max']['ii']}입니다.",
}
AAM = "https://artificialanalysis.ai/models/"
newRel = [
 ["2026-12-14", "DeepSeek V4.1 Flash 1214 (오픈 웨이트)", f"$0.30/$1.20, AA {ds['ii']}(1017판 33)", AAM + "deepseek-v4-1-flash"],
 ["2026-12-11", "GPT-6.3 Astra", f"$8/$40, AA 최대 {a63['max']['ii']} · {money(a63['max']['cost'])}, 전체 2위", AAM + "gpt-6-3-astra"],
 ["2026-12-08", "Meta Muse Ember 1.1", f"$0.07/$0.35, AA {em['ii']} · 과제당 {money(em['cost'])}", AAM + "muse-ember-1-1"],
 ["2026-12-03", "MiniMax-M4", f"$0.80/$3.10, AA 최대 {R['minimax4']['max']['ii']}", AAM + "minimax-m4"],
 ["2026-12-02", "GLM-5.4 (Z AI)", f"$1.40/$4.40, AA 최대 {R['glm54']['max']['ii']}", AAM + "glm-5-4"],
 ["2026-12-01", "Amazon Ergo (오픈 웨이트)", f"$1/$3, AA {R['ergo']['max']['ii']}", AAM + "amazon-ergo"],
 ["2026-11-30", "Step 5 (StepFun)", f"$1/$2.70, AA {R['step5']['max']['ii']}", AAM + "step-5"],
 ["2026-11-18", "Google Gemini 4 Neon", f"$3/$15, AA 엑스트라 {neo['xhigh']['ii']} · {money(neo['xhigh']['cost'])}", AAM + "gemini-4-neon"],
 ["2026-11-17", "GPT-6.2 Sol", f"$2/$10, AA 최대 {sol['max']['ii']} · {money(sol['max']['cost'])}", AAM + "gpt-6-2-sol"],
 ["2026-11-16", "Qwen4 Max (Alibaba)", f"$1.50/$4.50, AA {R['qwen4']['max']['ii']}", AAM + "qwen4-max"],
 ["2026-11-12", "Google Gemini 4 Hydrogen", f"$1.50/$7.50, AA 엑스트라 {hy['xhigh']['ii']} · {money(hy['xhigh']['cost'])}", AAM + "gemini-4-hydrogen"],
 ["2026-11-09", "Claude Fable 5.2 · Mythos 5.2", f"$8/$40, AA 지수 1위({f52['max']['ii']}). Mythos 5.2는 검증된 기관만, AA 미측정", "https://www.anthropic.com/claude-fable-and-mythos-5-2"],
]
verdicts = [
 ["Claude Fable 5.1", "없음", f"Fable 5.2가 같은 단계 5개 전부에서 AA 지수가 높고({', '.join(f'{LVK[l]} {f51[l][chr(105)+chr(105)]}→{f52[l][chr(105)+chr(105)]}' for l in ['low','medium','high','xhigh','max'])}), 토큰 단가도 20% 낮음."],
 ["Claude Opus 5", "없음", f"v5 기준 최대 지수 {R['opus5']['max']['ii']} vs Opus 5.5 최대 {o55['max']['ii']}, 과제당 {money(R['opus5']['max']['cost'])} vs {money(o55['max']['cost'])}."],
 ["Claude Fable 5", "없음", "v5 지수 미측정(AA가 Opus 4.8로 대체 실행). 옛 지수(v4.3) 50으로 Fable 5.1보다 낮았음."],
 ["Claude Opus 4.8 · 4.7 · 4.6 · Opus 3", "없음", "v5 지수 미측정. 옛 지수 기준 42 · 41(추정) · 32(추정) · 9(추정)."],
 ["Claude Sonnet 5 · Sonnet 4.6", "없음", "v5 지수 미측정. 옛 지수 38 · 30으로 Sonnet 5.5(옛 지수 56)에 크게 뒤짐."],
 ["Claude Haiku 4.5", "없음", "Haiku 5.5가 토큰 단가 90% 저렴($0.10/$0.50, 10만 토큰 이하). Anthropic 문서상 퇴역 예정일(10/15 이후)은 지났지만 아직 사용 가능으로 표시."],
]
support = [
 ["Fable 5.2", ["low","medium","high","xhigh","max"], "높음", "중간", "$8 / $40"],
 ["Opus 5.5", ["low","medium","high","xhigh","max"], "중간", "미확인", "$4 / $20"],
 ["Sonnet 5.5", ["low","medium","high","xhigh","max"], "높음", "중간", "$2 / $10"],
 ["Haiku 5.5", ["low","medium","high","xhigh","max"], "중간", "미확인", "$0.10 / $0.50"],
 ["Fable 5.1", ["low","medium","high","xhigh","max"], "높음", "중간", "$10 / $50"],
 ["Opus 4.6 · Sonnet 4.6", ["low","medium","high","max"], "높음", "—", "$5/$25 · $3/$15"],
 ["Haiku 4.5", [], "노력 미지원", "—", "$1 / $5"],
]
supportNote = "API 기본값은 Anthropic 노력 문서(11/11), 앱 기본값은 각 모델 발표문 기준. Fable은 출시 프로모션으로 Pro·Team 표준 좌석 주간 사용 한도의 최대 50%까지 쓸 수 있습니다(Anthropic 발표). 단계명은 영문 도움말 ‘Extra high (xhigh)’, 한국어 도움말 ‘매우 높음(xhigh)’, 앱 화면은 ‘엑스트라’입니다."
formula = [
 "벤치 원점수를 백분율로 통일: AA-Briefcase Elo는 (Elo − 500) ÷ 20, AA-Omniscience 음수는 0.",
 "벤치마다 측정된 모든 모델·노력 조합 중 최고값을 10으로 정규화.",
 "업무 점수 = 정규화 점수의 업무별 가중합(가중치는 위 표).",
 "모든 점수는 AA Intelligence Index v5.0.2가 그 모델·노력 조합을 직접 잰 값에서만 나옵니다. 다른 모델 곡선을 빌리거나 보간한 값은 없습니다(10/24판과 다른 점).",
 "추천: 최고품질 = 최고점의 97% 이상 중 과제당 비용 최소, 가성비 = 90% 이상 중 비용 최소, 속도 = 75% 이상 중 과제당 시간 최소. ‘Claude’ 추천은 Claude 모델만, ‘전 벤더’는 전부를 후보로 씁니다.",
 "과제당 비용·시간은 AA가 지수 전체 과제를 돌릴 때의 평균입니다. 구독 앱의 사용량 소모와 비례한다는 보장은 없습니다.",
 "GPT-6.3 Astra의 Persistent 모드는 노력 단계가 아니라서 뺐습니다. Claude Fable 5.1·Opus 5는 AA 순위표에서 빠졌지만(후속 모델로 대체) 모델 페이지에 v5.0.2 값이 있어 그대로 실었습니다.",
]
v5note = ("<span><b>왜 10/24판과 숫자가 다른가.</b> Artificial Analysis가 10월 27일 지수를 v5로 바꿨습니다(현재 v5.0.2). "
          "빠진 벤치: GDPval-AA·SciCode·AA-LCR·HLE. 새로 들어온 벤치: FrontierCode 2.0·Terminal-Bench-Science 0.1·HLE-Diamond. 바뀐 벤치: CritPt → CritPt v2(Hard), AA-Omniscience → v1.1, Terminal-Bench 4.0 → 4.1(v5.0.2, 12월; 기존 결과 재채점, FrontierCode 2.0도 재채점). "
          "과제 구성이 달라 같은 모델도 지수와 과제당 비용이 바뀌었습니다. 이 대시보드는 v5 벤치만으로 업무 매핑을 새로 짰습니다. "
          "또 v5에선 CursorBench·FrontierCode 1.1 같은 공급사 자체 측정값을 쓰지 않습니다. FrontierCode 2.0을 AA가 직접 재기 때문입니다.</span>")
sources = [
 ["Anthropic", "Claude Fable 5.2 and Mythos 5.2 (2026-11-09)", "https://www.anthropic.com/claude-fable-and-mythos-5-2"],
 ["Claude Platform Docs", "Pricing — Fable 5.2 $8/$40", "https://platform.claude.com/docs/en/about-claude/pricing"],
 ["Claude Platform Docs", "Effort — 단계·기본값", "https://platform.claude.com/docs/en/build-with-claude/effort"],
 ["Claude Platform Docs", "Models overview", "https://platform.claude.com/docs/en/about-claude/models/overview"],
 ["Claude Platform Docs", "Model deprecations", "https://platform.claude.com/docs/en/about-claude/model-deprecations"],
 ["Artificial Analysis", "Intelligence Index v5 발표 (2026-10-27)", "https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v5"],
 ["Artificial Analysis", "방법론 — v5.0.2 벤치·가중치", "https://artificialanalysis.ai/methodology/intelligence-benchmarking"],
 ["Artificial Analysis", "모델 순위표", "https://artificialanalysis.ai/leaderboards/models"],
 ["Artificial Analysis", "Fable 5.2 vs Opus 5.5 (최대)", "https://artificialanalysis.ai/models/comparisons/claude-fable-5-2-vs-claude-opus-5-5"],
 ["Artificial Analysis", "Opus 5.5 · Sonnet 5.5 · Fable 5.1 · Haiku 5.5 노력별 비교 페이지", "https://artificialanalysis.ai/models/comparisons/claude-opus-5-5-low-vs-claude-opus-5-5-xhigh"],
 ["Artificial Analysis", "GPT-6.3 Astra 모델 페이지 (노력별)", "https://artificialanalysis.ai/models/gpt-6-3-astra"],
 ["Artificial Analysis", "GPT-6.2 Sol 모델 페이지 (노력별)", "https://artificialanalysis.ai/models/gpt-6-2-sol"],
 ["Artificial Analysis", "Gemini 4 Neon · Hydrogen 모델 페이지", "https://artificialanalysis.ai/models/gemini-4-neon"],
 ["Artificial Analysis", "Gemini 4 Carbon vs Argon", "https://artificialanalysis.ai/models/comparisons/gemini-4-carbon-vs-gemini-4-argon"],
 ["Artificial Analysis", "Muse Wonder Full vs Kimi K3.1 Pro", "https://artificialanalysis.ai/models/comparisons/muse-wonder-full-vs-kimi-k3-1-pro"],
 ["OpenAI Developers", "GPT-6.1 Terra 모델 문서", "https://developers.openai.com/api/docs/models/gpt-6.1-terra"],
 ["OpenAI Developers", "API Pricing", "https://developers.openai.com/api/docs/pricing"],
 ["OpenAI", "GPT-6.1 Terra 시스템 카드 부록", "https://deploymentsafety.openai.com/gpt-6-1-terra"],
 ["Google", "Introducing Gemini 4 Carbon", "https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-carbon/"],
 ["Artificial Analysis", "Muse Ember 1.1 모델 페이지", "https://artificialanalysis.ai/models/muse-ember-1-1"],
 ["Tencent", "Tencent launches Hy4", "https://www.tencent.com/tencent-launches-hy4-joining-the-ranks-of-the-worlds-leading-open-source-ai-models/"],
 ["Mistral", "Mistral Large 4 open weights", "https://mistral.ai/news/mistral-large-4-oss/"],
 ["Opper", "모델 출시 일지 (출시일 교차 확인)", "https://opper.ai/model-releases"],
]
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
plan = ([["fable51", "xhigh", t, "기준선: Fable 5.1 엑스트라"] for t in T] +
        [["fable52", "low", t, f"대체 후보 (비용 {pct(f52['low']['cost'], f51['xhigh']['cost'])}%)"] for t in T] +
        [["fable52", "medium", "t2", "앱 기본값으로 분석이 충분한가"], ["fable52", "medium", "t3", "앱 기본값으로 리서치가 충분한가"],
         ["fable52", "high", "t1", "고도화 최종본"], ["fable52", "high", "t4", "게임 최종본"],
         ["opus55", "xhigh", "t5", "Opus 엑스트라가 Fable 5.2를 대신하나"], ["opus55", "high", "t2", "Opus 권장 기본 vs Fable 5.2"],
         ["sonnet55", "xhigh", "t5", "Sonnet 엑스트라로 스크립트 충분한가"], ["sol62", "max", "t2", "GPT 가성비 교차 확인 (API·Codex)"],
         ["haiku55", "max", "t5", "바닥선: 최저가 Claude"], ["fable52", "max", "t3", "최대까지 올릴 가치"]])
planLede = "1–10번이 가장 중요합니다. Fable 5.1 엑스트라 설정을 Fable 5.2 낮음이 대체할 수 있는지 5개 업무 전부에서 확인하고, 사용량 체감 칸으로 구독 한도 소모도 함께 기록합니다."
genNote = "같은 노력 단계의 AA 실측끼리 비교. 단계 버튼으로 바꿔 보세요."
X = dict(hero=hero, bigShift=bigShift, reasons=reasons, findings=findings, uncert=uncert, pairs=pairs, effNotes=effNotes,
         newRel=newRel, newIds=["astra63", "sol62", "neon", "hydrogen", "ember11", "minimax4", "qwen4", "glm54", "deepseek", "step5", "ergo"], verdicts=verdicts, support=support,
         supportNote=supportNote, formula=formula, v5note=v5note, sources=sources, prompts=prompts, rubric=rubric, plan=plan,
         planLede=planLede, genNote=genNote, subline=f"실무 5대 업무 기준 · 현존 주요 모델 {len(d['models'])}종 × 노력 단계 = 조합 {sum(len(v) for v in C.values())}개 · 한 잣대(AA 지수 v5.0.2)",
         credit="stayhungryasi.com · 정보 제공 목적.")

head = open("head6.html", encoding="utf-8").read()
body = open("body6.html", encoding="utf-8").read()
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
    desc = _h.escape(f"현존 주요 AI 모델 {nm}종 × 노력 단계 = 조합 {nc}개를 Artificial Analysis 지수 v5.0.2 한 잣대로 실무 5대 업무에 매핑한 대시보드. 기준일 {d['asof']}, 매월 갱신.")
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
