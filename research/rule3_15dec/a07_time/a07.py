"""a07: rule 3 by time of day and kind of day. Helpers. Everything is measured up to the signal's time only."""
import os, sys, json, time
os.environ["APEX_PORT"] = "8987"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import r3kit as R
K = R.K
EXP = set(R.EXPIRY)
BIG = ("2026-10-27", "2026-11-17")


def hr(t):
    """IST clock as a decimal hour"""
    return ((float(t) + 19800.0) % 86400.0) / 3600.0


def part(t):
    h = hr(t)
    return "morning" if h < 11.0 else ("midday" if h < 13.5 else "afternoon")


_f = {}


def _fw(day):
    if day not in _f:
        D = R.fl(day); f = np.asarray(D["fwd"], float).copy()
        ok = np.isfinite(f); idx = np.where(ok, np.arange(len(f)), 0); np.maximum.accumulate(idx, out=idx); f = f[idx]
        f[:int(np.argmax(ok))] = f[int(np.argmax(ok))]
        _f[day] = (float(D["t_open"]), f, np.maximum.accumulate(f), np.minimum.accumulate(f))
    return _f[day]


def kind(day, t):
    """index facts up to second t only: er = |move from open| / (high - low so far); move_pct = move from open in %; rng_pct = range so far in %"""
    t0, f, hi, lo = _fw(day); i = int(min(max(round(float(t) - t0), 1), len(f) - 1))
    rng = hi[i] - lo[i]; mv = f[i] - f[0]
    j = max(0, i - 3600); seg = f[j:i + 1]; r60 = seg.max() - seg.min()
    return {"er": abs(mv) / rng if rng > 0 else 0.0, "move_pct": 100.0 * mv / f[0], "rng_pct": 100.0 * rng / f[0],
            "er60": abs(f[i] - f[j]) / r60 if r60 > 0 else 0.0, "mv60": f[i] - f[j]}


def rule(minutes=60, on=None, same_side=True, why="rest after a loss"):
    """minutes: number or f(day, loss, trig) -> minutes; on: f(day, loss, trig, t) -> bool (rule applies), None = always"""
    def r(day, trig, m, t, closed, ctx):
        f = R.fam(m["book"])
        for x in reversed(closed):
            if trig >= float(x["t_out"]) + 60.0 * 240:
                break
            if (x.get("pnl_rs") or 0) <= 0 and R.fam(x["src"]) == f and (not same_side or x["rr"] == t["rr"]):
                mins = minutes(day, x, trig) if callable(minutes) else minutes
                if mins > 0 and trig < float(x["t_out"]) + 60.0 * mins and (on is None or on(day, x, trig, t)):
                    return why
        return None
    return r


def score(r, **kw):
    by, ref = R.run(r, **kw); sc = K.evaluate(by)
    return by, ref, sc


def row(name, sc, ref):
    g = lambda k: sc[k]
    return {"name": name, "lost": g("all36")["lost"], "trades": g("all36")["trades"], "all36": g("all36")["end_rs"], "live10": g("live10")["end_rs"],
            "live_lost": g("live10")["lost"], "live_trades": g("live10")["trades"], "first18": g("first18")["end_rs"], "last18": g("last18")["end_rs"],
            "no_big": g("no_big_days")["end_rs"], "real_costs": g("real_costs")["end_rs"] if isinstance(g("real_costs"), dict) else g("real_costs"),
            "fall": g("all36")["deepest_fall_pct"], "worst_day": g("all36")["worst_day_pct"], "better": g("days_better_than_four"), "worse": g("days_worse_than_four"),
            "ref_losers": sum(x["ret_pct"] <= 0 for x in ref), "ref_winners": sum(x["ret_pct"] > 0 for x in ref),
            "ref_best_winner": max([x["ret_pct"] for x in ref] or [0.0])}


def cr(x):
    return f"{x / 1e7:,.2f} cr" if abs(x) >= 1e7 else f"{x / 1e5:,.2f} L"


def show(r):
    return (f"{r['name']:<44} L {r['lost']:>3}/{r['trades']:<3} all {cr(r['all36']):>12} live {cr(r['live10']):>8} f18 {cr(r['first18']):>10} l18 {cr(r['last18']):>10} "
            f"nobig {cr(r['no_big']):>9} costs {cr(r['real_costs']):>9} fall {r['fall']:>6} +{r['better']}/-{r['worse']} ref L{r['ref_losers']} W{r['ref_winners']} maxW {r['ref_best_winner']}")
