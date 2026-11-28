"""account-level test of a BLOCK condition written as Python on the photograph w (missing item -> not blocked)."""
import numpy as np
from common import lab, admit_block

_BASE = {}


def base():
    if "r" not in _BASE:
        _BASE["r"] = lab.account()
    return _BASE["r"]


def cond_fn(expr):
    code = compile(expr, "<cond>", "eval")

    def f(w):
        return eval(code, {"abs": abs, "w": _W(w)})
    return f


class _W(dict):
    """w[...] that raises TypeError on a missing/None/NaN item, so a missing item never blocks."""
    def __init__(self, w):
        super().__init__(w or {})

    def __getitem__(self, k):
        v = self.get(k)
        if v is None or (isinstance(v, float) and v != v):
            raise TypeError(k)
        return v


def _photo_of(day, t):
    """the photograph of an ACCOUNT trade: the owner book's own trade with the same entry time."""
    B = lab.books_by_day()
    for bt in B[day][t["src"]]["trades"]:
        if abs(bt["t_in"] - t["t_in"]) < 1e-6:
            return bt.get("weather_trig") or {}
    return {}


def blocked_in_base(fn):
    """the baseline account's own trades that the condition would have blocked: n, winners, losers, sum of ret, days."""
    n = w = l = 0
    s = 0.0
    days = set()
    for day, rec in base().items():
        for t in rec["trades"]:
            try:
                b = bool(fn(_photo_of(day, t)))
            except (KeyError, TypeError):
                b = False
            if b:
                n += 1; s += t["ret_pct"]; days.add(day)
                w += t["pnl_rs"] > 0; l += t["pnl_rs"] <= 0
    return {"n": n, "win": w, "lose": l, "sum": round(s, 1), "days": len(days)}


def run(expr, members=None, show=False):
    fn = cond_fn(expr)
    new = lab.account(members=members, admit=admit_block(fn))
    old = base() if members is None else lab.account(members=members)
    s = lab.summary(new)
    cmp_ = lab.compare(new, old, show=show)
    return {"expr": expr, "sum_new": s["sum_pct"], "sum_old": lab.summary(old)["sum_pct"], "diff": cmp_["sum_diff"], "better": cmp_["better"],
            "worse": cmp_["worse"], "p_signflip": cmp_["p_signflip"], "trades": s["trades"], "winners": s["winners"], "losers": s["losers"],
            "days_up": s["days_up"], "worst": s["worst_day"], "wo_best": s["sum_without_best_day"], "by_day_diff": cmp_["by_day"],
            "blk": blocked_in_base(fn) if members is None else None}
