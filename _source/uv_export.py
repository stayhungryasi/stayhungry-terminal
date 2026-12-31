#!/usr/bin/env python3
"""
uv_export.py: univertrix.com (universe-dominator) market data -> hub live files
===============================================================================
Two hub pages run on universe-dominator's own daily data. The hub only reshapes it:

  live/rank.json      global market-cap Top 20, every daily snapshot since the first one
                      (rank and market cap per company per day) -> RANK page (#rank)
  live/earnings.json  earnings dates of the companies in that Top 20, from universe-dominator's
                      calendar (Finnhub), filled from the hub's data/schedule.json for companies
                      the calendar misses, plus the ones already reported (kept 45 days)
                      -> EARNINGS page (#earnings)
  data/rank.json, data/earnings.json   the same, for the open data API

The page computes month-end ranks, entries and exits, streaks and post-earnings
moves itself, so a new snapshot is all it needs. No trading rules are published.

Usage: python3 _source/uv_export.py --ud <universe-dominator checkout> --out <hub root>
"""
import argparse
import hashlib
import json
import subprocess
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from pathlib import Path

KST = timezone(timedelta(hours=9))
LANGS = ("ko", "en", "es", "ja")
EXCLUDE = {"2222.SR"}   # Saudi Aramco
KEEP_PAST_DAYS = 45
# Dates a company has announced itself, for Top 20 names that neither univertrix's calendar nor the
# hub schedule lists (D-123). Release time in UTC as the company states it. Used only when both
# sources lack the company; past rows are ignored, so old lines can be deleted at any time.
#   JPM: https://jpmorganchaseco.gcs-web.com/news-releases/news-release-details/jpmorganchase-host-fourth-quarter-and-full-year-2026-earnings
#        (Dec 18, 2026: results about 7:00 a.m. ET, call 8:30 a.m. ET)
IR_DATES = [{"t": "JPM", "date": "2027-01-14", "hour": "bmo", "utc": "2027-01-14T12:00:00Z"}]


