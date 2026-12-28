# Part B: is 0.5 + z/(4+u) the right chance for a price without direction, the spread counted?
from lib23 import *
con = [np.load(W / f"x_con_{a:02d}.npz") for a in (0, 12, 30)]
ids = np.concatenate([c["ids"] for c in con]); w = np.concatenate([c["w"] for c in con])
E = list(read(DOCS / "195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv"))
R = [E[i] for i in ids]
day = np.array([r["session"] for r in R]); out = np.array([r["outcome"] for r in R]); res_s = np.array([num(r["resolution_s"]) for r in R])
sgn = np.array([1 if r["side"] == "support" else -1 for r in R]); lev = np.array([float(r["level"]) for r in R]); wid = np.array([float(r["width"]) for r in R])
bid, ask, ok = w[:, :, 1].astype(float), w[:, :, 3].astype(float), w[:, :, 5] == 1
mid = (bid + ask) / 2
z = sgn * (mid[:, 60] - lev) / wid; u = (ask[:, 60] - bid[:, 60]) / wid; H = 2 + u / 2
print("visits", len(R), "quote at contact usable", int(ok[:, 60].sum()))
# the option's own one-second step in its last minute, in zone widths, and the shape of the steps
s = np.full(len(R), np.nan); shape = []
for i in range(len(R)):
    T = np.flatnonzero(ok[i, :61]); m = mid[i, T] / wid[i]; dt = np.diff(T); dm = np.diff(m)
    if len(T) > 10:
        s[i] = math.sqrt((dm ** 2).sum() / dt.sum())
        if s[i] > 0: shape.append(dm[dt == 1] / s[i])
X = np.concatenate(shape); X = np.r_[X, -X]; X /= X.std()
print("one-second step, in zone widths: median %.2f, tenth %.2f, ninth tenth %.2f; seconds without a move %.0f %%; kurtosis %.1f" %
      (np.nanmedian(s), np.nanpercentile(s, 10), np.nanpercentile(s, 90), (X == 0).mean() * 100, (X ** 4).mean()))
q = np.quantile(X, (np.arange(4000) + .5) / 4000)
from math import erf
gq = np.sort(np.random.default_rng(1).standard_normal(400000)); gq = np.quantile(np.r_[gq, -gq], (np.arange(4000) + .5) / 4000)

M = 401; y = np.linspace(-1, 1, M + 2)[1:-1]; hgrid = y[1] - y[0]
def solve(r, steps, n=90):
    """chance of leaving at the top / at the bottom, price moving in steps of r (in units of the half length)"""
    t = y[:, None] + r * steps[None, :]
    up = (t >= 1 - 1e-12).mean(1); dn = (t <= -1 + 1e-12).mean(1)
    pos = (t - y[0]) / hgrid; inside = (t < 1 - 1e-12) & (t > -1 + 1e-12)
    lo = np.clip(np.floor(pos), 0, M - 2).astype(int); fr = np.clip(pos - lo, 0, 1)
    P = np.zeros((M, M))
    for i in range(M):
        k = inside[i]; P[i] += np.bincount(lo[i, k], 1 - fr[i, k], M) + np.bincount(lo[i, k] + 1, fr[i, k], M)
    P /= steps.size
    never = np.linalg.solve(np.eye(M) - P, up)                    # no time limit
    a, b = np.zeros(M), np.zeros(M)
    for _ in range(n): a, b = up + P @ a, dn + P @ b              # n seconds
    return never, a, b
# 1. the formula's own world: tiny steps
nv, _, _ = solve(.02, gq); inner = np.abs(y) < .97
print("tiny steps: largest distance from the straight line 0.5 + y/2: %.4f" % np.abs(nv - (.5 + y / 2))[inner].max())
# 2. table for real steps
rg = np.array([.02, .04, .06, .08, .1, .13, .16, .2, .25, .3, .35, .4, .5, .6, .75, 1, 1.3, 1.8, 2.5, 4])
tab = {}
for nm, st in (("real shape", q), ("bell shape", gq)):
    rows = [solve(r, st) for r in rg]
    tab[nm] = [np.array([row[k] for row in rows]) for k in range(3)]
