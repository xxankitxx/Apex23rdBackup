"""a06: choose the conductor by the KIND OF DAY, using only what is known at the moment of choosing.
    APEX_PORT=8986 py -3.13 run.py
Every rule: "when the kind holds use pool P, otherwise today's four"; the pool is looked up only when the account is
flat (the simulator asks only then). Settings are ranked on the first 18 days only."""
import sys, json, os, time, copy, statistics as S
from bisect import bisect_right, bisect_left
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
from kit import C, SR, cond
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time()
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
for b in ORDER: assert b in K.BOOKS, b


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


# ---------- what is known, and when ----------
W = {}        # day -> ([trigger second], [readings]) from every book's signal readings (known at that second)
for d in K.DAYS:
    rows = sorted(((t["_tr"], t["weather_trig"]) for t in K.trades(d) if isinstance(t.get("weather_trig"), dict) and t["weather_trig"].get("mins_open") is not None), key=lambda r: r[0])
    W[d] = ([r[0] for r in rows], [r[1] for r in rows])


def reading(d, now):
    i = bisect_right(W[d][0], now)
    return W[d][1][i - 1] if i else None


def rng(w):
    return None if w is None or w.get("dist_hi") is None or w.get("dist_lo") is None else float(w["dist_hi"]) + float(w["dist_lo"])


def move(w):   # index now against today's open = (now - yesterday's close) - gap
    return None if w is None or w.get("to_pdc") is None or w.get("gap_pts") is None else -float(w["to_pdc"]) - float(w["gap_pts"])


def at_min(d, M):   # the last reading taken at or before minute M of the session
    ws = W[d][1]; lo = [w for w in ws if w["mins_open"] <= M]
    return lo[-1] if lo else None


FACT = {}
for d in K.DAYS:
    w0 = W[d][1][0]; exps = sorted({t.get("expiry") for t in K.trades(d) if t.get("expiry")})
    from datetime import date
    dd = date.fromisoformat(d); e = date.fromisoformat(exps[0])
    FACT[d] = {"weekday": dd.weekday(), "expiry": exps, "dte_cal": (e - dd).days, "dte_w": w0.get("dte"), "expiry_day_w": w0.get("expiry_day"),
               "gap": w0.get("gap_pts"), "vix_open": w0.get("vix"), "first_reading_min": w0.get("mins_open")}
    for M in (15, 30, 45):
        w = at_min(d, M)
        FACT[d][f"rng{M}"] = rng(w); FACT[d][f"mv{M}"] = move(w); FACT[d][f"er{M}"] = (w or {}).get("er_day"); FACT[d][f"read{M}_at"] = (w or {}).get("mins_open")
# typical range at minute M = the median of the EARLIER taped days (at least 3), nothing from today or later
for i, d in enumerate(K.DAYS):
    for M in (15, 30, 45):
        prev = [FACT[p][f"rng{M}"] for p in K.DAYS[:i] if FACT[p][f"rng{M}"] is not None]
        FACT[d][f"typ{M}"] = S.median(prev) if len(prev) >= 3 else None
        FACT[d][f"rr{M}"] = (FACT[d][f"rng{M}"] / FACT[d][f"typ{M}"]) if FACT[d][f"typ{M}"] and FACT[d][f"rng{M}"] is not None else None
# range so far against the typical range at the same minute on earlier days (continuous)
GRID = list(range(10, 376, 5)); RG = {d: [rng(at_min(d, M)) for M in GRID] for d in K.DAYS}
TYPG = {}
for i, d in enumerate(K.DAYS):
    TYPG[d] = []
    for j in range(len(GRID)):
        prev = [RG[p][j] for p in K.DAYS[:i] if RG[p][j] is not None]
        TYPG[d].append(S.median(prev) if len(prev) >= 3 else None)


def range_ratio(d, now):
    w = reading(d, now)
    if w is None: return None
    j = bisect_right(GRID, w["mins_open"]) - 1
    if j < 0 or TYPG[d][j] is None or rng(w) is None: return None
    return rng(w) / TYPG[d][j]


