"""revlib: shared helpers for agent a16_new_revert (reversal / mean-reversion entries for range days).

    import revlib as R
    D, L = R.load(day)                 # fastlab day + the council LiveDay (greeks cached in ./cache, built once by
                                       # apex.fastlab.live_day, the official builder; nothing else is changed)
    res = R.run(cls)                   # {day: [fastlab trades]} with lab.play_class on lab.fast_days()
    R.table(res)                       # trades, days, sum, sum without the best day, by day
    R.pooled(res, "name")              # the account with the book pooled BEHIND the live pool, lab.compare vs baseline

Sealed sessions are refused (lab.SEALED). Prior-day levels come from data/learning/day_levels.json (the engine's own
file, read-only): three numbers a day that the engine has before the open.
"""
import json
import os
import sys
import warnings

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
from apex import fastlab as FL  # noqa: E402

CACHE = os.path.join(HERE, "cache")
GREEKS = ("iv", "delta", "gamma", "theta")
EXPIRY = lab.EXPIRY
LEVELS_PATH = r"D:\ApexOptions\data\learning\day_levels.json"


def _check(day):
    if day in lab.SEALED or day not in lab.DISCOVERY:
        raise ValueError(f"{day} is sealed or not a discovery session")


def build_cache(day):
    """the official LiveDay (apex.fastlab.live_day), its four computed greek arrays saved once (float32, as LiveDay)."""
    _check(day)
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, day + ".npz")
    if os.path.exists(p):
        return p
    D = FL.load_day(day)
    L = FL.live_day(D)
    n = len(L.K)
    np.savez_compressed(p + ".tmp.npz", **{f: getattr(L, f)[:, :n] for f in GREEKS})
    os.replace(p + ".tmp.npz", p)
    return p


def load(day):
    """(D, L): the same LiveDay apex.fastlab.live_day builds, with the slow part (IV and greeks per contract) read from
    the cache. Extra (research only, not in the engine's LiveDay): L.fvol = the future's cumulative volume."""
    _check(day)
    from apex.engine.council import LiveDay
    D = FL.load_day(day)
    p = build_cache(day)
    L = LiveDay(D["day"], D["expiry"])
    cols = []
    for j, k in enumerate(D["K"]):
        for c, rr in ((0, "CE"), (1, "PE")):
            L.col[(int(k), rr)] = len(cols)
            cols.append((j, c, float(k), rr))
    n = len(cols)
    L.K = np.array([x[2] for x in cols])
    L.rr = np.array([x[3] for x in cols])
    L.fwd[:] = D["fwd"]
    L.spot[:] = D["sis"][:, 2]
    L.fut[:] = D["fmid"]
    for q, (j, c, k, rr) in enumerate(cols):
        bid = D["opt"][:, j, c, 0].astype(float)
        ask = D["opt"][:, j, c, 1].astype(float)
        mid = 0.5 * (bid + ask)
        L.bid[:, q], L.ask[:, q] = FL._ffill0(bid), FL._ffill0(ask)
        L.mid[:, q] = FL._ffill0(mid)
        L.ltp[:, q] = L.mid[:, q]
        L.age[:, q] = np.where(np.isfinite(bid), 0.5, 9e9)
    with np.load(p) as z:
        for f in GREEKS:
            getattr(L, f)[:, :n] = z[f]
    L.bnf[:] = FL._ffill0(D["sis"][:, 0].astype(float))
    L.fin[:] = FL._ffill0(D["sis"][:, 1].astype(float))
    L.fvol = FL._ffill0(D["fvol"].astype(float))        # research extra (session VWAP); the engine's LiveDay has none
    return D, L


def prior_levels(day):
    """(high, low, close) of the previous trading session in SPOT terms, or None. From the engine's day_levels.json;
    9 Nov is missing there, so for 11 Nov the levels of 9 Nov are read from the recorded spot (a discovery session)."""
    try:
        J = json.load(open(LEVELS_PATH, encoding="utf-8"))
    except Exception:
        return None
    if day == "2026-11-11":
        # s08: the recorded spot panel is unreliable after 15:20 (and in the first seconds) on every session, so the
        # high and low are read from 09:15:30 to 15:20 and the close is the last value. (The first version of this
        # function took the raw maximum, 25125.6 instead of 25060.0; no idea-C event on 11 Nov depended on it: with
        # either value the level is outside what the spot touched between 10:00 and 14:30.)
        D = FL.load_day("2026-11-09")
        sp = D["sis"][:, 2].astype(float)
        seg = sp[30:21901]
        seg = seg[np.isfinite(seg)]
        return float(seg.max()), float(seg.min()), float(sp[np.isfinite(sp)][-1])
    ks = sorted(k for k in J if k < day)
    if not ks:
        return None
    p = J[ks[-1]]
    return float(p["hi"]), float(p["lo"]), float(p["close"])


