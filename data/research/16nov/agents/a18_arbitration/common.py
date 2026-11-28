"""Shared helpers for agent a18_arbitration. Everything goes through lab.account (the engine's offline account)."""
import sys, os, json
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

HERE = os.path.dirname(os.path.abspath(__file__))
DAYS = lab.DISCOVERY
EXP = lab.EXPIRY
LIVE = lab.LIVE_POOL
C20 = ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_8x", "c20_9e", "c20_9h"]
TW = ["tp_c20_9y", "st15_c20_9y", "pgb_c20_9y", "pm_c20_9y", "fx_c20_9y", "fr_c20_9y"]   # rx_ and lw_ trade exactly as c20_9y here
TS = "ts_c20_9y"            # synthetic: tp_c20_9y's trades on expiry days, st15_c20_9y's on normal days (config.py, 16 Nov)


def books_with_ts():
    """books_by_day plus the synthetic ts_c20_9y (the engine's c20_9y_ts class: tp on expiry days, st15 on normal days).
    tp_c20_9y differs from c20_9y only on expiry days and st15_c20_9y only on normal days (s01), so the union is exact."""
    B = lab.books_by_day()
    out = {}
    for d, bk in B.items():
        bk2 = dict(bk)
        src = "tp_c20_9y" if d in EXP else "st15_c20_9y"
        bk2[TS] = {"trades": bk[src]["trades"], "family": "c20_twin"}
        out[d] = bk2
    return out


_B = None


def acct(members, admit=None, days=None):
    global _B
    if _B is None:
        _B = books_with_ts()
    return lab.account(members=members, admit=admit, days=days, B=_B)


def day_vec(res):
    return [res[d]["ret_day_pct"] for d in sorted(res)]


def tot(res, days=None):
    return sum(res[d]["ret_day_pct"] for d in (days or sorted(res)))


def tkey(t):
    return (round(float(t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"])), t.get("key"))


def hhmmss(t):
    return t.get("time_in") or ""


def short(res):
    s = lab.summary(res)
    return (f"sum {s['sum_pct']:+8.1f}  noBest {s['sum_without_best_day']:+7.1f}  up {s['days_up']:2d}/13  worst {s['worst_day']:+6.1f}  "
            f"n {s['trades']:3d}  W {s['winners']:2d}  L {s['losers']:2d}  exp {s['expiry_sum']:+7.1f}  norm {s['normal_sum']:+7.1f}  "
            f"last5 {sum(list(s['by_day'].values())[-5:]):+6.1f}")


def by_day_line(res):
    return "  ".join(f"{d[5:]} {res[d]['ret_day_pct']:+.0f}" for d in sorted(res))