LOSTCUM = {}
for d in K.DAYS:
    b = K.board(d); c = [0]
    for u in b.closed: c.append(c[-1] + (float(u["ret_pct"]) <= 0))
    LOSTCUM[d] = c


def lost_share(d, now, need=20):
    b = K.board(d); n = bisect_left(b.outs, now)
    return None if n < need else LOSTCUM[d][n] / n


def profit_share(d, now, need=10):
    st = K.board(d).standings(now)
    return None if len(st) < need else sum(r[0] > 0 for r in st) / len(st)


print("DAY FACTS (known at the open / at the minute shown)")
for d in K.DAYS:
    f = FACT[d]
    print(d, K.KIND[d][:4], "H1" if d in K.H1 else "H2", "wd", f["weekday"], "expiry", f["expiry"], "dte", f["dte_cal"], f["dte_w"], f["expiry_day_w"], "gap", f["gap"], "vix", f["vix_open"],
          "| rng15/30/45", f["rng15"], f["rng30"], f["rng45"], "| mv", *(None if f[k] is None else round(f[k], 1) for k in ("mv15", "mv30", "mv45")),
          "| ratio", *(None if f[k] is None else round(f[k], 2) for k in ("rr15", "rr30", "rr45")), "| er45", f["er45"], "read@", f["read15_at"], f["read30_at"], f["read45_at"])

# ---------- every candidate pool alone, all day ----------
POOLDAY = {p: {d: run_day(d, [p], lambda d, trig, closed, p=p: p)[0] for d in K.DAYS} for p in POOLS}
f4 = K.four_days()
key = lambda ts: [(t.get("src"), t["t_in"], t["t_out"]) for t in ts]
assert all(key(POOLDAY["four"][d]) == key(f4[d]) for d in K.DAYS), "my admit does not reproduce today's four"
chk = {d: C.account_trades(d, POOLS["c20_9s_lead"][0]) for d in K.DAYS}
assert all(key(POOLDAY["c20_9s_lead"][d]) == key(chk[d]) for d in K.DAYS), "c20_9s lead mismatch"
print("checks passed", round(time.time() - T0), "s")
OUT = {"facts": FACT, "variants": [], "pools_alone": {}, "kinds": {}}


def brief(sc):
    return {k: sc[k] for k in sc if k not in ("day_by_day", "ledger")}


print("\nPOOLS ALONE, ALL DAY")
for p in POOLS:
    sc = K.evaluate(POOLDAY[p]); OUT["pools_alone"][p] = brief(sc); print(K.line(p, sc), "| first18", C.inr(sc["first18"]["end_rs"]))


def daypct(ts):
    g = 1.0
    for t in ts: g *= float(t["exit"]) / float(t["entry"])
    return 100 * (g - 1)


PD = {p: {d: daypct(POOLDAY[p][d]) for d in K.DAYS} for p in POOLS}
PL = {p: {d: (len(POOLDAY[p][d]), sum(float(t["exit"]) <= float(t["entry"]) for t in POOLDAY[p][d])) for d in K.DAYS} for p in POOLS}
BKD = {b: {d: daypct(K.book_day(d, b)) for d in K.DAYS} for b in K.BOOKS}


def comp(vals):
    g = 1.0
    for v in vals: g *= 1 + v / 100
    return 100 * (g - 1)


# ---------- day-level kinds ----------
def q(vals, p):
    v = sorted(x for x in vals if x is not None); return v[min(len(v) - 1, int(p * len(v)))]


