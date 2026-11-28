"""r2_iv_clock_greeks step 1: per-minute table of REAL option IV and of real-price option carry, per session.

For each session of the split and each minute m (decision second i = 60*m + 59, rows <= i only for the features):
  F, T, dte, iv_atm (real ATM IV interpolated at F from the OTM put at the strike below and the OTM call above, each
  inverted from the broker's 1-minute close with Black-76 on the harness's own forward and T, exactly what
  arena.realiv_series prices with), iv_c / iv_p of the harness's CE / PE strikes (pick_strike dt 0.52),
  and LABELS (the future, used only to measure the clock on found, never inside a generator):
  for H in 15, 30, 60, 90 minutes and each side, the real-price return of holding that contract from minute m to
  m + H and its exact sequential split into delta, gamma, theta and vega parts (fractions of the entry premium).
Usage: py -3.13 build_tab.py found
"""
import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
import arena
from apex import fastlab as FL
from s44_wxfeat import minute_grid

OUT = r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks"
HS = (15, 30, 60, 90)
N = FL.N


def bad(iv):
    iv = np.asarray(iv, float).copy()
    iv[(iv <= 0.0105) | (iv >= 5.9)] = np.nan
    return iv


def session_rows(day):
    ctx = arena.context(day)
    if ctx is None:
        return None
    wx = arena._wx(day)
    if wx is None:
        return None
    D = ctx["D"]
    fw = FL._ffill0(D["fwd"])
    ends = np.minimum(np.arange(375) * 60 + 59, N - 1)
    F = fw[ends]; T = D["T"][ends]
    what = set(wx.what.unique())
    ks = sorted({int(x.split(":")[1]) for x in what if x.startswith("opt:")})
    px = {}; iv = {}
    for k in ks:
        for s, call in (("CE", True), ("PE", False)):
            key = f"opt:{k}:{'call' if call else 'put'}"
            if key not in what:
                continue
            c = minute_grid(wx, key)
            px[(k, s)] = c
            with np.errstate(all="ignore"):
                iv[(k, s)] = bad(FL.iv_of(F, float(k), T, c, call))
    rows = []
    for m in range(5, 345):
        Fm, Tm = F[m], T[m]
        if not (np.isfinite(Fm) and Tm > 0):
            continue
        klo = float(np.floor(Fm / 50.0) * 50.0); khi = klo + 50.0
        a = iv.get((int(klo), "PE"), np.full(375, np.nan))[m]
        if not np.isfinite(a):
            a = iv.get((int(klo), "CE"), np.full(375, np.nan))[m]
        b = iv.get((int(khi), "CE"), np.full(375, np.nan))[m]
        if not np.isfinite(b):
            b = iv.get((int(khi), "PE"), np.full(375, np.nan))[m]
        w = (Fm - klo) / 50.0
        iva = (1 - w) * a + w * b if (np.isfinite(a) and np.isfinite(b)) else (a if np.isfinite(a) else b)
        r = dict(day=day, dte=int(D["dte"]), m=m, F=Fm, T=Tm, ivm=float(D["iv"]), iv_atm=iva)
        i = 60 * m + 59
        for s in ("CE", "PE"):
            K = arena.pick_strike(D, i, s, 0.52)
            if K is None or (int(K), s) not in px:
                continue
            call = s == "CE"
            c = px[(int(K), s)]; v = iv[(int(K), s)]
            P0 = c[m]; s0 = v[m]
            r[f"K_{s}"] = K; r[f"iv_{s}"] = s0; r[f"P_{s}"] = P0
            if not (np.isfinite(P0) and P0 > 0 and np.isfinite(s0)):
                continue
            d0, g0, th0 = FL.greeks(Fm, K, Tm, s0, call)
            r[f"d_{s}"] = float(d0); r[f"g_{s}"] = float(g0); r[f"th_{s}"] = float(th0)
            # vega per unit sigma (points): F * pdf(d1) * sqrt(T)
            sq = s0 * np.sqrt(Tm); d1 = (np.log(Fm / K) + 0.5 * sq * sq) / sq
            r[f"vg_{s}"] = float(Fm * np.exp(-0.5 * d1 * d1) / np.sqrt(2 * np.pi) * np.sqrt(Tm))
            for H in HS:
                m1 = m + H
                if m1 > 374:
                    continue
                F1, T1, P1, s1 = F[m1], max(T[m1], 1e-9), c[m1], v[m1]
                if not (np.isfinite(F1) and np.isfinite(P1)):
                    continue
                if not np.isfinite(s1):
                    s1 = s0
                pA = float(FL.b76(Fm, K, Tm, s0, call))        # model at entry (= P0 up to the inversion)
                pB = float(FL.b76(F1, K, Tm, s0, call))        # forward moved
                pC = float(FL.b76(F1, K, T1, s0, call))        # time passed
                pD = float(FL.b76(F1, K, T1, s1, call))        # IV moved (= P1 up to the inversion)
                r[f"ret_{s}_{H}"] = P1 / P0 - 1
                r[f"dl_{s}_{H}"] = d0 * (F1 - Fm) / pA
                r[f"gm_{s}_{H}"] = (pB - pA - d0 * (F1 - Fm)) / pA
                r[f"tt_{s}_{H}"] = (pC - pB) / pA
                r[f"vv_{s}_{H}"] = (pD - pC) / pA
                r[f"dsig_{s}_{H}"] = s1 - s0
        # ATM IV H minutes later (label)
        rows.append(r)
    T_ = pd.DataFrame(rows)
    # label: ATM IV change over H (by the same interpolation, later rows of this table)
    return T_


def main(split):
    days = arena.sessions(split)
    t0 = time.time(); out = []
    for n, d in enumerate(days):
        x = session_rows(d)
        if x is not None and len(x):
            out.append(x)
        if n % 20 == 0:
            print(split, n, d, round(time.time() - t0), flush=True)
    T = pd.concat(out, ignore_index=True)
    T.to_parquet(os.path.join(OUT, f"tab_{split}.parquet"))
    print("rows", len(T), "sessions", T.day.nunique(), round(time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "found")
