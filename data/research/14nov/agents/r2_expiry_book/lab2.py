"""lab2 (FOUND expiry sessions only): the writer-flow exit plateau on the champion's expiry entries, the busy-follow
plateau (all sides / PE only) and exact union books, each run through arena.run_day (pricing memoised in-process)."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xlib as L
import numpy as np, pandas as pd
import arena, lab1s

_PC = {}
_orig_price = arena._price


def _cached_price(D, K, side, mode):
    key = (D["day"], float(K), side, mode)
    if key not in _PC:
        _PC[key] = _orig_price(D, K, side, mode)
    return _PC[key]


arena._price = _cached_price


def V():
    v = {}
    ch = L.champ
    for q in (0.03, 0.05, 0.075, 0.10, 0.15, 0.20):
        v[f"champ_oi{q}"] = (lambda q: lambda c: L.apply_exits(c, ch(c), q=q))(q)
    for q in (0.05, 0.10):
        v[f"champ_oi{q}_any"] = (lambda q: lambda c: L.apply_exits(c, ch(c), q=q, losing=False))(q)
        v[f"champ_oi{q}_30"] = (lambda q: lambda c: L.apply_exits(c, ch(c), q=q, col="dpcr30"))(q)
    for W in (10, 15):
        for z in (0.15, 0.2, 0.25):
            for hi in (0.6, 0.7, 0.8):
                for sd in ("all", "PE"):
                    sides = ("CE", "PE") if sd == "all" else ("PE",)
                    v[f"hmm_W{W}_z{z}_hi{hi}_{sd}_oi0.1"] = (lambda W, z, hi, sides: lambda c: L.apply_exits(c, L.hmm(W, z, hi)(c), q=0.10, sides=sides))(W, z, hi, sides)
    q = dict(q=0.10)
    P = dict(q=0.10, sides=("PE",))
    books = {
        "B_g80_fb_hmm": [(L.gk(0.80), q), (L.fb(), q), (L.hmm(), q)],
        "B_g80_fb_hmmPE": [(L.gk(0.80), q), (L.fb(), q), (L.hmm(), P)],
        "B_g80_hmmPE": [(L.gk(0.80), q), (L.hmm(), P)],
        "B_g80_hmm": [(L.gk(0.80), q), (L.hmm(), q)],
        "B_g80_fb": [(L.gk(0.80), q), (L.fb(), q)],
        "B_g70_fb_hmm": [(L.gk(0.70), q), (L.fb(), q), (L.hmm(), q)],
        "B_g90_fb_hmm": [(L.gk(0.90), q), (L.fb(), q), (L.hmm(), q)],
    }
    for k, parts in books.items():
        v[k] = L.book(parts)
    return v


def main(split="found", out="lab2_found_trades.parquet"):
    days = [d for d in arena.sessions(split) if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)]
    VV = V()
    allT = []; t0 = time.time()
    for n, d in enumerate(days):
        ctx = arena.context(d)
        if ctx is None:
            continue
        for name, fn in VV.items():
            for t in arena.run_day(ctx, fn(ctx)):
                t["var"] = name
                allT.append(t)
        _PC.clear()
        print(f"{n+1}/{len(days)} {d} {time.time()-t0:.0f}s", flush=True)
    pd.DataFrame(allT).to_parquet(os.path.join(HERE, out))
    print("done", len(allT), f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
