"""a06: choose the conductor by the KIND OF DAY, using only what is known at the moment of choosing.
    APEX_PORT=8986 py -3.13 run.py A      day-level kinds + morning kinds (first 15 / 30 / 45 minutes)
    APEX_PORT=8986 py -3.13 run.py B      kinds read at any moment (range so far, straightness, the board, the account's own trades)
    APEX_PORT=8986 py -3.13 run.py final  merge, rank on the first 18 days only, save the best rules
Every rule: "while the kind holds use pool P, otherwise today's four"; the pool is looked up only when the account is flat
(the simulator asks only then). Index readings come from the stored one-minute index bars (data/learning/avwap_bars.json,
read-only), only the bars finished before the moment of choosing."""
import sys, json, os, time, copy, statistics as S
from bisect import bisect_left
from datetime import datetime, date, timezone, timedelta
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
from kit import C, SR, cond
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time(); PART = sys.argv[1]
L, ORB, EDGE, NB = K.FOUR
POOLS = {  # name: (books in priority order, book in the Leader's place, extra books)
    "four": ([L, ORB, EDGE, NB], None, ()),
    "three_no_breakout": ([L, ORB, EDGE], None, ()),
    "c20_9s_lead": (["c20_9s", ORB, EDGE, NB], "c20_9s", ()),
    "four+fade3x": ([L, ORB, EDGE, NB, "fade3x"], None, ("fade3x",)),
    "four+p02_clock": ([L, ORB, EDGE, NB, "p02_clock"], None, ("p02_clock",)),
    "leader_only": ([L], None, ()),
    "orb+pullback": ([ORB, EDGE], None, ()),
    "no_leader": ([ORB, EDGE, NB], None, ()),
}
ALT = [p for p in POOLS if p != "four"]
ORDER = [L, "c20_9s", ORB, EDGE, NB, "fade3x", "p02_clock"]
IST = timezone(timedelta(hours=5, minutes=30))
OPEN_S = {d: datetime(*map(int, d.split("-")), 9, 15, tzinfo=IST).timestamp() for d in K.DAYS}
t = next(t for t in K.trades(K.DAYS[0]) if t.get("time_in")); hh, mm, ss = map(int, t["time_in"].split(":"))
assert abs((t["t_in"] - OPEN_S[K.DAYS[0]]) - ((hh - 9) * 3600 + (mm - 15) * 60 + ss)) < 2, "clock"
BARS = json.load(open(r"D:\ApexOptions\data\learning\avwap_bars.json"))["days"]; BDAYS = sorted(BARS)
assert all(d in BARS for d in K.DAYS)
print("bars with a missing price, by day:", {d: sum(x is None for x in BARS[d]["c"]) for d in BDAYS if any(x is None for x in BARS[d]["c"] + BARS[d]["h"] + BARS[d]["l"])})
LASTC = {d: [x for x in BARS[d]["c"] if x is not None][-1] for d in BDAYS}


def run_day(d, pools_used, poolfn):
    D = C.load()[d]["books"]
    names = [n for n in ORDER if n in D and any(n in POOLS[p][0] for p in pools_used)]
    bk = {n: {"trades": copy.deepcopy(D[n])} for n in names}
    hit = [0]

    def admit(trig, m, t, closed, books):
        p = poolfn(d, trig, closed)
        if p != "four": hit[0] += 1
        nm, lead, extra = POOLS[p]
        if m["book"] not in nm:
            return "not in the pool now"
        return cond.regime_admit(d, m, t, closed=closed, now_s=trig, lead=lead, extra=extra)
    mem = [{"book": n, "tier": 1} for n in names]
    tr = SR.AS.simulate_day(d, bk, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG, admit=admit)["trades"]
    return tr, hit[0] > 0


# ---------- what is known, and when (index bars finished before the moment) ----------
def bar_state(d, m):
    """after m finished one-minute bars: range so far, move from the open, straightness (|move| / range)"""
    b = BARS[d]; m = min(int(m), len(b["c"]))
    if m < 1: return None
    hs = [x for x in b["h"][:m] if x is not None]; ls = [x for x in b["l"][:m] if x is not None]; cs = [x for x in b["c"][:m] if x is not None]
    if not hs or not ls or not cs: return None
    o = (hs[0] + ls[0]) / 2.0     # the first minute's middle stands for the open (the file has no open price)
    r = max(hs) - min(ls); mv = cs[-1] - o
    return {"rng": r, "mv": mv, "straight": abs(mv) / r if r > 0 else 0.0}


