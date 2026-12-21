"""a03: today's four stay; one or two shadow books may be ADDED during the day if they pass a stricter test.
The pool is never changed while a trade is held. Everything used at a moment was known at that moment:
trades finished strictly before it, and earlier taped days. Engine's own account simulator (kit / account_sim)."""
import sys, os, json, time
from bisect import bisect_left, bisect_right
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec")
import kit as K
HERE = os.path.dirname(os.path.abspath(__file__))
EPS = 1e-6
FOUR = K.FOUR; F4 = set(FOUR)
C, SR = K.C, K.SR


def fam(b):
    if "c20_9" in b: return "Leader"
    if "orbfade" in b or b.startswith("fade"): return "Fade"
    if b.startswith("apex_edge") or b.startswith("edge_"): return "Pullback"
    if b.startswith("spot_orb"): return "Opening range"
    if b.startswith("p02_") or b.startswith("p05_"): return "Forecast"
    if b.startswith("t28_"): return "t28"
    if b.startswith("noise"): return "Breakout"
    if (b[:1] in "ns") and b[1:3].isdigit() and b.endswith("_ctl"): return "control"
    return "other"


POOLFAM = {fam(b) for b in FOUR}
BASE = dict(mint=1, up=0.0, wins=0, fast=None, prev=None, fam=False, after=None, quiet=None, n_add=1, drop=False, timing="flat")


def vname(cfg):
    p = [f"{k}={cfg[k]}" for k in BASE if cfg[k] != BASE[k]]
    return "base" if not p else " ".join(p)


class Day:
    def __init__(self, d):
        self.d = d; tr = K.trades(d); self.bd = K.board(d)
        self.by = {}
        for u in sorted(tr, key=lambda u: u["_out"]):
            self.by.setdefault(u["book"], []).append(u)
        self.outs = {b: [u["_out"] for u in v] for b, v in self.by.items()}
        self.four_sig = sorted(u["_tr"] for u in tr if u["book"] in F4)
        self.n = {b: len(v) for b, v in self.by.items()}
        g = {}
        for b, v in self.by.items():
            x = 1.0
            for u in v: x *= 1.0 + float(u["ret_pct"]) / 100.0
            g[b] = 100.0 * (x - 1.0)
        self.ret = g
        self.D = C.load()[d]["books"]
        self.midnight = None
        t0 = tr[0] if tr else None
        if t0:
            import datetime
            dt = datetime.datetime.fromtimestamp(t0["_tr"], K.SR.config.IST)
            self.midnight = t0["_tr"] - (dt.hour * 3600 + dt.minute * 60 + dt.second + dt.microsecond / 1e6)
        self.cache = {}

    def lastwins(self, b, at, k):
        n = bisect_left(self.outs[b], at)
        if n < k: return False
        return all(float(u["ret_pct"]) > 0 for u in self.by[b][n - k:n])


DD = {}
PREV = {}     # day -> {book: (avg trades/day earlier, [daily ret earlier days, oldest first])}


def prep():
    for d in K.DAYS:
        DD[d] = Day(d)
    for i, d in enumerate(K.DAYS):
        e = K.DAYS[:i]; m = {}
        for b in K.BOOKS:
            m[b] = (sum(DD[x].n.get(b, 0) for x in e) / len(e) if e else None, [DD[x].ret.get(b, 0.0) for x in e])
        PREV[d] = m


def day_ok(d, b, cfg):
    """the tests that use earlier days only (same answer all day)"""
    if b in F4: return False
    if cfg["fam"] and fam(b) in POOLFAM: return False
    avg, rets = PREV[d][b]
    if cfg["fast"] is not None and (avg is None or avg >= cfg["fast"]): return False
    if cfg["prev"] is not None:
        r = rets[-cfg["prev"]:]
        if not r: return False
        x = 1.0
        for v in r: x *= 1.0 + v / 100.0
        if x <= 1.0: return False
    return True


