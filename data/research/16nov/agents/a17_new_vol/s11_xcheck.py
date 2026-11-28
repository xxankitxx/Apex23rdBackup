"""s11: cross-check on the pool's REAL trades. The blind-buy grid (s03, s07) says two option-side states are bad for a
buyer whatever the direction: (A) the at-the-money IV above its median of the day so far, (B) the index's recent range
smaller than the move the option needs for +10 % (spread and theta included). Do the live pool's recorded trades
(photograph at the trigger) say the same? lab.veto_test (shuffle test) and lab.account / lab.compare.

Three pre-declared conditions, each run on c20_9y's own trades and on the live account; nothing else was tried here.
"""
import math

import numpy as np

import common as C
from common import lab


def req_move(delta, gamma, theta_min, premium, spread_pct, tgt=0.10, mins=15.0):
    d, g = abs(delta), gamma
    need = tgt * premium + spread_pct / 100.0 * premium + mins * abs(theta_min)
    return (-d + math.sqrt(d * d + 2.0 * g * need)) / g


def ok(*v):
    return all(x is not None and x == x for x in v)


# True = BLOCK
def block_iv(w):
    return ok(w.get("iv_vs_med")) and w["iv_vs_med"] > 0


def block_req(w):
    if not ok(w.get("delta"), w.get("gamma"), w.get("theta_min"), w.get("premium"), w.get("spread_pct"), w.get("range15")) or w["gamma"] <= 0:
        return False
    return w["range15"] < req_move(w["delta"], w["gamma"], w["theta_min"], w["premium"], w["spread_pct"])


def block_ratio(w):
    return ok(w.get("range15"), w.get("premium")) and w["range15"] < 0.2 * w["premium"]


def row_fn(f):
    return lambda r: f({k[2:]: r[k] for k in ("w_iv_vs_med", "w_delta", "w_gamma", "w_theta_min", "w_premium", "w_spread_pct", "w_range15")})


base = lab.account()
print("live account:"); lab.summary(base, show=True)
for name, f in (("A  w['iv_vs_med'] > 0", block_iv),
                ("B  w['range15'] < required move (+10 %, 15 min, spread and theta)", block_req),
                ("B' w['range15'] < 0.2 * w['premium']", block_ratio)):
    print(f"\n=== veto {name} ===")
    lab.veto_test(row_fn(f), books=["c20_9y"])
    lab.veto_test(row_fn(f), books=lab.LIVE_POOL)
    res = lab.account(admit=lambda trig, m, t, taken, books, f=f: "a17 veto" if f(t.get("weather_trig") or {}) else None)
    lab.summary(res, show=True)
    lab.compare(res, base)
    for dn, days in (("normal days", [d for d in sorted(base) if d not in lab.EXPIRY]), ("expiry days", [d for d in sorted(base) if d in lab.EXPIRY])):
        a = sum(res[d]["ret_day_pct"] for d in days); b = sum(base[d]["ret_day_pct"] for d in days)
        print(f"   {dn}: {a:+.1f} against {b:+.1f}")
