"""s17: the proposal's cut (0.6 x) on the independent per-second year: own-trade numbers, all-in day results against
random removal, quarters; and the four-year 1-minute pattern at the same cut."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
import hist as Hh
import numpy as np

rng = np.random.default_rng(11)


def versus_random(g, m, label, n=1000):
    g = g.reset_index(drop=True); m = np.asarray(m, bool)
    lr = np.log1p(g.ret.to_numpy(float) / 100.0)
    groups = [np.asarray(v) for v in g.groupby("day").indices.values()]
    gi = np.empty(len(g), int)
    for j, idx in enumerate(groups):
        gi[idx] = j
    total = lambda keep: 100.0 * (np.exp(np.bincount(gi, weights=lr * keep, minlength=len(groups))) - 1.0)  # noqa: E731
    base, new = total(np.ones(len(g))), total((~m).astype(float))
    dl = new - base
    sims = np.empty(n)
    for q in range(n):
        keep = np.ones(len(g))
        for idx in groups:
            k = int(m[idx].sum())
            if k:
                keep[rng.choice(idx, k, replace=False)] = 0.0
        sims[q] = total(keep).sum()
    print(f"  {label}: all-in day results, own trades: sum {base.sum():+.0f} -> {new.sum():+.0f}; days better {int((dl > 1e-9).sum())}, worse {int((dl < -1e-9).sum())}, "
          f"same {int((np.abs(dl) <= 1e-9).sum())}; random removal: {sims.mean():+.0f} on average, as good in {(sims >= new.sum()).mean():.3f} of {n}")


N = Hh.normal().copy()
N["x10"] = N.ext / N.need10
N["near"] = np.fmin(Hh.pivots_ahead(N) / N.need10, N.x10)
R = Hh.perm_matrix(N)
print(f"NORMAL days, real c20_9x class per second, {N.day.min()}..{N.day.max()}: {len(N)} trades, {N.day.nunique()} sessions")
Hh.show(N, "nearer of pivot / day extreme < 0.6 x", N.near < 0.6, R)
versus_random(N, N.near < 0.6, "nearer of the two < 0.6 x")
k = N[~(N.near < 0.6)]
print(f"  kept: {len(k)} trades on {k.day.nunique()} sessions, win {100*(k.ret>0).mean():.0f} %, mean {k.ret.mean():+.2f} %, sum {k.ret.sum():+.0f} (all: {len(N)}, {100*(N.ret>0).mean():.0f} %, {N.ret.mean():+.2f} %, {N.ret.sum():+.0f})")
for nm, g in (("Nov25-Jan26", N[N.day < "2026-02-01"]), ("Feb26-Apr26", N[(N.day >= "2026-02-01") & (N.day < "2026-05-01")]),
              ("May26-Jul26", N[(N.day >= "2026-05-01") & (N.day < "2026-08-01")]), ("Aug26-Oct26", N[N.day >= "2026-08-01"])):
    g = g.reset_index(drop=True)
    Hh.show(g, f"{nm}: nearer of the two < 0.6 x", g.near < 0.6, Hh.perm_matrix(g, 3000))
dd = N.assign(blk=(N.near < 0.6)).groupby(["day", "blk"]).ret.mean().unstack("blk").dropna()
df_ = dd[True] - dd[False]
print(f"  sessions with both: {len(df_)}, mean (blocked - kept) {df_.mean():+.2f} %, t {df_.mean() / (df_.std(ddof=1) / np.sqrt(len(df_))):+.2f}")
M = Hh.minute()
for lab_, sel in (("1-minute pattern, model option, four years", (M.variant == "hl") & (M.model) & (M.dte > 0)),
                  ("1-minute pattern, REAL option bars (Nov 2024 - Jun 2025)", (M.variant == "hl") & (~M.model) & (M.dte > 0))):
    g = M[sel].reset_index(drop=True)
    g["x10"] = g.ext / g.need10
    g["near"] = np.fmin(Hh.pivots_ahead(g) / g.need10, g.x10)
    Rg = Hh.perm_matrix(g, 3000)
    print(f"{lab_}: {len(g)} trades, {g.day.nunique()} sessions")
    Hh.show(g, "nearer of the two < 0.6 x", g.near < 0.6, Rg)
    Hh.show(g, "day extreme alone < 0.6 x", g.x10 < 0.6, Rg)
E = Hh.expiry().copy()
E["x10"] = E.ext / E.need10
print(f"EXPIRY days, real class per second: {len(E)} trades, {E.day.nunique()} sessions")
Hh.show(E, "day extreme < 0.5 x", E.x10 < 0.5, Hh.perm_matrix(E))
versus_random(E, E.x10 < 0.5, "expiry, day extreme < 0.5 x")
