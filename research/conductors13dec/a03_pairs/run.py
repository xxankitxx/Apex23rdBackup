"""a03: every two-book conductor under the live rules (C.walk_pool), 1,00,000 start.
Speed-up (results identical, checked against C.walk_pool on a sample): a day's conductor trades depend only on
the day and the pool, not on money, so they are cached per (day, pool). On a day where only one of the two books
traded, that book is simulated alone but in its pair role (lead/extra, as the fixed common.py sets them; checked), and on a day where neither traded there
are none."""
import sys, time, json, random, itertools, pickle, os
sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
D = C.load(); DAYS = C.days(); LIVE = C.live_days(); B = C.books()
ACCOUNT = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]

def fam(b):  # docs/128 families (books12dec/report_pdf.py)
    if "c20_9" in b: return "Leader"
    if b.startswith(("apex_edge", "edge_")): return "Pullback"
    if b.startswith("spot_orb"): return "Opening-range"
    if b == "noise_brk": return "Breakout"
    if b.startswith("fade") or b == "orbfade": return "Fade"
    if b.startswith(("p02_", "p05_")): return "Forecast"
    if b.startswith("t28_"): return "t28"
    return "other"

import system_report as SR
from apex.engine import conductor as cond
V4 = set(cond.REGIME_V4_BOOKS) | {cond.REGIME_NOISE_BOOK}

def roles(pool):
    """the lead/extra choice exactly as the fixed common.account_trades makes it (13 Dec fix)"""
    names = [n for n in pool if n in B]
    lead = None
    if cond.REGIME_V4_LEAD not in names:
        out4 = [n for n in names if n not in V4]
        lead = next((n for n in out4 if "c20_9" in n), out4[0] if out4 else None)
    extra = tuple(n for n in names if n not in V4 and n != lead)
    return lead, extra

def fast_account(d, pool, lead, extra):
    """fixed common.account_trades without the two deep copies (trades and weather_trig are flat dicts; a two-level
    copy gives the same protection). lead/extra come from the WHOLE pool (roles), so a day where only one book of the
    pair traded is simulated with that book in its pair role. Checked against C.walk_pool below."""
    bk = D[d]["books"]
    names = [n for n in pool if n in bk]
    cond.SAME_SIDE_FROM = "2026-10-01"
    books = {n: {"trades": [{k: (dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v) for k, v in t.items()}
                            for t in bk[n]]} for n in names}
    mem = [{"book": n, "tier": 1} for n in names]
    return SR.AS.simulate_day(d, books, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG,
                              admit=lambda trig, m, t, closed, b_: cond.regime_admit(d, m, t, closed=closed, now_s=trig,
                                                                                    lead=lead, extra=extra))["trades"]

traded = {b: {d for d in DAYS if D[d]["books"].get(b)} for b in B}
one_cache = {}
def one(d, x, lead, extra):
    """a day where only x of the pair traded: depends only on x's role (is it the lead, is it an extra)"""
    k = (d, x, lead == x, x in extra, lead is None, cond.REGIME_V4_LEAD == x)
    if k not in one_cache:
        one_cache[k] = fast_account(d, [x], lead if lead == x else None, tuple(e for e in extra if e == x))
    return one_cache[k]

def pair_by_day(a, b):
    lead, extra = roles([a, b])
    out = {}
    for d in DAYS:
        ia, ib = d in traded[a], d in traded[b]
        if ia and ib: out[d] = fast_account(d, [a, b], lead, extra)
        elif ia: out[d] = one(d, a, lead, extra)
        elif ib: out[d] = one(d, b, lead, extra)
    return out

def pool_by_day(pool):
    lead, extra = roles(pool)
    return {d: fast_account(d, list(pool), lead, extra) for d in DAYS}

def summ(byday, extra=None):
    s, _ = C.walk(byday)
    l, _ = C.walk(byday, dlist=LIVE)
    r = {k: s[k] for k in ("end_rs", "mult", "trades", "lost", "won", "unaffordable", "up_days", "down_days", "worst_day_pct", "max_drawdown_pct")}
    r.update(live_end_rs=l["end_rs"], live_trades=l["trades"], live_lost=l["lost"], live_won=l["won"],
             live_up_days=l["up_days"], live_down_days=l["down_days"])
    if extra: r.update(extra)
    return r

