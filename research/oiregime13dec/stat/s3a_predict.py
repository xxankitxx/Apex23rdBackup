"""Step 3a: does the OI-money state at minute m predict what the index does NEXT beyond what its own history predicts?

    py -3.13 research/oiregime13dec/stat/s3a_predict.py            # discovery days only (development)
    py -3.13 research/oiregime13dec/stat/s3a_predict.py --held     # frozen run, adds the held-back columns

Nested models, sample = every 5th minute from 09:50, complete cases, feed-gap minutes dropped:
  BASE  = 17 price-only features (features.PRICE);  FULL = BASE + 30 OI-money variables;  OI = the 30 alone.
Ridge (penalty by leave-one-day-out on discovery days) for move_15/30/60, log range_30, eff_30; ridge-logistic for the sign.
Placebo: FULL with the OI block of ANOTHER day of the same kind at the same minute (20 derangements).
Per-variable tests (ledger family A): partial effect of each OI variable given BASE, day-clustered.
"""
import warnings; warnings.filterwarnings("ignore")
from lib import *
from features import *
from s2_oistate import VARS
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor

HELD = "--held" in sys.argv
ALPH = [1.0, 10.0, 30.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0]
OUTC = ["move_15_s", "move_30_s", "move_60_s", "lrange_30_s", "eff_30"]
T = table()
T = T[(T.minute >= 35) & (T.minute % 5 == 0) & ~T.after_gap].copy()
T = T.dropna(subset=VARS + PRICE)
KINDS = {"normal": ~T.expiry_day, "expiry": T.expiry_day, "all": T.expiry_day | ~T.expiry_day}
print("rows after masks:", len(T), " days:", T.groupby(["disc", "expiry_day"]).day.nunique().to_dict())


def per_day(v, days):
    return pd.Series(v).groupby(np.asarray(days)).mean()


