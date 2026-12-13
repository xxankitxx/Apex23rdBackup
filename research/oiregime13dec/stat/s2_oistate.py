"""Step 2: the open-interest MONEY state vector, minute by minute, with causal standardisation.

    py -3.13 research/oiregime13dec/stat/s2_oistate.py

Out: oi_state.parquet (day, minute, raw variables, z_<name> standardised on EARLIER days only),
     s2_out.txt (distributions, persistence, principal components).
Every variable uses only values at or before minute m. rem = F x atm_iv x sqrt(T) is the remaining expected move to
expiry in index points (T floored at 30 minutes; atm_iv = Black-76 volatility of the strike nearest F, India VIX if missing).
"""
from lib import *

W = (15, 30)
T_FLOOR = 30 / (365 * 24 * 60)
LEVELS = ["mp_gap", "pain_tilt", "wpnl_imb", "cwall_d", "pwall_d", "gam", "pcr_oi", "pcr_worth", "basis_dev", "fwd_dev"]
CHG = ["d_worth_c", "d_worth_p", "d_oi_c", "d_oi_p", "d_cc", "d_pc", "d_mi", "d_mp", "foi", "foi_signed"]
VARS = LEVELS + [f"{c}_{w}" for w in W for c in CHG]
UNITS = {
    "mp_gap": "(F - maxpain) / rem; remaining expected moves, + = index above the least-payout level",
    "pain_tilt": "pain_slope / (oi_call + oi_put); net share of all OI already in the money, calls minus puts (-1..1)",
    "wpnl_imb": "(wpnl_call - wpnl_put) / (worth_call + worth_put); writers' mark-to-market gain, calls minus puts, per rupee of standing premium (MODELLED cost book)",
    "cwall_d": "cwall_dist / rem; distance up to the largest call OI, remaining expected moves",
    "pwall_d": "pwall_dist / rem; distance down to the largest put OI, remaining expected moves",
    "gam": "(gamma_call + gamma_put) x rem / (oi_call + oi_put); delta that changes hands per remaining expected move, per unit of OI (Black-76, modelled)",
    "pcr_oi": "ln(oi_put / oi_call)",
    "pcr_worth": "ln(worth_put / worth_call)",
    "basis_dev": "basis - median of the day's basis so far; index points",
    "fwd_dev": "fwd_minus_spot - median of the day's so far; index points",
    "d_worth_c": "ln worth_call[m] - ln worth_call[m-w]",
    "d_worth_p": "ln worth_put[m] - ln worth_put[m-w]",
    "d_oi_c": "ln oi_call[m] - ln oi_call[m-w]",
    "d_oi_p": "ln oi_put[m] - ln oi_put[m-w]",
    "d_cc": "(c_centroid[m] - c_centroid[m-w]) / rem",
    "d_pc": "(p_centroid[m] - p_centroid[m-w]) / rem",
    "d_mi": "((money_in_call - money_in_put)[m] - same[m-w]) / (worth_call + worth_put)[m]; net premium attached to new OI, calls minus puts",
    "d_mp": "(maxpain[m] - maxpain[m-w]) / rem",
    "foi": "ln fut_oi[m] - ln fut_oi[m-w]",
    "foi_signed": "foi x sign(fut[m] - fut[m-w]); + = OI built with the move or shed against it",
}


def atm_iv(day, F):
    p = np.load(os.path.join(OUT, f"panel_{day}.npz"), allow_pickle=True)
    K, iv = p["K"].astype(float), p["iv"]
    out = np.full(len(F), np.nan)
    for i in range(len(F)):
        if np.isfinite(F[i]) and np.isfinite(iv[i]).any():
            j = int(np.argmin(np.abs(K - F[i])))
            out[i] = iv[i, j]
    return out


