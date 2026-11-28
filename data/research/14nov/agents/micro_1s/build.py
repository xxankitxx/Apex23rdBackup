"""micro_1s build: the found split's decision-minute grid (i = 60 m + 59, m = 5..344) with one-second micro features.
Labels are joined from agents/ml_gbm/table_found.parquet (built with arena's own pricing and ladders: y_/x_ *_def =
the day type's default ladder, *_short = sl 0.10, trail 25, hold 1200, ramp floor, normal days only).
FOUND SPLIT ONLY (tuning).   py -3.13 build.py"""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import arena, mlib

G = 60 * np.arange(5, 345) + 59


def one(d):
    ctx = arena.context(d)
    if ctx is None:
        return None
    D = ctx["D"]; em = ctx["meta"]["em"]
    if D["dte0"] and not arena.has_wx(d):
        return None
    X = mlib.micro_feats(D, em)
    out = {"day": np.full(len(G), d), "i": G, "exp": np.full(len(G), int(bool(D["dte0"]))), "dte": np.full(len(G), D["dte"]),
           "em": np.full(len(G), em or np.nan)}
    for k, v in X.items():
        out[k] = v[G]
    out["fs"] = D["fs"][G]
    return pd.DataFrame(out)


if __name__ == "__main__":
    days = arena.sessions("found")
    t0 = time.time(); parts = []
    for k, d in enumerate(days):
        df = one(d)
        if df is not None:
            parts.append(df)
        if k % 20 == 0:
            print(k, d, f"{time.time() - t0:.0f}s", flush=True)
    T = pd.concat(parts, ignore_index=True)
    L = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\ml_gbm\table_found.parquet",
                        columns=["day", "i"] + [f"{a}_{s}_{l}" for a in ("y", "x") for s in ("CE", "PE") for l in ("def", "short")])
    T = T.merge(L, on=["day", "i"], how="left")
    T.to_parquet(os.path.join(HERE, "grid_found.parquet"))
    print("rows", len(T), "sessions", T.day.nunique(), "labelled", int(T.y_CE_def.notna().sum()), f"{time.time() - t0:.0f}s")
