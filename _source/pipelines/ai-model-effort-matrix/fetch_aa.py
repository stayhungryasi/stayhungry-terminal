#!/usr/bin/env python3
"""Read every model x effort row from Artificial Analysis and tell whether the hub page needs a new edition.

  python3 fetch_aa.py --check   # compare AA with the last published edition (aa_state.json). Writes nothing.
                                # exit 0 = nothing new, 10 = publish a new edition, 1 = could not read AA
  python3 fetch_aa.py           # fetch all rows -> rows.json + aa_state.json (then compute_v6.py, build6.py, ...)

AA pages embed their data as Next.js JSON. The leaderboard has every current variant; model pages add time, token counts and
superseded models. Every benchmark value is read from both pages and must match exactly, otherwise nothing is written.
registry.json maps AA slugs to our ids and hand-written notes; a new release that qualifies is added to it automatically.
Rules: a release is listed when AA has measured all nine index benchmarks and its best level is at index >= MIN_II, or it is already
in the registry. Non-reasoning, minimal and "Persistent" variants are not effort levels and are left out.
"""
import datetime, json, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://artificialanalysis.ai"
MIN_II = 30
LV = ["low", "medium", "high", "xhigh", "max"]
VENDOR = {"Kimi": "Moonshot", "SpaceXAI": "xAI", "SpaceX": "xAI", "Z.ai": "Z AI"}
GROUP = {"Anthropic": "claude", "OpenAI": "openai", "Google": "google", "Meta": "meta"}
# our key -> (leaderboard score key, model-page key, scale)
FIELDS = {
    "brief": ("aa-briefcase", None, 1), "auto": ("automationbench-aa", "automationbenchPartialScore", 100),
    "gdppdf": ("gdp-pdf", "gdpPdfAllPass", 100), "fc": ("frontiercode-2-0", "frontiercode20", 100),
    "tb4": ("terminalbench-4-1", "terminalBench41", 100), "tbsci": ("terminal-bench-science", "terminalBenchScience", 100),
    "phys": ("frontierphysics", "frontierphysics", 100), "hled": ("hle-diamond", "hleDiamond", 100),
}


def get(path):
    for i in range(4):
        try:
            req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0 (compatible; model-matrix)"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read().decode("utf-8")
        except Exception as e:
            err = e
            time.sleep(2 ** (i + 1))
    raise SystemExit(f"cannot read {path}: {err}")