def nested(kind, y, rng):
    S = T[KINDS[kind] & T[y].notna()]
    D, H = S[S.disc], S[~S.disc]
    out = dict(kind=kind, outcome=y, n_disc=len(D), d_disc=D.day.nunique(), n_held=len(H), d_held=H.day.nunique())
    blocks = {"BASE": PRICE, "FULL": PRICE + VARS, "OI": VARS}
    pred_cv, pred_h, e0_cv, e0_h = {}, {}, None, None
    yd, yh = D[y].values, H[y].values
    dd, dh = D.day.values, H.day.values
    # benchmark: the mean of the other discovery days / of all discovery days
    mu_cv = np.array([yd[dd != d].mean() for d in dd]) if len(D) else None
    for nm, cols in blocks.items():
        mu, sd = zfit(D[cols].values); Xd = (D[cols].values - mu) / sd
        a, p = ridge_lodo(Xd, yd, dd, ALPH); pred_cv[nm] = p; out[f"alpha_{nm}"] = a
        if HELD:
            b, c = ridge_fit(Xd, yd, a); pred_h[nm] = ((H[cols].values - mu) / sd) @ b + c
    res = {}
    for nm in blocks:
        res[f"r2cv_{nm}"] = 1 - ((yd - pred_cv[nm]) ** 2).sum() / ((yd - mu_cv) ** 2).sum()
        if HELD: res[f"r2held_{nm}"] = 1 - ((yh - pred_h[nm]) ** 2).sum() / ((yh - yd.mean()) ** 2).sum()
    # the nested gain: per-day mean of (squared error BASE - squared error FULL), in units of the outcome variance
    g = per_day((yd - pred_cv["BASE"]) ** 2 - (yd - pred_cv["FULL"]) ** 2, dd) / yd.var()
    ct = cluster_t(g.values); res.update(gain_cv=ct["mean"], gain_cv_se=ct["se"], gain_cv_p=ct["p"], gain_cv_pos=ct["pos"],
                                         gain_cv_mde=mde(g.std(ddof=1), len(g)))
    if HELD:
        g = per_day((yh - pred_h["BASE"]) ** 2 - (yh - pred_h["FULL"]) ** 2, dh) / yd.var()
        ct = cluster_t(g.values); lo, hi = boot_days(g.values)
        res.update(gain_held=ct["mean"], gain_held_se=ct["se"], gain_held_p=ct["p"], gain_held_pos=ct["pos"], gain_held_lo=lo, gain_held_hi=hi,
                   gain_held_mde=mde(g.std(ddof=1), len(g)))
    # placebo: the OI block of another day (same kind, same minute)
    pl_cv, pl_h = [], []
    key = S.set_index(["day", "minute"])[VARS]
    for rep in range(20):
        def swap(X):
            days = sorted(X.day.unique())
            if len(days) < 2: return None
            while True:
                perm = rng.permutation(len(days))
                if (perm != np.arange(len(days))).all(): break
            mp = dict(zip(days, [days[i] for i in perm]))
            ix = pd.MultiIndex.from_arrays([X.day.map(mp).values, X.minute.values])
            Z = X.copy(); Z[VARS] = key.reindex(ix).values
            return Z.dropna(subset=VARS)
        Dp = swap(D)
        if Dp is None or len(Dp) < 50: break
        ydp, ddp = Dp[y].values, Dp.day.values
        cols = PRICE + VARS; mu, sd = zfit(Dp[cols].values); Xd = (Dp[cols].values - mu) / sd
        a, p = ridge_lodo(Xd, ydp, ddp, ALPH)
        mub, sdb = zfit(Dp[PRICE].values); Xb = (Dp[PRICE].values - mub) / sdb
        ab, pb = ridge_lodo(Xb, ydp, ddp, ALPH)
        pl_cv.append((per_day((ydp - pb) ** 2 - (ydp - p) ** 2, ddp) / ydp.var()).mean())
        if HELD:
            Hp = swap(H)
            if Hp is not None and len(Hp) > 20:
                b, c = ridge_fit(Xd, ydp, a); bb, cb = ridge_fit(Xb, ydp, ab)
                yhp = Hp[y].values
                e1 = yhp - (((Hp[cols].values - mu) / sd) @ b + c); e0 = yhp - (((Hp[PRICE].values - mub) / sdb) @ bb + cb)
                pl_h.append((per_day(e0 ** 2 - e1 ** 2, Hp.day.values) / ydp.var()).mean())
    if pl_cv: res.update(placebo_cv=np.mean(pl_cv), placebo_cv_hi=np.max(pl_cv))
    if pl_h: res.update(placebo_held=np.mean(pl_h), placebo_held_lo=np.min(pl_h), placebo_held_hi=np.max(pl_h))
    out.update(res)
    return out