h1 = lambda k: [FACT[d][k] for d in K.H1]
absg = [abs(FACT[d]["gap"]) for d in K.H1]
DAYK = {
    "expiry day": lambda d: FACT[d]["dte_cal"] == 0,
    "day before expiry": lambda d: FACT[d]["dte_cal"] == 1,
    "expiry or the day before (0-1 days left)": lambda d: FACT[d]["dte_cal"] <= 1,
    "2-3 days left": lambda d: 2 <= FACT[d]["dte_cal"] <= 3,
    "4 or more days left": lambda d: FACT[d]["dte_cal"] >= 4,
    "not expiry day": lambda d: FACT[d]["dte_cal"] != 0,
    "Monday": lambda d: FACT[d]["weekday"] == 0, "Tuesday": lambda d: FACT[d]["weekday"] == 1, "Wednesday": lambda d: FACT[d]["weekday"] == 2,
    "Thursday": lambda d: FACT[d]["weekday"] == 3, "Friday": lambda d: FACT[d]["weekday"] == 4,
    "gap up": lambda d: FACT[d]["gap"] > 0, "gap down": lambda d: FACT[d]["gap"] < 0,
    f"big gap (over {q(absg, .5):.0f} pts, first-18 median)": lambda d, th=q(absg, .5): abs(FACT[d]["gap"]) > th,
    f"small gap (up to {q(absg, .5):.0f} pts)": lambda d, th=q(absg, .5): abs(FACT[d]["gap"]) <= th,
    f"very big gap (over {q(absg, .67):.0f} pts, first-18 top third)": lambda d, th=q(absg, .67): abs(FACT[d]["gap"]) > th,
}


def cnt(days):
    return {"all36": len(days), "first18": sum(d in K.H1 for d in days), "last18": sum(d in K.H2 for d in days), "live10": sum(d in K.LIVE for d in days)}


def add(family, kind, pool, by, kdays, when):
    sc = K.evaluate(by); r = brief(sc); r.update({"family": family, "kind": kind, "pool": pool, "kind_days": cnt(kdays), "kind_day_list": kdays, "when": when})
    OUT["variants"].append(r); return r


print("\nDAY-LEVEL KINDS: each pool's result inside the kind (sum of the days compounded, %), lost/trades; first 18 | last 18")
for kn, fn in DAYK.items():
    kd = [d for d in K.DAYS if fn(d)]; c = cnt(kd)
    print(f"\n== {kn}: {c['all36']} days ({c['first18']} in the first 18, {c['last18']} in the last 18, {c['live10']} live)" + ("   FEWER THAN 8 DAYS: PROVES NOTHING" if c["all36"] < 8 else ""))
    OUT["kinds"][kn] = {"days": kd, "count": c, "pools": {}, "books": {}}
    for p in POOLS:
        row = {}
        for nm, dl in (("first18", K.H1), ("last18", K.H2), ("live10", K.LIVE)):
            ds = [d for d in dl if d in kd]
            row[nm] = {"days": len(ds), "pct": round(comp(PD[p][d] for d in ds), 1), "up_days": sum(PD[p][d] > 0 for d in ds), "trades": sum(PL[p][d][0] for d in ds), "lost": sum(PL[p][d][1] for d in ds)}
        OUT["kinds"][kn]["pools"][p] = row
        print(f"   {p:18s} " + " | ".join(f"{nm} L{row[nm]['lost']:3d}/{row[nm]['trades']:3d} {row[nm]['pct']:9.1f}% up {row[nm]['up_days']}/{row[nm]['days']}" for nm in row))
    for b in ORDER:
        row = {nm: round(comp(BKD[b][d] for d in dl if d in kd), 1) for nm, dl in (("first18", K.H1), ("last18", K.H2), ("live10", K.LIVE))}
        OUT["kinds"][kn]["books"][b] = row
    print("   books alone on paper (first18 / last18 / live %): " + "; ".join(f"{b} {r['first18']}/{r['last18']}/{r['live10']}" for b, r in OUT["kinds"][kn]["books"].items()))
    top = sorted(K.BOOKS, key=lambda b: -comp(BKD[b][d] for d in K.H1 if d in kd))[:5]
    print("   top 5 of 120 books in this kind on the first 18, then the same books on the last 18: " + "; ".join(f"{b} {comp(BKD[b][d] for d in K.H1 if d in kd):.0f}% -> {comp(BKD[b][d] for d in K.H2 if d in kd):.0f}%" for b in top))
    for p in ALT:
        add("day", kn, p, {d: (POOLDAY[p][d] if d in kd else f4[d]) for d in K.DAYS}, kd, "all day")

