"""a01_length: how long the rest lasts. Rule factories + one-row summary. Nothing here reads the candidate's exit to decide."""
import os, sys, json, math
os.environ["APEX_PORT"] = "8981"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import r3kit as R
INF = float("inf")
FAMS = ("Leader", "Pullback", "Opening range", "Breakout")


def fam(b):
    f = R.fam(b)
    return "Breakout" if f == "noise_brk" else f


def idx(day, when):
    d = R.fl(day); i = int(float(when) - d.t_open); a = d.fwd
    i = max(0, min(len(a) - 1, i))
    while i > 0 and not (a[i] == a[i]):
        i -= 1
    return float(a[i])


def last_loss(closed, f, side):
    """most recent losing account trade of family f (and of this side if side is given)"""
    for x in reversed(closed):
        if (x.get("pnl_rs") or 0) <= 0 and fam(x["src"]) == f and (side is None or x["rr"] == side):
            return x
    return None


def timed(minutes, same_side=True):
    """minutes: number, or function(day, family) -> minutes (0 = no rest, INF = rest of the day)"""
    mf = minutes if callable(minutes) else (lambda day, f: minutes)
    def rule(day, trig, m, t, closed, ctx):
        f = fam(m["book"]); mins = mf(day, f)
        if not mins:
            return None
        x = last_loss(closed, f, t["rr"] if same_side else None)
        if x is not None and trig < float(x["t_out"]) + 60.0 * mins:
            return "rest after a loss"
        return None
    return rule


def moved(points, same_side=True, mode="abs", cap_min=INF, floor_min=0):
    """rest until the index has moved `points` from where it stood when the losing trade closed.
    abs = either way; with = in the direction the candidate needs (up for CE, down for PE); against = the other way.
    cap_min: the rest ends after this many minutes anyway. floor_min: the rest lasts at least this long."""
    def rule(day, trig, m, t, closed, ctx):
        f = fam(m["book"])
        x = last_loss(closed, f, t["rr"] if same_side else None)
        if x is None:
            return None
        el = (trig - float(x["t_out"])) / 60.0
        if el >= cap_min:
            return None
        if el < floor_min:
            return "rest after a loss"
        mv = idx(day, trig) - idx(day, x["t_out"])
        sgn = 1.0 if t["rr"] == "CE" else -1.0
        v = abs(mv) if mode == "abs" else (sgn * mv if mode == "with" else -sgn * mv)
        return None if v >= points else "rest after a loss"
    return rule


def skipped(n, same_side=True, count_same_side=True):
    """rest until the book has given n paper signals since the loss (they are skipped); the next one is free."""
    def rule(day, trig, m, t, closed, ctx):
        f = fam(m["book"])
        x = last_loss(closed, f, t["rr"] if same_side else None)
        if x is None:
            return None
        c = 0
        for p in ctx["all"].get(m["book"], ()):
            if float(x["t_out"]) < float(p["t_in"]) < float(t["t_in"]) and (not count_same_side or p["rr"] == t["rr"]):
                c += 1
        return None if c >= n else "rest after a loss"
    return rule


def row(name, rule, how="", policy=None):
    by, ref = R.run(rule, policy=policy) if rule is not None or policy else R.run(None)
    sc = R.K.evaluate(by)
    seen, rr = set(), []
    for r in ref:
        k = (r["day"], r["time"], r["book"], r["side"], r["ret_pct"])
        if k not in seen:
            seen.add(k); rr.append(r)
    a = sc["all36"]
    out = {"name": name, "how": how, "lost": a["lost"], "trades": a["trades"], "all36": a["end_rs"], "live10": sc["live10"]["end_rs"],
           "live10_lost": sc["live10"]["lost"], "live10_trades": sc["live10"]["trades"],
           "first18": sc["first18"]["end_rs"], "last18": sc["last18"]["end_rs"], "no_big_days": sc["no_big_days"]["end_rs"],
           "real_costs": sc["real_costs"]["end_rs"], "fall": a["deepest_fall_pct"], "worst_day": a["worst_day_pct"],
           "better": sc["days_better_than_four"], "worse": sc["days_worse_than_four"],
           "ref_losers": sum(r["ret_pct"] <= 0 for r in rr), "ref_winners": sum(r["ret_pct"] > 0 for r in rr),
           "ref_biggest_winner_pct": max([r["ret_pct"] for r in rr] or [0.0]),
           "ref_sum_pct": round(sum(r["ret_pct"] for r in rr), 1)}
    return out, by, ref


def cr(x):
    return f"{x/1e7:10.2f}cr" if abs(x) >= 1e7 else f"{x/1e5:10.2f}L "


def show(o):
    return (f"{o['name'][:34]:34s} L{o['lost']:4d}/{o['trades']:3d} all {cr(o['all36'])} live {cr(o['live10'])} f18 {cr(o['first18'])} l18 {cr(o['last18'])} "
            f"nobig {cr(o['no_big_days'])} cost {cr(o['real_costs'])} fall {o['fall']:6.1f} +{o['better']:2d}-{o['worse']:2d} ref L{o['ref_losers']:3d} W{o['ref_winners']:3d} bigW {o['ref_biggest_winner_pct']:6.1f}")
