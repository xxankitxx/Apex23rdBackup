"""Phase 2, sections A, B, C, D, E, F on trades_joined.parquet (rules and their reasons are in p1_join.py's docstring).

    py -3.13 research/oiregime13dec/stat/p2_tests.py            # discovery trades only
    py -3.13 research/oiregime13dec/stat/p2_tests.py --held     # the one frozen run with held-back columns

A  tables by state at entry (p2_A_<tag>.csv).  B-D  every rule: refused / losers / winners / sum, the account after,
   permutation (same number refused at random inside the same book, 10,000 times: share whose refused sum is as low
   or lower) and a bootstrap over days of the refused sum.  E  forward F after state onsets against the same clock
   minutes on other days.  F  the 10 biggest held-back losers and winners with the money picture at entry.
Refusing a trade frees the one-position account for a later trade; that cannot be replayed here.
"""
import warnings; warnings.filterwarnings("ignore")
from lib import *
from p1_join import RULES

HELD = "--held" in sys.argv
J = pd.read_parquet(os.path.join(HERE, "trades_joined.parquet"))
J["win"] = J.ret_pct > 0
SAMPLES = [("disc", J.disc)] + ([("held", ~J.disc)] if HELD else [])
BOOKN = {"ts_c20_9y": "Leader", "apex_edge": "Pullback", "spot_orb45": "OpenRange", "noise_brk": "Breakout"}
pd.set_option("display.width", 300); pd.set_option("display.max_rows", 900); pd.set_option("display.max_columns", 60)


def st(x):
    return dict(trades=len(x), lost=int(x.lost.sum()), won=int(x.win.sum()), sum_ret=round(x.ret_pct.sum(), 1), mean_ret=round(x.ret_pct.mean(), 2) if len(x) else np.nan)


def cat(series, mapping, unknown="unknown"):
    return series.map(mapping).fillna(unknown)

# ── A ──
J["A_dir"] = J.dir_rel.map({1: "with", -1: "against", 0: "neutral"})
J["A_vol"] = J.regime_vol.map({0: "quiet", 1: "active"})
J["A_oi_state"] = J.oi_state.map(lambda v: "unknown" if pd.isna(v) else f"state{int(v)}")
J["A_oi_state_side"] = np.where(J.oi_state.isna(), "unknown", "state" + J.oi_state.fillna(-1).astype(int).astype(str) + "_" + J.side)
J["A_joint"] = np.where(J.joint_state.isna(), "unknown", np.where(J.r_c6_joint_chase, "chasing (just moved my way)", np.where(((J.s > 0) & (J.joint_state == 2)) | ((J.s < 0) & (J.joint_state == 3)), "fading (just moved against)", "other")))
J["A_pcr15"] = np.where(J.pcr15_s.isna(), "unknown", np.where(J.pcr15_s > 0, "agrees", "disagrees"))
J["A_maxpain"] = np.where(J.mp_gap_s.isna(), "unknown", np.where(J.mp_gap_s > 0, "already beyond max pain", "moving toward max pain"))
J["A_wall"] = np.where(J.wall_ahead.isna(), "unknown", np.where(J.wall_ahead < 0.3, "wall ahead < 0.3", np.where(J.wall_ahead < 1, "0.3 - 1", "> 1")))
J["A_writers"] = np.where(J.wpnl_s.isna(), "unknown", np.where(J.wpnl_s > 0, "writers of my side winning", "writers of my side losing"))
J["A_own_oi"] = np.where(J.z_own_oi_15.isna(), "unknown", np.where(J.z_own_oi_15 > 0, "my side's OI growing fast", "growing slowly or falling"))
DIMS = ["A_dir", "A_vol", "A_oi_state", "A_oi_state_side", "A_joint", "A_pcr15", "A_maxpain", "A_wall", "A_writers", "A_own_oi"]
rows = []
for nm, sel in SAMPLES:
    X = J[sel]
    rows.append(dict(sample=nm, dim="ALL", value="all", book="ALL", **st(X)))
    for b in X.book.unique(): rows.append(dict(sample=nm, dim="ALL", value="all", book=BOOKN[b], **st(X[X.book == b])))
    for d in DIMS:
        for v, g in X.groupby(d):
            rows.append(dict(sample=nm, dim=d, value=v, book="ALL", **st(g)))
            for b, gb in g.groupby("book"): rows.append(dict(sample=nm, dim=d, value=v, book=BOOKN[b], **st(gb)))
