"""trend-follow regime from the PRIOR K sessions' 1-minute closes (lab1s.meta, known before the open): the forward
points a plain 20-minute breakout earned when held H minutes, one position at a time. > 0: trends have been paying."""
import sys
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import numpy as np
import lab1s
_P = {}


def day_proxy(d, W=20, v=40.0, H=60):
    k = (d, W, v, H)
    if k not in _P:
        c = np.asarray(lab1s.meta()[d]["c"], float)
        n = len(c); tot = 0.0; t = W; last = min(n - 1, 365)
        while t < last:
            seg = c[t - W:t]
            if np.isfinite(c[t]) and np.isfinite(seg).all():
                up = c[t] > seg.max() and c[t] - c[t - W] >= v
                dn = c[t] < seg.min() and c[t - W] - c[t] >= v
                if up or dn:
                    j = min(t + H, last)
                    tot += (c[j] - c[t]) * (1 if up else -1)
                    t = j + 1
                    continue
            t += 1
        _P[k] = tot
    return _P[k]


def regime(day, K=10, **kw):
    days = sorted(lab1s.meta())
    j = days.index(day)
    prev = days[max(0, j - K):j]
    if len(prev) < K:
        return np.nan
    return float(sum(day_proxy(d, **kw) for d in prev))
