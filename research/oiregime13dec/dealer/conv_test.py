"""13 Dec, dealer angle, step 2: which sign convention for the hedgers does the tape support?

    py -3.13 research/oiregime13dec/dealer/conv_test.py disc      (development: discovery days only)
    py -3.13 research/oiregime13dec/dealer/conv_test.py all       (the one frozen run: discovery | held-back)

Outcome y1 = ln( rv_30 / (30 * var_min) )  realized over implied variance of the next 30 minutes (trading-time implied)
        y2 = ac_30 = sum r_t r_t+1 / sum r_t^2 over the next 30 one-minute moves of F
Baseline (the placebo a regime variable must beat): session-to-expiry dummies, hour dummies, expiry-day x hour
dummies, ln(ATM iv).  Then one hedger-gamma variable x is added (standardised on discovery days).
Sampled every 5 minutes; windows touching a feed gap dropped. Uncertainty: bootstrap over days.
"""
import sys
import numpy as np
import pandas as pd
import lib as L

XS = dict(A_ln_gex_tot=lambda s: np.log(s.gex_tot),
          B_cp_share=lambda s: s.gex_cp / s.gex_tot,
          C1_book_share=lambda s: s.gex_C1 / s.gex_tot,
          C2_flow_share=lambda s: s.gex_C2 / s.gex_tot,
          P_ret_sofar=lambda s: (s.F - s.groupby("day").F.transform("first")) / s.F * 100)   # price-only placebo, %


