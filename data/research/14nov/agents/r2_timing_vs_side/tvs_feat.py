"""r2_timing_vs_side: causal features for (a) WHEN to buy (the side-averaged result) and (b) WHICH side to buy.

Every feature at decision second i reads rows <= i only:
  per-second future (D["fwd"] forward-filled, D["fs"]) at rows <= i;
  ctx["M"] (captured-data minute table) at the last row with M.i <= i;
  the broker's real 1-minute option closes (arena._wx) of minute bars that ENDED BEFORE the decision minute
  (bar m - 1 or earlier at i = 60 m + 59, one minute staler than M on purpose, so a noisy last print of the bar the
  entry is priced on can never be read).

Timing inputs:
  v5, v15, v60      realised variance per minute (points^2) from non-overlapping 15-s changes of the forward
  gt15, gt5         gamma rent per rupee of theta = 0.5*Gamma*v / |Theta per min| at the strike the arena would pick
                    (real ATM IV from M.o_iv when present, the day's model IV otherwise) - the Taylor break-even ratio
  x5_60, x15_60     realised-vol expansion (short window variance over the hour's)
  xr15              15-min range over the hour's range
  thp               |theta per minute| as a share of the premium (time-of-day / sessions-to-expiry carry)
  stretch20/60      |20-, 60-min move| in day sigmas (em)
Side inputs (positive = favour the CALL):
  fade20, fade60    -sign of the 20-, 60-min move
  ivgap             real IV of the PE the arena would buy minus real IV of the CE it would buy (bar m-1), in vol points
  ivgap_atm         the same at the one at-the-money strike (put minus call)
  skew              M.o_skew (put IV at ATM-100 minus call IV at ATM+100), sign kept as is (puts dear -> +)
  oi_flow           M.o_oi_put5 - M.o_oi_call5 (put writing minus call writing; writers' flow)
  daypos            -(position in the day's range) (fade the day's extreme)
"""
import os, sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena
N = FL.N
_B = {}


def _stride_cumsum(q, s=15):
    Q = np.zeros_like(q)
    for r in range(s):
        Q[r::s] = np.cumsum(q[r::s])
    return Q


def _ivgrid(ctx):
    """real IV per option key per minute (minute index 0..374 = bar end 60 m + 59), from the broker's closes."""
    day = ctx["day"]; D = ctx["D"]
    if not arena.has_wx(day):
        return None
    wx = arena._wx(day)
    if wx is None:
        return None
    from s44_wxfeat import minute_grid
    fw = FL._ffill0(D["fwd"])
    ends = np.minimum(np.arange(375) * 60 + 59, N - 1)
    out = {}
    keys = [k for k in wx.what.unique() if k.startswith("opt:")]
    for key in keys:
        _, K, cp = key.split(":")
        c = minute_grid(wx, key)
        with np.errstate(all="ignore"):
            iv = FL.iv_of(fw[ends], float(K), D["T"][ends], c, cp == "call")
        out[(int(K), "CE" if cp == "call" else "PE")] = iv
    return out


def base(ctx):
    day = ctx["day"]
    if day in _B:
        return _B[day]
    _B.clear()
    D, M = ctx["D"], ctx["M"]
    fw = FL._ffill0(D["fwd"]); fs = D["fs"]
    d15 = np.full(N, np.nan); d15[15:] = fw[15:] - fw[:-15]
    q = np.where(np.isfinite(d15), d15 * d15, 0.0)
    Q = _stride_cumsum(q)
    first = int(np.argmax(np.isfinite(fs)))
    dhi = pd.Series(fs).cummax().to_numpy(); dlo = pd.Series(fs).cummin().to_numpy()
    b = dict(fw=fw, fs=fs, Q=Q, dhi=dhi, dlo=dlo, first=first, ivg=_ivgrid(ctx))
    if M is not None:
        b["Mi"] = M["i"].to_numpy()
        for c in ("o_iv", "o_skew", "o_oi_put5", "o_oi_call5", "o_iv5", "o_iv15", "o_iv_rich", "hw_lead5", "sis_lead5", "f_vwap_d"):
            b["M_" + c] = M[c].to_numpy(dtype=float) if c in M else np.full(len(M), np.nan)
    _B[day] = b
    return b


def _var(b, i, W):
    a = i - W
    if a < b["first"] + 15:
        return np.nan
    return (b["Q"][i] - b["Q"][a]) / (W / 60.0)          # points^2 per minute


