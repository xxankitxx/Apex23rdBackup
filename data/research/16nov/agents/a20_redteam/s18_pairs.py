"""s18: the brief allows a veto on TWO items joined by AND. How much easier is the bar with two?
Random pairs of single-item conditions (each blocking 12-60 of c20_9y's trades) whose AND blocks 8-30, on the real
photographs and on photographs re-dealt inside the day (chance). Also: calls against puts in this stretch (items that
carry the option's sign are a call/put label)."""
import numpy as np
import pandas as pd
import rt, rt2
import lab

S = rt2.Space(kmin=12, kmax=60)
print("single conditions blocking 12-60:", len(S.conds), "on", len({c[0] for c in S.conds}), "items")
cols = np.array([c[0] for c in S.conds])
ucol, inv = np.unique(cols, return_inverse=True)
w = 1.0 / np.bincount(inv)[inv]; w /= w.sum()
rng = np.random.default_rng(21)
sh = rt.Shuffler(S.y_day, S.y_ret, n_perm=2000, seed=7)
groups = [g.index.to_numpy() for _k, g in S.ev.groupby([S.ev.day, S.ev_is9y], sort=False)]


def run(Mev, label, n=40000):
    a = rng.choice(len(S.conds), n, p=w); b = rng.choice(len(S.conds), n, p=w)
    ok = cols[a] != cols[b]
    a, b = a[ok], b[ok]
    M = Mev[a] & Mev[b]
    M9 = M[:, S.ev_of_9y]
    k = M9.sum(1)
    keep = (k >= 8) & (k <= 30)
    M, M9 = M[keep], M9[keep]
    own = S.own_stats(M9)
    acc = S.account_stats(M[:, S.ev_of_row])
    pre = S.prefilter(own, acc)
    ip = np.flatnonzero(pre)
    p = np.array([sh.p(M9[j]) for j in ip])
    bar = np.zeros(len(M), bool); bar[ip[p <= 0.05]] = True
    sd = acc["sum_diff"]
    print(f"{label}: {len(M)} random two-item vetoes blocking 8-30: share raising the account {float((sd > 0).mean()):.3f}; share passing every clause of the bar {float(bar.mean()):.4f}; "
          f"account improvement 99th pct {np.quantile(sd, .99):+.1f}, best {sd.max():+.1f}; best among bar-passers {sd[bar].max() if bar.any() else float('nan'):+.1f}")
    return float(bar.mean())


r = run(S.Mev, "REAL  ")
cs = []
for it in range(3):
    perm = np.arange(len(S.ev))
    for g in groups:
        perm[g] = rng.permutation(g)
    cs.append(run(S.Mev[:, perm], f"CHANCE re-deal {it + 1}"))
print(f"pass rate of one random two-item veto: real {r:.4f}, chance {np.mean(cs):.4f}; of one random single-item veto (s09): real 0.0052, chance 0.0066")

df = lab.trades()
d = df[~df.family.isin(["account", "raw"])]
print("\ncalls against puts, all books:", d.groupby("rr").agg(n=("ret_pct", "size"), win=("win", "mean"), mean_ret=("ret_pct", "mean")).round(3).to_dict("index"))
y = df[df.book == "c20_9y"]
print("c20_9y:", y.groupby("rr").agg(n=("ret_pct", "size"), win=("win", "mean"), mean_ret=("ret_pct", "mean"), sum_ret=("ret_pct", "sum")).round(3).to_dict("index"))
print("c20_9y calls/puts by day:", y.groupby(["day", "rr"]).ret_pct.agg(["size", "sum"]).round(1).unstack().fillna(0).to_dict("index"))
