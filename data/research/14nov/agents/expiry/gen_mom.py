"""expiry agent - EXPIRY-DAY GAMMA MOMENTUM (factory).

Idea: on expiry day the option writers are short gamma near the money and must chase the index, so a real move
tends to run further (the four-year 1-minute set, 102 expiry days before the holdout year, shows a small but
consistent continuation after 10-30 minute moves on expiry days and none on normal days; pinning toward the round
strike lost in every cell tried). Buy the move, not the stretch:

  at each minute's decision second i = 60m + 59 (rows <= i only):
    z_L = (fs[i] - fs[i - 60 L]) / em            the L-minute move in one-sigma day moves (meta em)
    rv  = sqrt(sum of squared 1-s changes of fs over the last 900 s) / em15[i]     realised / implied (model IV)
    signal CE when z_L >= thr (and rv >= rvmin), PE when z_L <= -thr; only the FIRST minute of each stretch
    (an edge), at least L minutes between two signals of one side.
  scales: several (L, thr) pairs may be given; a signal from any of them counts (more trades).
  exits: the ladder override for every trade (default: wider than the champion's expiry ladder - stop 30 %,
  trail 40 forward points, 30 minutes, the expiry profit floor and premium trail kept).
Expiry days only; returns [] on normal days."""
import numpy as np
from apex import fastlab as FL

W_EXIT = {"sl": 0.30, "trail": 40.0, "hold": 1800}


def _edges_min(c, gap):
    out = np.zeros(len(c), bool); last = -10 ** 6; prev = False
    for k in range(len(c)):
        if c[k] and not prev and k - last >= gap:
            out[k] = True; last = k
        prev = c[k]
    return out


def make(scales=((10, 0.3),), rvmin=1.0, m0=1, m1=324, exits=None, tag="xmom"):
    ex = dict(W_EXIT if exits is None else exits)

    def signals(ctx):
        D, X, me = ctx["D"], ctx["X"], ctx["meta"]
        if not D["dte0"] or not me.get("em"):
            return []
        em = float(me["em"])
        fs = D["fs"]
        mins = np.arange(m0, m1 + 1)
        rows = mins * 60 + 59
        r1 = np.diff(fs, prepend=np.nan); r1 = np.where(np.isfinite(r1), r1, 0.0)
        rv = (np.sqrt(FL.roll_sum(r1 * r1, 900)) / X["em15"])[rows]
        gate = np.ones(len(rows), bool) if rvmin is None else (np.nan_to_num(rv) >= rvmin)
        up_any = np.zeros(len(rows), bool); dn_any = np.zeros(len(rows), bool)
        for L, thr in scales:
            z = X[f"mom{60 * L}"][rows] / em
            up = gate & (np.nan_to_num(z) >= thr); dn = gate & (np.nan_to_num(z) <= -thr)
            up_any |= _edges_min(up, L); dn_any |= _edges_min(dn, L)
        out = []
        for k in np.flatnonzero(up_any | dn_any):
            out.append((int(rows[k]), "CE" if up_any[k] else "PE", tag, ex))
        return out
    return signals


signals = make()
