"""s13: two flow readings that BOTH disagree. Every pair of the 44 natural "flow disagrees" conditions of s03 joined
by AND (946 pairs), as a veto on the live pool. Whole bar as in s09 (trade level on c20_9y: >= 8 blocked on >= 4
days, blocked sum < 0, winners <= 35 %, one-sided p <= 0.05; account level: sum up, better on more days than worse).
Chance: photographs shuffled among the trigger moments of a day, the whole search repeated (300 times).
"""
import itertools
import time

import numpy as np
import pandas as pd

import flowlib as F
from flowlib import lab
import fsim
import s03_hypotheses as S3

pd.set_option("display.width", 250)
t0 = time.time()
PL = fsim.Pool()
print(f"simulator copy against lab.account: {PL.check():.4f}")
n = PL.n
is_y = np.array([p["book"] == "c20_9y" for p in PL.P])
mom = np.zeros(n, int)
k, last = -1, None
for i, p in enumerate(PL.P):
    key = (p["day"], round(p["trig"]))
    if key != last:
        k += 1
        last = key
    mom[i] = k
n_mom = k + 1
rep = np.array([np.where(mom == j)[0][0] for j in range(n_mom)])
mom_day = PL.day_of[rep]
S = np.stack([PL.mask(blk) for _, blk, _ in S3.H])[:, rep]          # 44 x moments
pairs = list(itertools.combinations(range(len(S3.H)), 2))
Mm = np.stack([S[a] & S[b] for a, b in pairs])
names = [f"{S3.H[a][0]} AND {S3.H[b][0]}" for a, b in pairs]
ok = Mm.any(axis=1)
Mm, names = Mm[ok], [nm for nm, o in zip(names, ok) if o]
print(f"pairs with at least one flagged moment: {len(Mm)}")
y_idx = np.where(is_y)[0]
ret_y = np.array([PL.P[i]["ret"] for i in y_idx])
day_y, mom_y = PL.day_of[y_idx], mom[y_idx]
ND = len(lab.DISCOVERY)
DI = np.stack([(day_y == d).astype(float) for d in range(ND)], axis=1)
nd = DI.sum(axis=0)
mu = (DI * ret_y[:, None]).sum(axis=0) / nd
var = np.array([ret_y[day_y == d].var(ddof=1) if (day_y == d).sum() > 1 else 0.0 for d in range(ND)])
win_y = (ret_y > 0).astype(float)


def evaluate(pm):
    My = Mm[:, pm[mom_y]].astype(float)
    blk = My.sum(axis=1)
    K = My @ DI
    s, w = My @ ret_y, My @ win_y
    SD = np.sqrt((K * (1.0 - K / nd) * var).sum(axis=1))
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(SD > 0, (s - K @ mu) / SD, 0.0)
    bar = (blk >= 8) & ((K > 0).sum(axis=1) >= 4) & (s < 0) & (w <= 0.35 * blk) & (z <= -1.645)
    out = []
    for ci in np.where(bar)[0]:
        d = PL.sim(Mm[ci, pm[mom]]) - PL.base
        out.append((ci, int(blk[ci]), int(w[ci]), round(float(s[ci]), 1), round(float(z[ci]), 2), round(float(d.sum()), 1), int((d > 1e-9).sum()), int((d < -1e-9).sum())))
    return out


ident = np.arange(n_mom)
obs = evaluate(ident)
O = pd.DataFrame([(names[c],) + tuple(r) for c, *r in obs], columns=["pair", "blk", "W", "sum", "z", "acct_diff", "better", "worse"])
O["full_bar"] = (O.acct_diff > 0) & (O.better > O.worse)
print(f"\nOBSERVED: pairs clearing the trade-level bar {len(O)}; the whole bar {int(O.full_bar.sum())}")
print(O.sort_values("acct_diff", ascending=False).to_string(index=False))
rng = np.random.default_rng(9)
R = 300
mbd = [np.where(mom_day == d)[0] for d in range(ND)]
nt, nf, best = np.zeros(R, int), np.zeros(R, int), np.zeros(R)
for r in range(R):
    pm = ident.copy()
    for ix in mbd:
        pm[ix] = rng.permutation(ix)
    ev = evaluate(pm)
    nt[r] = len(ev)
    full = [e for e in ev if e[5] > 0 and e[6] > e[7]]
    nf[r] = len(full)
    best[r] = max((e[5] for e in full), default=0.0)
no = int(O.full_bar.sum())
bo = float(O.loc[O.full_bar, "acct_diff"].max()) if no else 0.0
print(f"\nCHANCE ({R} shuffles): trade-level bar mean {nt.mean():.1f} (5..95 % {np.quantile(nt, .05):.0f}..{np.quantile(nt, .95):.0f}); whole bar mean {nf.mean():.1f} "
      f"(5..95 % {np.quantile(nf, .05):.0f}..{np.quantile(nf, .95):.0f}); share of shuffles with at least {no} whole-bar pairs: {float((nf >= no).mean()):.3f}")
print(f"best account gain among whole-bar pairs: observed {bo:+.1f}; chance median {np.median(best):+.1f}, 95 % {np.quantile(best, .95):+.1f}; "
      f"share of shuffles with at least as big a gain {float((best >= bo).mean()):.3f}   [{time.time() - t0:.0f}s]")