def look(table, zz, HH, ss):
    from scipy.interpolate import RegularGridInterpolator as G
    yy = np.r_[-1, y, 1]; pad = np.c_[np.zeros(len(rg)), table, np.ones(len(rg))]
    return G((np.log(rg), yy), pad, bounds_error=False, fill_value=None)(np.c_[np.log(np.clip(ss, rg[0], rg[-1])), np.clip(zz / HH, -1, 1)])
def look0(table, zz, HH, ss):   # for the timed chances the edges are not 0 and 1 for both
    from scipy.interpolate import RegularGridInterpolator as G
    return G((np.log(rg), y), table, bounds_error=False, fill_value=None)(np.c_[np.log(np.clip(ss, rg[0], rg[-1])), np.clip(zz / HH, y[0], y[-1])])
good = np.isin(out, ["held", "broke"]) & np.isfinite(s) & (s > 0)
later = good & (res_s > 0)      # undecided at the contact second: the document's 195K
held = (out == "held").astype(float)
form = np.clip(.5 + z / (4 + u), 0, 1); r = s / H
nolim = np.clip(look(tab["real shape"][0], z, H, r), 0, 1)
A, B = look0(tab["real shape"][1], z, H, r), look0(tab["real shape"][2], z, H, r); lim = np.clip(A / (A + B), 0, 1)
bell = np.clip(look(tab["bell shape"][0], z, H, r), 0, 1)
short = {c: np.clip(.5 + z / (4 + u + c * s), 0, 1) for c in (1.165, 1.5, 2)}
print("not usable for steps:", int((np.isin(out, ["held", "broke"]) & ~good).sum()))
def line(name, p, m):
    d = {}
    for D in np.unique(day[m]): k = m & (day == D); d[D] = ((held - p)[k].sum(), k.sum())
    g = np.random.default_rng(23); v = np.array(list(d.values())); pick = g.integers(0, len(v), (10000, len(v)))
    b = v[pick].sum(1); lo, hi = np.percentile(b[:, 0] / b[:, 1] * 100, [2.5, 97.5])
    de = m & (day >= "2026-12-01")
    print("  %-34s says %.1f, came %.1f, difference %+.1f (%+.1f to %+.1f) | December error %.5f" % (name, p[m].mean() * 100, held[m].mean() * 100, (held - p)[m].mean() * 100, lo, hi, ((held - p)[de] ** 2).mean()))
for nm, m in (("undecided at contact", later), ("all decided visits", good)):
    print(nm, int(m.sum()))
    line("formula of 7.B", form, m); line("spread forgotten: 0.5 + z/4", np.clip(.5 + z / 4, 0, 1), m)
    line("solved, one-second steps, no limit", nolim, m); line("solved, one-second steps, 90 s", lim, m); line("same with bell-shaped steps", bell, m)
    for c, p in short.items(): line("0.5 + z/(4 + u + %.3g step)" % c, p, m)
print("by place at contact (undecided visits): z, visits, came, formula, solved 90 s")
for a, b in ((-9, -1), (-1, -.5), (-.5, 0), (0, .5), (.5, .75), (.75, 1.01)):
    m = later & (z > a) & (z <= b)
    print("  %5.2f..%5.2f %5d  %.1f  %.1f  %.1f" % (a, b, m.sum(), held[m].mean() * 100, form[m].mean() * 100, lim[m].mean() * 100))
k = list(read(DOCS / "195K_AT_CONTACT_25DEC.csv")); dk = np.array([r["session"] >= "2026-12-01" for r in k])
pk = np.clip(.5 + np.array([float(r["distance"]) for r in k]) / (4 + np.array([float(r["spread"]) for r in k])), 0, 1); yk = np.array([r["outcome"] == "held" for r in k]) * 1.
print("document's 0.23367 from 195K: %.5f on %d December visits; formula inside 0..1 without the clip: %s" % (((yk - pk)[dk] ** 2).mean(), dk.sum(), bool(((pk > 0) & (pk < 1)).all())))
np.savez(W / "b_out.npz", ids=ids, z=z, u=u, s=s, form=form, lim=lim, held=held, good=good, later=later)
