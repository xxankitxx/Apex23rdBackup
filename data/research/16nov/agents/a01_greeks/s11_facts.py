"""s11: the facts behind the report's tables.
1 the buyer's mathematics by day type (what is needed, what is delivered, what happened)
2 stop-outs by day type
3 what the greek vetoes ALREADY inside the family removed (c20_9x -> c20_9y: IV_RICH and OI_WALL), in and out of sample
4 the 16 Nov losing trade against the family's own history, item by item
5 the 'winner marks' day by day
6 what candidate A's item (opt_iv_chg5 on expiry days) is correlated with: is it a stand-in for something simpler?
"""
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
d = gk.load()
y = d[d.book == "c20_9y"].reset_index(drop=True)
con = d[d.book == "conductor"].reset_index(drop=True)

print("1. THE BUYER'S MATHEMATICS, c20_9y, medians at the trigger")
y["cost15_share_of_target"] = y.m_cost15_pct / 10.0
items = [("premium paid (Rs)", "w_premium"), ("|delta|", "w_delta_abs"), ("option IV (%)", "iv_in"), ("gearing (delta x F / premium)", "w_gearing"),
         ("theta, % of premium per minute", "w_theta_pct"), ("15 min of theta, % of premium", "m_theta15_pct"), ("spread, % of premium", "w_spread_pct"),
         ("15 min of theta + spread, as a share of a 10 % target", "cost15_share_of_target"),
         ("index points needed for +10 % within 5 min", "m_x10_5"), ("index points needed for +10 % within 15 min", "m_x10_15"),
         ("the engine's own distance to +10 % (po_a, no theta, no spread)", "w_po_a"),
         ("index 1-min sd delivered (from speed15), points", "m_sig1"), ("last 15 minutes' range, points", "w_range15"),
         ("target in sigmas of 5 min of delivered movement", "m_z10_5"), ("target in sigmas of 15 min of delivered movement", "m_z10_15"),
         ("chance a driftless index touches the target in 15 min", "m_p10_15"), ("the engine's own model, same question (po_up15)", "w_po_up15"),
         ("target as a share of the last 15 minutes' range", "m_x10_rng15"),
         ("index points against that hit the -15 % stop", "m_xstop"), ("stop in sigmas of 5 min of delivered movement", "m_zstop5"),
         ("chance noise alone touches the stop within 5 min", "m_pstop_5"),
         ("option IV / realised vol of the last 5 min", "m_iv_rv_own"), ("ATM IV / realised 15 min (e_iv_rv)", "w_e_iv_rv"),
         ("gamma rent: gamma income / theta cost at delivered movement", "m_gamma_rent"),
         ("15-min carry with no drift, % of premium", "m_edge15_pct")]
t = pd.DataFrame({"expiry days": [y.loc[y.exp, c].median() for _, c in items], "normal days": [y.loc[~y.exp, c].median() for _, c in items],
                  "16 Nov trade": [float(y.loc[y.day == "2026-11-16", c].iloc[0]) for _, c in items]}, index=[n for n, _ in items]).round(3)
print(t.to_string())
for lab_, s in (("expiry days", y[y.exp]), ("normal days", y[~y.exp])):
    print(f"  what happened, {lab_}: {len(s)} trades on {s.day.nunique()} days; premium reached +10 % while held in {s.hit10.mean():.0%}; "
          f"winners {(s.ret_pct > 0).mean():.0%}; mean {s.ret_pct.mean():+.2f} %; sum {s.ret_pct.sum():+.1f} %; "
          f"share with negative no-drift carry {(s.m_edge15_pct < 0).mean():.0%}; share with IV above realised {(s.m_iv_rv_own > 1).mean():.0%}")

print("\n2. STOP-OUTS (reason contains SL)")
for nm, s in (("c20_9y", y), ("live account", con)):
    g = s.groupby("exp").agg(trades=("stopped", "size"), stopped=("stopped", "sum"), losers=("ret_pct", lambda x: int((x <= 0).sum())),
                             med_hold_s_stopped=("hold_s", lambda x: float(np.median(x[s.loc[x.index, "stopped"] == 1])) if (s.loc[x.index, "stopped"] == 1).any() else np.nan))
    print(nm); print(g)
    st = s[s.stopped == 1]
    print(f"  stopped trades: {len(st)}; held under 2 min: {(st.hold_s < 120).sum()}; median stop distance {st.m_xstop.median():.1f} pts = "
          f"{st.m_zstop1.median():.1f} one-minute sigmas; dte of the stopped trades: {sorted(st.dte_in.astype(int).tolist())}")
b = pd.cut(y.m_zstop5, [0, 0.8, 1.2, 2, 4, 99])
print(y.groupby(b, observed=True).agg(n=("stopped", "size"), days=("day", "nunique"), stopped=("stopped", "mean"), win=("ret_pct", lambda x: (x > 0).mean()),
                                      mean=("ret_pct", "mean")).round(3))

