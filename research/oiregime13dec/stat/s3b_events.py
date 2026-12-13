"""Step 3b: does the OI money LEAD the index's change-points, or follow them?

    py -3.13 research/oiregime13dec/stat/s3b_events.py [--held]

Events (from F alone, s1_price): B1 retrospective trend onsets (the pivot where an up or down segment starts);
B2 every zig-zag pivot, those that started a trend against those that did not; B3 causal CUSUM entries;
B4 lead-lag correlations of 5-minute changes. Each OI series is used RAW and as a RESIDUAL: its one-minute change with
the part explained by the index's own one-minute changes (lags 0..10, fitted on discovery days) taken out, re-summed.
A pivot is by construction the end of a move the other way, so only the residual says anything the index has not said.
Paths are in units of the discovery-day standard deviation of that series' 30-minute change, signed by the direction
of the move that follows (d = +1 up, -1 down). Permutation: event times redrawn inside the same day, 2000 times.
"""
import warnings; warnings.filterwarnings("ignore")
from lib import *
from features import table
import s1_price as S1

HELD = "--held" in sys.argv
SER = ["loi_c", "loi_p", "pcr_oi", "lworth_c", "lworth_p", "pcr_worth", "cc", "pc", "mi_net", "mp", "mp_gap", "pain_tilt",
       "wpnl_imb", "lfoi", "basis", "gam", "cwall_dist", "pwall_dist"]
NPERM = 2000
LAGS = 10


def stocks():
    m = load_minute()
    T = table()[["day", "minute", "lvl", "rem", "cus_state", "truth", "move_30", "move_30_s", "move_15_s", "eff_30"]]
    m = m.merge(T, on=["day", "minute"])
    bad = m.F_raw_nan | (m.chain_age_s > 200) | (m.minute < 5)
    X = pd.DataFrame(index=m.index)
    X["loi_c"] = np.log(m.oi_call); X["loi_p"] = np.log(m.oi_put); X["pcr_oi"] = X.loi_p - X.loi_c
    X["lworth_c"] = np.log(m.worth_call.where(m.worth_call > 0)); X["lworth_p"] = np.log(m.worth_put.where(m.worth_put > 0))
    X["pcr_worth"] = X.lworth_p - X.lworth_c
    X["cc"] = m.c_centroid; X["pc"] = m.p_centroid
    X["mi_net"] = (m.money_in_call - m.money_in_put) / 1e7
    X["mp"] = m.maxpain; X["mp_gap"] = (m.F - m.maxpain) / m.rem
    X["pain_tilt"] = m.pain_slope / (m.oi_call + m.oi_put)
    X["wpnl_imb"] = (m.wpnl_call - m.wpnl_put) / (m.worth_call + m.worth_put).where(m.worth_call > 0)
    X["gam"] = (m.gamma_call + m.gamma_put) * m.rem / (m.oi_call + m.oi_put)
    X["cwall_dist"] = m.cwall_dist; X["pwall_dist"] = m.pwall_dist
    X[bad.values] = np.nan
    X["lfoi"] = np.log(m.fut_oi); X["basis"] = m.basis
    X.loc[m.minute < 2, ["lfoi", "basis"]] = np.nan
    X = X.replace([np.inf, -np.inf], np.nan)
    return pd.concat([m[["day", "minute", "F", "r", "lvl", "disc", "expiry_day", "after_gap", "cus_state", "truth", "move_30", "move_30_s", "move_15_s", "eff_30"]], X], axis=1)


