"""6 Dec (owner's third document: "Anatomy of an explosive rally or breakdown" and "five independent scores").

The four phases and the five scores, built from the SAME readings the indicator panel shows (apex/engine/indicators.py),
with the ingredients the document names for each:

  Phase 1 compression     Bollinger width, ATR percentile, TTM squeeze, choppiness          (2 of the 4 read quiet)
  Phase 2 pressure        CVD, order-flow imbalance, absorption, heavyweights               (2 or more net one way)
  Phase 3 breakthrough    break of structure or of the Donchian channel in the last 3 bars,
                          with relative volume over 1.5 or premium acceleration the same way
  Phase 4 expansion       ADX with direction, momentum persistence, option-chain breadth    (2 or more one way, ADX on,
                          price still outside the Donchian middle on that side)
  The later phase wins when two hold at once. None of them holding = "no phase".

  Scores, each from -100 (bearish) to +100 (bullish), the document's weights:
  pressure 25 %      order-flow imbalance, CVD, absorption, premium velocity, option order books
  breakthrough 25 %  repeated attacks on the 30-bar high or low (bars that came within a quarter ATR without closing
                     through) and compression; the sign is the side attacked more
  alignment 20 %     Nifty, Bank Nifty, Fin Nifty and the heavyweight basket over five minutes
  expansion 20 %     thin volume ahead (low-volume node), ATR short over long, gamma, premium acceleration; signed by the move
  continuation 10 %  persistence of the last five bars, relative volume, the order book not leaning against

The document says of its own weights: "illustrative and need historical calibration". They are used as written; what
the phases and the scores were worth on the recorded sessions is counted by research/indicators/study.py and printed
beside them. They are a description, not a rule: no book reads them.
"""
import numpy as np
import pandas as pd

from . import indicators as I
from .indicators import ema, hh, ll

PHASES = ("no phase", "compression", "pressure building", "breakthrough", "expansion")
SCORES = (("pressure", "Pressure buildup", 0.25), ("breakthrough", "Breakthrough", 0.25), ("alignment", "Directional alignment", 0.20),
          ("expansion", "Expansion potential", 0.20), ("continuation", "Continuation", 0.10))


def _mean(parts):
    """row-wise mean of the finite parts; NaN where none is."""
    M = np.array([np.asarray(p, float) for p in parts])
    ok = np.isfinite(M)
    n = ok.sum(axis=0)
    with np.errstate(all="ignore"):
        return np.where(n > 0, np.where(ok, M, 0.0).sum(axis=0) / np.maximum(n, 1), np.nan)


def _sgn(x, dead):
    x = np.asarray(x, float)
    return np.where(np.isfinite(x), np.where(x > dead, 1.0, np.where(x < -dead, -1.0, 0.0)), np.nan)


