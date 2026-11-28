"""s18b: does the BEST two-item veto on the real data stand out from chance? The same 40,000 random pairs of
single-item conditions are scored on the real photographs and on 24 re-deals (photographs re-dealt inside the day).
Reported: the best account improvement, the number passing every clause of the bar, and the real top pairs."""
import sys, time
import numpy as np
import pandas as pd
import rt, rt2

pd.set_option("display.width", 250)
t0 = time.time()
S = rt2.Space(kmin=12, kmax=60)
cols = np.array([c[0] for c in S.conds])
ucol, inv = np.unique(cols, return_inverse=True)
w = 1.0 / np.bincount(inv)[inv]; w /= w.sum()
rng = np.random.default_rng(21)
n = 40000
a = rng.choice(len(S.conds), n, p=w); b = rng.choice(len(S.conds), n, p=w)
ok = cols[a] != cols[b]
a, b = a[ok], b[ok]
sh = rt.Shuffler(S.y_day, S.y_ret, n_perm=2000, seed=7)
groups = [g.index.to_numpy() for _k, g in S.ev.groupby([S.ev.day, S.ev_is9y], sort=False)]


def score(Mev, detail=False):
    M = Mev[a] & Mev[b]
    M9 = M[:, S.ev_of_9y]
    k = M9.sum(1)
    keep = np.flatnonzero((k >= 8) & (k <= 30))
    M, M9 = M[keep], M9[keep]
    own = S.own_stats(M9)
    acc = S.account_stats(M[:, S.ev_of_row])
    pre = S.prefilter(own, acc)
    ip = np.flatnonzero(pre)
    p = np.array([sh.p(M9[j]) for j in ip])
    bar = ip[p <= 0.05]
    sd = acc["sum_diff"]
    out = {"n": len(M), "max": float(sd.max()), "q99": float(np.quantile(sd, .99)), "n_bar": len(bar), "max_bar": float(sd[bar].max()) if len(bar) else np.nan}
    if detail:
        top = np.argsort(-sd)[:8]
        rows = []
        for j in top:
            ca, cb = S.conds[a[keep[j]]], S.conds[b[keep[j]]]
            rows.append({"veto": f"{ca[0]} {ca[1]} {ca[2]:.4g} AND {cb[0]} {cb[1]} {cb[2]:.4g}" if not isinstance(ca[2], (str, bool)) and not isinstance(cb[2], (str, bool))
                         else f"{ca[0]} {ca[1]} {ca[2]} AND {cb[0]} {cb[1]} {cb[2]}", "k": int(own["k"][j]), "days": int(own["ndays"][j]), "blk_sum": round(float(own["sum"][j]), 1),
                         "wins": int(own["wins"][j]), "p_shuffle": sh.p(M9[j]), "acc": round(float(sd[j]), 1), "better": int(acc["better"][j]), "worse": int(acc["worse"][j]),
                         "wo_best": round(float(sd[j] - acc["diff"][j].max()), 1)})
        out["top"] = pd.DataFrame(rows)
    return out


real = score(S.Mev, detail=True)
print("REAL:", {k: v for k, v in real.items() if k != "top"}, " seconds", round(time.time() - t0, 1), flush=True)
print(real["top"].to_string(index=False), flush=True)
res = []
it = 0
while it < 24 and time.time() - t0 < 150:
    perm = np.arange(len(S.ev))
    for g in groups:
        perm[g] = rng.permutation(g)
    res.append(score(S.Mev[:, perm]))
    it += 1
R = pd.DataFrame(res)
print(f"\nCHANCE, {len(R)} re-deals of the same pairs: best improvement median {R['max'].median():+.1f}, range [{R['max'].min():+.1f}, {R['max'].max():+.1f}]; "
      f"share of re-deals with a best at least as good as the real {real['max']:+.1f}: {float((R['max'] >= real['max']).mean()):.3f}")
print(f"   pairs passing every clause: real {real['n_bar']}, chance median {R.n_bar.median():.0f}, range [{R.n_bar.min()}, {R.n_bar.max()}]; share of re-deals with at least as many as real {float((R.n_bar >= real['n_bar']).mean()):.3f}")
print(f"   99th percentile of the improvement: real {real['q99']:+.1f}, chance median {R.q99.median():+.1f}")
R.to_csv("pairs_null.csv", index=False)
