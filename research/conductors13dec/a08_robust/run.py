"""a08_robust, 13 Dec 2026: stress the candidate conductors under real-world frictions.
Trades per day come from common.py (account_trades under the live rules for pools; book_trades for a single book,
matching the brief's checked figures). The money walk is re-done here so charges and a fill limit can be added."""
import json, os, sys, time, random
sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
DAYS = C.days(); LIVE = C.live_days(); REPLAY = [d for d in DAYS if d not in LIVE]
LOT = C.LOT
BIG = ["2026-10-27", "2026-11-17"]

A = json.load(open(os.path.join(C.ROOT, "research", "books12dec", "out", "analysis.json")))
cands = [
    ("today4", ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]),
    ("today3_no_noise", ["ts_c20_9y", "spot_orb45", "apex_edge"]),
    ("c20_orb_edge", ["c20_9y", "spot_orb45", "apex_edge"]),
    ("pgb_orb_edge", ["pgb_c20_9y", "spot_orb45", "apex_edge"]),
    ("ts_c20_9y_alone", ["ts_c20_9y"]),
    ("c20_9y_alone", ["c20_9y"]),
    ("pgb_c20_9y_alone", ["pgb_c20_9y"]),
    ("doc128_best", ["ts_c20_9y", "apex_edge", "fade3x", "p05_adaptive"]),
    ("today3_p02", ["ts_c20_9y", "spot_orb45", "apex_edge", "p02_top1"]),
]
for i, t in enumerate(A["top"][:15]):
    cands.append((f"top{i+1:02d}", list(t["pool"])))


import copy
import system_report as SR
from apex.engine import conductor as cond
V4 = set(cond.REGIME_V4_BOOKS) | {cond.REGIME_NOISE_BOOK}


def account_fixed(day, pool):
    """SR.account, but books outside the live four are admitted the way the engine's own shadow accounts admit them
    (conductor.regime_admit lead=/extra=): a c20-family first book takes the leader's place, the rest ride as extras.
    common.account_trades leaves lead/extra unset, so regime_admit silently refuses every book outside the live four."""
    D = C.load()[day]["books"]
    names = [n for n in pool if n in D]
    bk = {n: {"trades": copy.deepcopy(D[n])} for n in names}
    lead = pool[0] if pool[0] not in V4 else None
    extra = tuple(n for n in pool if n not in V4 and n != lead)
    cond.SAME_SIDE_FROM = "2026-10-01"
    mem = [{"book": n, "tier": 1} for n in names]
    return SR.AS.simulate_day(day, bk, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG,
                              admit=lambda trig, m, t, closed, b: cond.regime_admit(day, m, t, closed=closed, now_s=trig,
                                                                                    lead=lead, extra=extra))["trades"]


def trades_for(pool):
    if len(pool) == 1:
        return {d: C.book_trades(d, pool[0]) for d in DAYS}
    return {d: account_fixed(d, list(pool)) for d in DAYS}


def trades_common(pool):
    return {d: C.account_trades(d, list(pool)) for d in DAYS}


