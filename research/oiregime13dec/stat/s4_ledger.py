"""Step 4: the ledger of every hypothesis tested, Benjamini-Hochberg on the DISCOVERY p-values, held-back beside it.

    py -3.13 research/oiregime13dec/stat/s4_ledger.py

Reads the *_held.csv files of s3a, s3b, s3c (which hold both samples, computed by the same frozen code) and adds the
price-only tests of step 1. A row is CARRIED when its discovery q-value (BH over the whole ledger) is <= 0.10;
CONFIRMED when carried, same sign on held-back days and held-back p < 0.05. Out: ledger.csv, s4_out.txt.
"""
import warnings; warnings.filterwarnings("ignore")
from lib import *
import s1_price as S1

rows = []
def add(family, kind, hyp, stat, sd, nd, pd_, sh=np.nan, nh=np.nan, ph=np.nan, mde_=np.nan):
    rows.append(dict(family=family, kind=kind, hypothesis=hyp, statistic=stat, disc=sd, n_days_disc=nd, p_disc=pd_, held=sh, n_days_held=nh, p_held=ph, mde_disc=mde_))

# ── S: price-only (step 1) ──
m = load_minute(); pc = pd.read_parquet(os.path.join(HERE, "price_causal.parquet")); m = m.merge(pc[["day", "minute", "z", "cus_state"]], on=["day", "minute"])
P = json.load(open(os.path.join(HERE, "price_params.json")))
res = {}
for nm, sel in (("disc", m.disc), ("held", ~m.disc)):
    x = m[sel]; nd = x.day.nunique()
    ac = x[x.minute > 0].groupby("day").r.apply(lambda v: v.autocorr(1)); c1 = cluster_t(ac.values)
    seg = S1.seg_table(x); real = (seg.kind != "range").sum() / nd
    rng = np.random.default_rng(5); sh = [(S1.seg_table(x, shuffle=rng).kind != "range").sum() / nd for _ in range(200)]
    ent = lambda g: ((g != 0) & (np.r_[0, g[:-1]] != g)).sum()
    real_e = sum(ent(g.cus_state.values) for _, g in x.groupby("day")) / nd
    she = []
    for _ in range(200):
        c = 0
        for _, g in x.groupby("day"):
            z = g.z.values[1:].copy(); rng.shuffle(z); c += ent(S1.cusum(z, P["k"], P["h"], P["hx"])[0])
        she.append(c / nd)
    pday = x.assign(p=x.groupby("day").cus_state.shift(1).fillna(0) * x.r).groupby("day").p.sum(); c4 = cluster_t(pday.values)
    two = lambda real_, arr: min(1.0, 2 * min((np.array(arr) >= real_).mean() + 1 / 201, (np.array(arr) <= real_).mean() + 1 / 201))
    res[nm] = dict(ac=(c1["mean"], nd, c1["p"], mde(ac.std(ddof=1), nd)), tr=(real - np.mean(sh), nd, two(real, sh), 2.8 * np.std(sh)),
                   en=(real_e - np.mean(she), nd, two(real_e, she), 2.8 * np.std(she)), pt=(c4["mean"], nd, c4["p"], mde(pday.std(ddof=1), nd)))
for key, hyp, st in (("ac", "one-minute changes of F are autocorrelated (lag 1)", "mean per-day autocorrelation"),
                     ("tr", "more (or fewer) retrospective trend segments a day than the same days with shuffled minutes", "trends a day, real minus shuffled"),
                     ("en", "more (or fewer) causal CUSUM entries a day than shuffled minutes", "entries a day, real minus shuffled"),
                     ("pt", "following the causal direction label one minute ahead earns points", "points a day")):
    d, h = res["disc"][key], res["held"][key]
    add("S price only", "all", hyp, st, d[0], d[1], d[2], h[0], h[1], h[2], d[3])