def read(p, default=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return default


def write(p, obj):
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def h12(obj):
    return hashlib.sha1(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ud", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ud, out = Path(a.ud).resolve(), Path(a.out).resolve()
    (out / "live").mkdir(exist_ok=True)
    (out / "data").mkdir(exist_ok=True)
    sha = subprocess.run(["git", "-C", str(ud), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()[:12]
    now = datetime.now(KST)
    names_i18n = read(ud / "data/i18n/names.json", {}) or {}
    latest = read(ud / "data/latest.json", {}) or {}
    flags = {s.get("ticker"): s.get("flag", "") for s in ((latest.get("regions") or {}).get("earth") or {}).get("stocks", [])}

    # ---------------- rank ----------------
    snaps = sorted((ud / "data/snapshots").glob("*.json"))
    loaded = [(f, read(f, {}) or {}) for f in snaps]
    # snapshots written with the rank glued onto the ticker ("1AAPL", "16005930.KS", since
    # 2026-12-07) would split every company in two. When most rows of a snapshot look like that,
    # strip the rank back off (a lone real ticker such as 2222.SR at rank 2 is left alone).
    def glued(rows):
        n = sum(1 for r in rows if str(r.get("ticker") or "").startswith(str(r.get("rank"))) and
                len(str(r.get("ticker") or "")) > len(str(r.get("rank"))))
        return rows and n >= 0.8 * len(rows)

    def fix_rows(rows):
        if not glued(rows):
            return rows
        return [dict(r, ticker=str(r["ticker"])[len(str(r.get("rank"))):]) if r.get("ticker") else r for r in rows]

    days, rank, mc, name = [], {}, {}, {}
    for f, d in loaded:
        rows = fix_rows(((d.get("regions") or {}).get("earth")) or [])
        if len(rows) < 10:
            continue
        i = len(days)
        days.append(d.get("date") or f.stem)
        for r in rows:
            tk = r.get("ticker")
            if not tk:
                continue
            name.setdefault(tk, r.get("name") or tk)
            name[tk] = r.get("name") or name[tk]
            rank.setdefault(tk, [None] * i)
            mc.setdefault(tk, [None] * i)
            rank[tk].append(r.get("rank"))
            mc[tk].append(r.get("mc"))
        for tk in rank:
            if len(rank[tk]) < i + 1:
                rank[tk].append(None)
                mc[tk].append(None)
    if len(days) < 2:
        raise SystemExit("[uv_export] not enough snapshots - nothing written")
    # universe-dominator keeps only ~90 days of snapshots; the hub keeps every day it has seen
    old = read(out / "live/rank.json", {}) or {}
    odays = [d for d in (old.get("days") or []) if d < days[0]]
    if odays:
        n_old = len(odays)
        for tk in set(rank) | set(old.get("rank") or {}):
            orank = ((old.get("rank") or {}).get(tk) or [None] * len(old["days"]))[:n_old]
            omc = ((old.get("mc") or {}).get(tk) or [None] * len(old["days"]))[:n_old]
            rank[tk] = orank + (rank.get(tk) or [None] * len(days))
            mc[tk] = omc + (mc.get(tk) or [None] * len(days))
            if tk not in name:
                t0 = next((x for x in old.get("tickers") or [] if x.get("tk") == tk), None)
                name[tk] = ((t0 or {}).get("name") or {}).get("en") or tk
        days = odays + days
    for tk in [t for t in rank if not any(v is not None for v in rank[t])]:   # e.g. glued tickers from an older run
        rank.pop(tk); mc.pop(tk); name.pop(tk, None)
    # companies left out of the hub ranking on purpose (2026-12-15, Shafer: Saudi Aramco is not
    # relevant here). They are dropped from every day, old history included, and the others move up.
    for tk in EXCLUDE:
        rank.pop(tk, None); mc.pop(tk, None); name.pop(tk, None)
    for i in range(len(days)):
        on = sorted((rank[tk][i], tk) for tk in rank if rank[tk][i] is not None)
        for n, (_, tk) in enumerate(on, 1):
            rank[tk][i] = n

    def names_for(tk, nm):
        n = names_i18n.get(tk) or {}
        return {l: n.get(l) or nm for l in LANGS}

    tickers = [{"tk": tk, "name": names_for(tk, name[tk]), "flag": flags.get(tk, "")} for tk in rank]
    rank_doc = {"kind": "rank", "schema": 1, "universe": "earth", "unit": "USD billions", "note": "history accumulates in the hub; univertrix keeps about 90 days",
                "asof": days[-1], "first": days[0], "days": days, "tickers": tickers, "rank": rank, "mc": mc}

    # ---------------- earnings ----------------
    cal = read(ud / "data/calendar.json", {}) or {}
    today = now.date().isoformat()
    ever = set(rank)
    items = []
    for e in cal.get("events") or []:
        if e.get("type") != "earnings" or e.get("ticker") not in ever:
            continue
        tk = e["ticker"]
        items.append({"t": tk, "date": e.get("date"), "hour": e.get("hour") or "",
                      "name": names_for(tk, e.get("name") or name.get(tk, tk))})
    # univertrix's calendar sometimes lists almost nothing (2026-12-07: STX only), which left the
    # EARNINGS page at 0 upcoming. Fill the companies it misses from the hub's own schedule
    # (data/schedule.json, from schedule-bot). Those times are KST: a US release before noon KST
    # is the prior US day after the close.
    # The schedule writes Korean tickers bare ("005930"), the ranking with the exchange ("005930.KS").
    def ranked(tk):
        return next((t for t in (tk, f"{tk}.KS", f"{tk}.KQ") if t in ever), tk)

    have = {x["t"] for x in items if (x.get("date") or "") >= today}
    sched = read(out / "data/schedule.json", {}) or {}
    for e in sched.get("events") or []:
        if e.get("cat") != "실적" or not e.get("date"):
            continue
        for tk in map(ranked, e.get("tickers") or []):
            if tk not in ever or tk in have:
                continue
            d, hour = e["date"], ""
            if e.get("country") == "us" and e.get("time") and e["time"] < "12:00":
                d, hour = (date.fromisoformat(d) - timedelta(days=1)).isoformat(), "amc"
            if d < today:
                continue
            row = {"t": tk, "date": d, "hour": hour, "src": "schedule", "name": names_for(tk, name.get(tk, tk))}
            if e.get("country") == "kr" and (not e.get("time") or e.get("approx")):
                # no confirmed clock time: without one the page would assume the US close, a day late
                # in Korea. Use 09:00 KST and mark it as an estimate.
                at = datetime.fromisoformat(f"{d}T{e.get('time') or '09:00'}:00+09:00")
                row["utc"] = at.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                row["est"] = True
            items.append(row)
            have.add(tk)
    # clock time: a calendar row only knows the session, and TSMC or ASML report on their own local
    # clock, not around the US close (2026-12-23: TSMC was shown at 16:00 ET). When the schedule
    # has an exact time for the same report, pass it on; est = the company has not confirmed the date.
    for x in items:
        for e in sched.get("events") or []:
            if (e.get("cat") != "실적" or x["t"] not in map(ranked, e.get("tickers") or []) or not e.get("time")
                    or e.get("approx") or not e.get("date") or not x.get("date")
                    or abs((date.fromisoformat(e["date"]) - date.fromisoformat(x["date"])).days) > 1):
                continue
            at = datetime.fromisoformat(f"{e['date']}T{e['time']}:00+09:00")
            x["utc"] = at.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            if e.get("status") != "confirmed":
                x["est"] = True
            ny = at.astimezone(ZoneInfo("America/New_York"))
            if not x["hour"] and ny.date().isoformat() == x["date"] and (ny.hour, ny.minute) < (9, 30):
                x["hour"] = "bmo"
            break
    for r in IR_DATES:
        if r["t"] in ever and r["date"] >= today and not any(x["t"] == r["t"] and (x.get("date") or "") >= today for x in items):
            items.append({**r, "src": "ir", "name": names_for(r["t"], name.get(r["t"], r["t"]))})
    prev = read(out / "live/earnings.json", {}) or {}
    cut = (now.date() - timedelta(days=KEEP_PAST_DAYS)).isoformat()
    past = {(x["t"], x["date"]): x for x in (prev.get("past") or []) if x.get("date", "") >= cut}
    for x in (prev.get("items") or []):           # yesterday's upcoming that are now in the past
        if cut <= x.get("date", "") < today:
            past[(x["t"], x["date"])] = x
    for x in items:
        if x["date"] < today:
            past[(x["t"], x["date"])] = x
    items = sorted([x for x in items if x["date"] >= today], key=lambda x: (x["date"], x["t"]))
    seen = {x["t"] for x in items}
    # a calendar date that moved later (estimate revised) is not a report: drop past rows whose
    # company has an upcoming date within 30 days, and keep one row per company per 30 days
    def near(d1, d2):
        return abs((date.fromisoformat(d1) - date.fromisoformat(d2)).days) <= 30
    clean = []
    for x in sorted(past.values(), key=lambda x: x["date"], reverse=True):
        if any(u["t"] == x["t"] and near(u["date"], x["date"]) for u in items):
            continue
        if any(c["t"] == x["t"] and near(c["date"], x["date"]) for c in clean):
            continue
        x["name"] = names_for(x["t"], name.get(x["t"]) or (x.get("name") or {}).get("en") or x["t"])
        clean.append(x)
    earn_doc = {"kind": "earnings", "schema": 1, "universe": "earth Top 20",
                "calendar_generated": cal.get("generated_at"), "items": items,
                "past": clean,
                "no_date": [tk for tk in rank if rank[tk][-1] is not None and tk not in seen]}

    for nm, doc in (("rank", rank_doc), ("earnings", earn_doc)):
        hh = h12(doc)
        old = read(out / "live" / f"{nm}.json", {}) or {}
        if (old.get("meta") or {}).get("hash") == hh:
            print(f"[uv_export] {nm}: unchanged ({hh})")
            continue
        doc = dict(meta={"source": "univertrix.com (universe-dominator: daily market-cap snapshots, calendar via Finnhub)",
                         "commit": sha, "generated_at": now.strftime("%Y-%m-%d %H:%M KST"), "hash": hh,
                         "credit": "stayhungryasi.com",
                         "note": "Market data and dates only. Not investment advice."}, **doc)
        write(out / "live" / f"{nm}.json", doc)
        write(out / "data" / f"{nm}.json", doc)
        print(f"[uv_export] {nm}: wrote {hh} · " + (f"{len(days)} days, {len(rank)} companies" if nm == "rank"
                                                    else f"{len(items)} upcoming, {len(earn_doc['past'])} past"))


if __name__ == "__main__":
    main()
