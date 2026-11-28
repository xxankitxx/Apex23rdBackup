"""regime by the Lo-MacKinlay variance ratio of the PRIOR K sessions' 1-minute closes (lab1s.meta, known before the
open): VR(q) = Var(q-min return) / (q * Var(1-min return)); > 1 trending, < 1 mean-reverting."""
import sys
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import numpy as np
import lab1s
_C = {}


def _day_stats(d, q):
    k = (d, q)
    if k not in _C:
        c = np.asarray(lab1s.meta()[d]["c"], float)
        c = c[np.isfinite(c) & (c > 0)]
        lc = np.log(c)
        r1 = np.diff(lc); rq = lc[q:] - lc[:-q]
        _C[k] = (np.sum(r1 * r1), len(r1), np.sum(rq * rq), len(rq))
    return _C[k]


def vr_prior(day, K=10, q=15):
    days = sorted(lab1s.meta())
    j = days.index(day)
    prev = days[max(0, j - K):j]
    if len(prev) < K:
        return np.nan
    s1 = n1 = sq = nq = 0.0
    for d in prev:
        a, b, c_, e = _day_stats(d, q)
        s1 += a; n1 += b; sq += c_; nq += e
    return (sq / nq) / (q * s1 / n1)