def prep(s):
    s = s.copy()
    g = s.groupby("day").after_gap
    fut_gap = g.transform(lambda a: a[::-1].rolling(31, min_periods=1).max()[::-1])
    s["y1"] = np.log(s.rv_30 / (30 * s.var_min))
    s["y2"] = s.ac_30
    s["hour"] = np.minimum(s.minute // 60, 5)
    for k, f in XS.items():
        s[k] = f(s)
    s = s[(s.minute % 5 == 0) & (s.minute >= 5) & (s.minute <= 345) & (fut_gap == 0)]
    s = s[np.isfinite(s.y1) & np.isfinite(s.y2) & np.isfinite(s.atm_iv) & (s.gex_tot > 0)]
    return s


EXTRA = []


def base_matrix(s):
    cols = [np.ones(len(s)), np.log(s.atm_iv.values)] + [s[c].values for c in EXTRA]
    for v in range(1, 5):
        cols.append((s.sess_left.values == v) * 1.0)
    for h in range(1, 6):
        cols.append((s.hour.values == h) * 1.0)
        cols.append(((s.hour.values == h) & s.expiry_day.values) * 1.0)
    return np.column_stack(cols)


def coef(s, x, y):
    B = base_matrix(s)
    X = np.column_stack([B, s[x].values])
    ok = np.isfinite(X).all(1) & np.isfinite(s[y].values)
    b = np.linalg.lstsq(X[ok], s[y].values[ok], rcond=None)[0]
    return b[-1]


def resid(s, col):
    B = base_matrix(s)
    v = s[col].values
    ok = np.isfinite(v)
    b = np.linalg.lstsq(B[ok], v[ok], rcond=None)[0]
    return v - B @ b


def shuffle_p(s, x, y, n=300, seed=3):
    """day-shuffle placebo: every day gets the x path of another day with the same sessions-to-expiry (same minute);
    returns the share of shuffles whose |coef| is at least the real one"""
    rng = np.random.default_rng(seed)
    real = abs(coef(s, x, y))
    piv = {d: g.set_index("minute")[x] for d, g in s.groupby("day")}
    sl = s.groupby("day").sess_left.first()
    hit = tot = 0
    for _ in range(n):
        t = s.copy()
        new = []
        for d, g in t.groupby("day", sort=False):
            pool = [o for o in sl.index[sl == sl[d]] if o != d]
            if not pool:
                new.append(g[x].values)
                continue
            o = pool[rng.integers(len(pool))]
            new.append(piv[o].reindex(g.minute.values).values)
        t[x] = np.concatenate(new)
        t = t[np.isfinite(t[x])]
        tot += 1
        hit += abs(coef(t, x, y)) >= real
    return hit / tot


def table(s, tag):
    out = []
    for x in XS:
        for y in ("y1", "y2"):
            pt, lo, hi = L.boot_days(s, lambda d: coef(d, x, y), n=600)
            shp = shuffle_p(s, x, y) if tag.endswith("/normal") or tag.endswith("/all") else np.nan
            # per-day slope of residual y on residual x (within the day), then a sign test
            rx, ry = resid(s, x), resid(s, y)
            t = pd.DataFrame(dict(day=s.day.values, rx=rx, ry=ry)).dropna()
            sl = t.groupby("day").apply(lambda g: np.polyfit(g.rx, g.ry, 1)[0] if g.rx.std() > 0 else np.nan)
            k, n, p = L.sign_test(sl.values)
            out.append(dict(set=tag, x=x, y=y, n_days=s.day.nunique(), n_obs=len(s), coef_per_sd=pt, lo=lo, hi=hi,
                            days_pos=k, days_n=n, sign_p=p, shuffle_p=shp))
    return pd.DataFrame(out)


def r2_add(disc, held, x, y):
    """extra R2 from x beyond the baseline: in sample on discovery, and out of sample on held-back with the discovery fit"""
    res = {}
    Bd, Bh = base_matrix(disc), base_matrix(held)
    Xd, Xh = np.column_stack([Bd, disc[x]]), np.column_stack([Bh, held[x]])
    yd, yh = disc[y].values, held[y].values
    b0 = np.linalg.lstsq(Bd, yd, rcond=None)[0]
    b1 = np.linalg.lstsq(Xd, yd, rcond=None)[0]
    for nm, B, X, yy in (("disc", Bd, Xd, yd), ("held", Bh, Xh, yh)):
        e0, e1 = yy - B @ b0, yy - X @ b1
        res[nm] = 1 - (e1 ** 2).sum() / (e0 ** 2).sum()
    return res


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "disc"
    s = prep(pd.read_parquet(L.HERE + "/state.parquet"))
    disc = s[s.day <= L.DISCOVERY_LAST].copy()
    mu = {x: (disc[x].mean(), np.nanstd(resid(disc, x))) for x in XS}     # unit = one sd of x AFTER the baseline
    for x in XS:
        s[x] = (s[x] - mu[x][0]) / mu[x][1]
    disc = s[s.day <= L.DISCOVERY_LAST]
    held = s[s.day > L.DISCOVERY_LAST]
    pd.set_option("display.width", 220)
    T = []
    for nm, d in (("disc", disc), ("held", held)):
        if nm == "held" and which != "all":
            continue
        for sub, dd in (("all", d), ("normal", d[~d.expiry_day]), ("expiry", d[d.expiry_day])):
            T.append(table(dd, f"{nm}/{sub}"))
    T = pd.concat(T)
    print(T.round(4).to_string(index=False))
    # does the call-minus-put share survive the price-only control (the day's return so far)?
    EXTRA.append("P_ret_sofar")
    for nm, d in (("disc", disc), ("held", held)):
        if nm == "held" and which != "all":
            continue
        dd = d[~d.expiry_day]
        for y in ("y1", "y2"):
            pt, lo, hi = L.boot_days(dd, lambda q: coef(q, "B_cp_share", y), n=600)
            print(f"{nm}/normal B_cp_share with the day's return so far in the baseline: {y} coef {pt:.4f} [{lo:.4f}, {hi:.4f}]")
    EXTRA.clear()
    if which == "all":
        T.to_csv(L.HERE + "/conv_test.csv", index=False)
        for x in XS:
            for y in ("y1", "y2"):
                print(x, y, "extra R2 beyond baseline", {k: round(v, 4) for k, v in r2_add(disc, held, x, y).items()})
    # raw description on discovery
    print("\nbaseline-free description, discovery: mean y by tercile of x (terciles cut on discovery)")
    for x in XS:
        q = disc[x].quantile([1 / 3, 2 / 3]).values
        for nm, d in (("disc", disc), ("held", held)):
            if nm == "held" and which != "all":
                continue
            b = np.digitize(d[x], q)
            g = d.groupby(b).agg(n=("y1", "size"), days=("day", "nunique"), rv_iv=("y1", lambda v: np.exp(v.mean())),
                                 ac=("y2", "mean"), eff=("eff_30", "mean"))
            print(x, nm); print(g.round(3).to_string())