# ── A: per-variable partial effects ──
A = pd.read_csv(os.path.join(HERE, "s3a_pervar_held.csv"))
for r in A.itertuples():
    add("A partial effect given price", r.kind, f"{r.var} at m predicts {r.outcome} beyond the price baseline", "partial correlation", r.partial_r, r.d_disc, r.p_disc,
        getattr(r, "partial_r_held", np.nan), getattr(r, "d_held", np.nan), min(1.0, 2 * r.p_held_one_sided) if np.isfinite(getattr(r, "p_held_one_sided", np.nan)) else np.nan, r.mde_partial_r)
# ── N: nested gains ──
N = pd.read_csv(os.path.join(HERE, "s3a_nested_held.csv"))
for r in N.itertuples():
    add("N nested model gain", r.kind, f"all 30 OI variables lower the squared error of {r.outcome} beyond the price baseline", "fall in squared error, share of variance (LODO on discovery; frozen fit on held-back)",
        r.gain_cv, r.d_disc, r.gain_cv_p, r.gain_held, r.d_held, r.gain_held_p, r.gain_cv_mde)
Dr = pd.read_csv(os.path.join(HERE, "s3a_direction_held.csv"))
for r in Dr.itertuples():
    add("N nested model gain", r.kind, f"all 30 OI variables lower the log-loss of {r.outcome} beyond the price baseline", "fall in log-loss", r.llgain_cv, r.d_disc, r.llgain_cv_p, r.llgain_held, r.d_held, r.llgain_held_p, r.llgain_cv_mde)
# ── B ──
def pair(df, keys):
    d = df[df["sample"] == "disc"].set_index(keys); h = df[df["sample"] == "held"].set_index(keys)
    return d, h
B1 = pd.read_csv(os.path.join(HERE, "s3b_B1_held.csv")); B1 = B1[B1.series == "residual"]
d, h = pair(B1, ["kind", "var", "window"])
for ix, r in d.iterrows():
    g = h.loc[ix] if ix in h.index else None
    lead = ix[2].startswith("pre")
    add("B1 lead (before a trend onset)" if lead else "B1 follow (after a trend onset)", ix[0], f"residual {ix[1]} moves, signed by the trend, over {ix[2]} of a retrospective trend onset", "mean signed change, sd of a 30-min change (permutation of times within day)",
        r["mean"] - r.perm_mean, r.n_days, max(r.p_perm, 1 / 2001), (g["mean"] - g.perm_mean) if g is not None else np.nan, g.n_days if g is not None else np.nan, max(g.p_perm, 1 / 2001) if g is not None else np.nan, 2.8 * r.perm_sd)
B2 = pd.read_csv(os.path.join(HERE, "s3b_B2_held.csv")); d, h = pair(B2, ["kind", "var", "window"])
for ix, r in d.iterrows():
    g = h.loc[ix] if ix in h.index else None
    add("B2 trend pivots v other pivots", ix[0], f"residual {ix[1]} over {ix[2]} differs between pivots that start a trend and pivots that do not", "difference of signed means (labels permuted within day)",
        r["mean"], r.n_days, max(r.p_perm, 1 / 2001), g["mean"] if g is not None else np.nan, g.n_days if g is not None else np.nan, max(g.p_perm, 1 / 2001) if g is not None else np.nan, r.mde)
B3 = pd.read_csv(os.path.join(HERE, "s3b_B3_held.csv")); d, h = pair(B3, ["kind", "var"])
for ix, r in d.iterrows():
    g = h.loc[ix] if ix in h.index else None
    add("B3 at causal entries", ix[0], f"at a CUSUM entry: {ix[1]}" + ("" if ix[1].startswith("(") else " (residual, last 15 min, signed) predicts the signed move of the next 30"), "mean / correlation",
        r["mean"], r.n_days, r.p_day, g["mean"] if g is not None else np.nan, g.n_days if g is not None else np.nan, g.p_day if g is not None else np.nan, r.mde)