def flight(html):
    """Text of the Next.js data stream embedded in a page."""
    return "".join(json.loads('"' + m + '"') for m in re.findall(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', html, re.S))


def objects(text, need):
    dec, out = json.JSONDecoder(), {}
    for m in re.finditer(r'\{"id":"', text):
        try:
            o, _ = dec.raw_decode(text, m.start())
        except ValueError:
            continue
        if need in o and isinstance(o.get("release"), dict):
            out.setdefault(o["id"], o)
    return list(out.values())


def leaderboard():
    objs = objects(flight(get("/leaderboards/models")), "scores")
    if len(objs) < 50:
        raise SystemExit(f"leaderboard: only {len(objs)} models found, page layout changed?")
    return objs


def ruler():
    text = re.sub(r"<[^>]+>", " ", get("/methodology/intelligence-benchmarking"))
    m = re.search(r"Intelligence Index\s+(v\d+(?:\.\d+)*)\s+incorporates\s+\d+\s+evaluations:\s*(.+?)\.\s+Our", re.sub(r"\s+", " ", text))
    if not m:
        raise SystemExit("methodology page: index version not found")
    return m.group(1), m.group(2)


def level(o):
    """Effort level of a variant, None = not an effort level (non-reasoning, minimal, persistent)."""
    suffix = (o.get("suffix") or "").split(",")[0].strip().lower()
    if suffix in LV:
        return suffix
    return "max" if suffix == "" and o.get("isReasoning") else None


def vname(o):
    """Variant name without the effort suffix: shows silent version swaps such as 'DeepSeek V4.1 Flash 1214'."""
    return re.sub(r"\s*\([^)]*\)\s*$", "", o["name"])


def measured(o):
    s = o.get("scores") or {}
    return o.get("intelligenceIndex") is not None and o.get("omniscience") is not None and all(s.get(v[0]) is not None for v in FIELDS.values())


def priced(o):
    """A level AA has scored but not priced yet cannot be compared. It counts as new once the cost appears."""
    return o.get("price1mInputTokens") is None or o.get("intelligenceIndexCostPerTask") is not None


def group_releases(lb):
    rel = {}
    for o in lb:
        lv = level(o)
        if lv and measured(o) and priced(o) and "persistent" not in o["name"].lower():
            rel.setdefault(o["release"]["slug"], {})[lv] = o
    return rel


def state_of(ver, evals, rel):
    return {"ruler": ver, "evaluations": evals, "releases": {
        slug: {"name": vname(next(iter(v.values()))), "vendor": next(iter(v.values()))["modelCreatorName"],
               "price": [next(iter(v.values())).get("price1mInputTokens"), next(iter(v.values())).get("price1mOutputTokens")],
               "index": {l: round(v[l]["intelligenceIndex"], 1) for l in LV if l in v},
               "timed": all(v[l].get("intelligenceIndexTimePerTask") for l in v)}
        for slug, v in sorted(rel.items())}}


def compare(old, new, registry):
    """(reasons to publish, things worth knowing)"""
    why, info = [], []
    if old["ruler"] != new["ruler"] or old["evaluations"] != new["evaluations"]:
        why.append(f"ruler: {old['ruler']} -> {new['ruler']} ({new['evaluations']})")
    for slug, n in new["releases"].items():
        o, best = old["releases"].get(slug), max(n["index"].values())
        listed = slug in registry
        if o is None:
            (why if best >= MIN_II or listed else info).append(f"new model: {n['name']} ({n['vendor']}), index {best} {slug}")
            continue
        if not (listed or best >= MIN_II):
            continue
        if o["name"] != n["name"]: why.append(f"new version: {o['name']} -> {n['name']} {slug}")
        if o["price"] != n["price"]: why.append(f"price: {n['name']} {o['price']} -> {n['price']} {slug}")
        if set(n["index"]) - set(o["index"]): why.append(f"new effort levels: {n['name']} {sorted(set(n['index']) - set(o['index']))} {slug}")
        moved = {l: (o["index"][l], v) for l, v in n["index"].items() if l in o["index"] and abs(v - o["index"][l]) >= 2}
        if moved: why.append(f"index re-measured: {n['name']} {moved} {slug}")
        if n["timed"] and not o["timed"]: why.append(f"time per task now measured: {n['name']} {slug}")
    for slug in old["releases"]:
        if slug not in new["releases"] and slug in registry:
            info.append(f"left the leaderboard: {old['releases'][slug]['name']} {slug}")
    return why, info


def page_rows(slug):
    out = {}
    for o in objects(flight(get(f"/models/{slug}")), "intelligenceIndex"):
        if o["release"]["slug"] == slug and level(o) and "persistent" not in o["name"].lower() and "intelligenceIndexOutputTokensPerTask" in o:
            out[level(o)] = o
    return out


def make_row(p, lb):
    """One row from the model page (p); lb = the same variant on the leaderboard, None for superseded models."""
    r = {"ii": round(p["intelligenceIndex"]), "brief": round(p["briefcaseBreakdown"]["overall"]["elo"]), "omni": round(p["omniscience"])}
    for k, (lk, pk, mul) in FIELDS.items():
        if pk:
            r[k] = round(p[pk] * mul, 1)
        if lb is not None and pk and abs(p[pk] - lb["scores"][lk]) > 1e-9:
            raise SystemExit(f"{p['name']}: {k} differs between model page and leaderboard: {p[pk]} vs {lb['scores'][lk]}")
    if lb is not None:
        for a, b, n in ((p["intelligenceIndex"], lb["intelligenceIndex"], "index"), (p["omniscience"], lb["omniscience"], "omniscience"),
                        (p["briefcaseBreakdown"]["overall"]["elo"], lb["scores"]["aa-briefcase"], "briefcase")):
            if abs(a - b) > 1e-6:
                raise SystemExit(f"{p['name']}: {n} differs between model page and leaderboard: {a} vs {b}")
    c = p.get("intelligenceIndexCostPerTask") or {}
    t = p.get("intelligenceIndexOutputTokensPerTask") or {}
    total = (c.get("cost") or {}).get("total")
    src = lb or p
    r["cost"] = round(total, 4 if total < 0.1 else 2) if total else None
    r["out"] = round(t["output"] / 1000, 1) if t.get("output") else None
    r["reas"] = round(t["reasoning"] / 1000, 1) if t.get("reasoning") else None
    r["speed"] = round(src["outputSpeed"]) if src.get("outputSpeed") else None
    tm = p.get("intelligenceIndexTimePerTask")
    r["time"] = round(tm, 1) if tm else None
    return r


def main():
    path = lambda n: os.path.join(HERE, n)
    registry = json.load(open(path("registry.json"), encoding="utf-8"))
    by_slug = {v["slug"]: k for k, v in registry.items()}
    ver, evals = ruler()
    lb = leaderboard()
    rel = group_releases(lb)
    if not rel:
        raise SystemExit("no model has all index benchmarks under the keys in FIELDS: AA changed the index, update FIELDS (see RUNBOOK 'Ruler change')")
    new = state_of(ver, evals, rel)
    if "--check" in sys.argv:
        old = json.load(open(path("aa_state.json"), encoding="utf-8"))
        why, info = compare(old, new, by_slug)
        print(json.dumps({"publish": bool(why), "why": why, "info": info}, ensure_ascii=False, indent=1))
        sys.exit(10 if why else 0)

    for slug, v in rel.items():
        if slug not in by_slug and max(o["intelligenceIndex"] for o in v.values()) >= MIN_II:
            o = next(iter(v.values()))
            vendor = VENDOR.get(o["modelCreatorName"], o["modelCreatorName"])
            registry[slug] = {"slug": slug, "vendor": vendor, "group": GROUP.get(vendor, "other"), "note": ""}
            by_slug[slug] = slug
            print("added to registry:", slug)
    with ThreadPoolExecutor(4) as ex:
        pages = dict(zip(registry, ex.map(lambda m: page_rows(m["slug"]), registry.values())))
    models, rows = {}, {}
    for mid, m in registry.items():
        cur, page = rel.get(m["slug"], {}), pages[mid]
        good = {l: o for l, o in page.items() if o.get("intelligenceIndex") is not None and o.get("frontierphysics") is not None}
        if not good:
            print("not measured on", ver, "- left out:", mid)
            continue
        if set(cur) - set(good):
            raise SystemExit(f"{mid}: leaderboard levels {sorted(cur)} but model page has {sorted(good)}")
        o = next(iter(good.values()))
        price = [o["price1mInputTokens"], o["price1mOutputTokens"]] if o.get("price1mInputTokens") is not None else None
        rows[mid] = {l: make_row(good[l], cur.get(l)) for l in LV if l in good}
        if price:   # a level AA has scored but not priced yet cannot be compared: leave it out until it is
            rows[mid] = {l: r for l, r in rows[mid].items() if r["cost"] is not None}
        if not rows[mid]:
            del rows[mid]
            print("no cost measured yet - left out:", mid)
            continue
        models[mid] = {"slug": m["slug"], "label": m.get("label") or vname(o), "vendor": m["vendor"], "price": price, "open": bool(o["isOpenWeights"]),
                       "group": "claudeold" if m["group"] == "claude" and o["deprecated"] else m["group"], "release": o["releaseDate"],
                       "apiDefault": ((o["release"].get("defaultEffort") or {}).get("slug")), "appDefault": m.get("appDefault"),
                       "supersededBy": o["release"].get("deprecatedTo"), "note": m.get("note", "")}
    asof = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
    dump = lambda n, o: open(path(n), "w", encoding="utf-8").write(json.dumps(o, ensure_ascii=False, indent=1) + "\n")
    dump("registry.json", registry)
    dump("rows.json", {"asof": asof, "ruler": ver, "models": models, "rows": rows})
    dump("aa_state.json", new)
    print(f"{ver} {asof}: {len(models)} models, {sum(len(r) for r in rows.values())} combinations")


if __name__ == "__main__":
    main()