print("\n3. THE GREEK VETOES ALREADY IN THE FAMILY: c20_9x -> c20_9y (IV_RICH: ATM IV 3.5 pts above its median; OI_WALL)")
x = d[d.book == "c20_9x"].reset_index(drop=True)
kx = set(zip(x.day, x.t_in.round().astype(int), x.key)); ky = set(zip(y.day, y.t_in.round().astype(int), y.key))
only_x = x[[k not in ky for k in zip(x.day, x.t_in.round().astype(int), x.key)]]
only_y = y[[k not in kx for k in zip(y.day, y.t_in.round().astype(int), y.key)]]
print("trades c20_9x took and c20_9y did not (vetoed, or displaced):")
print(only_x[["day", "time_in", "rr", "ret_pct", "reason", "w_dte", "w_iv_vs_med", "w_atm_iv_chg5", "w_opt_iv_chg5", "w_wall_room"]].to_string(index=False))
print("trades c20_9y took and c20_9x did not (freed by a veto):")
print(only_y[["day", "time_in", "rr", "ret_pct", "reason", "w_dte", "w_iv_vs_med"]].to_string(index=False))
for lab_, sel in (("19 Oct - 4 Nov (the days the vetoes were fitted on)", lambda s: s.day <= "2026-11-04"), ("6 - 16 Nov (after)", lambda s: s.day > "2026-11-04")):
    print(f"  {lab_}: c20_9x sum {x[sel(x)].ret_pct.sum():+.1f} ({sel(x).sum()} trades), c20_9y sum {y[sel(y)].ret_pct.sum():+.1f} ({sel(y).sum()} trades); "
          f"9x-only {only_x[sel(only_x)].ret_pct.sum():+.1f} ({sel(only_x).sum()}), 9y-only {only_y[sel(only_y)].ret_pct.sum():+.1f} ({sel(only_y).sum()})")

print("\n4. THE 16 NOV LOSING TRADE against c20_9y's other 87 trades (percentile of its value; and the same among normal-day trades)")
tr = y[y.day == "2026-11-16"].iloc[0]
rest, restn = y[y.day != "2026-11-16"], y[(y.day != "2026-11-16") & ~y.exp]
rows = []
for c in ["w_delta_abs", "w_premium", "iv_in", "w_theta_pct", "w_gearing", "w_extrinsic_pct", "w_spread_pct", "w_iv_vs_med", "w_opt_iv_vs_atm", "w_e_iv_rv",
          "m_iv_rv_own", "w_atm_iv_chg5", "w_opt_iv_chg5", "w_atm_iv_day_pos", "w_po_up5", "w_po_up15", "w_po_dn15", "w_prem_chg5_pct",
          "w_prem_off_hi15_pct", "w_prem_pos15", "w_prem_rv5", "w_prem_resp1", "w_speed15", "w_range15", "w_rv5", "w_range_vs_strad",
          "w_day_move_vs_strad", "m_x10_15", "m_z10_15", "m_p10_15", "m_x10_rng15", "m_zstop5", "m_edge15_pct", "m_gamma_rent"]:
    v = float(tr[c])
    rows.append({"item": c, "16 Nov": round(v, 3), "pct among all": round(float((rest[c] < v).mean()), 2), "pct among normal days": round(float((restn[c] < v).mean()), 2),
                 "median winners (normal)": round(float(restn.loc[restn.ret_pct > 0, c].median()), 3),
                 "median losers (normal)": round(float(restn.loc[restn.ret_pct <= 0, c].median()), 3)})
print(pd.DataFrame(rows).to_string(index=False))

print("\n5. THE 'WINNER MARKS' day by day (c20_9y): n, winners, sum %")
for e in ("opt_iv_chg1 >= 0.3", "opt_iv_vs_atm >= 1.0", "po_up15 <= 0.85"):
    m = gk.block_mask(y, e)
    print(f"  {e}: {int(m.sum())} trades, {int((y.ret_pct[m] > 0).sum())} winners, mean {y.ret_pct[m].mean():+.1f} %; by day "
          + str({dd[5:]: (len(g), int((g.ret_pct > 0).sum()), round(float(g.ret_pct.sum()), 0)) for dd, g in y[m].groupby("day")}))

print("\n6. WHAT IS opt_iv_chg5 ON EXPIRY DAYS A STAND-IN FOR? Spearman with other items, expiry-day trades of c20_9y (56)")
e_ = y[y.exp]
rows = []
for c in ["w_prem_chg5_pct", "w_prem_chg1_pct", "w_prem_off_hi15_pct", "w_prem_pos15", "w_prem_resp1", "w_opt_iv_vs_atm", "w_opt_iv_chg1", "w_atm_iv_chg5",
          "w_iv_vs_med", "w_mins_open", "w_mv300", "w_mv60", "w_imp_depth", "w_speed15", "w_range15", "w_strad_chg5", "w_delta_abs", "w_theta_pct",
          "w_opp_prem_chg5_pct", "w_moneyness_pts", "w_svi_res", "w_e_iv_chg5"]:
    if c in e_:
        ok = e_[c].notna() & e_.w_opt_iv_chg5.notna()
        r, p = spearmanr(e_.loc[ok, c].astype(float), e_.loc[ok, "w_opt_iv_chg5"])
        rows.append({"item": c, "n": int(ok.sum()), "rho with opt_iv_chg5": round(r, 2), "p": round(p, 3)})
print(pd.DataFrame(rows).sort_values("p").to_string(index=False))
print("simpler stand-ins on expiry days (n / days / winners / mean / z / p):")
ns = gk.namespace(y)
for s in ("(dte == 0) & (prem_chg5_pct <= 0)", "(dte == 0) & (prem_chg5_pct <= 5)", "(dte == 0) & (atm_iv_chg5 <= -0.5)", "(dte == 0) & (e_iv_chg5 <= -0.5)",
          "(dte == 0) & (opt_iv_chg1 <= -0.2)", "(dte == 0) & (prem_resp1 <= 0.9)", "(dte == 0) & (opt_iv_vs_atm <= 0)",
          "(dte == 0) & (opt_iv_chg5 - atm_iv_chg5 <= -0.3)", "(dte == 0) & (opt_iv_chg5 <= -0.5)"):
    st = gk.veto_stats(y, gk.block_mask(y, s, ns), n_perm=3000)
    print(f"   {s:52s} {st['n']:3d} / {st['days']:2d} / {st['winners']:2d} / {st['mean']:+6.2f} / {st['z']:+5.2f} / {st['p']:.3f}")
