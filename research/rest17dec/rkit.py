"""17 Dec 2026 (owner: "It should have been applied to all the books. If they make a loss, rest them for one hour and
let the filler or the best book of that day take its place. Test this first thoroughly on all taped days.")

Read-only research: nothing in the live system changes. The account's walk is the study's (research/best15dec: the
engine's own account simulator over every book's recorded trades), the account's rules are the ENGINE's
(apex/engine/summit.refuse), and 16 and 17 Dec are added from the live record, so 40 taped days.

    import rkit as T
    by, ref = T.run(T.LIVE)                                   # the live account as it traded on 17 Dec
    by, ref = T.run(T.LIVE, T.rest(60))                       # + every book rests 60 min after its own loss
    by, ref = T.run(T.LIVE, T.rest(60), fill="any")           # + the filler may trade while a book rests
    by, ref = T.run(T.LIVE, T.rest(60), stand="best")         # + the day's best book may trade while a book rests
"""
import json, os, sys
from bisect import bisect_left
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = r"D:\ApexOptions"
os.environ.setdefault("APEX_PORT", "8994")
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "best15dec"))
import akit as AK, rebuild3 as R3
import summit as RS
from apex.engine import summit as SM
BK, K = AK.BK, AK.K
loss = BK.loss
NEW2 = ["2026-12-16", "2026-12-17"]
FB = "spot_pb45"; LEAD = "ts_c20_9y"
POOL = [LEAD, "spot_orb45", "apex_edge", "noise_brk", FB]
NICE = {LEAD: "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout", FB: "Filler"}
START, LOT = RS.START, RS.LOT


def _load_day(d):
    J = json.load(open(os.path.join(ROOT, "data", "paper", d + ".json"), encoding="utf-8")); books = {}
    for b, x in J.items():
        if b not in K.BOOKS or not isinstance(x, dict) or "trades" not in x: continue
        books[b] = sorted([dict(t) for t in x["trades"] if t.get("exit") is not None and t.get("rr") in ("CE", "PE") and t.get("ret_pct") is not None and t.get("t_in")], key=lambda t: t["t_in"])
    return books


for _d in NEW2:
    if _d not in AK._D: AK._D[_d] = {"src": "live", "books": _load_day(_d)}
DAYS = list(RS.DAYS) + NEW2
KIND = {d: AK._D[d]["src"] for d in DAYS}
LIVE_DAYS = [d for d in DAYS if KIND[d] == "live"]
SM._grid = lambda day: AK.tape(day)
RDIR = os.path.join(HERE, "ranges")


def _ranges():
    p = os.path.join(RDIR, "ranges.json")
    if os.path.exists(p) and set(json.load(open(p))) >= set(DAYS): return
    os.makedirs(RDIR, exist_ok=True); rows = {}
    for d in DAYS:
        tp = SM.offline_tape(d)
        rows[d] = {"range": tp.day_range(), "first30": tp.first_range(1800), "upto": int(tp.k), "from_open": tp.from_open()}
    json.dump(rows, open(p, "w"), indent=0, sort_keys=True)


_ranges()
# 17 Dec finding: the LIVE engine's waiting signal carries no index level ("spot_in" is written only once the trade is
# open, apex/engine/paper.py request_entry), so its "level rejection" check (apex/engine/conductor.py regime_admit: no
# re-entry on a side within 5 points of a losing trade's level for 45 min) can only read the level out of the reason
# text, which only the Opening-range book writes ("spot 25696.2 broke ..."). The recorded trades DO carry spot_in, so
# every earlier study applied the check to every book. AS_LIVE = True (default here) admits as the live engine really
# does; False admits as the earlier studies did.
AS_LIVE = [True]
_admit0 = BK.cond.regime_admit


def _admit(day, m, trade, **kw):
    if AS_LIVE[0] and trade.get("spot_in") is not None:
        trade = {k: v for k, v in trade.items() if k != "spot_in"}
    return _admit0(day, m, trade, **kw)


BK.cond.regime_admit = _admit
ENTRY = tuple(SM.SUMMIT_RULES)
LIVE = tuple(r for r in ENTRY if r != "iv_line") + ("late_take",)        # the live account from 17 Dec (volatility rule off)
SUMMIT = ENTRY + ("late_take",)                                           # the same with the volatility rule on
ALPHA = tuple(SM.ALPHA_RULES)


def eng(rules):
    rules = tuple(r for r in ENTRY if r in rules)

    def rule(day, trig, m, t, closed, ctx):
        return SM.refuse(m["book"], t["rr"], t["strike"], trig, closed, SM.OfflineEnv(day, t, ctx["all"], folder_=RDIR), rules, {})
    return rule


def _within(x, trig, mins): return float(x["t_out"]) <= trig < float(x["t_out"]) + 60.0 * mins


def rest(mins=60, same_side=False, only=None, paper=False):
    """the owner's rule: a book that made a loss takes no trade for `mins` minutes.
    same_side: only on the side it lost. only: apply to these books alone. paper: count the book's OWN recorded loss
    (whether or not the account took that trade) instead of the account's loss in that book."""
    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]
        if only is not None and b not in only: return None
        if paper:
            hit = any(_within(x, trig, mins) and float(x["exit"]) <= float(x["entry"]) and (not same_side or x["rr"] == t["rr"]) for x in ctx["all"].get(b) or [])
        else:
            hit = any(loss(x) and x.get("src") == b and _within(x, trig, mins) and (not same_side or x["rr"] == t["rr"]) for x in closed)
        return "REST: the book lost in the last %d min" % mins if hit else None
    return rule


