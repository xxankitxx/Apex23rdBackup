"""A3: intraday regime panel on the 1-minute four-year set (price only). For each session and decision minute t
(every 5 min, 30..330): causal regime features from minutes <= t and the next 30 / 60-min move. Saved for pre + found
only (other splits are not written)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import lab1s

def sp(d):
    if d < "2024-11-14": return "pre"
    if "2026-05-07" <= d <= "2026-10-16": return "found"
    return None

def vr_win(r, q):
    """variance ratio of the 1-min returns r (array) at aggregation q (overlapping sums)"""
    if len(r) < 4 * q:
        return np.nan
    v1 = np.var(r)
    cs = np.r_[0, np.cumsum(r)]
    rq = cs[q:] - cs[:-q]
    return np.var(rq) / (q * v1) if v1 > 0 else np.nan

def hurst(r):
    """slope of log std of q-aggregated returns on log q, q = 1,2,4,8 (aggregated-variance Hurst)"""
    cs = np.r_[0, np.cumsum(r)]
    qs = [1, 2, 4, 8]
    if len(r) < 40:
        return np.nan
    s = []
    for q in qs:
        rq = cs[q:] - cs[:-q]
        s.append(np.std(rq))
    s = np.array(s)
    if (s <= 0).any():
        return np.nan
    return np.polyfit(np.log(qs), np.log(s), 1)[0]

M = lab1s.meta()
rows = []
for d in sorted(M):
    s = sp(d)
    if s is None:
        continue
    m = M[d]; c = np.asarray(m["c"], float); em = m.get("em")
    if not em or not np.isfinite(em) or not np.isfinite(c).all():
        continue
    r = np.diff(c)                      # r[k] = c[k+1]-c[k], known at minute k+1
    for t in range(30, 331, 5):
        rt = r[:t]                      # returns up to minute t
        rw = r[max(0, t - 90):t]
        path60 = np.abs(r[t - 30:t]).sum()
        f30 = (c[min(t + 30, 374)] - c[t]) / em
        f60 = (c[min(t + 60, 374)] - c[t]) / em
        mx = c[t:min(t + 61, 375)]
        rows.append(dict(day=d, sp=s, dte0=bool(m["dte0"]), t=t,
                         vr_sf=vr_win(rt, 5), vr_90=vr_win(rw, 5), h_sf=hurst(rt), h_90=hurst(rw),
                         er_sf=abs(c[t] - c[0]) / max(np.abs(rt).sum(), 1e-9), er30=abs(c[t] - c[t - 30]) / max(path60, 1e-9),
                         ac_sf=np.corrcoef(rt[:-1], rt[1:])[0, 1] if np.std(rt) > 0 else np.nan,
                         rv_sf=np.std(rt) * np.sqrt(375) / em,
                         p10=(c[t] - c[t - 10]) / em, p20=(c[t] - c[t - 20]) / em, p60=(c[t] - c[max(t - 60, 0)]) / em,
                         pd_=(c[t] - c[0]) / em, f30=f30, f60=f60,
                         up60=(mx.max() - c[t]) / em, dn60=(c[t] - mx.min()) / em))
P = pd.DataFrame(rows)
P.to_parquet("panel.parquet")
print(P.shape)
