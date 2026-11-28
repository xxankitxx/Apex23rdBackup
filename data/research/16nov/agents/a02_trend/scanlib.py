"""scan machinery: candidate yes/no vetoes on photograph items, within-day shuffle p-values, family-wise (max-T) p.

A candidate = (name, scope, python text, mask). mask True = BLOCK. A missing item never blocks.
"""
from common import *

QS = (0.2, 0.25, 0.33, 0.4, 0.5, 0.6, 0.67, 0.75, 0.8)


def nice(v):
    """round a threshold to 2 significant-ish digits so that the rule can be written down."""
    if v == 0 or not np.isfinite(v):
        return float(v)
    a = abs(v)
    if a >= 100:
        return float(round(v, -1))
    if a >= 10:
        return float(round(v))
    if a >= 1:
        return float(round(v, 1))
    return float(round(v, 2))


def scope_mask(g, scope):
    e = g.expiry_day.astype(bool).to_numpy()
    return {"ALL": np.ones(len(g), bool), "EXP": e, "NORM": ~e}[scope]


def candidates(g, items=ITEMS, scopes=("ALL", "EXP", "NORM"), min_block=5):
    """single-item candidates on the trades g. Returns list of dicts(name, item, scope, text, mask)."""
    out = []
    for scope in scopes:
        sm = scope_mask(g, scope)
        for it in items:
            c = "w_" + it
            if c not in g.columns:
                continue
            raw = g[c]
            if it in ("regime",):
                vals = raw.astype(object)
                for v in sorted(set(x for x in vals[sm] if isinstance(x, str))):
                    m = (vals == v).to_numpy() & sm
                    out.append(dict(item=it, scope=scope, text=f'w["{it}"] == "{v}"', mask=m))
                continue
            x = num(raw).to_numpy(dtype=float)
            xs = x[sm & np.isfinite(x)]
            if len(xs) < 10:
                continue
            uniq = np.unique(xs)
            if len(uniq) <= 6:                                   # a flag or a small count: every cut between values
                for v in uniq:
                    m = (x == v) & sm
                    out.append(dict(item=it, scope=scope, text=f'w["{it}"] == {v:g}', mask=m))
                for v in uniq[1:-1]:
                    out.append(dict(item=it, scope=scope, text=f'w["{it}"] <= {v:g}', mask=(x <= v) & sm))
                    out.append(dict(item=it, scope=scope, text=f'w["{it}"] >= {v:g}', mask=(x >= v) & sm))
                continue
            seen = set()
            for q in QS:
                th = nice(float(np.quantile(xs, q)))
                if th in seen:
                    continue
                seen.add(th)
                out.append(dict(item=it, scope=scope, text=f'w["{it}"] < {th:g}', mask=(x < th) & sm))
                out.append(dict(item=it, scope=scope, text=f'w["{it}"] > {th:g}', mask=(x > th) & sm))
    # drop the empty, the tiny and the duplicates (the same set of blocked trades)
    keep, sig = [], set()
    for c in out:
        n = int(c["mask"].sum())
        if n < min_block or n > len(g) - 5:
            continue
        key = (c["scope"], c["mask"].tobytes())
        if key in sig:
            continue
        sig.add(key)
        keep.append(c)
    return keep


def perm_returns(g, n_perm=5000, seed=7):
    """n_perm x N matrix: the returns shuffled within each day (the same as blocking the same number at random in a day)."""
    rng = np.random.default_rng(seed)
    r = g.ret_pct.to_numpy(dtype=float)
    days = g.day.to_numpy()
    R = np.tile(r, (n_perm, 1))
    for d in np.unique(days):
        idx = np.where(days == d)[0]
        if len(idx) < 2:
            continue
        for p in range(n_perm):
            R[p, idx] = r[rng.permutation(idx)]
    return R


def evaluate(g, cands, n_perm=5000, seed=7):
    """table of the candidates with the shuffle p (as lab.veto_test: share of shuffles removing at least as much loss)
    and the family-wise p (max-T over all candidates passed in)."""
    r = g.ret_pct.to_numpy(dtype=float)
    days = g.day.to_numpy()
    M = np.array([c["mask"] for c in cands], dtype=float)            # K x N
    R = perm_returns(g, n_perm, seed)                                # P x N
    S = R @ M.T                                                      # P x K blocked sums under the shuffle
    obs = M @ r
    mu, sd = S.mean(0), S.std(0)
    sd[sd < 1e-9] = np.nan
    z_obs = (obs - mu) / sd
    Z = (S - mu) / sd
    zmin = np.nanmin(Z, axis=1)
    rows = []
    for k, c in enumerate(cands):
        m = c["mask"]
        b = r[m]
        rows.append(dict(scope=c["scope"], item=c["item"], text=c["text"], n=int(m.sum()), days=int(len(set(days[m]))),
                         L=int((b <= 0).sum()), Wn=int((b > 0).sum()), sum=round(float(b.sum()), 1), mean=round(float(b.mean()), 2),
                         kept_mean=round(float(r[~m].mean()), 2), p=round(float((S[:, k] <= obs[k] + 1e-12).mean()), 4),
                         z=round(float(z_obs[k]), 2) if np.isfinite(z_obs[k]) else np.nan,
                         p_fw=round(float((zmin <= z_obs[k] + 1e-12).mean()), 4) if np.isfinite(z_obs[k]) else np.nan))
    return pd.DataFrame(rows)


def bar(t):
    """the README's book-level bar for a veto (the account test is separate)."""
    return (t.n >= 8) & (t.days >= 4) & (t["mean"] < 0) & (t.Wn <= t.n / 3.0 + 1e-9) & (t.p <= 0.05)