def direction(kind, h):
    y = f"move_{h}"
    S = T[KINDS[kind] & T[y].notna() & (T[y] != 0)]
    D, H = S[S.disc], S[~S.disc]
    yd, yh = (D[y] > 0).astype(int).values, (H[y] > 0).astype(int).values
    dd, dh = D.day.values, H.day.values
    out = dict(kind=kind, outcome=f"up_{h}", n_disc=len(D), d_disc=D.day.nunique(), n_held=len(H), d_held=H.day.nunique())
    cv, hp = {}, {}
    for nm, cols in {"BASE": PRICE, "FULL": PRICE + VARS}.items():
        mu, sd = zfit(D[cols].values); Xd = (D[cols].values - mu) / sd
        best = None
        for C in (0.001, 0.003, 0.01, 0.03, 0.1):
            p = np.zeros(len(yd))
            for d in np.unique(dd):
                te = dd == d
                p[te] = LogisticRegression(C=C, max_iter=500).fit(Xd[~te], yd[~te]).predict_proba(Xd[te])[:, 1]
            ll = -(yd * np.log(p) + (1 - yd) * np.log(1 - p))
            if best is None or ll.mean() < best[0]: best = (ll.mean(), C, ll, p)
        cv[nm] = best; out[f"C_{nm}"] = best[1]; out[f"llcv_{nm}"] = best[0]; out[f"hitcv_{nm}"] = ((best[3] > 0.5) == yd).mean()
        if HELD:
            p = LogisticRegression(C=best[1], max_iter=500).fit(Xd, yd).predict_proba((H[cols].values - mu) / sd)[:, 1]
            ll = -(yh * np.log(p) + (1 - yh) * np.log(1 - p)); hp[nm] = (ll, p)
            out[f"llheld_{nm}"] = ll.mean(); out[f"hitheld_{nm}"] = ((p > 0.5) == yh).mean()
    out["ll_coin"] = np.log(2)
    g = per_day(cv["BASE"][2] - cv["FULL"][2], dd); ct = cluster_t(g.values)
    out.update(llgain_cv=ct["mean"], llgain_cv_se=ct["se"], llgain_cv_p=ct["p"], llgain_cv_mde=mde(g.std(ddof=1), len(g)))
    g = per_day(((cv["FULL"][3] > 0.5) == yd).astype(float) - ((cv["BASE"][3] > 0.5) == yd), dd); ct = cluster_t(g.values)
    out.update(hitgain_cv=ct["mean"], hitgain_cv_se=ct["se"], hitgain_cv_mde=mde(g.std(ddof=1), len(g)))
    if HELD:
        g = per_day(hp["BASE"][0] - hp["FULL"][0], dh); ct = cluster_t(g.values); lo, hi = boot_days(g.values)
        out.update(llgain_held=ct["mean"], llgain_held_se=ct["se"], llgain_held_p=ct["p"], llgain_held_lo=lo, llgain_held_hi=hi, llgain_held_mde=mde(g.std(ddof=1), len(g)))
        g = per_day(((hp["FULL"][1] > 0.5) == yh).astype(float) - ((hp["BASE"][1] > 0.5) == yh), dh); ct = cluster_t(g.values); lo, hi = boot_days(g.values)
        out.update(hitgain_held=ct["mean"], hitgain_held_se=ct["se"], hitgain_held_lo=lo, hitgain_held_hi=hi, hitgain_held_mde=mde(g.std(ddof=1), len(g)))
    return out


def per_variable():
    """family A: y ~ BASE + one OI variable. Frisch-Waugh on discovery days; score a day = sum of x~ y~;
    t = mean(score)/se over days. Held-back: residuals with the DISCOVERY coefficients, same score, same test."""
    rows = []
    for kind in ("normal", "expiry"):
        for y in OUTC:
            S = T[KINDS[kind] & T[y].notna()]
            D, H = S[S.disc], S[~S.disc]
            mu, sd = zfit(D[PRICE].values)
            A = np.c_[np.ones(len(D)), (D[PRICE].values - mu) / sd]; Ah = np.c_[np.ones(len(H)), (H[PRICE].values - mu) / sd]
            by = np.linalg.lstsq(A, D[y].values, rcond=None)[0]
            ry, ryh = D[y].values - A @ by, H[y].values - Ah @ by
            for v in VARS:
                m0, s0 = D[v].mean(), D[v].std()
                x, xh = (D[v].values - m0) / s0, (H[v].values - m0) / s0
                bx = np.linalg.lstsq(A, x, rcond=None)[0]
                rx, rxh = x - A @ bx, xh - Ah @ bx
                sc = pd.Series(rx * ry).groupby(D.day.values).sum()
                ct = cluster_t(sc.values)
                beta = (rx * ry).sum() / (rx * rx).sum()
                pr = np.corrcoef(rx, ry)[0, 1]
                # detectable partial correlation: the mean day score that a t test on these days would catch 80 % of the time
                mde_r = mde(sc.std(ddof=1), len(sc)) * len(sc) / np.sqrt((rx * rx).sum() * (ry * ry).sum())
                row = dict(family="A", kind=kind, outcome=y, var=v, d_disc=len(sc), n_disc=len(D), beta=beta, partial_r=pr, t_disc=ct["t"], p_disc=ct["p"],
                           pos_days_disc=ct["pos"], mde_partial_r=mde_r, x_r2_on_price=1 - (rx * rx).sum() / (x * x).sum())
                if HELD and len(H):
                    sh = pd.Series(rxh * ryh).groupby(H.day.values).sum() * np.sign(beta)
                    ch = cluster_t(sh.values)
                    from scipy import stats
                    row.update(d_held=len(sh), partial_r_held=np.corrcoef(rxh, ryh)[0, 1], t_held_signed=ch["t"],
                               p_held_one_sided=stats.t.sf(ch["t"], ch["n"] - 1) if np.isfinite(ch["t"]) else np.nan, pos_days_held=ch["pos"])
                rows.append(row)
    return pd.DataFrame(rows)


