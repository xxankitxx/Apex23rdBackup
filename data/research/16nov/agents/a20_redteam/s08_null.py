"""s08: the pure-chance world. The photographs are re-dealt among the trigger events of the SAME day (so no photograph
item can know anything about its trade), and the WHOLE search of s07 is run again: every item x threshold x direction.
What does the best veto look like when there is nothing to find?

    py -3.13 -B s08_null.py <mode> <seed> <n>      mode = shuffle (any re-deal inside the day)
                                                   mode = shift   (the day's photographs slide along the day's triggers
                                                                   in time order: keeps the time-clustering of both)
                                                   mode = real    (no re-deal: the real data through the same code)
Events where c20_9y fired are re-dealt among themselves, the others among themselves, so every condition blocks the
same number of c20_9y trades as on the real data. Appends one row per re-deal to null_<mode>.csv and a sample of
single random vetoes to null_<mode>_draws_<seed>.npz."""
import sys, time, os
import numpy as np
import pandas as pd
import rt, rt2

mode, seed, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
t0 = time.time()
S = rt2.Space()
rng = np.random.default_rng(1000 + seed)
ev = S.ev
groups = [g.index.to_numpy() for _k, g in ev.groupby([ev.day, S.ev_is9y], sort=False)]
cols = np.array([c[0] for c in S.conds])
ucol, inv = np.unique(cols, return_inverse=True)
wdraw = 1.0 / np.bincount(inv)[inv]
wdraw /= wdraw.sum()
sh = rt.Shuffler(S.y_day, S.y_ret, n_perm=2000, seed=7)
NDRAW = 800
rows, draws = [], []
for it in range(n):
    perm = np.arange(len(ev))
    if mode == "shuffle":
        for g in groups:
            perm[g] = rng.permutation(g)
    elif mode == "shift":
        for g in groups:
            if len(g) > 1:
                perm[g] = np.roll(g, int(rng.integers(1, len(g))))
    Mev = S.Mev[:, perm]
    M9 = Mev[:, S.ev_of_9y]
    own = S.own_stats(M9)
    acc = S.account_stats(Mev[:, S.ev_of_row])
    pre = S.prefilter(own, acc)
    ip = np.flatnonzero(pre)
    pp = np.array([sh.p(M9[j]) for j in ip]) if len(ip) else np.array([])
    bar = ip[pp <= 0.05] if len(ip) else ip
    # the strongest README clauses a careful agent might add: better on >= 2 more days than worse, gain without the best day
    wo_best = acc["sum_diff"] - acc["diff"].max(1)
    strict = [j for j in bar if acc["better"][j] - acc["worse"][j] >= 2 and wo_best[j] > 0]
    ztop = np.argsort(own["z"])[:40]
    pz = np.array([sh.p(M9[j]) for j in ztop])
    sd = acc["sum_diff"]
    r = {"mode": mode, "seed": seed, "it": it, "n_cond": len(sd), "share_improve": float((sd > 0).mean()),
         "q50": float(np.quantile(sd, .5)), "q90": float(np.quantile(sd, .9)), "q95": float(np.quantile(sd, .95)), "q99": float(np.quantile(sd, .99)),
         "q999": float(np.quantile(sd, .999)), "max": float(sd.max()), "n_pre": int(pre.sum()), "n_bar": int(len(bar)),
         "n_bar_items": int(len(set(cols[bar]))) if len(bar) else 0, "max_bar": float(sd[bar].max()) if len(bar) else np.nan,
         "n_strict": len(strict), "max_strict": float(sd[strict].max()) if strict else np.nan,
         "min_z": float(own["z"].min()), "min_p_top40": float(pz.min()), "n_better_ge8": int((acc["better"] >= 8).sum()),
         "max_better_minus_worse": int((acc["better"] - acc["worse"]).max())}
    rows.append(r)
    d = rng.choice(len(sd), NDRAW, p=wdraw)
    pd_ = np.array([sh.p(M9[j]) for j in d])
    isbar = np.isin(d, bar)
    draws.append(np.column_stack([sd[d], pd_, acc["better"][d], acc["worse"][d], isbar, own["k"][d], own["sum"][d], wo_best[d]]))
    if it % 10 == 0:
        print(it, round(time.time() - t0, 1), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k in ("max", "q99", "n_pre", "n_bar", "n_bar_items", "max_bar", "min_p_top40")}, flush=True)
    if mode == "real":
        break
out = f"null_{mode}.csv"
R = pd.DataFrame(rows)
R.to_csv(out, mode="a", header=not os.path.exists(out), index=False)
np.savez_compressed(f"null_{mode}_draws_{seed}.npz", draws=np.vstack(draws))
print("done", mode, seed, len(R), "re-deals in", round(time.time() - t0, 1), "s")
