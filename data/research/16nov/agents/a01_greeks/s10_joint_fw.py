"""s10: ONE family-wise test over everything searched in s04 and s07 together (3,703 veto conditions on c20_9y's own
trades): in how many shuffled worlds (results shuffled inside each day) does the whole search find a bar-clearing veto
at least as strong as the best real one?  Also the same for the live account's own 103 trades."""
import itertools
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk
import s04_tier1 as T1

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
d = gk.load()


def run(book, n_fw=1000, seed=5):
    y = d[d.book == book].reset_index(drop=True)
    ns = gk.namespace(y)
    ret = y.ret_pct.values.astype(float)
    days = y.day.values
    exp = y.exp.values
    day_ix = [np.where(days == dd)[0] for dd in np.unique(days)]
    base = [(e, gk.block_mask(y, e, ns)) for _, e in T1.ALL]
    items = [("T1", e, m) for e, m in base]
    items += [("T1x", f"expiry day and {e}", m & exp) for e, m in base] + [("T1x", f"normal day and {e}", m & ~exp) for e, m in base]
    items += [("T2", f"{a} and {b}", ma & mb) for (a, ma), (b, mb) in itertools.combinations(base, 2)]
    for c in [gk.col(c) for c in gk.RAW + gk.MKT] + gk.MATH:
        if c not in y.columns:
            continue
        x = pd.to_numeric(y[c], errors="coerce").values.astype(float)
        if np.isfinite(x).sum() < 40:
            continue
        for qv in (0.15, 0.20, 0.25, 0.33):
            lo, hi = np.nanquantile(x, qv), np.nanquantile(x, 1 - qv)
            with np.errstate(all="ignore"):
                items.append(("T3", f"{c} <= {lo:.4g}", x <= lo))
                items.append(("T3", f"{c} >= {hi:.4g}", x >= hi))
    el = [(t, k, m) for t, k, m in items if m.sum() >= 8 and len(set(days[m])) >= 4 and m.sum() <= 0.5 * len(m)]
    M = np.array([m for _, _, m in el], float)
    tiers = np.array([t for t, _, _ in el])
    nb = M.sum(axis=1)

    def stats(r):
        e = np.zeros(len(el)); v = np.zeros(len(el))
        for ix in day_ix:
            k = M[:, ix].sum(axis=1); n = len(ix)
            e += k * r[ix].mean()
            v += k * r[ix].var() * (n - k) / max(n - 1, 1)
        with np.errstate(all="ignore"):
            z = (M @ r - e) / np.sqrt(v)
        mean = (M @ r) / nb
        wins = (M @ (r > 0).astype(float)) / nb
        return z, np.where((mean < 0) & (wins <= 0.36), z, np.inf)
    z, q = stats(ret)
    rng = np.random.default_rng(seed)
    bz = np.empty(n_fw); bq = np.empty(n_fw); bq_t1 = np.empty(n_fw)
    pre = np.isin(tiers, ("T1", "T1x"))
    for j in range(n_fw):
        r = ret.copy()
        for ix in day_ix:
            r[ix] = ret[rng.permutation(ix)]
        z_, q_ = stats(r)
        bz[j], bq[j], bq_t1[j] = np.nanmin(z_), np.nanmin(q_), np.nanmin(q_[pre])
    i = int(np.nanargmin(q))
    print(f"\n{book}: {len(y)} trades; {len(items)} conditions written, {len(el)} eligible")
    print(f"  best bar-clearing veto: '{el[i][1]}' ({el[i][0]}), z {q[i]:.2f}, blocks {int(nb[i])}")
    print(f"  family-wise p over EVERYTHING searched: {float((bq <= q[i] + 1e-12).mean()):.3f}   (shuffled worlds' best bar-clearing z: median {np.median(bq):.2f},"
          f" 5th percentile {np.percentile(bq, 5):.2f})")
    print(f"  family-wise p over the pre-specified tiers only (T1 + T1x, {int(pre.sum())} eligible): {float((bq_t1 <= np.nanmin(q[pre]) + 1e-12).mean()):.3f}"
          f"   (best there: '{el[int(np.where(pre)[0][np.nanargmin(q[pre])])][1]}', z {np.nanmin(q[pre]):.2f})")
    o = pd.DataFrame({"tier": tiers, "veto": [k for _, k, _ in el], "n": nb.astype(int), "z": z.round(2), "bar_z": q.round(2)})
    print(o[np.isfinite(o.bar_z)].sort_values("bar_z").head(10).to_string(index=False))
    for a_name in ("expiry day and opt_iv_chg5 <= -0.5", "w_prem_rv5 <= 1.34", "m_x10_rng15 >= 0.85", "range15 <= 35"):
        hit = o[o.veto == a_name]
        if len(hit):
            zz = float(hit.z.iloc[0])
            print(f"  '{a_name}': z {zz:.2f}; shuffled worlds with ANY eligible veto at least that strong: {float((bz <= zz + 1e-12).mean()):.3f}")


run("c20_9y")
run("conductor")