def residual_paths(S):
    """RES_<v> = cumulative sum within the day of (one-minute change of v minus its projection on r[t-0..t-10]/lvl);
    coefficients from discovery days, normal and expiry days apart. Returns S with RES_ columns and the R2 table."""
    S = S.copy(); info = []
    z = S.r / S.lvl
    Z = pd.concat([z.groupby(S.day).shift(l).rename(f"l{l}") for l in range(LAGS + 1)], axis=1)
    for v in SER:
        dx = S.groupby("day")[v].diff()
        dx[S.after_gap.values] = np.nan
        res = pd.Series(np.nan, index=S.index)
        for kind, ksel in (("normal", ~S.expiry_day), ("expiry", S.expiry_day)):
            ok = ksel & dx.notna() & Z.notna().all(1)
            fit = ok & S.disc
            A = np.c_[np.ones(fit.sum()), Z[fit].values]; y = dx[fit].values
            lim = np.nanpercentile(np.abs(y), 99.5); yw = np.clip(y, -lim, lim)
            b = np.linalg.lstsq(A, yw, rcond=None)[0]
            e = dx[ok].values - np.c_[np.ones(ok.sum()), Z[ok].values] @ b
            res[ok] = e
            info.append(dict(var=v, kind=kind, r2_one_minute=1 - ((yw - A @ b) ** 2).sum() / ((yw - yw.mean()) ** 2).sum()))
        # where a one-minute residual is missing inside the day the path carries on flat, but windows touching it are dropped later
        S["RES_" + v] = res.fillna(0).groupby(S.day).cumsum().where(S[v].notna())
        S["RESNA_" + v] = res.isna().astype(float)
    return S, pd.DataFrame(info)


def win(x, t, a, b):
    """x[t+b] - x[t+a] for arrays of t inside one day (NaN when out of the day)"""
    n = len(x); i, j = t + a, t + b
    ok = (i >= 0) & (j < n)
    out = np.full(len(t), np.nan); out[ok] = x[j[ok]] - x[i[ok]]
    return out


def events_B1(seg, S, sel_days):
    ev = seg[(seg.kind != "range") & seg.day.isin(sel_days) & (seg.start >= 36) & (seg.start <= 345)]
    return [(q.day, int(q.start), 1 if q.kind == "up" else -1) for q in ev.itertuples()]


def perm_test(S, ev, col, a, b, rng, scale):
    """mean over events of d x (x[t+b]-x[t+a]) / scale; permutation = same number of events a day at random minutes"""
    by = {}
    for d, t, s in ev: by.setdefault(d, []).append((t, s))
    obs, per_day = [], {}
    P = np.zeros(NPERM); cnt = np.zeros(NPERM)
    for d, lst in by.items():
        g = S[S.day == d]
        x = g[col].values
        na = g["RESNA_" + col[4:]].values if col.startswith("RES_") else np.zeros(len(x))
        cna = np.cumsum(np.r_[0, na])
        t = np.array([q[0] for q in lst]); s = np.array([q[1] for q in lst])
        def val(tt):
            w = win(x, tt, a, b)
            i, j = np.clip(tt + a + 1, 0, len(x)), np.clip(tt + b + 1, 0, len(x))
            w[(cna[j] - cna[i]) > 0] = np.nan
            return w
        w = s * val(t) / scale
        obs.extend(w[np.isfinite(w)]); per_day[d] = np.nanmean(w) if np.isfinite(w).any() else np.nan
        tt = rng.integers(36, 346, (NPERM, len(t)))
        wp = (s[None] * val(tt.ravel()).reshape(NPERM, len(t))) / scale
        P += np.nansum(wp, 1); cnt += np.isfinite(wp).sum(1)
    obs = np.array(obs)
    if len(obs) < 5: return None
    pm = P / np.maximum(cnt, 1)
    ct = cluster_t(list(per_day.values()))
    return dict(n_events=len(obs), n_days=ct["n"], mean=obs.mean(), perm_mean=pm.mean(), perm_sd=pm.std(),
                p_perm=(np.abs(pm - pm.mean()) >= abs(obs.mean() - pm.mean())).mean(), t_day=ct["t"], p_day=ct["p"],
                mde=mde(np.nanstd(list(per_day.values()), ddof=1), ct["n"]) if ct["n"] > 2 else np.nan)


