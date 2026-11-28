"""s03: the one condition of s02 that met the own-trades bar: the day's extreme ahead is closer than half the
underlying move the option needs for +10 %.  Which trades, which days, dose-response, neighbouring cuts, raw points."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
import common as C
import numpy as np
import pandas as pd

pd.set_option("display.width", 260); pd.set_option("display.max_rows", 600); pd.set_option("display.max_columns", 40)
df = C.table(["c20_9y"])
R = C.perm_returns(df, 5000, 7)
x = df["f_ext_ahead_x10"]

print("the blocked trades (f_ext_ahead_x10 < 0.5):")
cols = ["day", "time_in", "rr", "strike", "entry", "ret_pct", "reason", "peak_pts", "worst_pts", "f_ext_ahead", "f_need10_pts", "f_ext_ahead_x10",
        "f_pos_dir", "f_swing_ahead", "f_ext_age_ahead", "w_mins_open"]
print(df.loc[x < 0.5, cols].round(2).to_string(index=False))

print("\ndose-response, room to the day's extreme ahead in units of the +10 % move:")
bins = [-9, 0.25, 0.5, 0.75, 1.0, 1.5, 2.5, 4, 8, 99]
df["b"] = pd.cut(x, bins)
print(df.groupby("b", observed=True).agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("ret_pct", lambda s: int((s > 0).sum())),
                                         mean=("ret_pct", "mean"), sum=("ret_pct", "sum"), med=("ret_pct", "median")).round(2))
print("\ndose-response, raw points to the day's extreme ahead:")
df["b2"] = pd.cut(df["f_ext_ahead"], [-10, 5, 10, 15, 20, 30, 50, 80, 120, 200, 600])
print(df.groupby("b2", observed=True).agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("ret_pct", lambda s: int((s > 0).sum())),
                                          mean=("ret_pct", "mean"), sum=("ret_pct", "sum"), med=("ret_pct", "median")).round(2))

print("\nneighbouring cuts (a real effect should not live on one cut):")
rows = []
for cut in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0, 1.25, 1.5):
    s = C.veto_stats(df, (x < cut).to_numpy(), R)
    rows.append((f"ext_ahead_x10 < {cut}", s["n"], s["days"], s["lose"], s["win"], round(s["sum"], 1), round(s["mean"], 2), round(s["p"], 4)))
for cut in (3, 5, 8, 10, 12, 15, 20, 25, 30):
    s = C.veto_stats(df, (df["f_ext_ahead"] < cut).to_numpy(), R)
    rows.append((f"ext_ahead < {cut} pts", s["n"], s["days"], s["lose"], s["win"], round(s["sum"], 1), round(s["mean"], 2), round(s["p"], 4)))
for cut in (0.80, 0.85, 0.90, 0.93, 0.95, 0.97):
    s = C.veto_stats(df, (df["f_pos_dir"] > cut).to_numpy(), R)
    rows.append((f"pos_dir > {cut}", s["n"], s["days"], s["lose"], s["win"], round(s["sum"], 1), round(s["mean"], 2), round(s["p"], 4)))
print(pd.DataFrame(rows, columns=["block if", "n", "days", "losers", "winners", "sum", "mean", "p_shuffle"]).to_string(index=False))

print("\nby day, blocked vs kept (cut 0.5):")
m = x < 0.5
t = df.assign(blk=m).groupby(["day", "blk"]).agg(n=("ret_pct", "size"), s=("ret_pct", "sum")).unstack("blk").round(1)
print(t)

print("\nleave one day out (cut 0.5): blocked sum without that day")
for d in sorted(df.loc[m, "day"].unique()):
    k = m & (df["day"] != d)
    print(d, "n", int(k.sum()), "sum", round(df.loc[k, "ret_pct"].sum(), 1), "winners", int((df.loc[k, "ret_pct"] > 0).sum()))

# the hypothesis family that the charter named: room to a level below the +10 % move. 10 levels x 4 cuts.
fam, names = [], []
for f in [c for c in df.columns if c.endswith("_x10")]:
    for cut in (0.5, 1.0, 1.5, 2.0):
        mk = (df[f] < cut).to_numpy()
        if mk.sum() >= 5:
            fam.append(mk.astype(float)); names.append(f"{f} < {cut}")
M = np.array(fam)
S = M @ R
obs = M @ df["ret_pct"].to_numpy()
z = (obs - S.mean(1)) / S.std(1)
Zp = (S - S.mean(1, keepdims=True)) / S.std(1, keepdims=True)
print(f"\ncharter family ('room to a level < k x the +10 % move'): {len(names)} conditions; best z {z.min():.2f} ({names[int(z.argmin())]}); "
      f"family-wise p {(Zp.min(0) <= z.min()).mean():.4f}")
