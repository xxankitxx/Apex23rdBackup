"""r2_xfade_two_sided library (my folder only): day-extreme break events, causal features at the event second, and
isolated trade labels priced by the harness itself (arena.run_day with ONE signal; one-position-at-a-time accounts are
then exact replays of run_day, because a taken trade's result depends only on its own entry second, side and ladder).

Everything an event carries is known at its second i (rows <= i; the minute row used is the last one with M.i <= i).
"""
import sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import numpy as np, pandas as pd
import arena
import sqlib as S
from apex import fastlab as FL

N = FL.N
WS = (300, 600, 1200, 1800)
ZMAX = 1.6
NO = 999.0
XE = {"sl": 0.10, "trail": 25.0, "hold": 1200}                                   # the round-1 xfade ladder
RV = {"tp": 0.20, "sl": 0.25, "hold": 2700, "trail": NO, "floor": None}          # exits_fade reversion ladder
MCOLS = ["o_iv", "o_iv5", "o_iv15", "f_mom5", "f_mom15", "o_iv_rich", "o_skew", "o_vol_pace", "hw_brd5", "hw_mv5",
         "f_vwap_d", "f_rv15", "o_pcr", "o_oi_call5", "o_oi_put5"]

# ── speed only: memoise the harness's own pricing per (day, strike, side) inside this process ─────────────────────────
_PM = {}
_orig_price = arena._price


def _price_memo(D, K, side, mode):
    key = (D["day"], float(K), side, mode)
    if key not in _PM:
        if len({k[0] for k in _PM}) > 2:
            _PM.clear()
        _PM[key] = _orig_price(D, K, side, mode)
    return _PM[key]


arena._price = _price_memo


def lab(ctx, i, side, exits=None, tag="x"):
    """the harness's result of ONE trade bought at second i (None when the harness would not take it)."""
    s = (int(i), side, tag, dict(exits)) if exits else (int(i), side, tag)
    T = arena.run_day(ctx, [s])
    return T[0] if T else None


def day_ext(fs):
    dhi = pd.Series(fs).cummax().shift(1).to_numpy(); dlo = pd.Series(fs).cummin().shift(1).to_numpy()
    return dhi, dlo


_EVC = {}


def events(ctx):
    """every first break of a compressed W-s box (sqlib.break_events, as gen_xfade), flagged xday / top10 (memoised
    per session inside one process: speed only)."""
    if ctx["day"] in _EVC:
        return [dict(e) for e in _EVC[ctx["day"]]]
    if len(_EVC) >= 2:
        _EVC.clear()
    _EVC[ctx["day"]] = _events(ctx)
    return [dict(e) for e in _EVC[ctx["day"]]]


def _events(ctx):
    D = ctx["D"]; fs = D["fs"]
    sig = S.sigma_ps(fs, 3600)
    dhi, dlo = day_ext(fs)
    out = []
    for W in WS:
        for (i, side, hb, lb, zr, zrv) in S.break_events(ctx, W, ZMAX, sig=sig):
            if not (dhi[i] == dhi[i] and dlo[i] == dlo[i]):
                continue
            xday = bool(fs[i] > dhi[i]) if side == "CE" else bool(fs[i] < dlo[i])
            top10 = False
            if dhi[i] > dlo[i]:
                pos = (fs[i] - dlo[i]) / (dhi[i] - dlo[i]) - 0.5
                top10 = bool((pos if side == "CE" else -pos) >= 0.4)
            if xday or top10:
                out.append(dict(i=int(i), bside=side, W=W, hb=hb, lb=lb, zr=zr, zrv=zrv, xday=xday, top10=top10))
    return sorted(out, key=lambda e: (e["i"], e["W"]))


def feats(ctx, e):
    D, X, M, meta = ctx["D"], ctx["X"], ctx["M"], ctx["meta"]
    fs = D["fs"]; i = e["i"]; em = float(meta["em"])
    f = dict(minute=i // 60, dte=int(D["dte"]), em=em)
    for k in ("er300", "er1200", "er3600", "mom300", "mom1200", "mom3600"):
        f[k] = float(X[k][i]) if k in X else np.nan
    seg = fs[:i + 1]
    hi, lo = np.nanmax(seg), np.nanmin(seg)
    op = seg[np.isfinite(seg)][0]
    f["R"] = (hi - lo) / em
    f["disp"] = (fs[i] - op) / em
    k = S.m_row(M, i)
    for c in MCOLS:
        f[c] = float(M[c].iloc[k]) if (k is not None and c in M) else np.nan
    f["m_age"] = (i - int(M["i"].iloc[k])) if k is not None else np.nan
    return f


def conf_back(fs, e, win=900):
    """first minute close (60m+59) after the break with the forward back inside the broken box, within win s."""
    i = e["i"]; up = e["bside"] == "CE"
    j = (i // 60) * 60 + 59
    if j <= i:
        j += 60
    while j <= min(i + win, N - 1):
        f = fs[j]
        if f == f and ((up and f < e["hb"]) or ((not up) and f > e["lb"])):
            return int(j)
        j += 60
    return None


def conf_hold(fs, e, buf=2.0):
    """the first minute close at least 60 s after the break: the forward still beyond the broken edge by buf."""
    i = e["i"]; up = e["bside"] == "CE"
    j = ((i + 60) // 60) * 60 + 59
    if j >= N:
        return None
    f = fs[j]
    if f == f and ((up and f >= e["hb"] + buf) or ((not up) and f <= e["lb"] - buf)):
        return int(j)
    return None


def opp(s):
    return "PE" if s == "CE" else "CE"


# ── account replay over isolated labels (exactly run_day's rule: take if i >= free; free = i_out + cool) ─────────────
def account(L, cool=60):
    """L: DataFrame of candidate trades with day, i (signal second), ret, i_in, i_out (+ any columns). Returns taken."""
    out = []
    for day, d in L.sort_values(["day", "i"], kind="stable").groupby("day", sort=False):
        free = -1
        for r in d.itertuples(index=False):
            if r.i >= free and r.i >= 60:
                out.append(r._asdict()); free = r.i_out + cool
    return pd.DataFrame(out)


def norm_days(split):
    import lab1s, os
    return [d for d in arena.sessions(split) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def exp_days(split):
    import lab1s, os
    return [d for d in arena.sessions(split) if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def score(T, days, C=None, name="", split="", typ="normal"):
    """arena.stats on the idea alone and pooled with the champion (arena.pool, champion first), as arena.evaluate."""
    Tt = T[T.day.isin(days)] if T is not None and len(T) else pd.DataFrame(columns=["day", "i_in", "i_out", "ret"])
    r = dict(idea=name, split=split, days=typ, **arena.stats(Tt if len(Tt) else None, days))
    if C is not None:
        Ct = C[C.day.isin(days)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, days), arena.stats(both, days)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                 pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
    return r