if __name__ == "__main__":
    pd.set_option("display.width", 280); pd.set_option("display.max_rows", 600); pd.set_option("display.max_columns", 60)
    rng = np.random.default_rng(77)
    S, R2 = residual_paths(stocks())
    seg = pd.read_csv(os.path.join(HERE, "price_segments.csv"))
    print("How much of each series' ONE-MINUTE change is the index's own last 11 one-minute changes (discovery days):")
    print(R2.pivot(index="var", columns="kind", values="r2_one_minute").loc[SER].round(3).to_string())
    # scale: sd of the 30-minute change on discovery days
    sc = {}
    for v in SER:
        for pre in ("", "RES_"):
            d = S[S.disc].groupby("day")[pre + v].diff(30)
            sc[pre + v] = d.std()
    samples = [("disc", True)] + ([("held", False)] if HELD else [])
    rows, paths = [], []
    for kind in ("normal", "expiry"):
        for nm, isd in samples:
            days = set(S.day[(S.disc == isd) & (S.expiry_day == (kind == "expiry"))])
            ev = events_B1(seg, S, days)
            for v in SER:
                for pre in ("", "RES_"):
                    col = pre + v
                    for (a, b, lab) in ((-30, 0, "pre30"), (-15, 0, "pre15"), (0, 15, "post15"), (0, 30, "post30")):
                        r = perm_test(S, ev, col, a, b, rng, sc[col])
                        if r: rows.append(dict(test="B1", kind=kind, sample=nm, var=v, series="residual" if pre else "raw", window=lab, **r))
                    for k in (-30, -20, -10, -5, 0, 5, 10, 20, 30):
                        vals = []
                        for d, t, s in ev:
                            x = S.loc[S.day == d, col].values
                            if t - 30 >= 0 and t + k < len(x): vals.append(s * (x[t + k] - x[t - 30]) / sc[col])
                        paths.append(dict(kind=kind, sample=nm, var=v, series="residual" if pre else "raw", k=k, mean=np.nanmean(vals) if vals else np.nan, n=int(np.isfinite(vals).sum())))
    B1 = pd.DataFrame(rows); PA = pd.DataFrame(paths)
    # the index itself around the same events (points), to show what a pivot is
    for kind in ("normal", "expiry"):
        days = set(S.day[S.disc & (S.expiry_day == (kind == "expiry"))]); ev = events_B1(seg, S, days)
        pp = {k: np.mean([s * (S.loc[S.day == d, "F"].values[t + k] - S.loc[S.day == d, "F"].values[t]) for d, t, s in ev]) for k in (-30, -15, -5, 5, 15, 30)}
        print(f"\nB1 {kind} discovery: {len(ev)} trend onsets on {len(set(e[0] for e in ev))} days; index path signed by the trend, points from the pivot: " + ", ".join(f"{k:+d}: {v:+.0f}" for k, v in pp.items()))
    # ── B2: pivots that started a trend against pivots that did not (all zig-zag legs) ──
    rows2 = []
    for kind in ("normal", "expiry"):
        for nm, isd in samples:
            recs = []
            for day, g in S[(S.disc == isd) & (S.expiry_day == (kind == "expiry"))].groupby("day"):
                F = g.F.values; s_d = 1.4826 * np.median(np.abs(np.diff(F))); th = S1.C_TH * s_d
                piv = S1.zigzag(F, th)
                for a, b in zip(piv[:-1], piv[1:]):
                    if 36 <= a <= 345: recs.append((day, a, 1 if F[b] > F[a] else -1, abs(F[b] - F[a]) >= S1.K_TR * th))
            for v in SER:
                for lag_lab, a, b in (("pre15", -15, 0), ("post10", 0, 10)):
                    col = "RES_" + v; pd_ = {}
                    for day, t, s, tr in recs:
                        g = S[S.day == day]; x = g[col].values; na = np.cumsum(np.r_[0, g["RESNA_" + v].values])
                        if t + a < 0 or t + b >= len(x) or na[t + b + 1] - na[t + a + 1] > 0 or not np.isfinite(x[t + b] - x[t + a]): continue
                        pd_.setdefault(day, []).append((s * (x[t + b] - x[t + a]) / sc[col], tr))
                    allv = [q for l in pd_.values() for q in l]
                    if len(allv) < 10: continue
                    tv = np.array([q[0] for q in allv]); tl = np.array([q[1] for q in allv])
                    obs = tv[tl].mean() - tv[~tl].mean()
                    pm = np.zeros(NPERM)
                    for i in range(NPERM):
                        lab = np.concatenate([rng.permutation([q[1] for q in l]) for l in pd_.values()])
                        pm[i] = tv[lab].mean() - tv[~lab].mean()
                    rows2.append(dict(test="B2", kind=kind, sample=nm, var=v, series="residual", window=lag_lab, n_events=len(tv), n_trend=int(tl.sum()), n_days=len(pd_),
                                      mean=obs, perm_sd=pm.std(), p_perm=(np.abs(pm) >= abs(obs)).mean(), mde=2.8 * pm.std()))
    B2 = pd.DataFrame(rows2)
    # ── B3: at a causal CUSUM entry, does the residual OI change over the last 15 minutes say whether the move goes on? ──
    rows3 = []
    for kind in ("normal", "expiry"):
        for nm, isd in samples:
            G = S[(S.disc == isd) & (S.expiry_day == (kind == "expiry"))]
            recs = []
            for day, g in G.groupby("day"):
                st = g.cus_state.values; ent = np.where((st != 0) & (np.r_[0, st[:-1]] != st))[0]
                for t in ent:
                    if 36 <= t <= 345 and np.isfinite(g.move_30_s.values[t]): recs.append((day, t, st[t], st[t] * g.move_30_s.values[t]))
            base = cluster_t(pd.Series([q[3] for q in recs]).groupby([q[0] for q in recs]).mean().values)
            rows3.append(dict(test="B3", kind=kind, sample=nm, var="(none: signed move_30 after an entry, sd units)", series="-", window="-", n_events=len(recs), n_days=base["n"], mean=base["mean"], t_day=base["t"], p_day=base["p"]))
            for v in SER:
                col = "RES_" + v; xs, ys, ds = [], [], []
                for day, t, s, y in recs:
                    g = S[S.day == day]; x = g[col].values; na = np.cumsum(np.r_[0, g["RESNA_" + v].values])
                    if na[t + 1] - na[t - 14] > 0 or not np.isfinite(x[t] - x[t - 15]): continue
                    xs.append(s * (x[t] - x[t - 15]) / sc[col]); ys.append(y); ds.append(day)
                if len(xs) < 10: continue
                xs, ys, ds = np.array(xs), np.array(ys), np.array(ds)
                xc, yc = xs - xs.mean(), ys - ys.mean()
                score = pd.Series(xc * yc).groupby(ds).sum(); ct = cluster_t(score.values)
                rows3.append(dict(test="B3", kind=kind, sample=nm, var=v, series="residual", window="pre15", n_events=len(xs), n_days=ct["n"], mean=np.corrcoef(xs, ys)[0, 1],
                                  t_day=ct["t"], p_day=ct["p"], mde=mde(score.std(ddof=1), ct["n"]) * ct["n"] / np.sqrt((xc ** 2).sum() * (yc ** 2).sum()) if ct["n"] > 2 else np.nan))
    B3 = pd.DataFrame(rows3)
    # ── B4: lead-lag of non-overlapping 5-minute changes (per day correlation, then across days) ──
    rows4 = []
    for kind in ("normal", "expiry"):
        for nm, isd in samples:
            G = S[(S.disc == isd) & (S.expiry_day == (kind == "expiry"))]
            for v in SER:
                for pre in ("", "RES_"):
                    cc = {k: [] for k in range(-6, 7)}
                    for day, g in G.groupby("day"):
                        g5 = g[g.minute % 5 == 0]
                        dx = g5[pre + v].diff().values.copy(); df = g5.F.diff().values.copy()
                        bad5 = g.after_gap.rolling(5, min_periods=1).max()[g.minute % 5 == 0].values > 0
                        dx[bad5] = np.nan
                        for k in cc:
                            a = dx[max(0, -k):len(dx) - max(0, k)]; b = df[max(0, k):len(df) - max(0, -k)]
                            ok = np.isfinite(a) & np.isfinite(b)
                            if ok.sum() > 20 and a[ok].std() > 0: cc[k].append(np.corrcoef(a[ok], b[ok])[0, 1])
                    def stat(ks):
                        arr = np.array([cc[k] for k in ks if len(cc[k]) == len(cc[0])])
                        return cluster_t(arr.sum(0)) if len(arr) else dict(mean=np.nan, t=np.nan, p=np.nan, n=0, se=np.nan)
                    c0, lead, lagg = stat([0]), stat([1, 2, 3]), stat([-1, -2, -3])
                    rows4.append(dict(test="B4", kind=kind, sample=nm, var=v, series="residual" if pre else "raw", n_days=c0["n"], corr0=c0["mean"], t0=c0["t"],
                                      oi_leads_sum=lead["mean"], t_lead=lead["t"], p_lead=lead["p"], price_leads_sum=lagg["mean"], t_lag=lagg["t"], p_lag=lagg["p"],
                                      mde_lead=2.8 * lead["se"] if np.isfinite(lead["se"]) else np.nan,
                                      **{f"c{k:+d}": (np.mean(cc[k]) if cc[k] else np.nan) for k in range(-6, 7)}))
    B4 = pd.DataFrame(rows4)
    tag = "held" if HELD else "disc"
    for nm, df in (("B1", B1), ("B1paths", PA), ("B2", B2), ("B3", B3), ("B4", B4)):
        df.to_csv(os.path.join(HERE, f"s3b_{nm}_{tag}.csv"), index=False)
    def show(df, cols, title):
        print("\n" + title); print(df[cols].round(4).to_string(index=False))
    d1 = B1[(B1["sample"] == "disc")]
    show(d1[(d1.kind == "normal") & (d1.window.isin(["pre15", "post15"]))].sort_values(["series", "window", "p_perm"]),
         ["var", "series", "window", "n_events", "n_days", "mean", "perm_sd", "p_perm", "t_day", "p_day", "mde"], "B1 normal days, discovery: signed change before (pre15) and after (post15) a trend onset, in sd of a 30-minute change")
    show(d1[(d1.kind == "expiry") & (d1.window.isin(["pre15", "post15"])) & (d1.series == "residual")].sort_values(["window", "p_perm"]),
         ["var", "series", "window", "n_events", "n_days", "mean", "perm_sd", "p_perm", "t_day", "p_day"], "B1 expiry days, discovery (residual only)")
    show(B2[B2["sample"] == "disc"].sort_values(["kind", "window", "p_perm"]), ["kind", "var", "window", "n_events", "n_trend", "n_days", "mean", "perm_sd", "p_perm", "mde"], "B2 discovery: trend-starting pivots minus other pivots (residual, signed)")
    show(B3[B3["sample"] == "disc"].sort_values(["kind", "p_day"]), ["kind", "var", "n_events", "n_days", "mean", "t_day", "p_day", "mde"], "B3 discovery: at CUSUM entries, correlation of signed residual OI change (last 15 min) with the signed move of the next 30")
    show(B4[(B4["sample"] == "disc") & (B4.kind == "normal")].sort_values(["series", "p_lead"]), ["var", "series", "n_days", "corr0", "t0", "oi_leads_sum", "t_lead", "p_lead", "price_leads_sum", "t_lag", "p_lag", "mde_lead"],
         "B4 normal days, discovery: 5-minute changes. corr0 = same 5 minutes; oi_leads = sum of correlations of the OI change with the index change 5, 10, 15 minutes LATER; price_leads = with the index change 5-15 minutes EARLIER")
    show(B4[(B4["sample"] == "disc") & (B4.kind == "expiry") & (B4.series == "residual")].sort_values(["p_lead"]), ["var", "series", "n_days", "corr0", "oi_leads_sum", "t_lead", "p_lead", "price_leads_sum", "t_lag", "p_lag"], "B4 expiry days, discovery (residual)")
    if HELD:
        print("\n\nHELD-BACK columns are in the s3b_*_held.csv files; s4_ledger.py lines them up against discovery.")