# ---------- kinds known only later in the day ----------
def sim(family, kind, pool, fn, when):
    by, kd = {}, []
    for d in K.DAYS:
        tr, hit = run_day(d, ["four", pool], lambda d, trig, closed: pool if fn(d, trig, closed) else "four")
        by[d] = tr
        if hit: kd.append(d)
    return add(family, kind, pool, by, kd, when)


LATE = []   # (family, kind text, fn(d, trig, closed) -> bool)
for M in (15, 30, 45):
    cut = W  # noqa
    am = [abs(x) for x in h1(f"mv{M}") if x is not None]; rr = [x for x in h1(f"rr{M}") if x is not None]; er = [x for x in h1(f"er{M}") if x is not None]
    t_s = {d: (min(tr for tr, w in zip(*W[d]) if w["mins_open"] > M) if any(w["mins_open"] > M for w in W[d][1]) else 1e18) for d in K.DAYS}  # first second after minute M
    def mk(test, M=M, t_s=t_s):
        return lambda d, trig, closed: trig >= t_s[d] and bool(test(d))
    for nm, th in (("median", q(am, .5)), ("top third", q(am, .67))):
        LATE.append((f"morning{M}", f"after {M} min: index moved more than {th:.0f} pts from the open (first-18 {nm})", mk(lambda d, th=th, M=M: FACT[d][f"mv{M}"] is not None and abs(FACT[d][f"mv{M}"]) > th)))
    LATE.append((f"morning{M}", f"after {M} min: index moved {q(am, .5):.0f} pts or less from the open", mk(lambda d, th=q(am, .5), M=M: FACT[d][f"mv{M}"] is not None and abs(FACT[d][f"mv{M}"]) <= th)))
    for th in (1.0, 1.3):
        LATE.append((f"morning{M}", f"after {M} min: range so far over {th} x the typical range of earlier days (trending/wide morning)", mk(lambda d, th=th, M=M: FACT[d][f"rr{M}"] is not None and FACT[d][f"rr{M}"] > th)))
    for th in (1.0, 0.75):
        LATE.append((f"morning{M}", f"after {M} min: range so far under {th} x the typical range (quiet/sideways morning)", mk(lambda d, th=th, M=M: FACT[d][f"rr{M}"] is not None and FACT[d][f"rr{M}"] < th)))
    LATE.append((f"morning{M}", f"after {M} min: move up from the open", mk(lambda d, M=M: FACT[d][f"mv{M}"] is not None and FACT[d][f"mv{M}"] > 0)))
    LATE.append((f"morning{M}", f"after {M} min: move down from the open", mk(lambda d, M=M: FACT[d][f"mv{M}"] is not None and FACT[d][f"mv{M}"] < 0)))
    LATE.append((f"morning{M}", f"after {M} min: move continues the gap", mk(lambda d, M=M: FACT[d][f"mv{M}"] is not None and FACT[d][f"mv{M}"] * FACT[d]["gap"] > 0)))
    LATE.append((f"morning{M}", f"after {M} min: move against the gap", mk(lambda d, M=M: FACT[d][f"mv{M}"] is not None and FACT[d][f"mv{M}"] * FACT[d]["gap"] < 0)))
for th in (1.0, 1.3):
    LATE.append(("range_now", f"any moment: day's range so far over {th} x typical for that minute", lambda d, trig, closed, th=th: (range_ratio(d, trig) or 0) > th))
for th in (1.0, 0.75):
    LATE.append(("range_now", f"any moment: day's range so far under {th} x typical for that minute", lambda d, trig, closed, th=th: (range_ratio(d, trig) or 9) < th))
