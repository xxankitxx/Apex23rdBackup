"""r2_timing_vs_side finalist F1 - WHEN and WHICH SIDE as two separate, independent rules.

WHEN (timing, screened on the side-averaged real-IV result of a CE and a PE bought at every minute, FOUND only):
  the 20-minute trend efficiency er20 = |20-min move| / path length of 15-s moves (lab1s X["er1200"]) >= 0.25.
  At such moments a call and a put averaged over both sides lose 0.2 % a trade on found instead of 1.3 % at random
  minutes (the exit ladder cuts the losing side at -15 % and lets the winning side run on the 40-point trail).
WHICH SIDE (independent of the timing, chosen on found against a coin at the same timing):
  the cheaper side in REAL implied volatility - the at-the-money strike's put IV minus call IV, from the broker's
  real 1-minute closes of the bar that ended a minute BEFORE the decision minute, minus its expanding within-day
  median (rows <= i): positive (the call is relatively cheap) -> buy the CE; negative -> buy the PE.
A signal every minute the state holds (the harness keeps one position at a time and the 60-s cooldown, so it
re-enters after each exit). Both day types, the champion's default ladders. One threshold (0.25), no other tuning.
Sessions without the broker's minute bars return [] (no side input)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import numpy as np, pandas as pd
from apex import fastlab as FL
import tvs_feat

THR = 0.25


def ivgap_atm(ctx, rows):
    """put IV minus call IV (vol points) at the strike nearest the forward, bar m-1, exactly as tvs_feat.feats."""
    g = tvs_feat._ivgrid(ctx)
    if g is None:
        return None
    fw = FL._ffill0(ctx["D"]["fwd"])
    out = np.full(len(rows), np.nan)
    for n, i in enumerate(rows):
        F = fw[i]; mb = (i - 59) // 60 - 1
        if not np.isfinite(F) or not (0 <= mb < 375):
            continue
        ka = int(round(F / 50.0) * 50)
        if (ka, "CE") in g and (ka, "PE") in g:
            out[n] = 100 * (g[(ka, "PE")][mb] - g[(ka, "CE")][mb])
    return out


def signals(ctx):
    rows = np.arange(5, 345) * 60 + 59
    gap = ivgap_atm(ctx, rows)
    if gap is None:
        return []
    rel = gap - pd.Series(gap).expanding(5).median().to_numpy()
    er = ctx["X"]["er1200"][rows]
    with np.errstate(invalid="ignore"):
        on = (er >= THR) & np.isfinite(rel) & (rel != 0)
    return [(int(rows[k]), "CE" if rel[k] > 0 else "PE", "tvs_ivatm") for k in np.flatnonzero(on)]
