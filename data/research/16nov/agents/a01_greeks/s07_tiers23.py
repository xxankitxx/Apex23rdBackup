"""s07: the wider searches, each with its own family-wise test, on c20_9y's own 88 trades.

  TIER 1x  the 73 theory-first vetoes, each also restricted to expiry days only and to normal days only (219 in all)
  TIER 2   every PAIR of the 73 theory-first vetoes joined by AND (2,628 pairs)
  TIER 3   a blind grid: every pricing item, both tails, cut at its 15 / 20 / 25 / 33 % quantile

For each tier: how many vetoes are even eligible (>= 8 blocked on >= 4 days), how many reach shuffle-z <= -1.645
(one-sided 5 %), how many clear the whole own-trade bar (also: blocked mean < 0, winners <= 36 % of the blocked), the
best one, and the FAMILY-WISE p: the trade results are shuffled inside each day 1,000 times and the whole tier is
re-run; p = the share of shuffled worlds whose best bar-clearing veto has a z at least as extreme as the real best.
"""
import itertools
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk
import s04_tier1 as T1

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
BOOK = sys.argv[1] if len(sys.argv) > 1 else "c20_9y"
d = gk.load()
y = d[d.book == BOOK].reset_index(drop=True)
ns = gk.namespace(y)
ret = y.ret_pct.values.astype(float)
days = y.day.values
exp = y.exp.values
day_ix = [np.where(days == dd)[0] for dd in np.unique(days)]
n_days_of = lambda m: len(set(days[m]))  # noqa: E731


def zs(M, r):
    """z of the blocked sum against 'the same number blocked at random inside each day', for every row of M at once."""
    e = np.zeros(M.shape[0]); v = np.zeros(M.shape[0])
    for ix in day_ix:
        k = M[:, ix].sum(axis=1); n = len(ix)
        e += k * r[ix].mean()
        v += k * r[ix].var() * (n - k) / max(n - 1, 1)
    with np.errstate(all="ignore"):
        return (M @ r - e) / np.sqrt(v)


def tier(name, items, n_fw=1000, seed=3, top=8):
    names = [k for k, m in items if m.sum() >= 8 and n_days_of(m) >= 4 and m.sum() <= 0.5 * len(m)]
    M = np.array([m for k, m in items if m.sum() >= 8 and n_days_of(m) >= 4 and m.sum() <= 0.5 * len(m)], float)
    if not len(names):
        print(f"\n{name}: nothing eligible"); return None
    nb = M.sum(axis=1)

    def stats(r):
        z = zs(M, r)
        mean = (M @ r) / nb
        wins = (M @ (r > 0).astype(float)) / nb
        q = np.where((mean < 0) & (wins <= 0.36), z, np.inf)        # bar-clearing vetoes only
        return z, q, mean, wins
    z, q, mean, wins = stats(ret)
    rng = np.random.default_rng(seed)
    bz = np.empty(n_fw); bq = np.empty(n_fw); cnt = np.empty(n_fw)
    for j in range(n_fw):
        r = ret.copy()
        for ix in day_ix:
            r[ix] = ret[rng.permutation(ix)]
        z_, q_, _, _ = stats(r)
        bz[j] = np.nanmin(z_); bq[j] = np.nanmin(q_); cnt[j] = np.sum(q_ <= -1.645)
    o = pd.DataFrame({"veto": names, "n": nb.astype(int), "days": [n_days_of(M[i] > 0) for i in range(len(names))],
                      "winners": (wins * nb).round().astype(int), "mean": mean.round(2), "z": z.round(2),
                      "bar": np.isfinite(q) & (q <= -1.645)}).sort_values("z")
    n_bar = int(o.bar.sum())
    print(f"\n=== {name}: {len(items)} vetoes written, {len(names)} eligible (>= 8 blocked on >= 4 days, at most half the trades)")
    print(f"    z <= -1.645: {int((z <= -1.645).sum())} (chance expects about {0.05 * len(names):.0f});  clearing the whole own-trade bar: {n_bar}"
          f" (shuffled worlds: median {np.median(cnt):.0f}, 95th percentile {np.percentile(cnt, 95):.0f})")
    print(f"    best z {np.nanmin(z):.2f}: family-wise p {float((bz <= np.nanmin(z) + 1e-12).mean()):.3f} (shuffled worlds' best z: median {np.median(bz):.2f})")
    if np.isfinite(np.nanmin(q)):
        print(f"    best bar-clearing z {np.nanmin(q):.2f}: family-wise p {float((bq <= np.nanmin(q) + 1e-12).mean()):.3f}"
              f" (shuffled worlds' best bar-clearing z: median {np.median(bq[np.isfinite(bq)]):.2f}; "
              f"{float(np.isfinite(bq).mean()):.0%} of shuffled worlds have at least one)")
    print(o.head(top).to_string(index=False))
    if n_bar:
        print("    bar-clearing vetoes:"); print(o[o.bar].head(12).to_string(index=False))
    return o


base = [(e, gk.block_mask(y, e, ns)) for _, e in T1.ALL]
t1x = base + [(f"expiry day and {e}", m & exp) for e, m in base] + [(f"normal day and {e}", m & ~exp) for e, m in base]
o1 = tier("TIER 1x (theory-first, also by day type)", t1x)
pairs = [(f"{a} and {b}", ma & mb) for (a, ma), (b, mb) in itertools.combinations(base, 2)]
o2 = tier("TIER 2 (pairs of theory-first vetoes)", pairs)
grid = []
for c in [gk.col(c) for c in gk.RAW + gk.MKT] + gk.MATH:
    if c not in y.columns:
        continue
    x = pd.to_numeric(y[c], errors="coerce").values.astype(float)
    if np.isfinite(x).sum() < 40:
        continue
    for qv in (0.15, 0.20, 0.25, 0.33):
        lo, hi = np.nanquantile(x, qv), np.nanquantile(x, 1 - qv)
        with np.errstate(all="ignore"):
            grid.append((f"{c} <= {lo:.4g}  (lowest {qv:.0%})", x <= lo))
            grid.append((f"{c} >= {hi:.4g}  (highest {qv:.0%})", x >= hi))
o3 = tier("TIER 3 (blind quantile grid on every pricing item)", grid)
for nm, o in (("t1x", o1), ("t2", o2), ("t3", o3)):
    if o is not None:
        o.to_csv(rf"D:\ApexOptions\data\research\16nov\agents\a01_greeks\out_s07_{nm}_{BOOK}.csv", index=False)
