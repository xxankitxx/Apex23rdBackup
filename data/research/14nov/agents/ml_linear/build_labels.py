"""label table: for every session of a split, every minute's decision second, the result of buying a CE and a PE
there with the champion's ladder, priced by the arena's own functions (pick_strike, _price, exit_ladder), exactly as
arena.run_day prices a single signal. Plus the causal features (feats.py) and the captured-data row (M) if any.
Usage: py -3.13 build_labels.py found"""
import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena
from apex import fastlab as FL
import feats as FT

OUT = os.path.dirname(os.path.abspath(__file__))


def day_labels(ctx):
    D = ctx["D"]
    mode = "realiv" if arena.has_wx(ctx["day"]) else ("model" if not D["dte0"] else None)
    if mode is None:
        return None
    base = arena.EXP if D["dte0"] else arena.NORM
    F = FT.feats(ctx)
    cache = {}
    rows = {f"{s}_{k}": np.full(len(F), np.nan) for s in ("CE", "PE") for k in ("ret", "out", "peak", "hold")}
    for n, i in enumerate(F["i"].to_numpy()):
        if i < base["t0"] or i > base["t1"]:
            continue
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
                    o = np.full((arena.N, 1, 2, 2), np.nan, np.float32)
                    c = 0 if side == "CE" else 1
                    o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
                    Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                    cache[key] = Dm
            if cache[key] is None:
                continue
            t = FL.exit_ladder(cache[key], int(i), side, 0, dict(base))
            if t is None:
                continue
            rows[f"{side}_ret"][n] = t["ret"]; rows[f"{side}_out"][n] = t["i_out"]
            rows[f"{side}_peak"][n] = t["peak"]; rows[f"{side}_hold"][n] = t["hold_s"]
    for k, v in rows.items():
        F[k] = v
    fs = pd.Series(D["fs"]).ffill().to_numpy()
    em = float(ctx["meta"]["em"])
    I = F["i"].to_numpy()
    for h in (900, 1800, 3600):
        j = np.minimum(I + h, arena.N - 1)
        F[f"fw{h // 60}"] = (fs[j] - fs[I]) / em
    F["day"] = ctx["day"]; F["expiry"] = bool(D["dte0"]); F["price"] = mode
    M = ctx["M"]
    if M is not None:
        Mc = M.drop(columns=[c for c in ("day", "minute") if c in M.columns])
        F = F.merge(Mc, on="i", how="left")
    return F


def main(split):
    days = arena.sessions(split)
    parts = []
    t0 = time.time()
    for k, d in enumerate(days):
        if arena.is_expiry(d) and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        F = day_labels(ctx)
        if F is not None:
            parts.append(F)
        if k % 10 == 0:
            print(k, d, round(time.time() - t0, 1), flush=True)
    T = pd.concat(parts, ignore_index=True)
    T.to_parquet(os.path.join(OUT, f"labels_{split}.parquet"))
    print("done", T.shape, round(time.time() - t0, 1))


if __name__ == "__main__":
    main(sys.argv[1])
