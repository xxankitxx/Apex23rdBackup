"""a04_release: rule 3 (rest after a loss) with an early release and/or an extension. Only facts known at the signal's second are used.
feats(): what is known at `trig` about the candidate and the loss that makes it rest. make_rule(): the rule family."""
import os, sys
os.environ["APEX_PORT"] = "8984"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import r3kit as R
K = R.K
FOUR = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk")
_F = {}


def F(day):
    """the future's mid by second (the options-implied forward where the future is missing), carried forward."""
    if day not in _F:
        D = R.fl(day); f = D["fmid"].astype(float); w = D["fwd"].astype(float)
        f = np.where(np.isfinite(f) & (f > 0), f, w); ok = np.isfinite(f) & (f > 0)
        idx = np.where(ok, np.arange(len(f)), 0); np.maximum.accumulate(idx, out=idx); f = f[idx]
        first = int(np.argmax(ok)); f[:first] = f[first]
        _F[day] = (f, float(D["t_open"]))
    return _F[day]


def at(day, when):
    f, t0 = F(day); i = int(round(float(when) - t0)); return i, f[min(max(i, 0), len(f) - 1)]


def feats(day, trig, t, x, ctx, family=R.fam):
    """x = the account's losing trade (a closed row). Everything here is known at trig."""
    sg = 1.0 if t["rr"] == "CE" else -1.0
    f, t0 = F(day); i, now = at(day, trig); _, fin = at(day, x["t_in"]); j, fout = at(day, x["t_out"])
    i = min(max(i, 1), len(f) - 1); j = min(max(j, 0), i)
    seg = f[:i + 1]; since = f[j:i + 1]
    o = {"mins": (float(trig) - float(x["t_out"])) / 60.0,
         "mv_in": sg * (now - fin),                      # index beyond the losing trade's entry level, in the trade's direction
         "mv_out": sg * (now - fout),                    # index move since the loss was booked, in the trade's direction
         "worst_since": sg * ((since.min() if sg > 0 else since.max()) - fout),   # the furthest it went against that side since the loss
         "from_ext": (seg.max() - now) if sg > 0 else (now - seg.min()),          # points away from the day's high (call) / low (put) so far
         "loss_pct": 100.0 * (float(x["exit"]) / float(x["entry"]) - 1.0)}
    src = ctx["info"].get((x["src"], x["t_in"])) or {}
    b = R.bidpath(day, dict(src, t_in=x["t_in"], strike=x["strike"], rr=x["rr"], entry=x["entry"])) if src else None
    if b is not None:
        k = int(round(float(trig) - float(x["t_in"])))
        o["bid_rec"] = 100.0 * (float(b[min(max(k, 0), len(b) - 1)]) / float(x["entry"]) - 1.0) if k >= 0 else None
    else:
        o["bid_rec"] = None
    try:
        o["dS"] = float((t.get("signal_trig") or {})["S"]) - float((src.get("signal_trig") or {})["S"])
    except (KeyError, TypeError, ValueError):
        o["dS"] = None
    fx = family(x["src"])
    o["acct_win"] = any(float(c["t_out"]) > float(x["t_out"]) and c["rr"] == t["rr"] and (c.get("pnl_rs") or 0) > 0 and family(c["src"]) != fx for c in ctx["_closed"])
    o["four_win"] = any(float(p["t_in"]) >= float(x["t_out"]) and float(p["t_out"]) <= trig and p["rr"] == t["rr"] and float(p["exit"]) > float(p["entry"])
                        for bk in FOUR if family(bk) != fx for p in ctx["all"].get(bk, ()))
    return o


def make_rule(minutes=60, same_side=True, family=R.fam, rel=None, ext=None, ext_max=0, log=None):
    """rest `minutes` after a loss of the family (on that side). rel(o) True -> the rest is lifted early.
    ext(o) True -> the rest goes on after `minutes`, up to `ext_max` minutes in all. o = feats()."""
    span = max(minutes, ext_max or 0)

    def rule(day, trig, m, t, closed, ctx):
        f = family(m["book"]); ctx["_closed"] = closed
        for x in reversed(closed):
            age = (trig - float(x["t_out"])) / 60.0
            if age >= span:
                break
            if (x.get("pnl_rs") or 0) <= 0 and family(x["src"]) == f and (not same_side or x["rr"] == t["rr"]):
                o = feats(day, trig, t, x, ctx, family) if (rel or ext or log is not None) else None
                if age < minutes:
                    if rel and x["rr"] == t["rr"] and rel(o):
                        if log is not None: log.append(dict(o, day=day, book=m["book"], side=t["rr"], ret=100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), what="released"))
                        return None            # the most recent loss decides
                    if log is not None: log.append(dict(o, day=day, book=m["book"], side=t["rr"], ret=100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), what="rest"))
                    return "rest after a loss"
                if ext and x["rr"] == t["rr"] and ext(o):
                    if log is not None: log.append(dict(o, day=day, book=m["book"], side=t["rr"], ret=100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), what="extended"))
                    return "rest extended"
                return None
        return None
    return rule


def figures(by, ref):
    sc = K.evaluate(by); g = lambda k: sc[k]["end_rs"]
    return {"lost": sc["all36"]["lost"], "trades": sc["all36"]["trades"], "all36": g("all36"), "live10": g("live10"), "live_lost": sc["live10"]["lost"], "live_trades": sc["live10"]["trades"],
            "first18": g("first18"), "last18": g("last18"), "no_big": g("no_big_days"), "costs": g("real_costs"), "fall": sc["all36"]["deepest_fall_pct"],
            "better": sc["days_better_than_four"], "worse": sc["days_worse_than_four"], "ref_losers": sum(r["ret_pct"] <= 0 for r in ref), "ref_winners": sum(r["ret_pct"] > 0 for r in ref),
            "ref_big_winners": sum(r["ret_pct"] >= 20 for r in ref)}


def show(name, r):
    cr = lambda v: f"{v/1e7:9.2f}cr" if v >= 1e7 else f"{v/1e5:9.2f}L "
    return (f"{name[:40]:40s} L{r['lost']:3d}/{r['trades']:3d} all {cr(r['all36'])} live {cr(r['live10'])} h1 {cr(r['first18'])} h2 {cr(r['last18'])} nobig {cr(r['no_big'])} "
            f"cost {cr(r['costs'])} fall {r['fall']:6.1f} d+{r['better']:2d}-{r['worse']:2d} ref L{r['ref_losers']:2d} W{r['ref_winners']:2d} big{r['ref_big_winners']}")