B4 = pd.read_csv(os.path.join(HERE, "s3b_B4_held.csv")); d, h = pair(B4, ["kind", "var", "series"])
for ix, r in d.iterrows():
    g = h.loc[ix] if ix in h.index else None
    add("B4 OI leads price", ix[0], f"5-min change of {ix[1]} ({ix[2]}) correlates with the index change 5-15 min LATER", "sum of 3 lagged correlations, per day", r.oi_leads_sum, r.n_days, r.p_lead,
        g.oi_leads_sum if g is not None else np.nan, g.n_days if g is not None else np.nan, g.p_lead if g is not None else np.nan, r.mde_lead)
    add("B4 price leads OI", ix[0], f"5-min change of {ix[1]} ({ix[2]}) correlates with the index change 5-15 min EARLIER", "sum of 3 lagged correlations, per day", r.price_leads_sum, r.n_days, r.p_lag,
        g.price_leads_sum if g is not None else np.nan, g.n_days if g is not None else np.nan, g.p_lag if g is not None else np.nan, np.nan)
# ── C ──
C = pd.read_csv(os.path.join(HERE, "s3c_states_held.csv")); C = C[C.model.isin(["oi", "joint"])]
d, h = pair(C, ["model", "state"])
for ix, r in d.iterrows():
    g = h.loc[ix] if ix in h.index else None
    for y in ("move_30_s", "abs_move_30_s", "lrange_30_s", "eff_30"):
        add("C hidden-state outcomes", "all", f"{ix[0]} model state {ix[1]}: {y} inside the state differs from the rest of the same day", "mean within-day difference", r[y + "_diff"], r[y + "_n"], r[y + "_p"],
            g[y + "_diff"] if g is not None else np.nan, g[y + "_n"] if g is not None else np.nan, g[y + "_p"] if g is not None else np.nan, r[y + "_mde"])

L = pd.DataFrame(rows)
L.insert(0, "id", np.arange(1, len(L) + 1))
L["q_bh"], L["carried"] = bh(L.p_disc.values, 0.10)
L["q_bh_family"] = np.nan
for f, g in L.groupby("family"): L.loc[g.index, "q_bh_family"] = bh(g.p_disc.values, 0.10)[0]
L["same_sign"] = np.sign(L.disc) == np.sign(L.held)
L["confirmed"] = L.carried & L.same_sign & (L.p_held < 0.05)
L.to_csv(os.path.join(HERE, "ledger.csv"), index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_rows", 900); pd.set_option("display.max_colwidth", 110)
print(f"LEDGER: {len(L)} hypotheses; discovery p < 0.05: {(L.p_disc < 0.05).sum()} (5 % of {L.p_disc.notna().sum()} = {0.05 * L.p_disc.notna().sum():.0f}); carried (BH q <= 0.10 over the whole ledger): {L.carried.sum()}; confirmed on held-back days: {L.confirmed.sum()}")
S = L.groupby("family").agg(tests=("id", "size"), p05=("p_disc", lambda p: (p < 0.05).sum()), carried=("carried", "sum"), confirmed=("confirmed", "sum"),
                            held_p05_same_sign=("id", lambda i: ((L.loc[i.index, "p_held"] < 0.05) & L.loc[i.index, "same_sign"]).sum()),
                            sign_agree=("same_sign", "mean"))
print(S.round(2).to_string())
# is the held-back sign agreement of UNcarried rows a coin? and the correlation of discovery with held-back statistics by family
print("\ncorrelation of the discovery statistic with the held-back statistic across the tests of a family (0 = discovery says nothing about held-back):")
print(L.groupby("family").apply(lambda g: pd.Series(dict(n=len(g), corr=g[["disc", "held"]].dropna().corr().iloc[0, 1] if len(g.dropna(subset=["disc", "held"])) > 3 else np.nan))).round(2).to_string())
print("\nCARRIED rows:")
print(L[L.carried].sort_values(["family", "p_disc"])[["id", "family", "kind", "hypothesis", "disc", "n_days_disc", "p_disc", "q_bh", "held", "n_days_held", "p_held", "confirmed"]].round(4).to_string(index=False))
print("\nNot carried but discovery p < 0.02 (shown so that nothing is hidden):")
print(L[~L.carried & (L.p_disc < 0.02)].sort_values("p_disc")[["id", "family", "kind", "hypothesis", "disc", "p_disc", "q_bh", "held", "p_held"]].round(4).to_string(index=False))