for th in (0.15, 0.25):
    LATE.append(("trend_now", f"any moment: day is trending (straightness reading er_day over {th})", lambda d, trig, closed, th=th: ((reading(d, trig) or {}).get("er_day") or 0) > th))
for th in (0.10, 0.06):
    LATE.append(("trend_now", f"any moment: day is sideways (er_day under {th})", lambda d, trig, closed, th=th: ((reading(d, trig) or {}).get("er_day") if (reading(d, trig) or {}).get("er_day") is not None else 9) < th))
for th in (0.30, 0.40):
    LATE.append(("board", f"any moment: under {int(th*100)} % of books with a finished trade are in profit (bad day for everyone)", lambda d, trig, closed, th=th: (lambda x: x is not None and x < th)(profit_share(d, trig))))
for th in (0.50, 0.60):
    LATE.append(("board", f"any moment: over {int(th*100)} % of books with a finished trade are in profit (good day)", lambda d, trig, closed, th=th: (lambda x: x is not None and x > th)(profit_share(d, trig))))
for th in (0.55, 0.60, 0.65):
    LATE.append(("board", f"any moment: over {int(th*100)} % of today's finished paper trades lost", lambda d, trig, closed, th=th: (lambda x: x is not None and x > th)(lost_share(d, trig))))
for th in (0.50, 0.45):
    LATE.append(("board", f"any moment: under {int(th*100)} % of today's finished paper trades lost", lambda d, trig, closed, th=th: (lambda x: x is not None and x < th)(lost_share(d, trig))))
LATE.append(("first_trade", "after the account's first trade of the day LOST", lambda d, trig, closed: bool(closed) and (closed[0].get("pnl_rs") or 0) <= 0))
LATE.append(("first_trade", "after the account's first trade of the day WON", lambda d, trig, closed: bool(closed) and (closed[0].get("pnl_rs") or 0) > 0))
LATE.append(("first_trade", "after the account's last trade LOST", lambda d, trig, closed: bool(closed) and (closed[-1].get("pnl_rs") or 0) <= 0))
LATE.append(("first_trade", "after the account's last trade WON", lambda d, trig, closed: bool(closed) and (closed[-1].get("pnl_rs") or 0) > 0))
LATE.append(("first_trade", "account is down on the day so far", lambda d, trig, closed: bool(closed) and closed[-1]["capital_after"] < closed[0]["capital_after"] - closed[0]["pnl_rs"]))
LATE.append(("first_trade", "account is up on the day so far", lambda d, trig, closed: bool(closed) and closed[-1]["capital_after"] > closed[0]["capital_after"] - closed[0]["pnl_rs"]))

# the candidate books' own paper trades split by each late kind at their signal (first 18 | last 18)
print("\nLATE KINDS: candidate books' own paper trades taken while the kind held (lost/trades, average % a trade), first 18 | last 18")
for fam, kn, fn in LATE:
    if fam == "first_trade": continue
    row = {}
    for b in ORDER:
        r = {}
        for nm, dl in (("first18", K.H1), ("last18", K.H2)):
            ts = [t for d in dl for t in K.book_day(d, b) if fn(d, float(t.get("trigger_t") or t["t_in"]), None)]
            r[nm] = (sum(float(t["ret_pct"]) <= 0 for t in ts), len(ts), round(sum(float(t["ret_pct"]) for t in ts) / len(ts), 1) if ts else None)
        row[b] = r
    OUT["kinds"][kn] = {"books_trades_in_kind": row}
    print(f"  {kn}\n      " + "; ".join(f"{b} L{r['first18'][0]}/{r['first18'][1]} {r['first18'][2]} | L{r['last18'][0]}/{r['last18'][1]} {r['last18'][2]}" for b, r in row.items()))

print(f"\n{len(LATE)} late kinds x {len(ALT)} pools", round(time.time() - T0), "s", flush=True)
for fam, kn, fn in LATE:
    for p in ALT:
        sim(fam, kn, p, fn, "from the moment the kind holds, checked whenever the account is flat")