def build():
    m = load_minute()
    parts = []
    for day, g in m.groupby("day", sort=True):
        g = g.copy()
        iv = atm_iv(day, g.F.values)
        iv = np.where(np.isfinite(iv) & (iv > 0.03) & (iv < 1.0), iv, np.nan)
        g["atm_iv"] = pd.Series(iv, index=g.index).ffill().fillna(g.vix / 100)
        g["rem"] = g.F * g.atm_iv * np.sqrt(np.maximum(g.T_years, T_FLOOR))
        bad = g.F_raw_nan | (g.chain_age_s > 200) | (g.minute < 5)       # stale chain or the first 5 minutes (chain still arriving)
        oi_t = g.oi_call + g.oi_put
        w_t = (g.worth_call + g.worth_put).where(g.worth_call > 0)
        o = pd.DataFrame(index=g.index)
        o["mp_gap"] = (g.F - g.maxpain) / g.rem
        o["pain_tilt"] = g.pain_slope / oi_t
        o["wpnl_imb"] = (g.wpnl_call - g.wpnl_put) / w_t
        o["cwall_d"] = g.cwall_dist / g.rem
        o["pwall_d"] = g.pwall_dist / g.rem
        o["gam"] = (g.gamma_call + g.gamma_put) * g.rem / oi_t
        o["pcr_oi"] = np.log(g.oi_put / g.oi_call)
        o["pcr_worth"] = np.log(g.worth_put.where(g.worth_put > 0) / g.worth_call.where(g.worth_call > 0))
        o["basis_dev"] = g.basis - g.basis.expanding().median()
        o["fwd_dev"] = g.fwd_minus_spot - g.fwd_minus_spot.expanding().median()
        o[bad.values] = np.nan
        mi = g.money_in_call - g.money_in_put
        gap = g.after_gap.astype(float)
        for w in W:
            c = pd.DataFrame(index=g.index)
            lw = lambda s: np.log(s.where(s > 0)) - np.log(s.where(s > 0)).shift(w)
            c[f"d_worth_c_{w}"] = lw(g.worth_call); c[f"d_worth_p_{w}"] = lw(g.worth_put)
            c[f"d_oi_c_{w}"] = lw(g.oi_call); c[f"d_oi_p_{w}"] = lw(g.oi_put)
            c[f"d_cc_{w}"] = (g.c_centroid - g.c_centroid.shift(w)) / g.rem
            c[f"d_pc_{w}"] = (g.p_centroid - g.p_centroid.shift(w)) / g.rem
            c[f"d_mi_{w}"] = (mi - mi.shift(w)) / w_t
            c[f"d_mp_{w}"] = (g.maxpain - g.maxpain.shift(w)) / g.rem
            c[f"foi_{w}"] = lw(g.fut_oi)
            c[f"foi_signed_{w}"] = c[f"foi_{w}"] * np.sign(g.fut - g.fut.shift(w))
            # a change is masked when its window starts before minute 5, ends in or just after a feed gap, or either end has a stale chain
            badc = bad | bad.shift(w).fillna(True) | (gap.rolling(w + 1, min_periods=1).max() > 0)
            c[badc.values] = np.nan
            fo = [f"foi_{w}", f"foi_signed_{w}"]                         # futures OI does not depend on the chain snapshot
            c.loc[:, fo] = np.c_[lw(g.fut_oi), lw(g.fut_oi) * np.sign(g.fut - g.fut.shift(w))]
            c.loc[(gap.rolling(w + 1, min_periods=1).max() > 0).values | (g.minute < w + 1).values, fo] = np.nan
            o = pd.concat([o, c], axis=1)
        o = o[VARS].replace([np.inf, -np.inf], np.nan)
        parts.append(pd.concat([g[["day", "minute", "F", "expiry_day", "disc", "after_gap", "atm_iv", "rem", "T_years"]], o], axis=1))
    s = pd.concat(parts)
    # causal standardisation: median and 1.4826 x MAD of all EARLIER days (at least 3); raw clipped to +-6 robust sd
    days = sorted(s.day.unique())
    for v in VARS:
        z = pd.Series(np.nan, index=s.index)
        for i, d in enumerate(days):
            if i < 3: continue
            prev = s.loc[s.day < d, v].dropna()
            med = prev.median(); mad = 1.4826 * (prev - med).abs().median()
            if not mad > 0: mad = prev.std()
            z[s.day == d] = ((s.loc[s.day == d, v] - med) / mad).clip(-6, 6)
        s["z_" + v] = z
    return s