# solo results (the book's own live-rules walk via C.walk_book is the plain book; we rank solos by C.walk_book as the brief's "solo result")
solo = {}
for b in B:
    s, _ = C.walk_book(b)
    solo[b] = s["end_rs"]
solo_rules = {b: summ(pool_by_day([b])) for b in B}
print("solos", round(time.time() - T0, 1), "s", flush=True)
order = sorted(B, key=lambda b: -solo[b])
rank = {b: i for i, b in enumerate(order)}

# check the shortcut on a sample against the brief's own C.walk_pool
random.seed(13)
sample = random.sample(list(itertools.combinations(order, 2)), 50) + [(x, y) for x in order[:6] for y in order[:6] if x < y][:10] + [('c20_9y', 'spot_orb45'), ('ts_c20_9y', 'c20_9y'), ('apex_edge', 'noise_brk')]
for a, b in sample:
    if rank[a] > rank[b]: a, b = b, a
    ref, _ = C.walk_pool([a, b]); got, _ = C.walk(pair_by_day(a, b))
    assert abs(ref["end_rs"] - got["end_rs"]) < 1e-6 and ref["trades"] == got["trades"], (a, b, ref["end_rs"], got["end_rs"])
print("shortcut check", len(sample), "pairs ok vs fixed C.walk_pool", round(time.time() - T0, 1), "s", flush=True)

# reference lines
acct = summ(pool_by_day(ACCOUNT))
print('account', C.inr(acct['end_rs']), acct['trades'], acct['lost'], flush=True)
assert C.inr(acct['end_rs']) == 'Rs 33,91,32,844' and acct['trades'] == 257
chk = summ(pool_by_day(['ts_c20_9y', 'spot_orb45', 'apex_edge'])); print('ts+orb+edge', C.inr(chk['end_rs']), flush=True)
assert C.inr(chk['end_rs']) == 'Rs 72,51,33,940'
best_single = order[0]
ref = {"account_four": acct, "best_single_book": best_single, "best_single_plain_walk": C.walk_book(best_single)[0]["end_rs"],
       "best_single_live_rules": solo_rules[best_single]}

rows = []
for i, (a, b) in enumerate(itertools.combinations(order, 2)):  # a has the better solo result -> first priority
    r = summ(pair_by_day(a, b), {"first": a, "second": b, "fam_first": fam(a), "fam_second": fam(b)})
    rows.append(r)
    if i % 1000 == 0: print(i, round(time.time() - T0, 1), "s", flush=True)
rows.sort(key=lambda r: -r["end_rs"])
for i, r in enumerate(rows): r["rank"] = i + 1

# best 50: other order
for r in rows[:50]:
    rv = summ(pair_by_day(r["second"], r["first"]))
    r["reversed_end_rs"] = rv["end_rs"]; r["reversed_trades"] = rv["trades"]; r["reversed_live_end_rs"] = rv["live_end_rs"]

# entry overlap (twins = same entries) for top pairs
def entries(b): return {(d, t.get("time_in"), t.get("side") or t.get("rr")) for d in DAYS for t in D[d]["books"].get(b) or []}
def overlap(a, b):
    ea, eb = {(d, ti) for d, ti, _ in entries(a)}, {(d, ti) for d, ti, _ in entries(b)}
    return len(ea & eb) / max(1, min(len(ea), len(eb)))
for r in rows[:100]: r["entry_overlap"] = round(overlap(r["first"], r["second"]), 3)

json.dump({"note": "RERUN AFTER BOTH 13 Dec common.py FIXES (lead=/extra= admission; trades_full.pkl with spot_in and signal_trig). every two-book conductor, live rules (common.account_trades), 1,00,000 start, all-in, carried; first = higher priority = better solo plain walk; live_* = the 10 live days alone from 1,00,000; entry_overlap = share of the smaller book's entries (day, minute) the other book also took",
           "reference": ref, "solo_plain_walk_rs": solo, "solo_live_rules": solo_rules, "pairs": rows,
           "runtime_s": round(time.time() - T0, 1)},
          open(os.path.join(HERE, "result.json"), "w"), indent=1, default=float)
print("done", round(time.time() - T0, 1), "s")
