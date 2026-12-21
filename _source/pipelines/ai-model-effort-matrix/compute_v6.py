"""One yardstick for every model = Artificial Analysis Intelligence Index (version in rows.json, written by fetch_aa.py).
Every scored combo is an AA measurement of that exact model+effort variant. Task scores = weighted mapping [추정]."""
import json
SRC = json.load(open("rows.json", encoding="utf-8"))
ROWS, MODELS, ASOF, RULER = SRC["rows"], SRC["models"], SRC["asof"], SRC["ruler"]
LV = ["low", "medium", "high", "xhigh", "max"]
MD = {k: (k, m["label"], m["vendor"], m["group"]) for k, m in MODELS.items()}

TASKS = [
 ("t1", "시스템 고도화", {"tb4": .35, "fc": .35, "auto": .20, "omni": .10}),
 ("t2", "기업분석",       {"brief": .30, "omni": .25, "gdppdf": .20, "hled": .15, "auto": .10}),
 ("t3", "리서치",         {"omni": .30, "hled": .30, "phys": .15, "brief": .15, "gdppdf": .10}),
 ("t4", "게임 개발",      {"fc": .45, "tb4": .35, "tbsci": .20}),
 ("t5", "프로그램 개발",  {"fc": .40, "tb4": .40, "auto": .20}),
]
BENCH = [  # key, name, unit, why, AA weight in the index
 ("brief", "AA-Briefcase (Elo)", "Elo", "실제 지식업무 산출물(보고서·분석) 블라인드 비교", 15),
 ("auto", "AutomationBench-AA v1.5", "%", "여러 앱을 잇는 업무 자동화", 5),
 ("gdppdf", "GDP.pdf v1.1", "%", "긴 전문 문서(PDF) 읽고 답하기", 5),
 ("fc", "FrontierCode 2.0", "%", "범위 밖 수정 없이 병합 가능한 코드", 15),
 ("tb4", "Terminal-Bench 4.1", "%", "장시간 터미널 에이전트 작업 완수", 10),
 ("tbsci", "Terminal-Bench-Science 0.1", "%", "과학 계산·시뮬레이션 에이전트", 15),
 ("phys", "FrontierPhysics", "%", "논문 수준 물리 연구를 끝까지 수행", 10),
 ("omni", "AA-Omniscience v1.1", "점", "모르면 모른다고 하는 정도(환각 억제, 순점수)", 15),
 ("hled", "HLE-Diamond", "%", "최고 난도 전문 지식 문제", 10),
]
BK = [b[0] for b in BENCH]

def pct(b, v):
    if v is None: return None
    if b == "brief": return (v - 500) / 20.0
    if b == "omni": return max(0.0, float(v))
    return float(v)

combos = []
for mid, rows in ROWS.items():
    for lv, r in rows.items():
        combos.append((mid, lv, r))
best = {b: max(pct(b, r[b]) for _, _, r in combos if r.get(b) is not None) for b in BK}

def score(r, tw):
    return sum(w * pct(b, r[b]) / best[b] * 10 for b, w in tw.items())

cells = {}
for mid, lv, r in combos:
    cells.setdefault(mid, {})
    cells[mid][lv] = {"s": {t[0]: round(score(r, t[2]), 2) for t in TASKS}, "cost": r["cost"], "time": r["time"], "ii": r["ii"]}

def pool(group_filter):
    return [(mid, lv, c) for mid, d in cells.items() for lv, c in d.items() if group_filter(MD[mid][3])]

def picks(pl, tid):
    withcost = [x for x in pl if x[2]["cost"] is not None]
    top = max(x[2]["s"][tid] for x in pl)
    topc = max(pl, key=lambda x: x[2]["s"][tid])
    q = min([x for x in withcost if x[2]["s"][tid] >= .97 * top], key=lambda x: x[2]["cost"])
    v = min([x for x in withcost if x[2]["s"][tid] >= .90 * top], key=lambda x: x[2]["cost"])
    sp = min([x for x in pl if x[2]["s"][tid] >= .75 * top and x[2]["time"]], key=lambda x: x[2]["time"])
    return {"top": round(top, 2), "topCombo": topc[:2], "quality": q[:2], "value": v[:2], "speed": sp[:2]}

recs = {"claude": {}, "all": {}}
for tid, *_ in TASKS:
    recs["claude"][tid] = picks(pool(lambda g: g in ("claude", "claudeold")), tid)
    recs["all"][tid] = picks(pool(lambda g: True), tid)

# per-model effort ladders (models with >=3 measured levels)
ladders = {}
for mid, d in cells.items():
    lvs = [l for l in LV if l in d]
    if len(lvs) < 3: continue
    t = {}
    for tid, *_ in TASKS:
        s = [d[l]["s"][tid] for l in lvs]; mx = max(s)
        first = lambda th: lvs[next(i for i, v in enumerate(s) if v >= th * mx)]
        t[tid] = {"s": s, "max": mx, "argmax": lvs[s.index(mx)], "p97": first(.97), "p90": first(.90), "p75": first(.75)}
    ladders[mid] = {"levels": lvs, "tasks": t}

models = [{"id": k, "label": m["label"], "vendor": m["vendor"], "group": m["group"], "price": m["price"], "open": m["open"], "release": m["release"],
           "appDefault": m["appDefault"], "apiDefault": m["apiDefault"], "note": m["note"], "slug": m["slug"], "supersededBy": m["supersededBy"],
           "levels": [l for l in LV if l in ROWS[k]]} for k, m in MODELS.items()]

out = {"asof": ASOF, "ruler": RULER, "levels": LV, "benches": [dict(k=b[0], name=b[1], unit=b[2], why=b[3], w=b[4]) for b in BENCH],
       "tasks": [dict(id=t[0], name=t[1], weights=t[2]) for t in TASKS], "models": models, "rows": ROWS, "best": best,
       "cells": cells, "recs": recs, "ladders": ladders}
# hero: what the reference setting costs after switching to the cheapest Claude combination that is at least as good on every task
REF = ("fable52", "high")   # Fable 5.2 at its API default; pick a new one when AA stops measuring it
ok = [(m, l) for m, l, c in pool(lambda g: g in ("claude", "claudeold")) if c["cost"] is not None
      and all(c["s"][t[0]] >= cells[REF[0]][REF[1]]["s"][t[0]] for t in TASKS)]
out["hero"] = {"from": list(REF), "to": list(min(ok, key=lambda x: cells[x[0]][x[1]]["cost"]))}
json.dump(out, open("data6.json", "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    for tid, name, _ in TASKS:
        print(tid, name, "CLAUDE", recs["claude"][tid], "\n      ALL", recs["all"][tid])
    print()
    for mid in cells:
        print(f"{mid:9}", " ".join(f"{lv[:3]}:" + ",".join(f"{c['s'][t[0]]:.1f}" for t in TASKS) + f" ${c['cost']}" for lv, c in cells[mid].items()))