A = pd.DataFrame(rows); tag = "held" if HELD else "disc"
A.to_csv(os.path.join(HERE, f"p2_A_{tag}.csv"), index=False)
print("A. STATE AT ENTRY, all books (by-book rows are in the csv)")
w = A[A.book == "ALL"].pivot_table(index=["dim", "value"], columns="sample", values=["trades", "lost", "sum_ret", "mean_ret"], sort=False)
print(w.swaplevel(axis=1).sort_index(axis=1, level=0, sort_remaining=False).to_string())
print("\nA. Leader only")
w = A[A.book == "Leader"].pivot_table(index=["dim", "value"], columns="sample", values=["trades", "lost", "sum_ret"], sort=False)
print(w.swaplevel(axis=1).sort_index(axis=1, level=0, sort_remaining=False).to_string())

# ── B, C, D ──
rng = np.random.default_rng(2026)
rows = []
for r in RULES:
    row = dict(rule=r)
    for nm, sel in SAMPLES:
        X = J[sel]; R = X[X[r]]; K = X[~X[r]]
        # permutation inside the book
        tot = np.zeros(10000)
        for b, gb in X.groupby("book"):
            k = int(gb[r].sum())
            if k: tot += np.array([rng.choice(gb.ret_pct.values, k, replace=False).sum() for _ in range(10000)])
        p = (tot <= R.ret_pct.sum() + 1e-9).mean() if len(R) else np.nan
        # bootstrap over days of the refused sum
        dsum = X.assign(v=np.where(X[r], X.ret_pct, 0.0)).groupby("day").v.sum().values
        bs = dsum[rng.integers(0, len(dsum), (4000, len(dsum)))].sum(1)
        row.update({f"{nm}_refused": len(R), f"{nm}_losers": int(R.lost.sum()), f"{nm}_winners": int(R.win.sum()), f"{nm}_sum_refused": round(R.ret_pct.sum(), 1),
                    f"{nm}_ci": f"{np.percentile(bs, 2.5):.0f}..{np.percentile(bs, 97.5):.0f}", f"{nm}_perm": round(p, 3) if len(R) else np.nan,
                    f"{nm}_after": f"{len(K)} / {int(K.lost.sum())} lost / {K.ret_pct.sum():.0f}"})
    rows.append(row)
R_ = pd.DataFrame(rows); R_.to_csv(os.path.join(HERE, f"p2_rules_{tag}.csv"), index=False)
for nm, sel in SAMPLES: print(f"\naccount, {nm}: {st(J[sel])}")
print("\nB-D. RULES (refused = trades the rule would turn away; perm = share of random same-book refusals with a refused sum as low or lower; ci = bootstrap over days of the refused sum)")
print(R_.to_string(index=False))
print("\nB1 detail, inside OI state 2:")
for nm, sel in SAMPLES:
    for sd in ("CE", "PE"): print(f"  {nm} {sd}: {st(J[sel & (J.oi_state == 2) & (J.side == sd)])}")
print("B4 detail by book (agrees / disagrees):")
for nm, sel in SAMPLES:
    for b in BOOKN:
        print(f"  {nm} {BOOKN[b]}: agrees {st(J[sel & (J.book == b) & (J.A_pcr15 == 'agrees')])}  disagrees {st(J[sel & (J.book == b) & (J.A_pcr15 == 'disagrees')])}")

