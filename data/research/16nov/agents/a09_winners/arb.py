"""arb.py: the arbitration harness of agent a09.

An ARBITRATION here is: on a pool trigger, a yes/no condition on the photograph says which exit sibling owns the trade.
    rent(w, t, taken) -> True  : the 'quick' sibling (default c20_9t, the rent trail) owns it
                         False : the pool as it is today (c20_9y first)
Implemented with lab.account's admit, exactly as the charter asks: when the condition says 'quick' and the quick book
has a trade on the same trigger (same contract, within 1 s), every other pool book is refused for that trigger, so the
quick book takes it. Nothing else changes: the quick book keeps its place (last) for triggers only it has.

strict=True also refuses the quick book whenever the condition says 'hold' (so its lone triggers are not taken then).
only=True  : when the condition says 'quick', ONLY the quick book may trade (its siblings are refused even when the
             quick book has no trade on that trigger).
A missing photograph item counts as 'hold' (today's behaviour).
"""
import bisect
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

_IDX = {}


def _index(book):
    if book not in _IDX:
        B = lab.books_by_day()
        ts = []
        for day in lab.DISCOVERY:
            for t in (B[day].get(book) or {}).get("trades") or []:
                trig = t.get("trigger_t") if t.get("trigger_t") is not None else t.get("t_in")
                if trig is not None:
                    ts.append((float(trig), t.get("key")))
        ts.sort()
        _IDX[book] = ts
    return _IDX[book]


def has_twin(book, trig, key, tol=1.0):
    ts = _index(book)
    i = bisect.bisect_left(ts, (trig - tol, ""))
    while i < len(ts) and ts[i][0] <= trig + tol:
        if ts[i][1] == key:
            return True
        i += 1
    return False


def make_admit(rent, quick="c20_9t", strict=False, only=False):
    def admit(trig, m, t, taken, books):
        w = t.get("weather_trig") or {}
        try:
            q = bool(rent(w, t, taken))
        except (KeyError, TypeError):
            q = False
        if m["book"] == quick:
            if q or not strict:
                return None
            return "hold regime: the quick book stands aside"
        if q and (only or has_twin(quick, trig, t.get("key"))):
            return "quick regime: the quick book owns this trigger"
        return None
    return admit


def run(rent, quick="c20_9t", strict=False, only=False, members=None, days=None):
    mem = list(members or lab.LIVE_POOL)
    if quick not in mem:
        mem.append(quick)
    return lab.account(members=mem, admit=make_admit(rent, quick, strict, only), days=days)


def row(name, res, base, extra=None):
    s = lab.summary(res)
    c = lab.compare(res, base, show=False)
    own = s["owners"]
    d = dict(name=name, sum=s["sum_pct"], diff=c["sum_diff"], better=c["better"], worse=c["worse"], p=c["p_signflip"],
             wo_best=s["sum_without_best_day"], up=s["days_up"], worst=s["worst_day"], trades=s["trades"], win=s["winners"],
             lose=s["losers"], d26=s["by_day"]["2026-10-26"], d27=s["by_day"]["2026-10-27"],
             last5=round(sum(s["by_day"][x] for x in ["2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16"]), 1),
             n_quick=own.get("c20_9t", 0))
    if extra:
        d.update(extra)
    return d
