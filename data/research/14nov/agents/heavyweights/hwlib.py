"""heavyweights / hwlib: derived heavyweight-basket features from one session's M (minutes 5..344, decision second
i = 60 m + 59). EVERY column at row m uses rows <= m only (cumsums, shifts >= 0, trailing rolling windows).

  npath      the index (future minus basis) from the open, points            (M.f_from_open)
  hpath      the heavyweight basket path in Nifty points (cumsum of hw_mv1)
  bxpath     banks minus the rest of the basket, cumulative (cumsum of hw_bank_x1)
  dN{W}      index move over W minutes;  dH{W} basket move;  dv{W} = dH - dN (basket lead over the index)
  zN{W}      dN in day-sigmas (c_em);  zv{W}  dv in day-sigmas
  brd{W}     mean of the 1-minute weighted breadth over W minutes (participation, -1 .. 1)
  bx{W}      banks minus rest over W minutes, points
  cdiv       basket minus index since minute 5;  cdz = cdiv / its trailing 60-min std
"""
import numpy as np, pandas as pd


def feats(M):
    g = M.copy().reset_index(drop=True)
    em = float(g.c_em.dropna().iloc[0]) if g.c_em.notna().any() else np.nan
    n = g.f_from_open.ffill().fillna(0.0)
    h1 = g.hw_mv1.fillna(0.0); b1 = g.hw_bank_x1.fillna(0.0); r1 = g.hw_brd1.fillna(0.0)
    g["npath"] = n
    g["hpath"] = h1.cumsum()
    g["bxpath"] = b1.cumsum()
    n0 = n - n.iloc[0]
    g["cdiv"] = g.hpath - n0
    for W in (5, 10, 15, 20, 30, 60):
        g[f"dN{W}"] = n - n.shift(W)
        g[f"dH{W}"] = g.hpath - g.hpath.shift(W)
        g[f"dv{W}"] = g[f"dH{W}"] - g[f"dN{W}"]
        g[f"zN{W}"] = g[f"dN{W}"] / em
        g[f"zH{W}"] = g[f"dH{W}"] / em
        g[f"zv{W}"] = g[f"dv{W}"] / em
        g[f"brd{W}"] = r1.rolling(W, min_periods=max(2, W // 2)).mean()
        g[f"bx{W}"] = g.bxpath - g.bxpath.shift(W)
        g[f"zbx{W}"] = g[f"bx{W}"] / em
    sd = g.cdiv.diff().rolling(60, min_periods=20).std() * np.sqrt(15)
    g["cdz"] = (g.cdiv - g.cdiv.rolling(30, min_periods=10).mean()) / sd
    g["em"] = em
    return g


def edges(g, up, dn, gap, tag, ex, tmin=5, tmax=344, side_up="CE", side_dn="PE"):
    """first minute of each run of a condition (a rising edge), at most one per `gap` minutes per direction."""
    out = []; last = {1: -999, -1: -999}
    mins = g.minute.to_numpy()
    for sg, m in ((1, up), (-1, dn)):
        m = np.nan_to_num(np.asarray(m, float), nan=0.0) > 0
        prev = np.r_[False, m[:-1]]
        for j in np.flatnonzero(m & ~prev):
            mi = int(mins[j])
            if mi < tmin or mi > tmax or mi - last[sg] < gap:
                continue
            out.append((60 * mi + 59, side_up if sg > 0 else side_dn, tag, dict(ex) if ex else {}))
            last[sg] = mi
    return sorted(out, key=lambda x: x[0])


def levels(g, up, dn, tag, ex, tmin=5, tmax=344, side_up="CE", side_dn="PE"):
    """every minute where the condition holds (the harness's one-position + cooldown rule thins them)."""
    out = []
    mins = g.minute.to_numpy()
    for sg, m in ((1, up), (-1, dn)):
        m = np.nan_to_num(np.asarray(m, float), nan=0.0) > 0
        for j in np.flatnonzero(m):
            mi = int(mins[j])
            if tmin <= mi <= tmax:
                out.append((60 * mi + 59, side_up if sg > 0 else side_dn, tag, dict(ex) if ex else {}))
    return sorted(out, key=lambda x: x[0])