_DAYS = {}


def days(normal_only=False):
    ds = lab.fast_days()
    return [d for d in ds if not (normal_only and d in EXPIRY)]


def run(classes, day_list=None, keep=False):
    """{name: {day: [fastlab trades]}} for a dict {name: class} (or one class), stepped by lab.play_class.
    One day in memory at a time."""
    one = not isinstance(classes, dict)
    if one:
        classes = {"x": classes}
    out = {n: {} for n in classes}
    for day in (day_list or days()):
        D, L = load(day)
        for n, cls in classes.items():
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                out[n][day] = lab.play_class(D, L, cls)
        del D, L
    return out["x"] if one else out


def stats(res, normal_only=False):
    """trades, days traded, winners, sum of trade %, sum of all-in day %, the same without the best day, by day."""
    ds = [d for d in sorted(res) if not (normal_only and d in EXPIRY)]
    tr = [t for d in ds for t in res[d]]
    dp = {d: lab.day_pct(res[d]) for d in ds}
    traded = [d for d in ds if res[d]]
    s = sum(dp.values())
    best = max(dp.values()) if dp else 0.0
    r = [t["ret"] for t in tr]
    return dict(n=len(tr), days=len(traded), days_up=sum(v > 0 for v in dp.values()), days_dn=sum(v < 0 for v in dp.values()),
                win=sum(x > 0 for x in r), mean=(float(np.mean(r)) if r else float("nan")), sum_tr=float(sum(r)), day_sum=float(s),
                ex_best=float(s - max(best, 0.0)), worst=min(dp.values()) if dp else 0.0, by_day=dp)


def line(name, res, normal_only=False):
    s = stats(res, normal_only)
    by = " ".join(f"{d[5:]}:{v:+.0f}" for d, v in s["by_day"].items() if res[d])
    return (f"{name:28s} n {s['n']:3d} days {s['days']:2d} win {s['win']:3d} ({100 * s['win'] / max(s['n'], 1):3.0f}%) "
            f"mean {s['mean']:+5.1f} sumtr {s['sum_tr']:+7.1f} daysum {s['day_sum']:+7.1f} exbest {s['ex_best']:+7.1f} "
            f"up/dn {s['days_up']}/{s['days_dn']} worst {s['worst']:+6.1f} | {by}")


_BASE = {}


def baseline():
    if "b" not in _BASE:
        _BASE["b"] = lab.account()
    return _BASE["b"]


def pooled(res, name="rev_book", show=False, first=False):
    """the live account with this book pooled BEHIND the five c20 books (first=True: ahead of them)."""
    extra = {d: {name: lab.to_sim(d, tr)} for d, tr in res.items() if tr}
    mem = ([name] + lab.LIVE_POOL) if first else (lab.LIVE_POOL + [name])
    new = lab.account(members=mem, extra=extra)
    cmp_ = lab.compare(new, baseline(), show=show)
    s = lab.summary(new, show=show)
    taken = [t for d in new for t in new[d]["trades"] if t["src"] == name]
    return dict(sum_new=s["sum_pct"], sum_diff=cmp_["sum_diff"], better=cmp_["better"], worse=cmp_["worse"], p=cmp_["p_signflip"],
                taken=len(taken), taken_days=len({d for d in new for t in new[d]["trades"] if t["src"] == name}),
                taken_win=sum(1 for t in taken if t["pnl_rs"] > 0), taken_sum=sum(t["ret_pct"] for t in taken),
                by_day=cmp_["by_day"], new=new, ex_best_new=s["sum_without_best_day"])


def pline(name, P):
    by = " ".join(f"{d[5:]}:{v:+.0f}" for d, v in P["by_day"].items() if abs(v) > 0.05)
    return (f"{name:28s} pooled: account {P['sum_new']:+7.1f} (diff {P['sum_diff']:+6.1f}, better {P['better']}, worse {P['worse']}, "
            f"p {P['p']:.2f}) took {P['taken']} on {P['taken_days']} days, {P['taken_win']} winners, their sum {P['taken_sum']:+.1f} | {by}")


if __name__ == "__main__":
    for d in sys.argv[1:]:
        import time
        t0 = time.time()
        build_cache(d)
        print(d, "cached", round(time.time() - t0, 1), "s", flush=True)