def compute(T, R):
    """{phase, pdir, comp, score id ..., composite}: arrays over the table."""
    st = lambda i: np.asarray(R[i][0], float)
    z0 = lambda i: np.nan_to_num(st(i))
    val = lambda i: np.asarray(R[i][1], float)
    a = T.atr(14).to_numpy(float)
    c, h, l = T.c.to_numpy(float), T.h.to_numpy(float), T.l.to_numpy(float)
    # ---- phase 1: compression
    mid, s = I._bb(T)
    a20 = T.atr(20)
    sq = ((mid + 2 * s < ema(T.c, 20) + 1.5 * a20) & (mid - 2 * s > ema(T.c, 20) - 1.5 * a20)).to_numpy(bool)
    with np.errstate(invalid="ignore"):
        comp = (val("bbw") < 0.2).astype(float) + (val("atr_pct") < 0.25) + sq + (val("chop") > 61.8)
    # ---- phase 2: pressure
    hw5 = _sgn(T.hw.diff(5).to_numpy(float), 2.0)
    press = z0("cvd") + z0("ofi") + z0("absorption") + np.nan_to_num(hw5)
    # ---- phase 3: breakthrough
    don, frac = pd.Series(z0("donchian")), pd.Series(z0("fractal"))
    fresh = np.where((don != 0) & (don != don.shift(1)), don, np.where((frac != 0) & (frac != frac.shift(1)), frac, 0.0))
    brk = I.hold(fresh, 3)
    with np.errstate(invalid="ignore"):
        rv = pd.Series((val("rvol") > 1.5).astype(float)).rolling(3, min_periods=1).max().to_numpy() > 0
    pacc = z0("premacc")
    is_brk = (brk != 0) & (rv | (pacc == brk))
    # ---- phase 4: expansion
    d1 = np.sign(pd.Series(c).diff().fillna(0.0))
    run = d1.rolling(5, min_periods=5).sum().to_numpy(float)
    pers = np.where(run >= 3, 1.0, np.where(run <= -3, -1.0, 0.0))
    adx = z0("adx")
    expd = adx + pers + z0("breadth")
    is_exp = (np.abs(expd) >= 2) & (adx != 0) & (np.sign(expd) == adx) & (z0("donchian") == adx)
    phase = np.where(is_exp, 4, np.where(is_brk, 3, np.where(np.abs(press) >= 2, 2, np.where(comp >= 2, 1, 0)))).astype(float)
    pdir = np.where(phase == 4, adx, np.where(phase == 3, brk, np.where(phase == 2, np.sign(press), 0.0)))
    ready = np.isfinite(a) & np.isfinite(val("bbw"))
    phase, pdir = np.where(ready, phase, np.nan), np.where(ready, pdir, np.nan)
    # ---- the five scores
    out = dict(phase=phase, pdir=pdir, comp=comp)
    out["pressure"] = 100.0 * _mean([st("ofi"), st("cvd"), st("absorption"), st("premvel"), st("optbook")])
    hi30, lo30 = hh(T.h, 30).shift(1).to_numpy(float), ll(T.l, 30).shift(1).to_numpy(float)
    with np.errstate(invalid="ignore"):
        at_up = ((h >= hi30 - 0.25 * a) & (c <= hi30)).astype(float)
        at_dn = ((l <= lo30 + 0.25 * a) & (c >= lo30)).astype(float)
    tu = np.minimum(pd.Series(at_up).rolling(30, min_periods=1).sum().to_numpy(), 4.0) / 4.0
    td = np.minimum(pd.Series(at_dn).rolling(30, min_periods=1).sum().to_numpy(), 4.0) / 4.0
    out["breakthrough"] = np.where(np.isfinite(hi30) & ready, 100.0 * np.sign(tu - td) * (0.5 * np.maximum(tu, td) + 0.5 * comp / 4.0), np.nan)
    fin = T.fin if hasattr(T, "fin") else pd.Series(np.full(T.n, np.nan))
    out["alignment"] = 100.0 * _mean([_sgn(T.c.diff(5).to_numpy(float), 0.25 * a), _sgn((T.c * np.log(T.bnf).diff(5)).to_numpy(float), 0.25 * a),
                                      _sgn((T.c * np.log(fin).diff(5)).to_numpy(float), 0.25 * a), hw5])
    dirn = np.asarray(T.dirn(5), float)
    with np.errstate(all="ignore"):
        liq = np.clip(1.0 - val("nodes"), 0.0, 1.0)
        atrx = np.clip((val("atr_exp") - 0.8) / 0.7, 0.0, 1.0)
        gam = np.where(np.isfinite(val("gex")), (val("gex") < 0).astype(float), np.nan)
        pa = np.clip(np.abs(val("premacc")) / np.where(a > 0, a, np.nan), 0.0, 1.0)
        vol = np.clip(val("rvol") - 0.5, 0.0, 1.0)
    out["expansion"] = np.where(ready, 100.0 * dirn * _mean([liq, atrx, gam, pa]), np.nan)
    out["continuation"] = np.where(ready, 100.0 * _mean([run / 5.0, dirn * vol, st("obi")]), np.nan)
    comp_s = np.zeros(T.n)
    wsum = np.zeros(T.n)
    for sid, _, w in SCORES:
        x = out[sid]
        ok = np.isfinite(x)
        comp_s += np.where(ok, w * x, 0.0)
        wsum += np.where(ok, w, 0.0)
    out["composite"] = np.where(wsum > 0.5, comp_s / np.maximum(wsum, 1e-9), np.nan)
    return out
