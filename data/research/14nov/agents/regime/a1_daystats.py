"""Phase A1: day-level regime statistics on the four-year 1-minute set (lab1s.meta()), price only, no option pricing.
Writes daystats.parquet: one row per session with
  vr5, vr15   variance ratio of 1-minute returns (q = 5, 15 min, overlapping) over the whole session
  er          |close - open| / path length of 1-minute closes
  ac5         lag-1 autocorrelation of 5-minute returns
  b20         continuation slope: OLS of the next-30-min move on the past-20-min move (both / em), minutes 20..344
  b60         same with the past-60-min move
  fc / ff     forward-point results of a FOLLOW and a FADE of a 20-min 0.3-em stretch, 30-min hold, per day (sum, em units)
Splits used for tuning: 'pre' (before 2024-11-14) and 'found'. judged / window / holdout rows are written (they feed
the causal trailing inputs of later days) but are not looked at in this phase."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import lab1s


def vr(c, q):
    r = np.diff(c)
    if len(r) < 3 * q:
        return np.nan
    v1 = np.var(r)
    rq = c[q:] - c[:-q]
    return np.var(rq) / (q * v1) if v1 > 0 else np.nan


def slope(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 20:
        return np.nan
    x, y = x[ok], y[ok]
    return float(np.sum(x * y) / np.sum(x * x)) if np.sum(x * x) > 0 else np.nan


def stretch_pnl(c, em, W=20, z=0.3, H=30, gap=20):
    fol = 0.0; n = 0; last = -999
    for t in range(W, 345):
        if t - last < gap:
            continue
        mv = c[t] - c[t - W]
        if abs(mv) >= z * em:
            s = np.sign(mv)
            fol += s * (c[min(t + H, 374)] - c[t]) / em
            n += 1; last = t
    return fol, n


def main():
    M = lab1s.meta()
    rows = []
    for d in sorted(M):
        m = M[d]
        c = np.asarray(m["c"], float)
        em = m.get("em")
        if not em or not np.isfinite(em) or not np.isfinite(c).all():
            continue
        r1 = np.diff(c)
        path = np.abs(r1).sum()
        r5 = c[5::5] - c[:-5:5]
        ac5 = np.corrcoef(r5[:-1], r5[1:])[0, 1] if len(r5) > 10 and np.std(r5) > 0 else np.nan
        t = np.arange(375)
        f30 = np.full(375, np.nan); f30[:-30] = c[30:] - c[:-30]
        p20 = np.full(375, np.nan); p20[20:] = c[20:] - c[:-20]
        p60 = np.full(375, np.nan); p60[60:] = c[60:] - c[:-60]
        sel = (t >= 20) & (t <= 344)
        b20 = slope(p20[sel] / em, f30[sel] / em)
        sel6 = (t >= 60) & (t <= 344)
        b60 = slope(p60[sel6] / em, f30[sel6] / em)
        fol, n = stretch_pnl(c, em)
        rows.append(dict(day=d, dte=m["dte"], dte0=bool(m["dte0"]), em=float(em), rng=(np.max(m["h"]) - np.min(m["l"])) / em,
                         vr5=vr(c, 5), vr15=vr(c, 15), er=abs(c[-1] - c[0]) / path if path > 0 else np.nan, ac5=ac5,
                         b20=b20, b60=b60, fol=fol, nst=n, gap=(m["o"][0] - m["pc"]) / em if m.get("pc") else np.nan))
    S = pd.DataFrame(rows)
    S.to_parquet(r"D:\ApexOptions\data\research\14nov\agents\regime\daystats.parquet")
    print(len(S), S.day.min(), S.day.max())


if __name__ == "__main__":
    main()
