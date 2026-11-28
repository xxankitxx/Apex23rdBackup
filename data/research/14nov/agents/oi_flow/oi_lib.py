"""oi_flow: option-writer flow features from the captured 1-minute option chain (13 strikes, +-300 around the
prior ATM), every value read from bars that have CLOSED by the decision second 60*m+59 (m = minute of the session).

Features (one row per minute 5..344, aligned to ctx["M"] rows; flows are fractions of the chain's total OI so days
compare):
  nfL      writers' net bullish flow near the money (+-150 pts): (put OI change - call OI change) over L minutes / total OI
  caL      call OI change at strikes ABOVE the price over L minutes / total OI (resistance being written)
  pbL      put OI change at strikes BELOW the price over L minutes / total OI (support being written)
  cuL/puL  call OI change BELOW the price / put OI change ABOVE the price (in-the-money unwinding)
  pcr, dpcrL   put-call OI ratio over the chain and its change over L minutes
  kc, kp   OI-weighted centroid strike of calls and puts; pos = (F - kp) / (kc - kp) - 0.5;  dkcL, dkpL their drift
  cw, pw   call wall strike (max call OI above F) and put wall strike (max put OI below F); cwd, pwd = distance in
           points; cws/pws = wall OI / median strike OI;  dcwL / dpwL = OI change at that wall strike over L minutes
  mp       max-pain strike over the 13 strikes; mpd = F - mp
"""
import os, sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd

NM = 375
_C = {}


def _grid(df, what, col):
    from s44_wxfeat import minute_grid
    return minute_grid(df, what, col)


def chain(day):
    """per-minute arrays: strikes ks, CO/PO (n_min x n_k) OI, CC/PC closes. ffilled, causal."""
    if day in _C:
        return _C[day]
    while len(_C) >= 3:
        _C.pop(next(iter(_C)))
    import arena
    wx = arena._wx(day)
    if wx is None:
        _C[day] = None
        return None
    ks = sorted({int(x.split(":")[1]) for x in wx.what.unique() if x.startswith("opt:")})
    if len(ks) < 5:
        _C[day] = None
        return None
    o = wx[wx.what.str.startswith("opt:")]
    t = pd.to_datetime(o.datetime)
    m = ((t.dt.hour * 60 + t.dt.minute) - 555).to_numpy()
    ok = (m >= 0) & (m < NM)
    o = o[ok].assign(m=m[ok])
    def piv(kind, col):
        g = o[o.what.str.endswith(kind)]
        k = g.what.str.split(":").str[1].astype(int)
        A = np.full((NM, len(ks)), np.nan)
        idx = {kk: n for n, kk in enumerate(ks)}
        A[g.m.to_numpy(), k.map(idx).to_numpy()] = g[col].to_numpy(float)
        return pd.DataFrame(A).ffill().to_numpy()       # minute_grid's convention: carry the last closed bar
    CO = piv(":call", "open_interest"); PO = piv(":put", "open_interest")
    CC = piv(":call", "close"); PC = piv(":put", "close")
    out = dict(ks=np.array(ks, float), CO=CO, PO=PO, CC=CC, PC=PC)
    _C[day] = out
    return out


def _lagm(A, L):
    o = np.full(A.shape, np.nan)
    o[L:] = A[L:] - A[:-L]
    return o


