"""s01: the blind-buy grid. On every discovery fastlab session, at every 30th second from 09:20 to the last entry time,
BUY each side (the champion's contract choice: |delta| >= 0.52, nearest 0.52 on a normal day, 0.65 on an expiry day) at
the next second's ask and run the champion's exit ladder (fastlab.exit_ladder). Beside each buy: what was known AT
that second about the option (greeks, IV, spread) and the index (moves, ranges, realised movement, straddle).
Everything in a row except ret*, fwd_mv*, hold, why, peak, i_out is causal (rows <= i).

    py -3.13 -B s01_grid.py 0 4      # sessions 0..3 of C.DAYS  -> grid_<day>.parquet (one file a session)

The machine is loaded, so the picks and greeks are vectorised over the grid rows; only the ladder is per buy.
"""
import sys
import time
from collections import deque

import numpy as np
import pandas as pd

import common as C
from common import FL

STEP = 30
XK = ("mom60", "mom180", "mom300", "mom600", "mom900", "mom1200", "mom1800", "mom3600",
      "brk300", "brk600", "brk900", "brk1200", "brk1800", "brk3600",
      "rng300", "rng600", "rng900", "rng1200", "rng1800", "rng3600", "pos600", "pos1800", "pos3600",
      "day_rng", "day_pos", "mv_open", "er300", "er1200", "er3600", "squeeze", "vwap_d",
      "iv", "iv300", "iv_rich", "em15", "vix", "vix300", "straddle", "since_gap", "hw60", "hw300", "bn60", "bn300", "fin60",
      "brd300", "imb60", "vr60")


