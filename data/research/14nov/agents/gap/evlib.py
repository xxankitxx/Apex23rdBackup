"""event library: the option result of buying CE / PE at the end of every minute 1..KMAX of each session, priced by
arena's own pricing (arena.pick_strike, arena._price) and fastlab.exit_ladder, WITHOUT position blocking, so any
entry rule can be scored as a subset. Used for search only; finalists are re-scored by arena.evaluate.
usage: py -3.13 evlib.py found"""
import os, sys, time, pickle
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL
OUT = os.path.dirname(os.path.abspath(__file__))
KMAX = 150
VAR = {"def": {}, "long": dict(sl=0.20, trail=60.0, hold=10800), "short": dict(hold=1800, trail=30.0)}


def day_events(d):
    ctx = arena.context(d)
    if ctx is None:
        return None, None
    D = ctx["D"]
    mode = "realiv" if arena.has_wx(d) else ("model" if not D["dte0"] else None)
    if mode is None:
        return None, None
    base = arena.EXP if D["dte0"] else arena.NORM
    cache = {}; rows = []
    for k in range(1, KMAX + 1):
        i = 60 * k + 59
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
                    o = np.full((arena.N, 1, 2, 2), np.nan, np.float32); c = 0 if side == "CE" else 1
                    o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
                    Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K]); cache[key] = (Dm, how)
            if cache[key] is None:
                continue
            Dm, how = cache[key]
            r = dict(day=d, k=k, side=side, K=K, price=how, dte=D["dte"])
            for vn, ex in VAR.items():
                P = dict(base, **ex)
                t = FL.exit_ladder(Dm, i, side, 0, P, None)
                if t is None:
                    r[f"ret_{vn}"] = np.nan; continue
                r[f"ret_{vn}"] = t["ret"]; r[f"out_{vn}"] = t["i_out"]; r[f"why_{vn}"] = t["why"]; r[f"pk_{vn}"] = t["peak"]
            rows.append(r)
    fs = D["fs"]; ends = np.minimum(np.arange(375) * 60 + 59, arena.N - 1)
    info = dict(day=d, fsm=np.asarray(fs[ends], float), hi=np.asarray(pd.Series(fs).rolling(60, min_periods=1).max().to_numpy()[ends]),
                lo=np.asarray(pd.Series(fs).rolling(60, min_periods=1).min().to_numpy()[ends]), meta=ctx["meta"], dte=D["dte"], dte0=D["dte0"],
                iv=D["iv"], has_M=ctx["M"] is not None, mode=mode)
    if ctx["M"] is not None:
        M = ctx["M"]; info["M"] = M[[c for c in M.columns if c.startswith(("o_", "c_", "f_")) or c == "i"]].head(KMAX + 5).copy()
    return rows, info


if __name__ == "__main__":
    sp = sys.argv[1]
    days = arena.sessions(sp)
    if len(sys.argv) > 2:
        days = days[:int(sys.argv[2])]
    allr, infos = [], {}
    t0 = time.time()
    for n, d in enumerate(days):
        if arena.is_expiry(d) and not arena.has_wx(d):
            continue
        r, inf = day_events(d)
        if r is None:
            continue
        allr += r; infos[d] = inf
        if n % 10 == 0:
            print(n, d, round(time.time() - t0, 1), flush=True)
    pd.DataFrame(allr).to_parquet(os.path.join(OUT, f"ev_{sp}.parquet"))
    pickle.dump(infos, open(os.path.join(OUT, f"info_{sp}.pkl"), "wb"))
    print("done", len(allr), round(time.time() - t0, 1))