def walk(tbd, dlist, rate=0.0, cap_limit=None, start=C.START):
    """rate: charge as a share of premium, each side; cap_limit: most premium one trade may hold (rest idle)."""
    cap = float(start); n = lost = 0; per_day = {}
    for d in dlist:
        c0 = cap
        for t in tbd.get(d) or []:
            e, x = float(t["entry"]), float(t["exit"])
            if e <= 0:
                continue
            lots = int(cap // (e * LOT * (1 + rate)))
            if cap_limit is not None:
                lots = min(lots, int(cap_limit // (e * LOT)))
            if lots < 1:
                continue
            q = lots * LOT
            pnl = q * (x - e) - rate * q * (e + x)
            cap += pnl; n += 1; lost += pnl <= 0
        per_day[d] = cap / c0 - 1.0 if c0 > 0 else 0.0
    return {"end_rs": round(cap), "trades": n, "lost": lost}, per_day


def boot(tbd, rate, cap_limit, draws=2000, seed=13):
    rng = random.Random(seed); ends = []
    for _ in range(draws):
        seq = [rng.choice(DAYS) for _ in DAYS]
        # a day can be drawn twice: walk() keys by day, so walk the list directly
        cap = C.START
        for d in seq:
            for t in tbd.get(d) or []:
                e, x = float(t["entry"]), float(t["exit"])
                if e <= 0:
                    continue
                lots = int(cap // (e * LOT * (1 + rate)))
                if cap_limit is not None:
                    lots = min(lots, int(cap_limit // (e * LOT)))
                if lots < 1:
                    continue
                q = lots * LOT
                cap += q * (x - e) - rate * q * (e + x)
        ends.append(cap)
    ends.sort()
    return {"below_1lakh_pct": round(100.0 * sum(e < C.START for e in ends) / draws, 1),
            "p10_rs": round(ends[int(0.10 * draws)]), "median_rs": round(ends[draws // 2]),
            "p90_rs": round(ends[int(0.90 * draws) - 1])}


out = {"days": len(DAYS), "live_days": LIVE, "big_days": BIG, "rows": []}
seen = {}
for name, pool in cands:
    key = tuple(pool)
    tbd = trades_for(pool)
    r = {"name": name, "pool": pool}
    if len(pool) > 1:
        r["common_py_as_is"], _ = walk(trades_common(pool), DAYS)
    import collections
    r["trades_by_book"] = dict(collections.Counter(t.get("src") or t.get("book") or pool[0] for d in DAYS for t in tbd[d]))
    r["as_is"], pd = walk(tbd, DAYS)
    best3 = sorted(DAYS, key=lambda d: pd[d], reverse=True)[:3]
    r["best3_days"] = best3
    r["no_27oct"], _ = walk(tbd, [d for d in DAYS if d != BIG[0]])
    r["no_17nov"], _ = walk(tbd, [d for d in DAYS if d != BIG[1]])
    r["no_both"], _ = walk(tbd, [d for d in DAYS if d not in BIG])
    r["no_own_best3"], _ = walk(tbd, [d for d in DAYS if d not in best3])
    r["charge_0.25"], _ = walk(tbd, DAYS, rate=0.0025)
    r["charge_0.5"], _ = walk(tbd, DAYS, rate=0.005)
    r["cap_25L"], _ = walk(tbd, DAYS, cap_limit=25e5)
    r["cap_1cr"], _ = walk(tbd, DAYS, cap_limit=1e7)
    r["real_0.5_25L"], _ = walk(tbd, DAYS, rate=0.005, cap_limit=25e5)
    r["real_0.5_25L_no_both"], _ = walk(tbd, [d for d in DAYS if d not in BIG], rate=0.005, cap_limit=25e5)
    r["real_0.5_25L_live"], _ = walk(tbd, LIVE, rate=0.005, cap_limit=25e5)
    r["replay_only"], _ = walk(tbd, REPLAY)
    r["live_only"], _ = walk(tbd, LIVE)
    r["boot_as_is"] = boot(tbd, 0.0, None)
    r["boot_real"] = boot(tbd, 0.005, 25e5)
    r["same_as"] = seen.get(json.dumps(r["as_is"]) + json.dumps(r["live_only"]))
    seen.setdefault(json.dumps(r["as_is"]) + json.dumps(r["live_only"]), name)
    out["rows"].append(r)
    print(f"{name:18s} {C.inr(r['as_is']['end_rs']):>22s} real {C.inr(r['real_0.5_25L']['end_rs']):>16s}  {time.time()-T0:.0f}s", flush=True)

rank = sorted(out["rows"], key=lambda r: -r["real_0.5_25L"]["end_rs"])
asis = sorted(out["rows"], key=lambda r: -r["as_is"]["end_rs"])
pos = {r["name"]: i + 1 for i, r in enumerate(asis)}
out["rank_real"] = [{"rank": i + 1, "as_is_rank": pos[r["name"]], "name": r["name"], "pool": r["pool"],
                     "end_rs": r["real_0.5_25L"]["end_rs"], "trades": r["real_0.5_25L"]["trades"],
                     "lost": r["real_0.5_25L"]["lost"]} for i, r in enumerate(rank)]
out["seconds"] = round(time.time() - T0)
json.dump(out, open(os.path.join(HERE, "result.json"), "w"), indent=1)
print("done", out["seconds"], "s")