def chosen(dy, cfg, ok, at, dropped):
    key = (bisect_left(dy.bd.outs, at), dropped)
    if key in dy.cache: return dy.cache[key]
    out, fams = [], set()
    for prof, b, cnt in dy.bd.standings(at):
        if prof <= cfg["up"] or len(out) >= cfg["n_add"]: break
        if b not in ok or b in dropped or cnt < cfg["mint"]: continue
        if cfg["wins"] and not dy.lastwins(b, at, cfg["wins"]): continue
        if cfg["fam"] and fam(b) in fams: continue
        out.append(b); fams.add(fam(b))
    dy.cache[key] = out
    return out


def run_day(d, cfg):
    dy = DD[d]; dy.cache = {}
    ok = {b for b in K.BOOKS if day_ok(d, b, cfg)}      # earlier days only: nothing about today's trade count
    names = [n for n in FOUR + sorted(ok) if n in dy.D]
    bk = {n: {"trades": dy.D[n]} for n in names}
    t_after = dy.midnight + cfg["after"] * 3600 if cfg["after"] is not None else None
    q = cfg["quiet"] * 60.0 if cfg["quiet"] is not None else None

    def admit(tg, m, t, closed, books):
        b = m["book"]
        if b in F4:
            return K.live_rule(d, m, t, closed, tg)
        if t_after is not None and tg < t_after: return "too early"
        if q is not None:
            i = bisect_right(dy.four_sig, tg)
            if i and dy.four_sig[i - 1] > tg - q: return "the four signalled lately"
        dropped = frozenset(x["src"] for x in closed if x["src"] not in F4 and float(x["exit"]) <= float(x["entry"])) if cfg["drop"] else frozenset()
        at = tg if (cfg["timing"] == "flat" or not closed) else max(float(x["t_out"]) for x in closed) + EPS
        if b not in chosen(dy, cfg, ok, at, dropped): return "not an added book now"
        return K.live_rule(d, m, t, closed, tg, extra=(b,))
    mem = [{"book": n, "tier": 1} for n in names]
    return SR.AS.simulate_day(d, bk, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG, admit=admit)["trades"]


def stats(by, sc):
    f = K.four_days(); key = lambda ts: {(t.get("src"), t["t_in"]) for t in ts}
    led = sc["ledger"]; out = {}
    for nm, dl in (("all36", K.DAYS), ("first18", K.H1), ("last18", K.H2), ("live10", K.LIVE)):
        s = set(dl); x = [r for r in led if r["day"] in s and r["book"] not in F4]
        out["added_" + nm] = {"trades": len(x), "lost": sum(r["pnl_rs"] <= 0 for r in x),
                              "avg_ret_pct": round(sum(r["ret_pct"] for r in x) / len(x), 2) if x else None,
                              "rupees": sum(r["pnl_rs"] for r in x),
                              "four_blocked": sum(len(key(f[d]) - key(by[d])) for d in dl)}
    bk = {}
    for r in led:
        if r["book"] not in F4:
            m = bk.setdefault(r["book"], [0, 0]); m[0] += 1; m[1] += r["pnl_rs"] <= 0
    out["added_books"] = dict(sorted(bk.items(), key=lambda kv: -kv[1][0]))
    return out


def run(cfg):
    by = {d: run_day(d, cfg) for d in K.DAYS}
    sc = K.evaluate(by); st = stats(by, sc)
    row = {"cfg": dict(cfg), "name": vname(cfg)}
    for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10"):
        row[k] = sc[k]
    row["days_better"] = sc["days_better_than_four"]; row["days_worse"] = sc["days_worse_than_four"]
    row.update(st)
    return row, by, sc


def show(r):
    a, f, h, l, rc = r["all36"], r["first18"], r["last18"], r["live10"], r["real_costs"]
    A, A1, A2, AL = r["added_all36"], r["added_first18"], r["added_last18"], r["added_live10"]
    return (f"{r['name'][:58]:58s} H1 {f['end_rs']:>13,d} | H2 {h['end_rs']:>10,d} | all {a['end_rs']:>14,d} {a['trades']:4d} L{a['lost']:3d} | live {l['end_rs']:>8,d} | cost {rc['end_rs']:>12,d} "
            f"| add H1 {A1['trades']:3d} L{A1['lost']:3d} {A1['avg_ret_pct']} blk {A1['four_blocked']:2d} | add all {A['trades']:3d} L{A['lost']:3d} {A['avg_ret_pct']} blk {A['four_blocked']:2d} | d +{r['days_better']} -{r['days_worse']}")