def resting(trig, closed, mins, side=None):
    """pool books (not the filler) resting now under the owner's rule: they lost for the account in the last `mins` minutes."""
    return [x for x in closed if loss(x) and x.get("src") in POOL and x.get("src") != FB and _within(x, trig, mins) and (side is None or x["rr"] == side)]


def filler(mode, mins=60):
    """when the filler may trade. 'now': as live (60 min after a losing Leader trade, that side). 'any': also while any
    of the four rests after a loss, either side. 'side': also while one rests, on the side that lost. 'free': always."""
    def rule(day, trig, m, t, closed, ctx):
        if m["book"] != FB or mode == "free": return None
        ok = any(loss(x) and SM.fam(x.get("src")) == "Leader" and x["rr"] == t["rr"] and _within(x, trig, 60) for x in closed)
        if not ok and mode in ("any", "side"):
            ok = bool(resting(trig, closed, mins, t["rr"] if mode == "side" else None))
        return None if ok else "FILLER: outside its window"
    return rule


class Board:
    """the day's best book so far: among books outside the five, the highest paper result from trades it had FINISHED by now."""
    def __init__(self, allb, pick=None):
        tr = sorted((float(t["t_out"]), b, float(t["exit"]) / float(t["entry"])) for b, v in allb.items() if b not in POOL and (pick is None or pick(b)) for t in v)
        self.tr = tr; self.outs = [x[0] for x in tr]; self.cache = {}

    def leader(self, now):
        n = bisect_left(self.outs, now)
        if n not in self.cache:
            g = {}
            for _, b, r in self.tr[:n]: g[b] = g.get(b, 1.0) * r
            best = max(g.items(), key=lambda kv: (kv[1], kv[0])) if g else None
            self.cache[n] = best[0] if best and best[1] > 1.0 else None
        return self.cache[n]


def standin(mode, mins=60):
    """books outside the five. None: never. 'best': the day's best book so far, in profit, while one of the four rests
    after a loss (either side). 'best_side': same, only on the side that lost."""
    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]
        if b in POOL: return None
        if not mode: return "STAND-IN: off"
        if not resting(trig, closed, mins, t["rr"] if mode == "best_side" else None): return "STAND-IN: no book is resting"
        bd = ctx["state"].get("board")
        if bd is None: bd = ctx["state"]["board"] = Board(ctx["all"])
        return None if bd.leader(trig) == b else "STAND-IN: not the day's best book"
    return rule


def spec(stand):
    others = [b for b in K.BOOKS if b not in POOL] if stand else []
    return {**AK.SPEC, "extra": [FB] + others}


def run(rules, extra=None, fill="now", stand=None, mins=60, days=None):
    """{day: [account trades]}, [refusals]. rules: the engine rule names in force (and 'late_take')."""
    r = tuple(x for x in rules if x != "filler") if "filler" in rules else tuple(rules)
    parts = [eng(r), filler(fill, mins) if "filler" in rules else None, extra, standin(stand, mins)]
    by, ref = BK.run(spec(stand), BK.both(*parts), days=days or DAYS, xform=R3.late_take() if "late_take" in rules else None)
    return by, [x for x in ref if not x["rule"].startswith(("FILLER", "STAND-IN", "summit: the filler"))]


def src(t): return t.get("src") or t.get("book")
def key(t): return (round(float(t["t_in"])), src(t), t["rr"], float(t["strike"]))


def day_mult(trades, rate=0.0):
    pot = START
    for t in trades:
        e, x = float(t["entry"]), float(t["exit"]); lots = int(pot // (e * LOT * (1 + rate)))
        if e > 0 and lots >= 1: pot += lots * LOT * (x - e) - rate * lots * LOT * (e + x)
    return pot / START


def walk(by, days, rate=0.0):
    """the owner's way: Rs 1,00,000, all the money in every trade, carried day to day. fresh_pct = the day from Rs 1,00,000."""
    pot = START; rows = []; led = []
    for d in days:
        p0 = pot; n = l = 0
        for t in by.get(d) or []:
            e, x = float(t["entry"]), float(t["exit"]); lots = int(pot // (e * LOT * (1 + rate)))
            if e <= 0 or lots < 1: continue
            pnl = lots * LOT * (x - e) - rate * lots * LOT * (e + x); pot += pnl; n += 1; l += pnl <= 0
            led.append({"day": d, "t_in": float(t["t_in"]), "t_out": float(t["t_out"]), "book": src(t), "rr": t["rr"], "strike": float(t["strike"]), "entry": e, "exit": x,
                        "ret_pct": round(100 * (x / e - 1), 2), "reason": t.get("reason"), "pnl_rs": round(pnl), "money": round(pot)})
        rows.append({"day": d, "trades": n, "lost": l, "fresh_pct": round(100 * (day_mult(by.get(d) or [], rate) - 1), 2), "money": round(pot)})
    f = [r["fresh_pct"] for r in rows]; top = sorted(f, reverse=True)
    def prod(v):
        m = 1.0
        for x in v: m *= 1 + x / 100.0
        return m
    return {"end": round(pot), "trades": len(led), "lost": sum(r["pnl_rs"] <= 0 for r in led), "won": sum(r["pnl_rs"] > 0 for r in led),
            "up": sum(x > 0 for x in f), "down": sum(x < 0 for x in f), "flat": sum(x == 0 for x in f), "sum_fresh": round(sum(f), 1),
            "median_fresh": round(sorted(f)[len(f) // 2], 2) if f else 0.0, "worst": min(rows, key=lambda r: r["fresh_pct"]) if rows else None,
            "x_fresh": round(prod(f), 3), "x_no_top3": round(prod(top[3:]), 3), "big_wins": sum(r["ret_pct"] >= 20 for r in led),
            "full_stops": sum(r["ret_pct"] <= -9.5 for r in led), "days": rows, "ledger": led}