def feats(ctx, i):
    """the feature dict at decision second i (rows <= i only)."""
    D, X, meta = ctx["D"], ctx["X"], ctx["meta"]
    b = base(ctx)
    i = int(i)
    F = b["fw"][i]
    em = meta.get("em") or np.nan
    r = dict(i=i, minute=i // 60, dte=int(D["dte"]), dte0=bool(D["dte0"]))
    v5, v15, v60 = _var(b, i, 300), _var(b, i, 900), _var(b, i, 3600)
    r.update(v5=v5, v15=v15, v60=v60, x5_60=v5 / v60 if v60 > 0 else np.nan, x15_60=v15 / v60 if v60 > 0 else np.nan)
    r["xr15"] = X["rng900"][i] / X["rng3600"][i] if X["rng3600"][i] > 0 else np.nan
    sig = float(D["iv"])
    if "Mi" in b:
        j = np.searchsorted(b["Mi"], i, side="right") - 1
        if j >= 0:
            ov = b["M_o_iv"][j] / 100.0
            if np.isfinite(ov) and ov > 0.03:
                sig = ov
            r.update(skew=b["M_o_skew"][j], oi_flow=b["M_o_oi_put5"][j] - b["M_o_oi_call5"][j], iv5=b["M_o_iv5"][j],
                     iv15=b["M_o_iv15"][j], iv_rich=b["M_o_iv_rich"][j], hw_lead5=b["M_hw_lead5"][j], sis_lead5=b["M_sis_lead5"][j],
                     vwap_d=b["M_f_vwap_d"][j])
    r["sig"] = sig
    dt = 0.65 if D["dte0"] else 0.52
    T = D["T"][i]
    gts = []; thps = []; Ks = {}
    for side in ("CE", "PE"):
        K = arena.pick_strike(D, i, side, dt)
        Ks[side] = K
        if K is None or not np.isfinite(F):
            continue
        dl, gm, th = FL.greeks(F, K, T, sig, side == "CE")
        P = float(FL.b76(F, K, T, sig, side == "CE"))
        if P > 0 and th < 0:
            if np.isfinite(v15):
                gts.append(0.5 * float(gm) * v15 / abs(float(th)))
            thps.append(abs(float(th)) / P)
    r["gt15"] = float(np.mean(gts)) if gts else np.nan
    r["gt5"] = r["gt15"] * v5 / v15 if (gts and v15 > 0) else np.nan
    r["thp"] = float(np.mean(thps)) if thps else np.nan
    m20, m60 = X["mom1200"][i], X["mom3600"][i]
    r.update(mom20=m20, mom60=m60, stretch20=abs(m20) / em if em == em else np.nan, stretch60=abs(m60) / em if em == em else np.nan,
             fade20=-np.sign(m20) if m20 == m20 else 0.0, fade60=-np.sign(m60) if m60 == m60 else 0.0, er20=X["er1200"][i])
    rng = b["dhi"][i] - b["dlo"][i]
    r["daypos"] = -((b["fs"][i] - b["dlo"][i]) / rng - 0.5) if rng > 0 else 0.0
    r["dayrng"] = rng / em if em == em else np.nan
    # real IV gap, bar m-1 (ended at 60 (m-1) + 59 < i)
    r["ivgap"] = np.nan; r["ivgap_atm"] = np.nan
    g = b["ivg"]
    if g is not None:
        mb = (i - 59) // 60 - 1
        if 0 <= mb < 375:
            kc, kp = Ks.get("CE"), Ks.get("PE")
            if kc is not None and kp is not None and (int(kc), "CE") in g and (int(kp), "PE") in g:
                a, c = g[(int(kp), "PE")][mb], g[(int(kc), "CE")][mb]
                r["ivgap"] = 100 * (a - c)
            ka = int(round(F / 50.0) * 50) if np.isfinite(F) else None
            if ka is not None and (ka, "CE") in g and (ka, "PE") in g:
                r["ivgap_atm"] = 100 * (g[(ka, "PE")][mb] - g[(ka, "CE")][mb])
    return r


def table(ctx, rows):
    return pd.DataFrame([feats(ctx, i) for i in rows])


def derive(Ft):
    """columns derived from the per-minute table of ONE day (rows in time order; every value uses rows <= its own):
    gtb / gtb5 = the gamma rent in business time (implied variance per TRADING minute: the calendar-minute theta
    times calendar minutes left over trading minutes left, Tc_min ~ 0.5 / thp for a near-ATM strike);
    *_rel = the side gaps minus their expanding within-day median (rows <= i)."""
    Ft = Ft.copy()
    Tb_min = (375 - Ft.minute - 1) + 375 * Ft.dte
    ratio = Tb_min * 2.0 * Ft.thp
    Ft["gtb"] = Ft.gt15 * ratio
    Ft["gtb5"] = Ft.gt5 * ratio
    for c in ("ivgap", "ivgap_atm", "skew"):
        if c in Ft:
            Ft[c + "_rel"] = Ft[c] - Ft[c].expanding(5).median()
    return Ft
