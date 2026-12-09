"""7 Dec, owner: "test this idea of option growing but the index still at the same level for different permutations
and combinations. Be very exhaustive." Step 1: one table of every candidate minute on every tape.
Rows: kind 'sat' (index never 12 points from the level since), 'away' (went 12+ and came back), and 'base' (no reason:
every 5th minute, the two strikes each side). Event rows are kept loosely (extra >= 1, dearer in plain terms, extra >=
2 x spread) so the search can vary the bar. Each row: the event's own numbers, the context at that minute (time, days
to expiry, index trend, place in the day's range, open interest by the owner's definition, forward, price), and the
outcome from buying at the ask one second after the minute: first touch of +5/-5/+10/-10 % on the bid in 30 minutes."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import load, OUT, NB
from apex import fastlab as FL
from apex.engine import revisit as RV
HOLD, LAST, BIG = 1800, 22380, 10 ** 9


def label(bid, ask, j, c, i):
    if i + 2 >= bid.shape[0]: return None
    e = ask[i + 1, j, c]
    if not (np.isfinite(e) and e > 1): return None
    b = bid[i + 2:min(i + 1 + HOLD, LAST) + 1, j, c]
    if len(b) < 60: return None
    r = b / e - 1.0
    fin = r[np.isfinite(r)]
    if not len(fin): return None
    f = lambda m: (lambda z: int(z[0]) if len(z) else BIG)(np.flatnonzero(m))
    return dict(e=float(e), u5=f(r >= 0.05), d5=f(r <= -0.05), u10=f(r >= 0.10), d10=f(r <= -0.10), u15=f(r >= 0.15),
                ret30=float(100 * fin[-1]), mfe=float(100 * np.nanmax(r)), mae=float(100 * np.nanmin(r)))


def one(day):
    import pcr as P
    L = load(day)
    if L is None: return []
    D, spot, bid, ask, (S, F, T, ce, pe, cs, ps) = L; K = D["K"]
    try:
        KO, O = P.oi_minutes(day)
    except Exception:
        KO, O = None, None
    dte = (pd.Timestamp(D["expiry"]) - pd.Timestamp(day)).days
    rows = []
    hi = np.fmax.accumulate(np.where(np.isfinite(S), S, -np.inf)); lo = np.fmin.accumulate(np.where(np.isfinite(S), S, np.inf))
    s_open = S[np.isfinite(S)][0] if np.isfinite(S).any() else np.nan
    B = F - S
    for m in range(RV.GAP_MIN, NB - 3):
        if not np.isfinite(S[m]): continue
        ctx = dict(day=day, m=m, dte=dte, s=float(S[m]),
                   d5=float(S[m] - S[m - 5]), d15=float(S[m] - S[m - 15]) if m >= 15 else np.nan, d30=float(S[m] - S[m - 30]) if m >= 30 else np.nan,
                   pos=float((S[m] - lo[m]) / (hi[m] - lo[m])) if hi[m] - lo[m] > 20 else np.nan, vs_open=float(S[m] - s_open),
                   F=float(F[m]), T=float(T[m]),
                   rv30=float(np.nanstd(np.diff(S[max(0, m - 30):m + 1]))) if m >= 10 else np.nan,      # index points per root-minute
                   rvday=float(np.nanstd(np.diff(S[:m + 1]))) if m >= 10 else np.nan,
                   db15=float(B[m] - B[m - 15]) if m >= 15 else np.nan, rng30=float(np.nanmax(S[max(0, m - 30):m + 1]) - np.nanmin(S[max(0, m - 30):m + 1])))
        oi = P.readings(KO, O, m, S[m], "CE", 0.0) if O is not None else None
        ctx.update(dce15=oi["dce15"] if oi else np.nan, dpe15=oi["dpe15"] if oi else np.nan, pcr=oi["pcr"] if oi else np.nan,
                   dpcr30=oi["dpcr30"] if oi else np.nan)
        fs = [dict(f, kind2="away") for f in RV.scan(m, S, F, T, K, ce, pe, cs, ps)] + \
             [dict(f, kind2="sat") for f in RV.scan_sat(m, S, F, T, K, ce, pe, cs, ps)]
        for f in fs:
            if not (f["extra"] >= 1.0 and f["raw"] >= 0 and f["extra"] >= 2 * f["spread"]): continue
            lb = label(bid, ask, f["j"], 0 if f["side"] == "CE" else 1, m * 60 + 59)
            if lb:
                rows.append(dict(ctx, src=f["kind2"], side=f["side"], strike=f["strike"], rank=f["rank"], p0=f["p0"], p1=f["p1"], extra=f["extra"],
                                 basis=f["basis"], vol=f["vol"], raw=f["raw"], decay=f["decay"], other=f["other"] if f["other"] is not None else np.nan,
                                 spread=f["spread"], gap=f["gap"], rng=f.get("rng", np.nan), exc=f.get("exc", np.nan), beats=f["beats"], refs=f["refs"], **lb))
        if m % 5 == 0:
            up, dn = RV.watch(K, S[m])
            for side, js in (("CE", up), ("PE", dn)):
                for rank, j in enumerate(js):
                    lb = label(bid, ask, j, 0 if side == "CE" else 1, m * 60 + 59)
                    p1 = (ce if side == "CE" else pe)[m, j]
                    if lb and np.isfinite(p1):
                        rows.append(dict(ctx, src="base", side=side, strike=float(K[j]), rank=rank, p1=float(p1),
                                         spread=float((cs if side == "CE" else ps)[m, j]), **lb))
    return rows


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as pool:
        out = pool.map(one, FL.days())
    R = pd.DataFrame([r for d in out for r in d])
    R.to_parquet(os.path.join(OUT, "grid.parquet"))
    print(R.groupby("src").size(), R.day.nunique(), "days")
