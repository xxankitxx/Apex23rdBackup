"""research table for the found split (tuning only): per session, per decision minute 5..344, the OI-flow features
(oi_lib), the captured-data minute inputs (ctx["M"]), a few price inputs, and the label = what a CE and a PE bought at
that second would have made with the arena's default ladder for the day type, priced exactly as arena.run_day prices
(real-IV, the harness's own pick_strike / exit_ladder; the per-contract price series cached across minutes).
    py -3.13 build_labels.py [split]
"""
import os, sys, time
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, oi_lib
from apex import fastlab as FL


def label_day(ctx):
    D = ctx["D"]; day = ctx["day"]
    mode = "realiv" if arena.has_wx(day) else ("model" if not D["dte0"] else None)
    if mode is None:
        return None
    base = arena.EXP if D["dte0"] else arena.NORM
    P = dict(base)
    cache = {}
    rows = []
    for m in range(5, 345):
        i = 60 * m + 59
        r = dict(minute=m)
        for side in ("CE", "PE"):
            r[f"y_{side}"] = np.nan
            if i < base["t0"] or i > base["t1"]:
                continue
            K = arena.pick_strike(D, i, side, P["dt"])
            if K is None:
                continue
            key = (K, side)
            if key not in cache:
                px, how = arena._price(D, K, side, mode)
                if px is None:
                    cache[key] = None
                else:
                    o = np.full((arena.N, 1, 2, 2), np.nan, np.float32)
                    c = 0 if side == "CE" else 1
                    o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
                    Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                    cache[key] = Dm
            if cache[key] is None:
                continue
            t = FL.exit_ladder(cache[key], i, side, 0, P, None)
            if t is None:
                continue
            r[f"y_{side}"] = t["ret"]; r[f"h_{side}"] = t["hold_s"]; r[f"pk_{side}"] = t["peak"]
        rows.append(r)
    return pd.DataFrame(rows)


def main(split="found"):
    days = arena.sessions(split)
    out = []
    t0 = time.time()
    for n, d in enumerate(days):
        exp = arena.is_expiry(d)
        if exp and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        O = oi_lib.feats(ctx)
        if O is None:
            continue
        L = label_day(ctx)
        X = O.merge(L, on="minute", how="left")
        M = ctx["M"]
        if M is not None:
            keep = [c for c in M.columns if c.startswith(("f_", "o_", "hw_", "sis_", "c_"))]
            X = X.merge(M[["minute"] + keep], on="minute", how="left")
        Xs = ctx["X"]
        for k in ("mom300", "mom900", "mom1200", "mom1800", "mom3600", "rng1200", "rng3600", "er1200"):
            X["x_" + k] = Xs[k][X.i.to_numpy()]
        X["day"] = d; X["exp"] = exp; X["dte"] = ctx["D"]["dte"]; X["em"] = ctx["meta"]["em"]
        out.append(X)
        print(n, d, "exp" if exp else "", round(time.time() - t0, 1), flush=True)
    T = pd.concat(out, ignore_index=True)
    T.to_parquet(os.path.join(HERE, f"tab_{split}.parquet"))
    print("rows", len(T), "days", T.day.nunique(), round(time.time() - t0, 1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "found")
