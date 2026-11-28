"""volnorm_mom label table (FOUND split only, the tuning half).

For every minute decision second i = 60 m + 59 of every found session the harness can price, record
  * causal features known at i (normalised momentum at many horizons, efficiency, local realised vol, day context,
    and the captured minute inputs M when the session has them), and
  * what a CE and a PE bought at i would make, priced and exited EXACTLY as arena.run_day does (arena.pick_strike,
    arena._price real-IV / model, fastlab.exit_ladder) under a few exit ladders.
The labels are research targets only (they look forward); generators read features only.

    py -3.13 build_labels.py [split]      -> labels_<split>.parquet next to this file
"""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena
from apex import fastlab as FL

HERE = os.path.dirname(os.path.abspath(__file__))
N = FL.N
LS = (60, 150, 300, 600, 900, 1200, 1800, 3600)


def exit_sets(base):
    return {"A": dict(base)}                                            # the champion's ladder for the day type (one set: compute)


def local_rv(fs, W):
    """per-second sigma (points / sqrt(s)) from 15-s changes over the last W s (rows <= i)."""
    d = FL.lagdiff(fs, 15)
    d2 = np.where(np.isfinite(d), d * d, 0.0); ok = np.isfinite(d).astype(float)
    s = FL.roll_sum(d2, W); n = FL.roll_sum(ok, W)
    with np.errstate(all="ignore"):
        return np.sqrt(s / np.maximum(n, 1) / 15.0)


def one_day(d):
    ctx = arena.context(d)
    if ctx is None:
        return None
    D, X, M, meta = ctx["D"], ctx["X"], ctx["M"], ctx["meta"]
    mode = "realiv" if arena.has_wx(d) else ("model" if not D["dte0"] else None)
    if mode is None:
        return None
    base = arena.EXP if D["dte0"] else arena.NORM
    ES = exit_sets(base)
    fs = D["fs"]
    rv900, rv1800, rv3600 = local_rv(fs, 900), local_rv(fs, 1800), local_rv(fs, 3600)
    ffs = pd.Series(fs).ffill().to_numpy()
    dhi = np.fmax.accumulate(np.where(np.isfinite(fs), fs, -np.inf))
    dlo = np.fmin.accumulate(np.where(np.isfinite(fs), fs, np.inf))
    op = meta["open"]
    rows = [60 * m + 59 for m in range(1, 345) if base["t0"] <= 60 * m + 59 <= base["t1"]]
    cache = {}
    recs = []
    for i in rows:
        if not np.isfinite(fs[i]):
            continue
        r = dict(day=d, i=i, minute=i // 60, dte=int(D["dte"]), dte0=bool(D["dte0"]), iv=float(D["iv"]), T=float(D["T"][i]),
                 fs=float(fs[i]), em=float(meta["em"] or np.nan), rv20=meta["rv20"], gap=meta["gap"], pc=meta["pc"], ph=meta["ph"],
                 pl=meta["pl"], open=op, dhi=float(dhi[i]), dlo=float(dlo[i]), em15=float(X["em15"][i]),
                 rv900=float(rv900[i]), rv1800=float(rv1800[i]), rv3600=float(rv3600[i]), price=mode)
        for L in LS:
            r[f"mom{L}"] = float(X[f"mom{L}"][i])
        for W in (300, 1200, 3600):
            r[f"er{W}"] = float(X[f"er{W}"][i])
        for W in (300, 600, 900, 1200, 1800, 3600):
            r[f"hi{W}"] = float(X[f"hi{W}"][i]); r[f"lo{W}"] = float(X[f"lo{W}"][i])
        for side in ("CE", "PE"):
            K = arena.pick_strike(D, i, side, base["dt"])
            if K is None:
                continue
            key = (K, side)
            if key not in cache:
                px, how = arena._price(D, K, side, mode)
                if px is None:
                    cache[key] = None
                else:
                    o = np.full((N, 1, 2, 2), np.nan, np.float32)
                    c = 0 if side == "CE" else 1
                    o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
                    Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                    cache[key] = Dm
            if cache[key] is None:
                continue
            for nm, P in ES.items():
                t = FL.exit_ladder(cache[key], i, side, 0, P, None)
                if t is None:
                    continue
                r[f"{side}_{nm}"] = t["ret"]; r[f"{side}_{nm}_h"] = t["hold_s"]
                if nm == "A":
                    r[f"{side}_e"] = t["e"]; r[f"{side}_K"] = K
        recs.append(r)
    T = pd.DataFrame(recs)
    if M is not None and len(T):
        T = T.merge(M.drop(columns=[c for c in ("day", "minute") if c in M.columns]), on="i", how="left")
    return T


def main(split="found"):
    days = arena.sessions(split)
    out = []; t0 = time.time()
    for n, d in enumerate(days):
        if arena.is_expiry(d) and not arena.has_wx(d):
            continue
        T = one_day(d)
        if T is not None and len(T):
            out.append(T)
        if n % 10 == 0:
            print(n, d, round(time.time() - t0, 1), flush=True)
    A = pd.concat(out, ignore_index=True)
    A.to_parquet(os.path.join(HERE, f"labels_{split}.parquet"))
    print("rows", len(A), "days", A.day.nunique(), "secs", round(time.time() - t0, 1))


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["found"]))