print("simulated", round(time.time() - T0), "s", flush=True)

# ---------- choose on the first 18 only ----------
V = OUT["variants"]; four = OUT["pools_alone"]["four"]
def show(r):
    c = r["kind_days"]
    return (f"{r['pool']:18s} | {r['kind'][:78]:78s} | days {c['all36']:2d} ({c['first18']}/{c['last18']}/{c['live10']}) | first18 {C.inr(r['first18']['end_rs']):>16s} | last18 {C.inr(r['last18']['end_rs']):>15s} L{r['last18']['lost']}/{r['last18']['trades']}"
            f" | live {C.inr(r['live10']['end_rs']):>12s} L{r['live10']['lost']}/{r['live10']['trades']} | all36 {C.inr(r['all36']['end_rs']):>18s} L{r['all36']['lost']}/{r['all36']['trades']} | costs {C.inr(r['real_costs']['end_rs']):>15s} | nobig {C.inr(r['no_big_days']['end_rs']):>14s} | +{r['days_better_than_four']} -{r['days_worse_than_four']}")
print(f"\nTODAY'S FOUR: first18 {C.inr(four['first18']['end_rs'])} | last18 {C.inr(four['last18']['end_rs'])} L{four['last18']['lost']}/{four['last18']['trades']} | live {C.inr(four['live10']['end_rs'])} L{four['live10']['lost']}/{four['live10']['trades']}"
      f" | all36 {C.inr(four['all36']['end_rs'])} L{four['all36']['lost']}/{four['all36']['trades']} | costs {C.inr(four['real_costs']['end_rs'])} | nobig {C.inr(four['no_big_days']['end_rs'])}")
print(f"\n{len(V)} switching rules. Beat the four on the first 18: {sum(r['first18']['end_rs'] > four['first18']['end_rs'] for r in V)}; of those, also beat it on the last 18: "
      f"{sum(r['first18']['end_rs'] > four['first18']['end_rs'] and r['last18']['end_rs'] > four['last18']['end_rs'] for r in V)}; and on the live 10 as well: "
      f"{sum(r['first18']['end_rs'] > four['first18']['end_rs'] and r['last18']['end_rs'] > four['last18']['end_rs'] and r['live10']['end_rs'] > four['live10']['end_rs'] for r in V)}")
print(f"Beat the four on the last 18 regardless of the first 18: {sum(r['last18']['end_rs'] > four['last18']['end_rs'] for r in V)} of {len(V)}; on live 10: {sum(r['live10']['end_rs'] > four['live10']['end_rs'] for r in V)}")
fams = sorted({r["family"] for r in V})
print("\nBEST IN EACH FAMILY BY THE FIRST 18 DAYS (kind seen on at least 8 of 36 days and 4 of the first 18)")
elig = [r for r in V if r["kind_days"]["all36"] >= 8 and r["kind_days"]["first18"] >= 4 and r["kind_days"]["last18"] >= 1]
for fam in fams:
    for r in sorted([r for r in elig if r["family"] == fam], key=lambda r: -r["first18"]["end_rs"])[:3]:
        print(f"{fam:11s} " + show(r))
print("\nBEST BY THE FIRST 18 WHATEVER THE DAY COUNT (thin kinds included)")
for r in sorted(V, key=lambda r: -r["first18"]["end_rs"])[:12]: print(f"{r['family']:11s} " + show(r))
print("\nHINDSIGHT ONLY: best on all 36 days")
for r in sorted(V, key=lambda r: -r["all36"]["end_rs"])[:8]: print(f"{r['family']:11s} " + show(r))
print("\nHINDSIGHT ONLY: best on the last 18")
for r in sorted(V, key=lambda r: -r["last18"]["end_rs"])[:8]: print(f"{r['family']:11s} " + show(r))
json.dump(OUT, open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
print("done", round(time.time() - T0), "s")
