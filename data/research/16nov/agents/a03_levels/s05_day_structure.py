"""s05: the level picture day by day and for today's losing trade; expiry-mode (breakout) vs normal-mode (pullback)
split of the 'room to the day's extreme' effect; normal-day-only scan (the last five sessions are where it hurts)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
import common as C
import numpy as np
import pandas as pd

pd.set_option("display.width", 260); pd.set_option("display.max_rows", 600); pd.set_option("display.max_columns", 60)
df = C.table(["c20_9y"])
df["exp"] = df["day"].isin(C.lab.EXPIRY)

print("1. today's losing trade (16 Nov, CE 25300 at 10:03), every level feature, with its percentile among the 88 trades")
r = df[df.day == "2026-11-16"].iloc[0]
rows = []
for f in [c for c in df.columns if c.startswith("f_")]:
    v = r[f]
    pct = (df[f] < v).mean() if v == v else np.nan
    rows.append((f[2:], None if v != v else round(float(v), 2), None if pct != pct else round(100 * pct)))
print(pd.DataFrame(rows, columns=["feature", "value", "pctile"]).to_string(index=False))
print("sl_next_res:", r["w_sl_next_res"], "| gex_regime:", r["w_gex_regime"], "| to_pdh", r["w_to_pdh"], "to_pdl", r["w_to_pdl"], "to_pdc", r["w_to_pdc"])

print("\n2. day by day: the structure the trades met (means over the day's c20_9y trades)")
g = df.groupby("day").agg(n=("ret_pct", "size"), win=("ret_pct", lambda s: int((s > 0).sum())), sum=("ret_pct", "sum"), exp=("exp", "first"),
                          pd_range=("f_pd_range", "first"), gap=("f_gap_abs", "first"), inside_pd=("f_inside_pd", "mean"),
                          range_vs_pd=("f_range_vs_pd", "mean"), day_range=("f_day_range", "mean"), pos_dir=("f_pos_dir", "mean"),
                          ext_x10=("f_ext_ahead_x10", "median"), swing_x10=("f_swing_ahead_x10", "median"),
                          need10=("f_need10_pts", "mean"), gexbal=("f_gex_balance", "mean"), dampen=("f_gex_dampen", "mean"),
                          wall_x10=("f_gex_wall_ahead_x10", "median")).round(2)
print(g.to_string())

print("\n3. 'room to the day's extreme < 0.5 x the +10 % move', expiry-day entries (range breakout) vs normal-day entries (pullback)")
for lab_, sub in (("expiry days", df[df.exp]), ("normal days", df[~df.exp])):
    sub = sub.reset_index(drop=True)
    R = C.perm_returns(sub, 5000, 7)
    for cut in (0.3, 0.5, 0.7, 1.0):
        s = C.veto_stats(sub, (sub["f_ext_ahead_x10"] < cut).to_numpy(), R)
        print(f"  {lab_:12s} cut {cut}: blocks {s['n']} of {len(sub)} ({s['lose']} L, {s['win']} W) on {s['days']} days, sum {s['sum']:+.1f}, "
              f"mean {s['mean'] if s['n'] else float('nan'):+.2f}, p {s.get('p', float('nan')):.3f}")

print("\n4. normal days only (32 trades, 9 days): the same grid as s02")
sub = df[~df.exp].reset_index(drop=True)
R = C.perm_returns(sub, 5000, 7)
feats = [c for c in sub.columns if c.startswith("f_")]
rows, Z = [], []
for f in feats:
    x = sub[f].astype(float); ok = x.notna()
    if ok.sum() < 15:
        continue
    cs = []
    if x[ok].nunique() <= 2:
        cs = [(f"{f} == {v:g}", (x == v).to_numpy()) for v in sorted(x[ok].unique())]
    else:
        if f.endswith("_x10"):
            cs += [(f"{f} < {c:g}", (x < c).to_numpy()) for c in (0.5, 1.0, 1.5, 2.0)]
        cs += [(f"{f} < {x[ok].quantile(q):.2f} (q{int(q*100)})", (x < x[ok].quantile(q)).to_numpy()) for q in (0.25, 0.33)]
        cs += [(f"{f} > {x[ok].quantile(q):.2f} (q{int(q*100)})", (x > x[ok].quantile(q)).to_numpy()) for q in (0.67, 0.75)]
    for name, m in cs:
        s = C.veto_stats(sub, m, R)
        if s["n"] < 5:
            continue
        S = m.astype(float) @ R
        sd = S.std()
        Z.append((S - S.mean()) / sd if sd > 0 else np.zeros_like(S))
        rows.append((name, s["n"], s["days"], s["lose"], s["win"], round(s["sum"], 1), round(s["mean"], 2), round(s["p"], 4), round(s["z"], 2)))
g = pd.DataFrame(rows, columns=["block if", "n", "days", "losers", "winners", "sum", "mean", "p_shuffle", "z"])
Z = np.array(Z)
print(f"conditions {len(g)}; p<=0.05: {(g.p_shuffle <= 0.05).sum()} (chance {0.05*len(g):.0f}); family-wise p of the best z ({g.z.min():.2f}): "
      f"{(Z.min(0) <= g.z.min()).mean():.3f}")
print(g.sort_values("p_shuffle").head(20).to_string(index=False))

print("\n5. expiry days only (56 trades, 4 days): the same grid")
sub = df[df.exp].reset_index(drop=True)
R = C.perm_returns(sub, 5000, 7)
rows, Z = [], []
for f in feats:
    x = sub[f].astype(float); ok = x.notna()
    if ok.sum() < 15:
        continue
    cs = []
    if x[ok].nunique() <= 2:
        cs = [(f"{f} == {v:g}", (x == v).to_numpy()) for v in sorted(x[ok].unique())]
    else:
        if f.endswith("_x10"):
            cs += [(f"{f} < {c:g}", (x < c).to_numpy()) for c in (0.5, 1.0, 1.5, 2.0)]
        cs += [(f"{f} < {x[ok].quantile(q):.2f} (q{int(q*100)})", (x < x[ok].quantile(q)).to_numpy()) for q in (0.25, 0.33)]
        cs += [(f"{f} > {x[ok].quantile(q):.2f} (q{int(q*100)})", (x > x[ok].quantile(q)).to_numpy()) for q in (0.67, 0.75)]
    for name, m in cs:
        s = C.veto_stats(sub, m, R)
        if s["n"] < 5:
            continue
        S = m.astype(float) @ R
        sd = S.std()
        Z.append((S - S.mean()) / sd if sd > 0 else np.zeros_like(S))
        rows.append((name, s["n"], s["days"], s["lose"], s["win"], round(s["sum"], 1), round(s["mean"], 2), round(s["p"], 4), round(s["z"], 2)))
g = pd.DataFrame(rows, columns=["block if", "n", "days", "losers", "winners", "sum", "mean", "p_shuffle", "z"])
Z = np.array(Z)
print(f"conditions {len(g)}; p<=0.05: {(g.p_shuffle <= 0.05).sum()} (chance {0.05*len(g):.0f}); family-wise p of the best z ({g.z.min():.2f}): "
      f"{(Z.min(0) <= g.z.min()).mean():.3f}")
print(g.sort_values("p_shuffle").head(20).to_string(index=False))
