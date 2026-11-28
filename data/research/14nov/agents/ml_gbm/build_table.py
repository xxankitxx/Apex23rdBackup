"""ml_gbm: the training table. One row per decision minute (m = 5..344, i = 60 m + 59) per session, with
  * the captured inputs ctx["M"] (f_, c_, hw_, sis_, o_ columns) when the session has them,
  * price-only inputs computed here from ctx (rows <= i only; feats_px.px_feats), on every session,
  * labels: the result of a CE and a PE bought at that second, priced EXACTLY as arena prices it (real-IV on sessions
    with minute option history, the arena's model option otherwise), exit = the day type's default ladder
    (NORM on normal days, EXP on expiry days), plus the exit second (to simulate one position at a time).
Labels are built for found-half sessions only (training); nothing from judged / window / holdout is read here.

    py -3.13 build_table.py [split]          default split = found
"""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import arena
from apex import fastlab as FL
import feats_px

LADDERS = {"def": None,                                                  # the day type's default ladder
           "short": dict(sl=0.10, trail=25.0, hold=1200, floor="ramp")}  # a 20-minute ladder (normal days)


def label_day(ctx, P_over=None):
    D = ctx["D"]
    base = arena.EXP if D["dte0"] else arena.NORM
    P = dict(base, **(P_over or {}))
    mode = "realiv" if arena.has_wx(ctx["day"]) else ("model" if not D["dte0"] else None)
    mins = np.arange(5, 345); rows = 60 * mins + 59
    out = {f"y_{s}": np.full(len(rows), np.nan) for s in ("CE", "PE")}
    out.update({f"x_{s}": np.full(len(rows), np.nan) for s in ("CE", "PE")})
    if mode is None:
        return out
    cache = {}
    for n, i in enumerate(rows):
        if i < base["t0"] or i > base["t1"]:
            continue
        for side in ("CE", "PE"):
            K = arena.pick_strike(D, int(i), side, P["dt"])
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
            t = FL.exit_ladder(cache[key], int(i), side, 0, P, None)
            if t is None:
                continue
            out[f"y_{side}"][n] = t["ret"]; out[f"x_{side}"][n] = t["i_out"]
    return out


def build(split="found", ladders=("def", "short")):
    days = arena.sessions(split)
    parts = []
    t0 = time.time()
    for k, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        F = feats_px.px_feats(ctx)
        M = ctx["M"]
        if M is not None:
            F = F.merge(M.drop(columns=[c for c in ("day", "minute") if c in M.columns]), on="i", how="left")
        F.insert(0, "day", d); F.insert(1, "expiry", int(bool(ctx["D"]["dte0"])))
        F["has_M"] = int(M is not None)
        for lad in ladders:
            if lad == "short" and ctx["D"]["dte0"]:
                continue
            L = label_day(ctx, LADDERS[lad])
            for c, v in L.items():
                F[f"{c}_{lad}"] = v
        parts.append(F)
        if k % 10 == 0:
            print(f"{k}/{len(days)} {d} {typ} {time.time() - t0:.0f}s", flush=True)
    T = pd.concat(parts, ignore_index=True)
    p = os.path.join(HERE, f"table_{split}.parquet")
    T.to_parquet(p + ".tmp"); os.replace(p + ".tmp", p)
    print("rows", len(T), "sessions", T.day.nunique(), "with M", T.groupby("day").has_M.first().sum(), f"{time.time() - t0:.0f}s")
    return T


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "found")