# ── E: forward F after onsets ──
L = pd.read_parquet(os.path.join(HERE, "labels.parquet"))
L["disc"] = L.day <= LAST_DISC
for h in (15, 30, 60): L[f"mv{h}"] = L.groupby("day").F.shift(-h) - L.F
L["oi_prev"] = L.groupby("day").oi_state.shift(1); L["jt_prev"] = L.groupby("day").joint_state.shift(1)
ons = {"direction label onset (buy its side)": L.dir_onset.values.astype(float),
       "active-volatility onset (buy the label's side)": np.where((L.vol_onset == 1) & (L.regime_dir != 0), L.regime_dir, 0.0),
       "entry into OI state 2 (buy CE)": np.where((L.oi_state == 2) & (L.oi_prev.notna()) & (L.oi_prev != 2), 1.0, 0.0),
       "entry into joint state 3, just rose (buy CE)": np.where((L.joint_state == 3) & (L.jt_prev.notna()) & (L.jt_prev != 3), 1.0, 0.0),
       "entry into joint state 2, just fell (buy PE)": np.where((L.joint_state == 2) & (L.jt_prev.notna()) & (L.jt_prev != 2), -1.0, 0.0)}
print("\nE. FORWARD F AFTER AN ONSET, signed points; 'minus clock' = minus the same-signed move at the same minute on the other days of the sample; per-day means, +- se")
erows = []
for nm in [s_[0] for s_ in SAMPLES]:
    X = L[L.disc == (nm == "disc")]
    piv = {h: X.pivot(index="minute", columns="day", values=f"mv{h}") for h in (15, 30, 60)}
    for name, d in ons.items():
        dd = pd.Series(d, index=L.index)[X.index]; E = X[dd != 0].assign(d=dd[dd != 0])
        r = dict(sample=nm, onset=name, n=len(E), days=E.day.nunique())
        for h in (15, 30, 60):
            v = E.d * E[f"mv{h}"]
            base = np.array([e.d * piv[h].loc[e.minute].drop(e.day).mean() for e in E.itertuples()])
            c1 = cluster_t(v.groupby(E.day).mean().values); c2 = cluster_t((v - base).groupby(E.day).mean().values)
            r[f"move_{h}"] = f"{c1['mean']:+.1f} +- {c1['se']:.1f}"; r[f"move_{h}_minus_clock"] = f"{c2['mean']:+.1f} +- {c2['se']:.1f} (p {c2['p']:.2f})"; r[f"up_share_{h}"] = round((v > 0).mean(), 2)
        erows.append(r)
E_ = pd.DataFrame(erows); E_.to_csv(os.path.join(HERE, f"p2_E_{tag}.csv"), index=False); print(E_.to_string(index=False))

# ── F ──
if HELD:
    H = J[~J.disc].sort_values("ret_pct")
    cols = ["day", "book", "side", "minute", "ret_pct", "A_dir", "A_vol", "A_oi_state", "mp_gap_s", "wall_ahead", "pcr15_s", "pcr30_s", "z_own_oi_15", "F_chg30_s", "cus_side", "cus_opp", "wpnl_s"]
    print("\nF. 10 BIGGEST HELD-BACK LOSERS (signed columns: + = in the trade's favour / the trade's way)"); print(H.head(10)[cols].round(2).to_string(index=False))
    print("\nF. 10 BIGGEST HELD-BACK WINNERS"); print(H.tail(10)[::-1][cols].round(2).to_string(index=False))
    for nm, g in (("losers", H.head(10)), ("winners", H.tail(10))):
        print(f"  {nm}: with label {int((g.dir_rel == 1).sum())}, against {int((g.dir_rel == -1).sum())}; active {int((g.regime_vol == 1).sum())}; pcr15 agrees {int((g.pcr15_s > 0).sum())} disagrees {int((g.pcr15_s < 0).sum())}; "
              f"median F_chg30_s {g.F_chg30_s.median():.0f}; median wall_ahead {g.wall_ahead.median():.2f}; median mp_gap_s {g.mp_gap_s.median():.2f}; rules that would refuse: " +
              ", ".join(f"{r[2:5]}={int(g[r].sum())}" for r in RULES))
