"""sisters / tab: the outcome of a CE and a PE bought at every decision minute (i = 60 m + 59, minutes 5..344) of each
session of a split, for a few exit ladders, priced and exited by arena.run_day itself (one call per entry, contract
prices memoised per (day, K, side, mode) in this process only). Used ONLY to screen ideas fast on the found split;
every number reported comes from arena.evaluate / the sweep that calls arena.run_day on the real signal list.
    py -3.13 tab.py found
"""
import os, sys, time
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

OUT = r"D:\ApexOptions\data\research\14nov\agents\sisters"
_pc = {}
_orig = arena._price


def _cached(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _pc:
        _pc[k] = _orig(D, K, side, mode)
    return _pc[k]


arena._price = _cached

LAD = {"N": {"A": {}, "B": dict(hold=1800, trail=25.0, sl=0.12), "C": dict(hold=900, trail=15.0, sl=0.10, floor="pex")},
       "E": {"A": {}, "B": dict(hold=1800, trail=25.0), "C": dict(hold=600, trail=15.0, sl=0.10)}}


def lean_day(ctx, typ):
    """exactly arena.run_day for a single entry, with the per-contract option array built once per (K, side)."""
    D = ctx["D"]
    mode = "realiv" if arena.has_wx(ctx["day"]) else ("model" if not D["dte0"] else None)
    if mode is None:
        return []
    base = arena.EXP if D["dte0"] else arena.NORM
    cache = {}
    out = []
    for m in range(5, 345):
        i = 60 * m + 59
        if i < base["t0"] or i > base["t1"]:
            continue
        for side in ("CE", "PE"):
            for L, ex in LAD[typ].items():
                P = dict(base, **ex)
                P["dt"] = max(float(P.get("dt", base["dt"])), 0.52)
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
                        Dm = arena.FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                        cache[key] = (Dm, how)
                if cache[key] is None:
                    continue
                Dm, how = cache[key]
                t = arena.FL.exit_ladder(Dm, i, side, 0, P, None)
                if t is None:
                    continue
                out.append((ctx["day"], typ, m, side, L, t["i_in"], t["i_out"], t["ret"], t["why"], how))
    return out


def build(split):
    days = arena.sessions(split)
    rows = []
    t0 = time.time()
    for n, d in enumerate(days):
        typ = "E" if arena.is_expiry(d) else "N"
        if typ == "E" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None or ctx["M"] is None:
            continue
        rows += lean_day(ctx, typ)
        _pc.clear()
        if n % 10 == 0:
            print(" ", split, n, d, round(time.time() - t0), len(rows), flush=True)
    T = pd.DataFrame(rows, columns=["day", "typ", "minute", "side", "lad", "i_in", "i_out", "ret", "why", "price"])
    T.to_parquet(os.path.join(OUT, f"tab_{split}.parquet"))
    return T


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "found")
