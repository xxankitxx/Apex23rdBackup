"""heavyweights / x4_tab: outcome of a CE and a PE bought at every decision minute (i = 60 m + 59, minutes 5..344) of
each found-split session WITH captured data, for short fixed-hold ladders (the lead-lag effects live at 5-20 minutes),
priced and exited exactly as arena.run_day does (arena.pick_strike, arena._price, fastlab.exit_ladder). SCREENING ONLY:
reported numbers come from arena.evaluate on the real generator.
Also stores, for analysis only, the raw forward future at the fill second and 5/10/20 min later.
    py -3.13 x4_tab.py found
"""
import os, sys, time
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
FIX = dict(sl=0.95, trail=9999.0, floor=None, ptrail=False, tp=None)
LAD = {"H5": dict(FIX, hold=300), "H10": dict(FIX, hold=600), "H20": dict(FIX, hold=1200),
       "S20": dict(hold=1200, trail=12.0, sl=0.08, floor=None, ptrail=False, tp=None)}


def lean_day(ctx):
    D = ctx["D"]
    mode = "realiv" if arena.has_wx(ctx["day"]) else ("model" if not D["dte0"] else None)
    if mode is None:
        return []
    base = arena.EXP if D["dte0"] else arena.NORM
    fw = arena.FL._ffill0(D["fwd"])
    cache = {}
    out = []
    for m in range(5, 345):
        i = 60 * m + 59
        if i < base["t0"] or i > base["t1"]:
            continue
        a = i + 1
        fx = [fw[min(a + k, arena.N - 1)] for k in (0, 300, 600, 1200)]
        for side in ("CE", "PE"):
            P0 = dict(base); P0["dt"] = max(float(P0.get("dt", 0.52)), 0.52)
            K = arena.pick_strike(D, i, side, P0["dt"])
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
                    Dm = arena.FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                    cache[key] = (Dm, how)
            if cache[key] is None:
                continue
            Dm, how = cache[key]
            for L, ex in LAD.items():
                P = dict(base, **ex); P["dt"] = P0["dt"]
                t = arena.FL.exit_ladder(Dm, i, side, 0, P, None)
                if t is None:
                    continue
                out.append((ctx["day"], "E" if D["dte0"] else "N", m, side, L, t["i_in"], t["i_out"], t["ret"], t["why"], how, *fx))
    return out


def build(split):
    days = arena.sessions(split)
    rows = []
    t0 = time.time()
    for n, d in enumerate(days):
        if arena.is_expiry(d) and not arena.has_wx(d):
            continue
        if not os.path.exists(os.path.join(arena.FE, f"{d}.parquet")):
            continue
        ctx = arena.context(d)
        if ctx is None or ctx["M"] is None:
            continue
        rows += lean_day(ctx)
        arena._CTX.clear(); arena._WXC.clear()
        if n % 10 == 0:
            print(" ", split, n, d, round(time.time() - t0), len(rows), flush=True)
    T = pd.DataFrame(rows, columns=["day", "typ", "minute", "side", "lad", "i_in", "i_out", "ret", "why", "price", "f0", "f5", "f10", "f20"])
    T.to_parquet(os.path.join(HERE, f"x4_tab_{split}.parquet"))
    print("done", len(T), round(time.time() - t0), flush=True)
    return T


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "found")