TYP = {}   # (day, minute) -> median range after that many minutes on EARLIER days only (at least 3)
def typical(d, m):
    m = (int(m) // 5) * 5
    if (d, m) not in TYP:
        prev = [bar_state(p, m)["rng"] for p in BDAYS if p < d and bar_state(p, m)]
        TYP[(d, m)] = S.median(prev) if len(prev) >= 3 else None
    return TYP[(d, m)]


def now_state(d, trig):
    m = int((trig - OPEN_S[d]) // 60)
    if m < 30: return None
    s = bar_state(d, m); ty = typical(d, m)
    if s is None: return None
    s["rr"] = s["rng"] / ty if ty else None
    return s


FACT = {}
for d in K.DAYS:
    exps = sorted({t.get("expiry") for t in K.trades(d) if t.get("expiry")}); dd = date.fromisoformat(d)
    w0 = next((t["weather_trig"] for t in K.trades(d) if isinstance(t.get("weather_trig"), dict) and t["weather_trig"].get("gap_pts") is not None), {})
    prev = [p for p in BDAYS if p < d]; s1 = bar_state(d, 1) or bar_state(d, 5)
    gap_bar = (LASTC[d] - bar_state(d, 400)["mv"]) - LASTC[prev[-1]] if prev else None
    FACT[d] = {"weekday": dd.weekday(), "expiry": exps, "dte": (date.fromisoformat(exps[0]) - dd).days, "dte_reading": w0.get("dte"), "gap_reading": w0.get("gap_pts"),
               "gap": gap_bar if gap_bar is not None else w0.get("gap_pts"), "prev_bar_day": prev[-1] if prev else None}
    for M in (15, 30, 45):
        s = bar_state(d, M); ty = typical(d, M)
        FACT[d].update({f"rng{M}": round(s["rng"], 1), f"mv{M}": round(s["mv"], 1), f"st{M}": round(s["straight"], 2), f"rr{M}": round(s["rng"] / ty, 2) if ty else None})

LOSTCUM = {}
for d in K.DAYS:
    c = [0]
    for u in K.board(d).closed: c.append(c[-1] + (float(u["ret_pct"]) <= 0))
    LOSTCUM[d] = c


def lost_share(d, now, need=20):
    b = K.board(d); n = bisect_left(b.outs, now)
    return None if n < need else LOSTCUM[d][n] / n


def profit_share(d, now, need=10):
    st = K.board(d).standings(now)
    return None if len(st) < need else sum(r[0] > 0 for r in st) / len(st)


def brief(sc):
    return {k: sc[k] for k in sc if k not in ("day_by_day", "ledger")}


def cnt(days):
    return {"all36": len(days), "first18": sum(d in K.H1 for d in days), "last18": sum(d in K.H2 for d in days), "live10": sum(d in K.LIVE for d in days)}


def q(vals, p):
    v = sorted(x for x in vals if x is not None); return v[min(len(v) - 1, int(p * len(v)))]


def daypct(ts):
    g = 1.0
    for t in ts: g *= float(t["exit"]) / float(t["entry"])
    return 100 * (g - 1)


def comp(vals):
    g = 1.0
    for v in vals: g *= 1 + v / 100
    return 100 * (g - 1)


f4 = K.four_days()
absg = [abs(FACT[d]["gap"]) for d in K.H1]; G50, G67 = q(absg, .5), q(absg, .67)
DAYK = {
    "expiry day": lambda d: FACT[d]["dte"] == 0,
    "day before expiry": lambda d: FACT[d]["dte"] == 1,
    "expiry or the day before (0-1 days left)": lambda d: FACT[d]["dte"] <= 1,
    "2-3 days left": lambda d: 2 <= FACT[d]["dte"] <= 3,
    "4 or more days left": lambda d: FACT[d]["dte"] >= 4,
    "not expiry day": lambda d: FACT[d]["dte"] != 0,
    "Monday": lambda d: FACT[d]["weekday"] == 0, "Tuesday": lambda d: FACT[d]["weekday"] == 1, "Wednesday": lambda d: FACT[d]["weekday"] == 2,
    "Thursday": lambda d: FACT[d]["weekday"] == 3, "Friday": lambda d: FACT[d]["weekday"] == 4,
    "gap up": lambda d: FACT[d]["gap"] > 0, "gap down": lambda d: FACT[d]["gap"] < 0,
    f"big gap (over {G50:.0f} pts either way; first-18 median)": lambda d: abs(FACT[d]["gap"]) > G50,
    f"small gap (up to {G50:.0f} pts)": lambda d: abs(FACT[d]["gap"]) <= G50,
    f"very big gap (over {G67:.0f} pts; first-18 top third)": lambda d: abs(FACT[d]["gap"]) > G67,
    f"big gap, not expiry day": lambda d: abs(FACT[d]["gap"]) > G50 and FACT[d]["dte"] != 0,
}
MORN = []   # (family, kind text, M, test(d))
for M in (15, 30, 45):
    th = q([abs(FACT[d][f"mv{M}"]) for d in K.H1], .5)
    MORN += [(f"morning{M}", f"after {M} min: index more than {th:.0f} pts from the open (first-18 median)", M, lambda d, M=M, th=th: abs(FACT[d][f"mv{M}"]) > th),
             (f"morning{M}", f"after {M} min: index within {th:.0f} pts of the open", M, lambda d, M=M, th=th: abs(FACT[d][f"mv{M}"]) <= th),
             (f"morning{M}", f"after {M} min: wide morning (range over 1.15 x typical of earlier days)", M, lambda d, M=M: FACT[d][f"rr{M}"] is not None and FACT[d][f"rr{M}"] > 1.15),
             (f"morning{M}", f"after {M} min: quiet morning (range under 0.85 x typical)", M, lambda d, M=M: FACT[d][f"rr{M}"] is not None and FACT[d][f"rr{M}"] < 0.85),
             (f"morning{M}", f"after {M} min: trending morning (index sits over 60 % of its range away from the open)", M, lambda d, M=M: FACT[d][f"st{M}"] > 0.6),
             (f"morning{M}", f"after {M} min: sideways morning (index back within 30 % of its range from the open)", M, lambda d, M=M: FACT[d][f"st{M}"] < 0.3),
             (f"morning{M}", f"after {M} min: move so far continues the gap", M, lambda d, M=M: FACT[d][f"mv{M}"] * FACT[d]["gap"] > 0),
             (f"morning{M}", f"after {M} min: move so far goes against the gap", M, lambda d, M=M: FACT[d][f"mv{M}"] * FACT[d]["gap"] < 0)]
ns = lambda d, trig, k: (now_state(d, trig) or {}).get(k)
LATE = [
    ("range_now", "any moment after 09:45: day's range so far over 1.15 x typical for that minute (wide day)", lambda d, trig, closed: (ns(d, trig, "rr") or 0) > 1.15),
    ("range_now", "any moment after 09:45: day's range so far under 0.85 x typical for that minute (quiet day)", lambda d, trig, closed: (ns(d, trig, "rr") or 9) < 0.85),
    ("trend_now", "any moment after 09:45: trending (index over 60 % of the day's range away from the open)", lambda d, trig, closed: (ns(d, trig, "straight") or 0) > 0.6),
    ("trend_now", "any moment after 09:45: sideways (index within 30 % of the day's range from the open)", lambda d, trig, closed: (lambda x: x is not None and x < 0.3)(ns(d, trig, "straight"))),
    ("board", "any moment: under 35 % of books with a finished trade are in profit (bad day for everyone)", lambda d, trig, closed: (lambda x: x is not None and x < 0.35)(profit_share(d, trig))),
    ("board", "any moment: over 55 % of books with a finished trade are in profit (good day for everyone)", lambda d, trig, closed: (lambda x: x is not None and x > 0.55)(profit_share(d, trig))),
    ("board", "any moment: over 60 % of today's finished paper trades lost", lambda d, trig, closed: (lambda x: x is not None and x > 0.60)(lost_share(d, trig))),
    ("board", "any moment: under 50 % of today's finished paper trades lost", lambda d, trig, closed: (lambda x: x is not None and x < 0.50)(lost_share(d, trig))),
    ("account", "after the account's first trade of the day LOST (rest of the day)", lambda d, trig, closed: bool(closed) and (closed[0].get("pnl_rs") or 0) <= 0),
    ("account", "after the account's first trade of the day WON (rest of the day)", lambda d, trig, closed: bool(closed) and (closed[0].get("pnl_rs") or 0) > 0),
    ("account", "while the account's last trade was a LOSS", lambda d, trig, closed: bool(closed) and (closed[-1].get("pnl_rs") or 0) <= 0),
    ("account", "while the account's last trade was a WIN", lambda d, trig, closed: bool(closed) and (closed[-1].get("pnl_rs") or 0) > 0),
    ("account", "while the account is DOWN on the day", lambda d, trig, closed: bool(closed) and closed[-1]["capital_after"] < closed[0]["capital_after"] - closed[0]["pnl_rs"]),
    ("account", "while the account is UP on the day", lambda d, trig, closed: bool(closed) and closed[-1]["capital_after"] > closed[0]["capital_after"] - closed[0]["pnl_rs"]),
]
OUT = {"variants": []}


def add(family, kind, pool, by, kdays, when):
    sc = K.evaluate(by); r = brief(sc); r.update({"family": family, "kind": kind, "pool": pool, "kind_days": cnt(kdays), "kind_day_list": kdays, "when": when})
    OUT["variants"].append(r); return r


def morn_rule(pool, M, test):
    by, kd = {}, []
    for d in K.DAYS:
        if test(d):
            by[d] = run_day(d, ["four", pool], lambda d, trig, closed: pool if trig >= OPEN_S[d] + 60 * M else "four")[0]; kd.append(d)
        else:
            by[d] = f4[d]
    return by, kd


def late_rule(pool, fn):
    by, kd = {}, []
    for d in K.DAYS:
        tr, hit = run_day(d, ["four", pool], lambda d, trig, closed: pool if fn(d, trig, closed) else "four"); by[d] = tr
        if hit: kd.append(d)
    return by, kd


def book_split(kn, fn):
    row = {}
    for b in ORDER:
        r = {}
        for nm, dl in (("first18", K.H1), ("last18", K.H2)):
            ts = [t for d in dl for t in K.book_day(d, b) if fn(d, float(t.get("trigger_t") or t["t_in"]))]
            r[nm] = (sum(float(t["ret_pct"]) <= 0 for t in ts), len(ts), round(sum(float(t["ret_pct"]) for t in ts) / len(ts), 1) if ts else None)
        row[b] = r
    print(f"  {kn}\n      " + "; ".join(f"{b} L{r['first18'][0]}/{r['first18'][1]} {r['first18'][2]} | L{r['last18'][0]}/{r['last18'][1]} {r['last18'][2]}" for b, r in row.items()), flush=True)
    return row


def part_a():
    print("TRADE FIELDS:", sorted(K.trades(K.DAYS[0])[0].keys()))
    print("SIGNAL READINGS (weather_trig) KEYS:", sorted(next(t["weather_trig"] for t in K.trades(K.DAYS[0]) if len(t.get("weather_trig") or {}) > 5).keys()))
    print("\nDAY FACTS. gap = first minute's middle less the previous day's last bar; rng/mv/st = range, move from the open, straightness after 15/30/45 min; rr = range / typical of earlier days")
    for d in K.DAYS:
        f = FACT[d]
        print(d, K.KIND[d][:4], "H1" if d in K.H1 else "H2", "weekday", f["weekday"], "contract expiry", f["expiry"], "days left", f["dte"], "| gap", round(f["gap"], 1), "(reading", f["gap_reading"], ")",
              "| rng", f["rng15"], f["rng30"], f["rng45"], "| mv", f["mv15"], f["mv30"], f["mv45"], "| st", f["st15"], f["st30"], f["st45"], "| rr", f["rr15"], f["rr30"], f["rr45"])
    POOLDAY = {p: {d: run_day(d, [p], lambda d, trig, closed, p=p: p)[0] for d in K.DAYS} for p in POOLS}
    key = lambda ts: [(t.get("src"), t["t_in"], t["t_out"]) for t in ts]
    assert all(key(POOLDAY["four"][d]) == key(f4[d]) for d in K.DAYS), "my admit does not reproduce today's four"
    chk = {d: C.account_trades(d, POOLS["c20_9s_lead"][0]) for d in K.DAYS}
    assert all(key(POOLDAY["c20_9s_lead"][d]) == key(chk[d]) for d in K.DAYS), "c20_9s lead mismatch"
    print("checks passed", round(time.time() - T0), "s", flush=True)
    OUT.update({"facts": FACT, "pools_alone": {}, "kinds": {}})
    print("\nPOOLS ALONE, ALL DAY")
    for p in POOLS:
        sc = K.evaluate(POOLDAY[p]); OUT["pools_alone"][p] = brief(sc); print(K.line(p, sc), "| first18", C.inr(sc["first18"]["end_rs"]))
    PD = {p: {d: daypct(POOLDAY[p][d]) for d in K.DAYS} for p in POOLS}
    PL = {p: {d: (len(POOLDAY[p][d]), sum(float(t["exit"]) <= float(t["entry"]) for t in POOLDAY[p][d])) for d in K.DAYS} for p in POOLS}
    BKD = {b: {d: daypct(K.book_day(d, b)) for d in K.DAYS} for b in K.BOOKS}
    print("\nDAY-LEVEL KINDS: each pool's result on the kind's days (compounded %), lost/trades, days up; first 18 | last 18 | live 10")
    allk = dict(DAYK); allk.update({kn: test for _, kn, M, test in MORN})
    for kn, fn in allk.items():
        kd = [d for d in K.DAYS if fn(d)]; c = cnt(kd)
        print(f"\n== {kn}: {c['all36']} days ({c['first18']} in the first 18, {c['last18']} in the last 18, {c['live10']} live)" + ("   FEWER THAN 8 DAYS: PROVES NOTHING" if c["all36"] < 8 else ""))
        OUT["kinds"][kn] = {"days": kd, "count": c, "pools": {}, "books": {}, "note": "pools shown as if run the whole day" if kn not in DAYK else ""}
        for p in POOLS:
            row = {}
            for nm, dl in (("first18", K.H1), ("last18", K.H2), ("live10", K.LIVE)):
                ds = [d for d in dl if d in kd]
                row[nm] = {"days": len(ds), "pct": round(comp(PD[p][d] for d in ds), 1), "up_days": sum(PD[p][d] > 0 for d in ds), "trades": sum(PL[p][d][0] for d in ds), "lost": sum(PL[p][d][1] for d in ds)}
            OUT["kinds"][kn]["pools"][p] = row
            print(f"   {p:18s} " + " | ".join(f"{nm} L{row[nm]['lost']:3d}/{row[nm]['trades']:3d} {row[nm]['pct']:9.1f}% up {row[nm]['up_days']}/{row[nm]['days']}" for nm in row))
        for b in ORDER:
            OUT["kinds"][kn]["books"][b] = {nm: round(comp(BKD[b][d] for d in dl if d in kd), 1) for nm, dl in (("first18", K.H1), ("last18", K.H2), ("live10", K.LIVE))}
        print("   books alone on paper (first18 / last18 / live %): " + "; ".join(f"{b} {r['first18']}/{r['last18']}/{r['live10']}" for b, r in OUT["kinds"][kn]["books"].items()))
        top = sorted(K.BOOKS, key=lambda b: -comp(BKD[b][d] for d in K.H1 if d in kd))[:5]
        print("   top 5 of 120 books in this kind on the first 18 -> the same books on the last 18: " + "; ".join(f"{b} {comp(BKD[b][d] for d in K.H1 if d in kd):.0f}% -> {comp(BKD[b][d] for d in K.H2 if d in kd):.0f}%" for b in top))
        if kn in DAYK:
            for p in ALT:
                add("day", kn, p, {d: (POOLDAY[p][d] if d in kd else f4[d]) for d in K.DAYS}, kd, "all day")
    print("\nmorning rules", round(time.time() - T0), "s", flush=True)
    for fam, kn, M, test in MORN:
        for p in ALT:
            by, kd = morn_rule(p, M, test); add(fam, kn, p, by, kd, f"today's four until minute {M}, then the pool for the rest of the day")
        print("  ", kn, round(time.time() - T0), "s", flush=True)


def part_b():
    print("LATE KINDS: candidate books' own paper trades signalled while the kind held (lost/trades, average % a trade), first 18 | last 18")
    OUT["kinds"] = {}
    for fam, kn, fn in LATE:
        if fam != "account":
            OUT["kinds"][kn] = {"books_trades_in_kind": book_split(kn, lambda d, trig: fn(d, trig, None))}
    for fam, kn, fn in LATE:
        for p in ALT:
            by, kd = late_rule(p, fn); add(fam, kn, p, by, kd, "whenever the account is flat and the kind holds at that moment")
        print("  ", kn, round(time.time() - T0), "s", flush=True)


def show(r):
    c = r["kind_days"]; a, l, h, rc, nb = r["all36"], r["live10"], r["last18"], r["real_costs"], r["no_big_days"]
    return (f"{r['pool']:17s} | {r['kind'][:84]:84s} | days {c['all36']:2d} ({c['first18']}/{c['last18']}/{c['live10']}) | first18 {C.inr(r['first18']['end_rs']):>15s} | last18 {C.inr(h['end_rs']):>15s} L{h['lost']}/{h['trades']}"
            f" | live {C.inr(l['end_rs']):>12s} L{l['lost']}/{l['trades']} | all36 {C.inr(a['end_rs']):>18s} L{a['lost']}/{a['trades']} | costs {C.inr(rc['end_rs']):>15s} | nobig {C.inr(nb['end_rs']):>14s} | +{r['days_better_than_four']} -{r['days_worse_than_four']}")


def final():
    A = json.load(open(os.path.join(HERE, "partA.json"), encoding="utf-8")); B = json.load(open(os.path.join(HERE, "partB.json"), encoding="utf-8"))
    V = A["variants"] + B["variants"]; four = A["pools_alone"]["four"]; f18, l18, lv = four["first18"]["end_rs"], four["last18"]["end_rs"], four["live10"]["end_rs"]
    print(f"TODAY'S FOUR: first18 {C.inr(f18)} | last18 {C.inr(l18)} L{four['last18']['lost']}/{four['last18']['trades']} | live {C.inr(lv)} L{four['live10']['lost']}/{four['live10']['trades']}"
          f" | all36 {C.inr(four['all36']['end_rs'])} L{four['all36']['lost']}/{four['all36']['trades']} | costs {C.inr(four['real_costs']['end_rs'])} | costs live {C.inr(four['real_costs_live10']['end_rs'])} | nobig {C.inr(four['no_big_days']['end_rs'])}")
    w1 = [r for r in V if r["first18"]["end_rs"] > f18]
    tally = {"rules": len(V), "beat_four_first18": len(w1), "of_those_beat_last18": sum(r["last18"]["end_rs"] > l18 for r in w1), "of_those_beat_live10": sum(r["live10"]["end_rs"] > lv for r in w1),
             "of_those_beat_both": sum(r["last18"]["end_rs"] > l18 and r["live10"]["end_rs"] > lv for r in w1),
             "of_those_beat_both_and_costs": sum(r["last18"]["end_rs"] > l18 and r["live10"]["end_rs"] > lv and r["real_costs"]["end_rs"] > four["real_costs"]["end_rs"] for r in w1),
             "any_beat_last18": sum(r["last18"]["end_rs"] > l18 for r in V), "any_beat_live10": sum(r["live10"]["end_rs"] > lv for r in V),
             "lost_first18_beat_last18": sum(r["last18"]["end_rs"] > l18 for r in V if r["first18"]["end_rs"] <= f18), "lost_first18": sum(r["first18"]["end_rs"] <= f18 for r in V)}
    print("\nTALLY", json.dumps(tally))
    elig = [r for r in V if r["kind_days"]["all36"] >= 8 and r["kind_days"]["first18"] >= 4]
    print(f"\nBEST 3 IN EACH FAMILY BY THE FIRST 18 DAYS ONLY (kinds seen on at least 8 of the 36 days and 4 of the first 18: {len(elig)} rules)")
    for fam in sorted({r["family"] for r in V}):
        for r in sorted([r for r in elig if r["family"] == fam], key=lambda r: -r["first18"]["end_rs"])[:3]: print(f"{fam:10s} " + show(r))
    print("\nTOP 15 BY THE FIRST 18 (eligible kinds)")
    top = sorted(elig, key=lambda r: -r["first18"]["end_rs"])
    for r in top[:15]: print(f"{r['family']:10s} " + show(r))
    print("\nTOP 8 BY THE FIRST 18, THIN KINDS INCLUDED (fewer than 8 days: proves nothing)")
    for r in sorted(V, key=lambda r: -r["first18"]["end_rs"])[:8]: print(f"{r['family']:10s} " + show(r))
    print("\nHINDSIGHT ONLY: best on all 36 days")
    for r in sorted(V, key=lambda r: -r["all36"]["end_rs"])[:8]: print(f"{r['family']:10s} " + show(r))
    print("\nHINDSIGHT ONLY: best on the last 18")
    for r in sorted(V, key=lambda r: -r["last18"]["end_rs"])[:8]: print(f"{r['family']:10s} " + show(r))
    print("\nHINDSIGHT ONLY: best on the live 10")
    for r in sorted(V, key=lambda r: -r["live10"]["end_rs"])[:8]: print(f"{r['family']:10s} " + show(r))
    print("\nRULES THAT BEAT THE FOUR ON FIRST 18, LAST 18 AND LIVE 10 (eligible kinds), by first 18")
    rob = [r for r in top if r["first18"]["end_rs"] > f18 and r["last18"]["end_rs"] > l18 and r["live10"]["end_rs"] > lv]
    for r in rob[:25]: print(f"{r['family']:10s} " + show(r))
    # save the best three by the first 18 (different kinds), plus the first rule that also held on the last 18 and live
    picks, seen = [], set()
    for r in top:
        if r["kind"] not in seen: picks.append(r); seen.add(r["kind"])
        if len(picks) == 3: break
    for r in rob[:2]:
        if r not in picks: picks.append(r)
    lookA = {kn: ("day", test, None) for kn, test in DAYK.items()}; lookA.update({kn: ("morn", test, M) for _, kn, M, test in MORN}); lookB = {kn: fn for _, kn, fn in LATE}
    saved = []
    for i, r in enumerate(picks):
        kn, p = r["kind"], r["pool"]
        if kn in lookA and lookA[kn][0] == "day":
            by = {d: (run_day(d, [p], lambda d, trig, closed: p)[0] if lookA[kn][1](d) else f4[d]) for d in K.DAYS}
        elif kn in lookA:
            by = morn_rule(p, lookA[kn][2], lookA[kn][1])[0]
        else:
            by = late_rule(p, lookB[kn])[0]
        name = f"rule{i + 1}_{r['family']}_{p}".replace("+", "_")
        sc = K.save(HERE, name, by, f"When: {kn}. Then the account's books are: {POOLS[p][0]} ({r['when']}). Otherwise today's four. Chosen by its result on the first 18 days only. Kind seen on {r['kind_days']}.")
        assert sc["all36"]["end_rs"] == r["all36"]["end_rs"]; saved.append(name)
        print("\nSAVED", name, "|", show(r)); print(f"   real costs live10 {C.inr(sc['real_costs_live10']['end_rs'])} | deepest fall {sc['all36']['deepest_fall_pct']} (four {sc['four_all36']['deepest_fall_pct']})")
        for x in sc["day_by_day"]:
            if abs(x["day_pct"] - x["four_day_pct"]) > 1e-9 or x["day"] in r["kind_day_list"]:
                print(f"   {x['day']} {x['kind'][:4]} {'KIND' if x['day'] in r['kind_day_list'] else '    '} rule {x['day_pct']:8.2f}% L{x['lost']}/{x['trades']} {x['books']} | four {x['four_day_pct']:8.2f}% ({x['four_trades']} trades)")
        if i == 0 or r in rob[:1]:
            for x in sc["ledger"]:
                if x["day"] in K.LIVE and x["day"] in r["kind_day_list"]: print("      ", x["day"], x["in"], x["out"], x["book"], x["side"], x["strike"], x["ret_pct"], "%", "money", x["money_after"])
    json.dump({"note": __doc__, "four": four, "tally": tally, "pools_alone": A["pools_alone"], "facts": A["facts"], "kinds": {**A["kinds"], **B["kinds"]}, "saved_rules": saved,
               "variants": sorted(V, key=lambda r: -r["first18"]["end_rs"])}, open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)


if PART == "A": part_a()
if PART == "B": part_b()
if PART in "AB": json.dump(OUT, open(os.path.join(HERE, f"part{PART}.json"), "w", encoding="utf-8"), indent=1, default=str)
if PART == "final": final()
print("done", round(time.time() - T0), "s")
