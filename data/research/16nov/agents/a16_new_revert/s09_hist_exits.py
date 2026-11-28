"""s09: which PLAIN exit suits the failed-break entry? Decided on the OLDER sessions (s05's 444 events of
A0_day_extreme, 2 Dec 2024 to 16 Oct 2026, model option), not on the 8 discovery days where 6 trades cannot choose.

Same model as s05 (Black-76 at the day's constant volatility, half-spread 0.11 %, strike = first |delta| >= 0.52).
Exit sets: the five of s04 (without the structure stops) and three more plain ones. Forced flat at 15:20.
Nothing on or after 19 Oct 2026 is opened.
"""
import datetime as dt
import math
import os
import pickle
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revlib as R  # noqa: E402
import s05_history as H  # noqa: E402
from apex import fastlab as FL  # noqa: E402

RULES = {                      # stop, target, trail (arm, keep), time limit s
    "X1  -13/+20/40m":        (0.13, 0.20, None, 2400),
    "X3  -10/+10/15m":        (0.10, 0.10, None, 900),
    "X2' -15/trail10/60m":    (0.15, None, (0.10, 0.5), 3600),
    "X4  -25/trail15/45m":    (0.25, None, (0.15, 0.5), 2700),
    "    -13/none/40m":       (0.13, None, None, 2400),
    "    -13/+30/60m":        (0.13, 0.30, None, 3600),
    "    -13/+12/30m":        (0.13, 0.12, None, 1800),
    "    -8/+20/40m":         (0.08, 0.20, None, 2400),
}
FLAT = 21900


def path(fs, i, side, sig, texp_s):
    a = i + 1
    F = fs[a]
    iv = sig / F * math.sqrt(252.0)
    call = side == "CE"
    n = min(3602, FLAT - a + 2)
    T = np.maximum(texp_s - np.arange(a, a + n), 60.0) / FL.YEAR_S
    Ks = (np.floor(F / 50.0) * 50.0 + 50.0 * np.arange(-4, 5)).astype(float)
    dl, _, _ = FL.greeks(F, Ks, T[0], iv, call)
    ad = np.abs(dl)
    ok = ad >= 0.52
    if not ok.any():
        return None, None
    K = float(Ks[int(np.argmin(np.where(ok, np.abs(ad - 0.52), 9.0)))])
    with np.errstate(all="ignore"):
        px = FL.b76(fs[a:a + n], K, T, iv, call)
    return float(px[0]) * (1 + H.HALF), px * (1 - H.HALF)


def apply(e, bid, rule):
    sl, tp, tr, hold = rule
    L = len(bid) - 1
    k = min(hold, L - 1)
    w = np.flatnonzero(bid[:k + 1] <= e * (1 - sl))
    if len(w):
        k = min(k, int(w[0]))
    if tp is not None:
        w = np.flatnonzero(bid[:k + 1] >= e * (1 + tp))
        if len(w):
            k = min(k, int(w[0]))
    if tr is not None:
        g = np.maximum.accumulate(bid[:k + 1]) / e - 1.0
        w = np.flatnonzero((g >= tr[0]) & (bid[:k + 1] <= e * (1 + tr[1] * g)))
        if len(w):
            k = min(k, int(w[0]))
    return 100.0 * (float(bid[min(k + 1, L)]) / e - 1.0)


if __name__ == "__main__":
    st = pickle.load(open(os.path.join(R.HERE, "out_s05_hist.pkl"), "rb"))
    S = {d: v for d, v in st["done"].items() if v is not None and v["ev"].get("A0_day_extreme")}
    F = H.files()
    exp = H.weekly_expiry(list(F))
    out = {r: {} for r in RULES}
    for d in sorted(S):
        assert d <= H.LAST
        fs = FL.ema(H.grid(pd.read_parquet(os.path.join(H.HIST, F[d][1])), d), 5.0)
        e_ = dt.date.fromisoformat(exp[d])
        texp_s = (e_ - dt.date.fromisoformat(d)).days * 86400 + (H.N - 1)
        for x in S[d]["ev"]["A0_day_extreme"]:
            e, bid = path(fs, x["i"], x["side"], S[d]["sig"], texp_s)
            if e is None:
                continue
            for r, rule in RULES.items():
                out[r].setdefault(d, []).append(apply(e, bid, rule))
    print(f"failed break of the day's extreme, {sum(len(v) for v in out['X1  -13/+20/40m'].values())} events on {len(S)} older normal sessions, model option")
    print(f"{'exit set':22s} {'mean %':>7s} {'t(day)':>7s} {'>0':>5s} {'sum of all-in day %':>20s} {'first half':>11s} {'second half':>12s}")
    for r in RULES:
        byd = {d: v for d, v in out[r].items()}
        allv = [x for v in byd.values() for x in v]
        dm = np.array([np.mean(v) for v in byd.values()])
        t = dm.mean() / (dm.std(ddof=1) / math.sqrt(len(dm)))
        dsum = {d: 100.0 * (np.prod([1 + x / 100.0 for x in v]) - 1.0) for d, v in byd.items()}
        h1 = [x for d, v in byd.items() if d < "2025-11-01" for x in v]
        h2 = [x for d, v in byd.items() if d >= "2025-11-01" for x in v]
        print(f"{r:22s} {np.mean(allv):+7.2f} {t:+7.2f} {100 * np.mean([x > 0 for x in allv]):4.0f}% {sum(dsum.values()):+20.0f} "
              f"{np.mean(h1):+11.2f} {np.mean(h2):+12.2f}")
