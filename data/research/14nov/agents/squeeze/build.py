"""build the squeeze event table for a split: every candidate event (loose net) with causal features and its trade
outcome under several exit ladders, priced and exited by arena.run_day itself (one signal per call, so the outcome
of a signal does not depend on the others; the account logic is then replayed exactly in sim.py).
usage: py -3.13 build.py found [day_types]"""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL
import sqlib as S

OUT = r"D:\ApexOptions\data\research\14nov\agents\squeeze"
N = FL.N
_pc = {}
_orig = arena._price


def _cached(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _pc:
        _pc[k] = _orig(D, K, side, mode)
    return _pc[k]


arena._price = _cached

EX_N = {"N": {}, "Q": {"sl": 0.10, "trail": 25.0, "hold": 1200}, "W": {"sl": 0.25, "trail": 60.0, "hold": 3600},
        "S": {"stall": (600, 0.08, 0.04)}}
EX_E = {"E": {}, "EW": {"sl": 0.30, "trail": 40.0, "hold": 1800}, "EQ": {"sl": 0.10, "hold": 600}}
MCOLS = ("o_iv", "o_iv_rich", "o_iv5", "o_iv15", "o_vol_pace", "f_vwap_d", "o_skew", "hw_brd5", "sis_lead5", "o_pcr", "f_rv5", "f_rv60")


def day_events(ctx, Ws=(300, 600, 1200, 1800), zmax=1.6):
    D, X, M = ctx["D"], ctx["X"], ctx["M"]
    fs = D["fs"]; em = ctx["meta"]["em"]
    if not em:
        return []
    sig = S.sigma_ps(fs, 3600)
    sigs = S.sigma_ps(fs, 600)
    dhi = pd.Series(fs).cummax().shift(1).to_numpy(); dlo = pd.Series(fs).cummin().shift(1).to_numpy()
    op = ctx["meta"]["open"]
    rows = []
    for W in Ws:
        brks = S.break_events(ctx, W, zmax, sig=sig)
        evs = [(i, s, "brk", i) for (i, s, *_r) in brks] + S.follow_events(ctx, brks)
        bk = {b[0]: b for b in brks}
        for (i, side, kind, ib) in evs:
            if i >= N - 2:
                continue
            b = bk[ib]
            r = dict(day=ctx["day"], i=int(i), m=int(i // 60), side=side, kind=kind, W=W, i_brk=int(ib), bside=b[1],
                     zr=b[4], zrv=b[5], width=b[2] - b[3], dte=int(D["dte"]), exp=bool(D["dte0"]), em=em,
                     cr=float(sigs[ib] / sig[ib]) if sig[ib] == sig[ib] and sig[ib] > 0 else np.nan,
                     tr60=X["mom3600"][i] / em, tr20=X["mom1200"][i] / em, z5=X["mom300"][i] / em, z1=X["mom60"][i] / em,
                     er20=X["er1200"][i], dayhi=bool(fs[ib] > dhi[ib]) if dhi[ib] == dhi[ib] else False,
                     daylo=bool(fs[ib] < dlo[ib]) if dlo[ib] == dlo[ib] else False,
                     dayrng=(dhi[i] - dlo[i]) / em if dhi[i] == dhi[i] else np.nan, fopen=(fs[i] - op) / em,
                     daypos=((fs[i] - dlo[i]) / (dhi[i] - dlo[i]) - 0.5) if dhi[i] == dhi[i] and dhi[i] > dlo[i] else np.nan,
                     lag=int(i - ib))
            k = S.m_row(M, i)
            for c in MCOLS:
                r[c] = float(M[c].iat[k]) if (k is not None and c in M) else np.nan
            rows.append(r)
    return rows


def build(split, day_types=("normal", "expiry")):
    days = arena.sessions(split)
    out = []
    t0 = time.time()
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ not in day_types or (typ == "expiry" and not arena.has_wx(d)):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        ev = day_events(ctx)
        EX = EX_E if typ == "expiry" else EX_N
        memo = {}
        for r in ev:
            key = (r["i"], r["side"])
            if key not in memo:
                res = {}
                for ek, ex in EX.items():
                    T = arena.run_day(ctx, [(r["i"], r["side"], "t", ex)])
                    if T:
                        t = T[0]
                        res[ek] = (t["ret"], t["i_out"], t["why"], t["peak"], t["price"])
                memo[key] = res
            res = memo[key]
            for ek in EX:
                if ek in res:
                    r[f"ret_{ek}"], r[f"out_{ek}"], r[f"why_{ek}"], r[f"pk_{ek}"], r["price"] = res[ek]
            out.append(r)
        _pc.clear()
        print(" ", n, d, typ, len(ev), len(out), round(time.time() - t0), flush=True)
    E = pd.DataFrame(out)
    E.to_parquet(os.path.join(OUT, f"events_{split}.parquet"))
    print("done", len(E), round(time.time() - t0))
    return E


if __name__ == "__main__":
    sp = sys.argv[1]
    dt_ = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("normal", "expiry")
    build(sp, dt_)
