"""s10: the level leads on the independent history (hist.py; nothing from 19 Oct 2026 on).
 A. normal days, real class per second (393 trades): a floor pivot ahead, the day's extreme ahead, placebo levels,
    the premium on its own, halves, the two together.
 B. normal days, 1-minute pattern, four years (variant hl): the same, by year, and without the per-second year.
 C. expiry days, real class per second (639 trades): room to the day's extreme against random removal."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
import hist as Hh
import numpy as np
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
show = Hh.show

N = Hh.normal().copy()
N["piv"] = Hh.pivots_ahead(N)
N["piv_x10"] = N.piv / N.need10
N["x10"] = N.ext / N.need10
R = Hh.perm_matrix(N)
print(f"A. NORMAL days, real c20_9x class per second, {N.day.min()}..{N.day.max()}: {len(N)} trades, {N.day.nunique()} sessions, win {100*(N.ret>0).mean():.0f} %, mean {N.ret.mean():+.2f}")
print(" A1. a floor pivot ahead (true levels)")
for c in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0):
    show(N, f"pivot ahead < {c} x the +10 % move", N.piv_x10 < c, R)
for c in (15, 20, 30, 40, 50, 60):
    show(N, f"pivot ahead < {c} pts", N.piv < c, R)
print(" A2. PLACEBO: the same five levels moved by a fixed number of points (no market meaning)")
res = []
for sh in (-137, -113, -89, -71, -53, -37, 37, 53, 71, 89, 113, 137):
    pv = Hh.pivots_ahead(N, shift=sh)
    m = (pv / N.need10) < 0.75
    a = N[m]
    p = float(((m.to_numpy(float) @ R) <= a.ret.sum() + 1e-9).mean())
    res.append((sh, len(a), round(a.ret.mean(), 2), round(N[~m].ret.mean(), 2), round(p, 3)))
print(pd.DataFrame(res, columns=["shift_pts", "n_blocked", "blocked_mean", "kept_mean", "p_shuffle"]).to_string(index=False))
print(" A3. the premium on its own (need10 = 0.10 x premium / 0.55): is a dear option the real driver?")
for q in (0.5, 0.67, 0.75):
    c = N.need10.quantile(q)
    show(N, f"need10 > {c:.1f} pts (q{int(q*100)})", N.need10 > c, R)
print("  inside need10 halves: pivot ahead < 0.75 x")
med = N.need10.median()
for nm, g in (("cheap half", N[N.need10 <= med]), ("dear half", N[N.need10 > med])):
    g = g.reset_index(drop=True)
    show(g, f"{nm}: pivot ahead < 0.75 x", g.piv_x10 < 0.75, Hh.perm_matrix(g, 3000))
print(" A4. halves of the year")
for nm, g in (("Nov25-Apr26", N[N.day < "2026-05-01"]), ("May26-Oct26", N[N.day >= "2026-05-01"])):
    g = g.reset_index(drop=True); Rg = Hh.perm_matrix(g, 3000)
    show(g, f"{nm}: pivot ahead < 0.75 x", g.piv_x10 < 0.75, Rg)
    show(g, f"{nm}: pivot ahead < 1.0 x", g.piv_x10 < 1.0, Rg)
    show(g, f"{nm}: pivot ahead < 40 pts", g.piv < 40, Rg)
    show(g, f"{nm}: day extreme ahead < 1.0 x", g.x10 < 1.0, Rg)
print(" A5. the day's extreme ahead, and the two together")
for c in (0.5, 0.75, 1.0):
    show(N, f"day extreme ahead < {c} x", N.x10 < c, R)
N["near"] = np.fmin(N.piv_x10, N.x10)
for c in (0.5, 0.75, 1.0):
    show(N, f"nearer of the two < {c} x", N.near < c, R)
show(N, "pivot < 0.75 x AND extreme >= 1 x", (N.piv_x10 < 0.75) & (N.x10 >= 1), R)
show(N, "extreme < 1 x AND pivot >= 0.75 x", (N.x10 < 1) & ~(N.piv_x10 < 0.75), R)
print(" A6. all-in day result, own trades compounded, with and without the pivot veto (0.75 x), against random removal")
rng = np.random.default_rng(11)


def versus_random(g, m, label, n=500):
    """all-in day result of the own trades (compounded), with the veto and with the same number removed at random."""
    g = g.reset_index(drop=True); m = np.asarray(m, bool)
    lr = np.log1p(g.ret.to_numpy(float) / 100.0)
    groups = [np.asarray(v) for v in g.groupby("day").indices.values()]
    gi = np.empty(len(g), int)
    for j, idx in enumerate(groups):
        gi[idx] = j

    def total(keep):
        s_ = np.bincount(gi, weights=lr * keep, minlength=len(groups))
        return 100.0 * (np.exp(s_) - 1.0)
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
    print(f"  {label}: sum of day results {base.sum():+.0f} -> {new.sum():+.0f}; days better {int((dl > 1e-9).sum())}, worse {int((dl < -1e-9).sum())}; "
          f"random removal of the same number per day gives {sims.mean():+.0f} on average; share of random removals as good: {(sims >= new.sum()).mean():.3f}")


versus_random(N, N.piv_x10 < 0.75, "normal, pivot ahead < 0.75 x")
versus_random(N, N.piv < 40, "normal, pivot ahead < 40 pts")
versus_random(N, N.x10 < 1.0, "normal, day extreme ahead < 1.0 x")

M = Hh.minute()
M = M[(M.variant == "hl") & (M.model) & (M.dte > 0)].reset_index(drop=True)
M["piv"] = Hh.pivots_ahead(M); M["piv_x10"] = M.piv / M.need10; M["x10"] = M.ext / M.need10
R = Hh.perm_matrix(M, 3000)
print(f"\nB. NORMAL days, the pattern on 1-minute bars, model option, {M.day.min()}..{M.day.max()}: {len(M)} trades, {M.day.nunique()} sessions, win {100*(M.ret>0).mean():.0f} %, mean {M.ret.mean():+.2f}")
for c in (0.5, 0.75, 1.0, 1.25):
    show(M, f"pivot ahead < {c} x the +10 % move", M.piv_x10 < c, R)
for c in (20, 30, 40):
    show(M, f"pivot ahead < {c} pts", M.piv < c, R)
for c in (0.5, 0.75, 1.0):
    show(M, f"day extreme ahead < {c} x", M.x10 < c, R)
early = M.day < "2025-11-14"
print("  only the three years BEFORE the per-second year (to 13 Nov 2025):")
for nm, m in (("pivot ahead < 0.75 x", M.piv_x10 < 0.75), ("pivot ahead < 1.0 x", M.piv_x10 < 1.0), ("pivot ahead < 40 pts", M.piv < 40), ("day extreme ahead < 1.0 x", M.x10 < 1.0)):
    g = M[early].reset_index(drop=True)
    show(g, nm, m[early].to_numpy(), Hh.perm_matrix(g, 3000))
print("  by year: blocked mean / kept mean (n blocked)")
M["year"] = M.day.str[:4]
for nm, m in (("pivot ahead < 0.75 x", M.piv_x10 < 0.75), ("pivot ahead < 40 pts", M.piv < 40), ("day extreme ahead < 1.0 x", M.x10 < 1.0)):
    print(f"   {nm:28s} " + "  ".join(f"{y}: {g[m[g.index]].ret.mean():+.2f}/{g[~m[g.index]].ret.mean():+.2f} ({int(m[g.index].sum())})" for y, g in M.groupby("year")))

E = Hh.expiry().copy()
E["x10"] = E.ext / E.need10
E["piv"] = Hh.pivots_ahead(E); E["piv_x10"] = E.piv / E.need10
R = Hh.perm_matrix(E)
print(f"\nC. EXPIRY days, real class per second, real option seconds, {E.day.min()}..{E.day.max()}: {len(E)} trades, {E.day.nunique()} sessions, win {100*(E.ret>0).mean():.0f} %, mean {E.ret.mean():+.2f}")
for c in (0.3, 0.5, 0.7, 1.0):
    show(E, f"day extreme ahead < {c} x the +10 % move", E.x10 < c, R)
for c in (0.75, 1.0, 2.0):
    show(E, f"pivot ahead < {c} x", E.piv_x10 < c, R)
versus_random(E, E.x10 < 0.5, "expiry, day extreme ahead < 0.5 x")
# plain comparison with the session as the unit: mean of blocked minus mean of kept inside each session, t over sessions
for nm, X, m in (("normal: pivot ahead < 0.75 x", N, N.piv_x10 < 0.75), ("normal: day extreme < 1.0 x", N, N.x10 < 1.0), ("expiry: day extreme < 0.5 x", E, E.x10 < 0.5)):
    dd = X.assign(blk=np.asarray(m, bool)).groupby(["day", "blk"]).ret.mean().unstack("blk").dropna()
    df_ = dd[True] - dd[False]
    print(f"  {nm}: sessions with both {len(df_)}, mean (blocked - kept) {df_.mean():+.2f} %, t {df_.mean() / (df_.std(ddof=1) / np.sqrt(len(df_))):+.2f}")
