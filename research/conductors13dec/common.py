"""13 Dec 2026, owner: "which books had been the leader in all the taped days and which conductors (combination of
books) had been even better than the leader ... start with a capital of 1 lac and keep using the profits/losses in
the next trade with the capital left. All in every trade and use the same capital the next day."

Shared by the ten agents, so every figure in the report is counted one way.

DATA   research/books12dec/out/trades.pkl (docs/128): 36 days, 21 Oct - 11 Dec 2026.
       26 replayed days (the 28 Nov code on every tape, every book ran every day) + 10 live days (30 Nov - 11 Dec,
       live fills). 120 books. noise_brk before 2 Dec is a stand-in (the real book stepped over the recorded
       second rows), not the full engine.

MONEY  1,00,000 on the first day. Every trade buys as many whole lots as the money left buys (lot 65 x entry price),
       keeps the rest in cash, adds the trade's rupee profit or loss, and the next trade (the same day or the next
       day) starts from what is left. A trade the money cannot buy one lot of is not taken (counted as "unaffordable").
       No charges and no limit on lots (the market could not fill crores of rupees in one option: say so in the report).
       `mult` is the plain product of (1 + return) for comparison with docs/126 and docs/128.

ACCOUNT  a conductor (a pool of books) is walked with the engine's live rules by research/winners/system_report.account
       (one position at a time, first trigger wins, the same-side-after-a-loss rule and the rest as live), as docs/128
       "under the live rules". AN.mirror is the plain walk without the rules.
"""
import math
import os
import pickle
import sys
from functools import lru_cache

ROOT = r"D:\ApexOptions"
for p in (ROOT, os.path.join(ROOT, "research", "winners"), os.path.join(ROOT, "research", "books12dec")):
    if p not in sys.path:
        sys.path.insert(0, p)
from apex import config  # noqa: E402

LOT = int(config.LOT_SIZE)
START = 100_000.0
HERE = os.path.dirname(os.path.abspath(__file__))


@lru_cache(maxsize=1)
def load():
    # 13 Dec FIX 2 (found by a10): books12dec's trades.pkl dropped spot_in and signal_trig, which the live admission
    # rule reads (level rejection, falling knife); trades_full.pkl is the same table with both fields put back.
    return pickle.load(open(os.path.join(HERE, "trades_full.pkl"), "rb"))


def days():
    return sorted(load())


def live_days():
    D = load()
    return [d for d in days() if D[d]["src"] == "live"]


def books():
    D = load()
    return sorted({b for d in D for b in D[d]["books"]})


def book_trades(day, book):
    return list(load()[day]["books"].get(book) or [])


def account_trades(day, pool):
    """the conductor's trades on one day under the live rules; pool = book names in priority order"""
    import copy
    import system_report as SR
    from apex.engine import conductor as cond
    D = load()[day]["books"]
    names = [n for n in pool if n in D]
    bk = {n: {"trades": copy.deepcopy(D[n])} for n in names}
    # 13 Dec FIX (found by a08): the live admission rule refuses every book outside the live four unless it is told,
    # the way the engine's own shadow accounts tell it (conductor.regime_admit lead=/extra=). Without this, c20_9y,
    # pgb_c20_9y, p02_top1, ... never traded in any pool. The leader's place (same-side rule, no chop sieve) goes to
    # ts_c20_9y when present, else to the pool's first Leader-family book, else to its first book outside the four.
    v4 = set(cond.REGIME_V4_BOOKS) | {cond.REGIME_NOISE_BOOK}
    lead = None
    if cond.REGIME_V4_LEAD not in names:
        out4 = [n for n in names if n not in v4]
        lead = next((n for n in out4 if "c20_9" in n), out4[0] if out4 else None)
    extra = tuple(n for n in names if n not in v4 and n != lead)
    cond.SAME_SIDE_FROM = "2026-10-01"
    mem = [{"book": n, "tier": 1} for n in names]
    return SR.AS.simulate_day(day, bk, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG,
                              admit=lambda trig, m, t, closed, b: cond.regime_admit(day, m, t, closed=closed, now_s=trig,
                                                                                    lead=lead, extra=extra))["trades"]


def walk(trades_by_day, start=START, dlist=None):
    """trades_by_day: {day: [trade, ...]} in time order. Returns a summary and the ledger (one row a trade)."""
    cap, mult, peak, dd = float(start), 1.0, float(start), 0.0
    rows, per_day, skipped = [], {}, 0
    for d in (dlist or days()):
        c0 = cap
        for t in trades_by_day.get(d) or []:
            e, x = float(t["entry"]), float(t["exit"])
            lots = int(cap // (e * LOT)) if e > 0 else 0
            if lots < 1:
                skipped += 1
                continue
            pnl = lots * LOT * (x - e)
            cap += pnl
            mult *= 1.0 + float(t["ret_pct"]) / 100.0
            peak = max(peak, cap); dd = min(dd, cap / peak - 1.0)
            rows.append({"day": d, "time_in": t.get("time_in"), "time_out": t.get("time_out"), "book": t.get("src") or t.get("book"),
                         "rr": t.get("rr"), "strike": t.get("strike"), "entry": e, "exit": x, "lots": lots,
                         "ret_pct": float(t["ret_pct"]), "pnl_rs": pnl, "capital_after": cap})
        per_day[d] = 100.0 * (cap / c0 - 1.0) if c0 > 0 else 0.0
    n = len(rows)
    lost = sum(1 for r in rows if r["pnl_rs"] <= 0)
    dv = list(per_day.values())
    return {"end_rs": cap, "mult": mult, "trades": n, "lost": lost, "won": n - lost, "unaffordable": skipped,
            "up_days": sum(v > 0 for v in dv), "down_days": sum(v < 0 for v in dv), "worst_day_pct": min(dv) if dv else 0.0,
            "max_drawdown_pct": 100.0 * dd, "per_day_pct": per_day}, rows


def walk_book(book, dlist=None):
    return walk({d: book_trades(d, book) for d in (dlist or days())}, dlist=dlist)


def walk_pool(pool, dlist=None):
    return walk({d: account_trades(d, list(pool)) for d in (dlist or days())}, dlist=dlist)


def inr(x):
    s, x = ("-" if x < 0 else ""), abs(int(round(x)))
    t = str(x)
    if len(t) <= 3:
        return "Rs " + s + t
    h, rest = t[-3:], t[:-3]
    parts = []
    while len(rest) > 2:
        parts.insert(0, rest[-2:]); rest = rest[:-2]
    if rest:
        parts.insert(0, rest)
    return "Rs " + s + ",".join(parts + [h])