def half_life(x_by_day, maxlag=180):
    """pooled within-day autocorrelation (deviation from the day mean); first lag with acf < 0.5 and < 1/e"""
    num = np.zeros(maxlag + 1); den = 0.0
    for x in x_by_day:
        x = x - np.nanmean(x)
        ok = np.isfinite(x)
        den += np.nansum(x * x) / max(ok.sum(), 1)
        for L in range(1, maxlag + 1):
            p = x[L:] * x[:-L]
            if np.isfinite(p).sum() > 20: num[L] += np.nanmean(p)
    ac = num / den
    h = next((L for L in range(1, maxlag + 1) if ac[L] < 0.5), maxlag)
    e = next((L for L in range(1, maxlag + 1) if ac[L] < 1 / np.e), maxlag)
    return ac, h, e


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 50)
    s = build()
    s.to_parquet(os.path.join(HERE, "oi_state.parquet"))
    print("rows", len(s), " share of minutes with every variable present:", s[VARS].notna().all(1).mean().round(3))
    print("\nUNITS"); [print(f"  {k}: {v}") for k, v in UNITS.items()]
    print("\nDistributions (raw units), discovery days, normal and expiry days apart: 5 %, 25 %, median, 75 %, 95 %, share missing")
    for nm, sel in (("normal", s.disc & ~s.expiry_day), ("expiry", s.disc & s.expiry_day)):
        q = s.loc[sel, VARS].quantile([.05, .25, .5, .75, .95]).T
        q["missing"] = s.loc[sel, VARS].isna().mean()
        q["between_day_share"] = [s.loc[sel].groupby("day")[v].mean().var() / s.loc[sel, v].var() for v in VARS]
        print(nm, f"({s.loc[sel].day.nunique()} days)"); print(q.round(4).to_string())
    print("\nPersistence within the day (discovery days): autocorrelation at 5/15/30/60 minutes; minutes until it falls below 0.5 and below 1/e")
    rows = []
    for v in VARS:
        for nm, sel in (("normal", s.disc & ~s.expiry_day), ("expiry", s.disc & s.expiry_day)):
            ac, h, e = half_life([g[v].values for _, g in s[sel].groupby("day")])
            rows.append(dict(var=v, days=nm, ac5=ac[5], ac15=ac[15], ac30=ac[30], ac60=ac[60], below_half=h, below_1e=e))
    pr = pd.DataFrame(rows)
    print(pr.pivot(index="var", columns="days", values=["ac15", "ac30", "ac60", "below_half", "below_1e"]).loc[VARS].round(2).to_string())
    pr.to_csv(os.path.join(HERE, "oi_persistence.csv"), index=False)
    # principal components on discovery days (frozen), three views
    d = s[s.disc].copy()
    def pca(X, label, names):
        X = X.dropna()
        Z = (X - X.mean()) / X.std()
        ev, evec = np.linalg.eigh(np.corrcoef(Z.values.T))
        o = np.argsort(ev)[::-1]; ev = ev[o]; evec = evec[:, o]
        sh = ev / ev.sum()
        pr_ = ev.sum() ** 2 / (ev ** 2).sum()
        print(f"\nPCA {label}: {len(X)} minutes, {len(names)} variables. variance shares {np.round(sh[:8], 3).tolist()}; cumulative {np.round(np.cumsum(sh)[:8], 3).tolist()}")
        print(f"  components for 80 % / 90 %: {np.searchsorted(np.cumsum(sh), .8) + 1} / {np.searchsorted(np.cumsum(sh), .9) + 1}; participation ratio (effective dimensions) {pr_:.1f}")
        for j in range(4):
            top = np.argsort(-np.abs(evec[:, j]))[:6]
            print(f"  PC{j + 1}: " + ", ".join(f"{names[i]} {evec[i, j]:+.2f}" for i in top))
        return ev, evec
    pca(d[VARS], "all variables, pooled", VARS)
    dm = d[VARS] - d.groupby("day")[VARS].transform("mean")
    pca(dm, "all variables, WITHIN day (day means removed)", VARS)
    pca(dm[LEVELS], "levels only, within day", LEVELS)
    ch30 = [f"{c}_30" for c in CHG]
    pca(dm[ch30], "30-minute changes only, within day", ch30)
    # how much of each variable is the index's own path restated? R2 on price-path features, within day
    pc = pd.read_parquet(os.path.join(HERE, "price_causal.parquet")) if os.path.exists(os.path.join(HERE, "price_causal.parquet")) else None
    d["ret15"] = d.groupby("day").F.diff(15) / d.rem; d["ret30"] = d.groupby("day").F.diff(30) / d.rem
    d["from_open"] = (d.F - d.groupby("day").F.transform("first")) / d.rem
    d["tod"] = d.minute / 375
    P = ["ret15", "ret30", "from_open", "tod"]
    print("\nShare of each variable's WITHIN-day variance explained by the index's own path (ret15, ret30, move from open, clock; all / rem), discovery days; corr with ret30")
    rows = []
    for v in VARS:
        x = d[[v] + P + ["day"]].dropna()
        xm = x[[v] + P] - x.groupby("day")[[v] + P].transform("mean")
        A = xm[P].values; y = xm[v].values
        b = np.linalg.lstsq(A, y, rcond=None)[0]
        rows.append(dict(var=v, r2_price=1 - ((y - A @ b) ** 2).sum() / (y ** 2).sum(), corr_ret30=np.corrcoef(xm.ret30, y)[0, 1], corr_from_open=np.corrcoef(xm.from_open, y)[0, 1]))
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "oi_price_share.csv"), index=False)