def roll_mean(x, W):
    ok = np.isfinite(x)
    c = np.cumsum(np.where(ok, x, 0.0))
    n = np.cumsum(ok)
    o, m = c.copy(), n.copy()
    o[W:] = c[W:] - c[:-W]
    m[W:] = n[W:] - n[:-W]
    return np.where(m >= max(2, W // 4), o / np.maximum(m, 1), np.nan)


def roll_min_ago(x, W):
    """min of x over rows i-W+1 .. i and how many rows ago it was set (causal)."""
    mn = np.full(len(x), np.nan)
    ago = np.full(len(x), np.nan)
    q = deque()
    for i, v in enumerate(x):
        if v == v:
            while q and q[-1][1] >= v:
                q.pop()
            q.append((i, v))
        while q and q[0][0] <= i - W:
            q.popleft()
        if q and i >= W // 4:
            mn[i] = q[0][1]
            ago[i] = i - q[0][0]
    return mn, ago


def my_features(D, X):
    """extra causal per-second arrays (row i reads rows <= i)."""
    fs = D["fs"]
    M = {}
    d60 = FL.lagdiff(fs, 60)
    gap = np.cumsum(D["lag"].astype(float) > FL.GAP_S)
    for W in (600, 900, 1800):
        v = roll_mean(d60 * d60, W)                     # realised variance of the forward, points^2 per TRADING minute
        g = gap.astype(float).copy()
        g[W + 60:] = gap[W + 60:] - gap[:-(W + 60)]
        M[f"rvm{W}"] = np.where(g > 0, np.nan, v)       # a feed gap inside the window: no reading
    sts = pd.Series(X["straddle"]).rolling(30, min_periods=5).mean().to_numpy()      # 30-s mean of the ATM straddle
    M["strad"] = sts
    for L in (300, 900, 1800, 3600):
        prev = sts - FL.lagdiff(sts, L)                 # the straddle L s ago (NaN before row L)
        M[f"strad_chg{L}"] = 100.0 * (sts / prev - 1.0)
    for W in (1800, 3600):
        mn, ago = roll_min_ago(sts, W)
        M[f"strad_minago{W}"] = ago
        M[f"strad_up{W}"] = 100.0 * (sts / mn - 1.0)   # % above the low of the last W s
    op = float(np.nanmean(sts[300:600])) if np.isfinite(sts[300:600]).any() else np.nan
    M["strad_vs_open"] = 100.0 * (sts / op - 1.0)
    M["strad_vs_open"][:600] = np.nan
    M["iv900"] = FL.lagdiff(X["iv"], 900)
    return M


def picks(D, rows):
    """vectorised FL.pick over `rows`: {side: (j, bid, ask, iv, delta, gamma, theta)} with j = -1 where no contract."""
    K = D["K"].astype(float)
    F = D["fwd"][rows].astype(float)
    T = D["T"][rows]
    dt = D["P"]["dt"]
    j0 = np.argmin(np.abs(K[None, :] - F[:, None]), axis=1)
    out = {}
    for c, side in ((0, "CE"), (1, "PE")):
        q = D["opt"][rows][:, :, c].astype(float)             # (rows, strikes, bid/ask)
        bid, ask = q[:, :, 0], q[:, :, 1]
        mid = 0.5 * (bid + ask)
        ok = np.isfinite(mid) & (bid > 0) & (ask >= bid)
        iv = FL.iv_of(F[:, None], K[None, :], T[:, None], mid, c == 0)
        dl, gm, th = FL.greeks(F[:, None], K[None, :], T[:, None], np.where(np.isfinite(iv), iv, 0.15), c == 0)
        ad = np.abs(dl)
        itm = (K[None, :] < F[:, None]) if c == 0 else (K[None, :] > F[:, None])
        ad = np.where(np.isfinite(iv), ad, np.where(itm, 0.99, 0.0))
        near = np.abs(np.arange(len(K))[None, :] - j0[:, None]) <= 5
        good = ok & (ad >= 0.52) & near
        score = np.where(good, np.abs(ad - dt), 9.0)
        j = np.argmin(score, axis=1)
        r = np.arange(len(rows))
        j = np.where(good[r, j], j, -1)
        jj = np.maximum(j, 0)
        out[side] = (j, bid[r, jj], ask[r, jj], iv[r, jj], ad[r, jj], gm[r, jj], np.abs(th[r, jj]))
    return out


def grid_day(day):
    D = C.load(day)
    X = FL.features(D)
    M = my_features(D, X)
    P = D["P"]
    K = D["K"].astype(float)
    fs = D["fs"]
    dte = C.dte(D)
    rows = np.array([i for i in range(300, P["t1"] + 1, STEP)
                     if not D["black"][i] and np.isfinite(fs[i]) and np.isfinite(D["fwd"][i])])
    pk = picks(D, rows)
    out = []
    for n, i in enumerate(rows):
        i = int(i)
        base = dict(day=day, i=i, hm=FL.hm(i), mins=555 + i / 60.0, dte=dte, exp=int(D["dte0"]), F=float(fs[i]))
        for k in XK:
            base[k] = float(X[k][i])
        for k, a in M.items():
            base[k] = float(a[i])
        for side in ("CE", "PE"):
            j, bid, ask, iv, ad, gm, th = (a[n] for a in pk[side])
            j = int(j)
            if j < 0 or not np.isfinite(iv):
                continue
            c = 0 if side == "CE" else 1
            t = FL.exit_ladder(D, i, side, j)
            if t is None:
                continue
            sg = 1 if c == 0 else -1
            mid = 0.5 * (bid + ask)
            F = float(D["fwd"][i])
            r = dict(base, side=side, sg=sg, K=float(K[j]), bid=float(bid), ask=float(ask), mid=float(mid),
                     spread_pct=100.0 * (ask - bid) / mid, o_iv=100.0 * float(iv), o_delta=float(ad), o_gamma=float(gm), o_theta=float(th),
                     money=(F - K[j]) * sg, e=t["e"], ret=t["ret"], why=t["why"], hold=t["hold_s"], peak=t["peak"], i_out=t["i_out"])
            a = i + 1
            for H in (300, 600, 900, 1800):
                b = a + H
                if b < FL.N - 30:
                    seg = D["opt"][b:b + 30, j, c, 0].astype(float)
                    seg = seg[np.isfinite(seg) & (seg > 0)]
                    r[f"ret{H}"] = 100.0 * (seg[0] / t["e"] - 1.0) if len(seg) else np.nan
                    r[f"fwd_mv{H}"] = float((fs[b] - fs[i]) * sg) if np.isfinite(fs[b]) else np.nan
                else:
                    r[f"ret{H}"] = np.nan
                    r[f"fwd_mv{H}"] = np.nan
            out.append(r)
    return out


if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    t0 = time.time()
    for day in C.DAYS[a:b]:
        t1 = time.time()
        r = grid_day(day)
        pd.DataFrame(r).to_parquet(C.os.path.join(C.HERE, f"grid_{day}.parquet"))
        print(f"{day}: {len(r)} buys  [{time.time() - t1:.1f} s]", flush=True)
    print(f"done {time.time() - t0:.0f} s", flush=True)