def feats(ctx):
    """DataFrame with one row per minute 5..344 (column i = decision second), or None without a chain."""
    day = ctx["day"]
    ch = chain(day)
    if ch is None:
        return None
    D = ctx["D"]
    from apex import fastlab as FL
    fw = FL._ffill0(D["fwd"])
    mins = np.arange(5, 345)
    rows = mins * 60 + 59
    F = fw[rows]
    ks = ch["ks"]; CO = np.nan_to_num(ch["CO"]); PO = np.nan_to_num(ch["PO"])
    TOT = CO.sum(1) + PO.sum(1)
    TOT = np.where(TOT > 0, TOT, np.nan)
    X = pd.DataFrame({"minute": mins, "i": rows, "F": F})
    Fm = F[:, None]
    near = np.abs(ks[None, :] - Fm) <= 150
    above = ks[None, :] > Fm
    below = ks[None, :] < Fm
    tot = TOT[mins]
    for L in (5, 15, 30, 60):
        dC = _lagm(CO, L)[mins]; dP = _lagm(PO, L)[mins]
        dC = np.where(np.isfinite(dC), dC, 0.0); dP = np.where(np.isfinite(dP), dP, 0.0)
        ok = mins >= L
        def f_(x):
            return np.where(ok, x / tot, np.nan)
        X[f"nf{L}"] = f_((dP * near).sum(1) - (dC * near).sum(1))
        X[f"ca{L}"] = f_((dC * above).sum(1))
        X[f"pb{L}"] = f_((dP * below).sum(1))
        X[f"cu{L}"] = f_((dC * below).sum(1))
        X[f"pu{L}"] = f_((dP * above).sum(1))
        X[f"tf{L}"] = f_(dC.sum(1) + dP.sum(1))            # total OI flow (writing vs unwinding overall)
    sc = CO.sum(1); sp = PO.sum(1)
    pcr = np.where(sc > 0, sp / np.where(sc > 0, sc, 1), np.nan)
    X["pcr"] = pcr[mins]
    for L in (15, 30, 60):
        X[f"dpcr{L}"] = (pcr - np.r_[np.full(L, np.nan), pcr[:-L]])[mins]
    X["dpcr_d"] = pcr[mins] - pcr[5]
    kc = (CO * ks).sum(1) / np.where(sc > 0, sc, np.nan); kp = (PO * ks).sum(1) / np.where(sp > 0, sp, np.nan)
    X["kc"] = kc[mins]; X["kp"] = kp[mins]
    X["pos"] = (F - kp[mins]) / np.where(kc[mins] - kp[mins] != 0, kc[mins] - kp[mins], np.nan) - 0.5
    for L in (15, 30):
        X[f"dkc{L}"] = (kc - np.r_[np.full(L, np.nan), kc[:-L]])[mins]
        X[f"dkp{L}"] = (kp - np.r_[np.full(L, np.nan), kp[:-L]])[mins]
    # walls
    COm = CO[mins]; POm = PO[mins]
    ca = np.where(above, COm, -1.0); pb = np.where(below, POm, -1.0)
    jc = ca.argmax(1); jp = pb.argmax(1)
    hasc = ca.max(1) > 0; hasp = pb.max(1) > 0
    med = np.median(np.concatenate([COm, POm], 1), 1)
    X["cw"] = np.where(hasc, ks[jc], np.nan); X["pw"] = np.where(hasp, ks[jp], np.nan)
    X["cwd"] = X.cw - F; X["pwd"] = F - X.pw
    X["cws"] = np.where(hasc, COm[np.arange(len(mins)), jc] / np.where(med > 0, med, np.nan), np.nan)
    X["pws"] = np.where(hasp, POm[np.arange(len(mins)), jp] / np.where(med > 0, med, np.nan), np.nan)
    for L in (5, 15):
        dC = _lagm(CO, L)[mins]; dP = _lagm(PO, L)[mins]
        X[f"dcw{L}"] = np.where(hasc & (mins >= L), dC[np.arange(len(mins)), jc] / tot, np.nan)
        X[f"dpw{L}"] = np.where(hasp & (mins >= L), dP[np.arange(len(mins)), jp] / tot, np.nan)
    # max pain over the listed strikes: the settlement that pays option holders least
    pay = np.zeros((len(mins), len(ks)))
    for n, s in enumerate(ks):
        pay[:, n] = (COm * np.maximum(s - ks[None, :], 0)).sum(1) + (POm * np.maximum(ks[None, :] - s, 0)).sum(1)
    X["mp"] = ks[pay.argmin(1)]
    X["mpd"] = F - X.mp
    return X
