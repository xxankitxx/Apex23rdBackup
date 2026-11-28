"""s19: how many of the 2,051 scanned conditions meet the TRADE-LEVEL part of the bar on c20_9y (>= 8 trades on >= 4
days, blocked mean < 0, winners <= 1/3, single shuffle p <= 0.05), and how many do so when the returns are shuffled
inside each day? If shuffled data gives about as many, 'clearing the bar' is what a search this size does by itself."""
import numpy as np
import pandas as pd
from common import book, conditions, perm_returns

c = book("c20_9y")
r = c.ret_pct.to_numpy()
pe = (c.rr == "PE").to_numpy()
exp = (c.dte_in == 0).to_numpy()
M, L = [], []
for label, it, op, th, mask in conditions(c):
    M.append(mask); L.append("all | " + label)
    M.append(mask & pe); L.append("PE | " + label)
    M.append(mask & ~pe); L.append("CE | " + label)
for nm, sub in (("expiry", exp), ("other days", ~exp)):
    cs = c[sub].reset_index(drop=True)
    idx = np.where(sub)[0]
    for label, it, op, th, mask in conditions(cs):
        full = np.zeros(len(c), bool)
        full[idx] = mask
        M.append(full); L.append(f"{nm} | {label}")
M = np.array(M, dtype=float)
L = np.array(L)
n = M.sum(axis=1)
days = np.array([c.day[m.astype(bool)].nunique() for m in M])
size = (n >= 8) & (days >= 4)
M, L, n = M[size], L[size], n[size]
P = perm_returns(c, 2000, 3)
sums = P @ M.T                                   # perm x cond
wins = (P > 0).astype(float) @ M.T
from scipy.stats import rankdata
N = len(P)
p_perm = rankdata(sums, method="max", axis=0) / N          # each shuffle's own p: share of shuffles with a sum <= its sum
obs_s, obs_w = M @ r, M @ (r > 0).astype(float)
p_obs = (sums <= obs_s + 1e-12).mean(axis=0)
ok_obs = (obs_s < 0) & (obs_w <= n / 3 + 1e-9) & (p_obs <= 0.05)
ok_perm = (sums < 0) & (wins <= n / 3 + 1e-9) & (p_perm <= 0.05)
cnt = ok_perm.sum(axis=1)
print("conditions of the right size:", len(M))
print("meeting the trade-level bar in the real data:", int(ok_obs.sum()))
print("in shuffled data: mean", round(float(cnt.mean()), 1), " median", int(np.median(cnt)), " 5th-95th percentile", int(np.quantile(cnt, 0.05)), "-", int(np.quantile(cnt, 0.95)),
      " share of shuffles with at least as many as the real data:", round(float((cnt >= ok_obs.sum()).mean()), 3))
print("\nthe real ones:")
order = np.argsort(obs_s / np.sqrt(n))
for j in order:
    if ok_obs[j]:
        print(f"   {L[j]:48s} n {int(n[j]):2d}  winners {int(obs_w[j]):2d}  sum {obs_s[j]:+7.1f}  single p {(sums[:, j] <= obs_s[j] + 1e-12).mean():.4f}")
