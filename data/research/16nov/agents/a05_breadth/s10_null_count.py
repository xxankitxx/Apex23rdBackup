"""s10: how many conditions would clear the OWN-TRADE part of the bar by luck alone?
The returns of c20_9y are shuffled inside each day (the photograph stays where it is), and the whole scan is repeated
on each shuffle: n >= 8, days >= 4, blocked mean < 0, blocked winners <= 34 %, shuffle p <= 0.05.
The null distribution of a mask's blocked sum does not depend on which shuffle is "observed", so one set of 4,000
shuffles serves as both the null and the repeated scans."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import book
import conds as C
import numpy as np

c = book("c20_9y")
ret, day = c.ret_pct.to_numpy(float), c.day.to_numpy()
idx = [np.where(day == d)[0] for d in np.unique(day)]
rng = np.random.default_rng(3)
NP = 4000
R = np.empty((NP, len(ret)))
for k in range(NP):
    r = ret.copy()
    for ix in idx:
        r[ix] = ret[rng.permutation(ix)]
    R[k] = r
W = (R > 0).astype(float)

for sname, cs in (("quantile (s03)", C.quantile_conds(c)), ("natural singles + pairs (s06)", C.natural_conds(C.NATURAL)),
                  ("natural, second round", [(a,) for a in C.NATURAL2])):
    M, names = [], []
    for cond in cs:
        m = C.mask(c, cond)
        if m.sum() < 5:
            continue
        M.append(m)
        names.append(C.name(cond))
    M = np.array(M, bool)
    n = M.sum(1)
    ndays = np.array([len(set(day[m])) for m in M])
    size_ok = (n >= 8) & (ndays >= 4)
    T = M.astype(float) @ R.T                       # conditions x shuffles: blocked sum
    Wn = M.astype(float) @ W.T                      # blocked winners
    q05 = np.quantile(T, 0.05, axis=1)
    obs_T = M.astype(float) @ ret
    obs_W = M.astype(float) @ (ret > 0)
    obs_ok = size_ok & (obs_T < 0) & (obs_W / n <= 0.34) & (obs_T <= q05)
    null_ok = size_ok[:, None] & (T < 0) & (Wn / n[:, None] <= 0.34) & (T <= q05[:, None])
    cnt = null_ok.sum(0)
    print(f"\n[{sname}] {len(M)} conditions, {int(size_ok.sum())} block at least 8 trades on at least 4 days")
    print(f"  clear the own-trade bar on the real data: {int(obs_ok.sum())}: {[names[i] for i in np.where(obs_ok)[0]]}")
    print(f"  on shuffled returns: mean {cnt.mean():.2f} a scan; share of shuffled scans with at least one: {(cnt >= 1).mean():.3f}; "
          f"with at least as many as the real scan: {(cnt >= obs_ok.sum()).mean():.3f}")
    print("  distribution of the count over shuffled scans:", {int(k): round(float((cnt == k).mean()), 3) for k in range(0, 8)})
    # the single strongest condition by its own p, against the strongest of each shuffled scan (min-p family-wise)
    rank = (T <= obs_T[:, None]).mean(1)            # the observed shuffle p of each condition
    # p of each condition inside each shuffle = its rank in its own null row
    order = np.argsort(T, axis=1)
    ranks = np.empty_like(order)
    rows = np.arange(T.shape[0])[:, None]
    ranks[rows, order] = np.arange(1, NP + 1)[None, :]
    P = ranks / NP
    minp = P[size_ok].min(0)
    best = rank[size_ok].min()
    print(f"  lowest shuffle p among the conditions of that size: {best:.4f} ({np.array(names)[size_ok][rank[size_ok].argmin()]}); "
          f"share of shuffled scans whose lowest p is at least as low: {(minp <= best).mean():.3f}")
