"""gamma_rent pass 1 (FOUND split only): per-minute gamma-rent features and, for every decision minute, the harness's
own trade outcome for a CE and a PE bought at that second with the default ladder (arena.run_day, one signal at a
time). The outcome columns are LABELS for research only; no rule reads them.

Feature conventions (decision second i = 60*m + 59, rows <= i only):
  rv{N}   realised vol of the last N minutes from 15-second log returns of the forward, annualised in TRADING time
          (252 sessions x 22 500 s), so rv / iv ~ 1 means realised = implied on the trading clock
  ivm     the day's model IV (D["iv"], from rv20, available on every split)
  ivr     the real ATM straddle IV (M.o_iv / 100, calendar clock) where the broker minute history exists
"""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena
from apex import fastlab as FL

OUT = r"D:\ApexOptions\data\research\14nov\agents\gamma_rent"
WINS = (5, 10, 15, 30, 60)
TRADING_YEAR_S = 252 * 22500.0

_pc = {}
_orig = arena._price


def _cached(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _pc:
        _pc[k] = _orig(D, K, side, mode)
    return _pc[k]


arena._price = _cached


def minute_feats(ctx):
    D, X, M = ctx["D"], ctx["X"], ctx["M"]
    fw = FL._ffill0(D["fwd"]); fs = D["fs"]
    mins = np.arange(5, 345); rows = mins * 60 + 59
    lf = np.log(fw)
    r15 = np.full(len(fw), np.nan); r15[15:] = lf[15:] - lf[:-15]
    q = np.where(np.isfinite(r15), r15 * r15, 0.0)
    # sum of squared 15-s returns sampled every 15 s ending at i: use a strided cumulative sum per phase
    out = pd.DataFrame({"day": ctx["day"], "m": mins, "i": rows, "dte": D["dte"], "exp": int(D["dte0"]), "ivm": D["iv"]})
    for N in WINS:
        L = 60 * N
        v = []
        for i in rows:
            a = max(15, i - L + 15)
            idx = np.arange(i, a - 1, -15)
            s = q[idx].sum(); n = len(idx)
            v.append(np.sqrt(s / (15.0 * n) * TRADING_YEAR_S) if n >= 4 else np.nan)
        out[f"rv{N}"] = v
    for L in (300, 900, 1800, 3600):
        out[f"mom{L // 60}"] = X[f"mom{L}"][rows]
    for W in (300, 1200, 3600):
        out[f"er{W // 60}"] = X[f"er{W}"][rows]
    out["fs"] = fs[rows]
    first = fs[np.isfinite(fs)][0]
    out["from_open"] = fs[rows] - first
    out["em"] = ctx["meta"]["em"]
    out["ivr"] = (M["o_iv"].to_numpy() / 100.0) if M is not None else np.nan
    if M is not None:
        for c in ("o_iv5", "o_iv15", "o_iv_rich", "o_skew", "f_rv5", "f_rv15", "f_rv60"):
            out[c] = M[c].to_numpy()
    # labels: forward moves (research only)
    for h in (15, 30, 60):
        j = np.minimum(rows + 60 * h, len(fs) - 1)
        out[f"y_fwd{h}"] = fs[j] - fs[rows]
    return out


def outcomes(ctx, rows):
    res = []
    for i in rows:
        rr = {}
        for side in ("CE", "PE"):
            T = arena.run_day(ctx, [(int(i), side, "x")])
            if T:
                t = T[0]
                rr[f"r_{side}"] = t["ret"]; rr[f"h_{side}"] = t["hold_s"]; rr[f"w_{side}"] = t["why"]; rr[f"pr_{side}"] = t["price"]
            else:
                rr[f"r_{side}"] = np.nan; rr[f"h_{side}"] = np.nan; rr[f"w_{side}"] = None; rr[f"pr_{side}"] = None
        res.append(rr)
    return pd.DataFrame(res)


def main(split="found"):
    days = arena.sessions(split)
    parts = []
    t0 = time.time()
    for n, d in enumerate(days):
        typ = arena.is_expiry(d)
        if typ and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        F = minute_feats(ctx)
        O = outcomes(ctx, F.i.to_numpy())
        parts.append(pd.concat([F, O], axis=1))
        _pc.clear()
        if n % 10 == 0:
            print(n, d, round(time.time() - t0), flush=True)
    A = pd.concat(parts, ignore_index=True)
    A.to_parquet(os.path.join(OUT, f"table_{split}.parquet"))
    print("done", len(A), round(time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "found")