def boosted():
    rows = []
    for y in ("move_30_s", "lrange_30_s", "eff_30"):
        S = T[KINDS["normal"] & T[y].notna()]; D, H = S[S.disc], S[~S.disc]
        r = dict(outcome=y)
        for nm, cols in {"BASE": PRICE, "FULL": PRICE + VARS}.items():
            p = np.zeros(len(D))
            for f in range(6):
                te = np.isin(D.day.values, sorted(D.day.unique())[f::6])
                p[te] = HistGradientBoostingRegressor(max_depth=3, max_iter=150, learning_rate=0.03, min_samples_leaf=40, random_state=0).fit(D[cols].values[~te], D[y].values[~te]).predict(D[cols].values[te])
            r[f"r2cv_{nm}"] = 1 - ((D[y].values - p) ** 2).sum() / ((D[y].values - D[y].mean()) ** 2).sum()
            if HELD:
                ph = HistGradientBoostingRegressor(max_depth=3, max_iter=150, learning_rate=0.03, min_samples_leaf=40, random_state=0).fit(D[cols].values, D[y].values).predict(H[cols].values)
                r[f"r2held_{nm}"] = 1 - ((H[y].values - ph) ** 2).sum() / ((H[y].values - D[y].mean()) ** 2).sum()
        rows.append(r)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    pd.set_option("display.width", 280); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
    rng = np.random.default_rng(31)
    tag = "held" if HELD else "disc"
    N = pd.DataFrame([nested(k, y, rng) for k in ("normal", "expiry", "all") for y in OUTC])
    N.to_csv(os.path.join(HERE, f"s3a_nested_{tag}.csv"), index=False)
    print("\nNESTED RIDGE. r2cv = leave-one-day-out R2 on discovery days; gain = fall in squared error BASE -> FULL as a share of outcome variance (day-clustered); placebo = same with another day's OI")
    print(N.round(4).T.to_string())
    Dr = pd.DataFrame([direction(k, h) for k in ("normal", "expiry", "all") for h in (15, 30, 60)])
    Dr.to_csv(os.path.join(HERE, f"s3a_direction_{tag}.csv"), index=False)
    print("\nDIRECTION (ridge-logistic). ll = log-loss (coin = 0.6931); gain = BASE - FULL, per day")
    print(Dr.round(4).T.to_string())
    B = boosted(); B.to_csv(os.path.join(HERE, f"s3a_boosted_{tag}.csv"), index=False)
    print("\nBOOSTED TREES (depth 3, one setting, normal days): 6-fold-by-day R2 on discovery" + (", then held-back" if HELD else ""))
    print(B.round(4).to_string(index=False))
    A = per_variable()
    A["q_bh"], A["carried"] = bh(A.p_disc.values, 0.10)
    A.to_csv(os.path.join(HERE, f"s3a_pervar_{tag}.csv"), index=False)
    print(f"\nPER-VARIABLE (family A): {len(A)} tests; p<0.05 on discovery: {(A.p_disc < 0.05).sum()} (expected by chance {0.05 * len(A):.0f}); BH q<=0.10 within the family: {A.carried.sum()}")
    print("median detectable partial correlation (80 % power):", A.groupby("kind").mde_partial_r.median().round(3).to_dict())
    print(A.sort_values("p_disc").head(30).round(4).to_string(index=False))
