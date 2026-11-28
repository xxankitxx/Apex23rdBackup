"""s12: the proposal 'a level ahead (the day's extreme or a floor pivot) nearer than k x the +10 % move, normal days'
on the independent history: cut dependence, halves, quarters, all-in day results against random removal, and the
1-minute four-year pattern (with and without the per-second year)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
import hist as Hh
import numpy as np
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
show = Hh.show
rng = np.random.default_rng(11)


def versus_random(g, m, label, n=500):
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
N["piv_x10"] = Hh.pivots_ahead(N) / N.need10
N["x10"] = N.ext / N.need10
N["near"] = np.fmin(N.piv_x10, N.x10)
R = Hh.perm_matrix(N)
print(f"A. NORMAL days, real c20_9x class per second, {N.day.min()}..{N.day.max()}: {len(N)} trades on {N.day.nunique()} sessions, win {100*(N.ret>0).mean():.0f} %, mean {N.ret.mean():+.2f} %, sum {N.ret.sum():+.0f}")
for c in (0.3, 0.4, 0.5, 0.6, 0.75, 0.9, 1.0, 1.25, 1.5):
    show(N, f"nearer of pivot / day extreme < {c} x", N.near < c, R)
for nm, g in (("Nov25-Jan26", N[N.day < "2026-02-01"]), ("Feb26-Apr26", N[(N.day >= "2026-02-01") & (N.day < "2026-05-01")]),
              ("May26-Jul26", N[(N.day >= "2026-05-01") & (N.day < "2026-08-01")]), ("Aug26-Oct26", N[N.day >= "2026-08-01"])):
    g = g.reset_index(drop=True)
    if len(g) > 10:
        show(g, f"{nm}: nearer of the two < 0.75 x", g.near < 0.75, Hh.perm_matrix(g, 3000))
versus_random(N, N.near < 0.75, "nearer of the two < 0.75 x")
versus_random(N, N.near < 0.5, "nearer of the two < 0.5 x")
versus_random(N, N.x10 < 0.5, "day extreme alone < 0.5 x")
k = N[~(N.near < 0.75)]
print(f"  kept trades: {len(k)} on {k.day.nunique()} sessions, win {100*(k.ret>0).mean():.0f} %, mean {k.ret.mean():+.2f} %, sum {k.ret.sum():+.0f}; "
      f"sessions with no trade left: {N.day.nunique() - k.day.nunique()} of {N.day.nunique()}")
# by side and by time of day (is it one corner of the day?)
N["tod"] = pd.cut(N.i_in / 60.0, [0, 60, 165, 285, 400], labels=["first hour", "to 12:00", "to 14:00", "last"])
print("  by time of day: blocked mean / kept mean (n blocked / n kept)")
print("   " + "  ".join(f"{t}: {g[g.near < 0.75].ret.mean():+.2f}/{g[~(g.near < 0.75)].ret.mean():+.2f} ({int((g.near < 0.75).sum())}/{int((~(g.near < 0.75)).sum())})" for t, g in N.groupby("tod", observed=True)))
print("   " + "  ".join(f"{s}: {g[g.near < 0.75].ret.mean():+.2f}/{g[~(g.near < 0.75)].ret.mean():+.2f} ({int((g.near < 0.75).sum())}/{int((~(g.near < 0.75)).sum())})" for s, g in N.groupby("side")))

M = Hh.minute()
M = M[(M.variant == "hl") & (M.model) & (M.dte > 0)].reset_index(drop=True)
M["piv_x10"] = Hh.pivots_ahead(M) / M.need10; M["x10"] = M.ext / M.need10; M["near"] = np.fmin(M.piv_x10, M.x10)
R = Hh.perm_matrix(M, 3000)
print(f"\nB. NORMAL days, the pattern on 1-minute bars, model option, {M.day.min()}..{M.day.max()}: {len(M)} trades on {M.day.nunique()} sessions, mean {M.ret.mean():+.2f} %")
for c in (0.5, 0.75, 1.0):
    show(M, f"nearer of pivot / day extreme < {c} x", M.near < c, R)
    show(M, f"day extreme alone < {c} x", M.x10 < c, R)
e = (M.day < "2025-11-14").to_numpy()
g = M[e].reset_index(drop=True); Rg = Hh.perm_matrix(g, 3000)
print("  the three years before the per-second year only (to 13 Nov 2025):")
for c in (0.5, 0.75, 1.0):
    show(g, f"nearer of the two < {c} x", g.near < c, Rg)
    show(g, f"day extreme alone < {c} x", g.x10 < c, Rg)
M["year"] = M.day.str[:4]
for nm, m in (("nearer of the two < 0.75 x", M.near < 0.75), ("day extreme alone < 0.75 x", M.x10 < 0.75), ("day extreme alone < 0.5 x", M.x10 < 0.5)):
    print(f"   by year, {nm:28s} " + "  ".join(f"{y}: {gg[m[gg.index]].ret.mean():+.2f}/{gg[~m[gg.index]].ret.mean():+.2f} ({int(m[gg.index].sum())})" for y, gg in M.groupby("year")))
# the real option bars inside the four-year lab (Nov 2024 - Jun 2025)
Q = Hh.minute()
Q = Q[(Q.variant == "hl") & (~Q.model) & (Q.dte > 0)].reset_index(drop=True)
Q["piv_x10"] = Hh.pivots_ahead(Q) / Q.need10; Q["x10"] = Q.ext / Q.need10; Q["near"] = np.fmin(Q.piv_x10, Q.x10)
Rq = Hh.perm_matrix(Q, 3000)
print(f"\nC. NORMAL days, the 1-minute pattern on REAL option bars, {Q.day.min()}..{Q.day.max()}: {len(Q)} trades on {Q.day.nunique()} sessions, mean {Q.ret.mean():+.2f} %")
for c in (0.5, 0.75, 1.0):
    show(Q, f"nearer of the two < {c} x", Q.near < c, Rq)
    show(Q, f"day extreme alone < {c} x", Q.x10 < c, Rq)

E = Hh.expiry().copy()
E["x10"] = E.ext / E.need10
print(f"\nD. EXPIRY days, real class per second: day extreme alone < 0.5 x, by quarter")
for nm, g in (("Nov25-Jan26", E[E.day < "2026-02-01"]), ("Feb26-Apr26", E[(E.day >= "2026-02-01") & (E.day < "2026-05-01")]),
              ("May26-Jul26", E[(E.day >= "2026-05-01") & (E.day < "2026-08-01")]), ("Aug26-Oct26", E[E.day >= "2026-08-01"])):
    g = g.reset_index(drop=True)
    show(g, f"{nm}: day extreme < 0.5 x", g.x10 < 0.5, Hh.perm_matrix(g, 3000))
