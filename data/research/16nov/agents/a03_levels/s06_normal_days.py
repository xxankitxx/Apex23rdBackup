"""s06: the normal-day (pullback-mode) leads from s05: a trade WITH the opening gap, and a floor pivot close ahead.
Lists the 32 normal-day trades, dose-response, neighbouring cuts, by day, and the same conditions on all days."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
import common as C
import numpy as np
import pandas as pd

pd.set_option("display.width", 260); pd.set_option("display.max_rows", 600); pd.set_option("display.max_columns", 60)
df = C.table(["c20_9y"])
df["exp"] = df["day"].isin(C.lab.EXPIRY)
nd = df[~df.exp].reset_index(drop=True)
R = C.perm_returns(nd, 5000, 7)
Rall = C.perm_returns(df, 5000, 7)

cols = ["day", "time_in", "rr", "ret_pct", "reason", "peak_pts", "worst_pts", "f_gap_pts", "w_gap_filled", "f_piv_next_ahead", "f_piv_next_ahead_x10",
        "f_pivot_dist", "f_need10_pts", "f_ext_ahead_x10", "f_round_dist_x10", "f_pdc_ahead", "f_inside_pd"]
print("the 32 normal-day trades of c20_9y")
print(nd[cols].round(2).to_string(index=False))


def line(name, sub, m, RR):
    s = C.veto_stats(sub, np.asarray(m, bool), RR)
    return (name, s["n"], s["days"], s["lose"], s["win"], round(s["sum"], 1), round(s["mean"], 2) if s["n"] else None, round(s.get("p", np.nan), 4))


H = ["block if", "n", "days", "losers", "winners", "sum", "mean", "p_shuffle"]
print("\nGAP: trade in the direction of the opening gap (gap_pts > cut), normal days")
rows = [line(f"gap_pts > {c}", nd, nd.f_gap_pts > c, R) for c in (0, 10, 20, 30, 40, 50, 60, 70, 80, 100)]
rows += [line(f"gap_pts < -{c} (against the gap)", nd, nd.f_gap_pts < -c, R) for c in (0, 20, 50, 80)]
rows += [line(f"|gap| > {c} (either way)", nd, nd.f_gap_abs > c, R) for c in (20, 50, 80)]
print(pd.DataFrame(rows, columns=H).to_string(index=False))
print("\nGAP, all 13 days (expiry days included)")
rows = [line(f"gap_pts > {c}", df, df.f_gap_pts > c, Rall) for c in (0, 20, 50, 80, 100)]
print(pd.DataFrame(rows, columns=H).to_string(index=False))
ex = df[df.exp].reset_index(drop=True)
Rex = C.perm_returns(ex, 5000, 7)
print("\nGAP, expiry days only")
rows = [line(f"gap_pts > {c}", ex, ex.f_gap_pts > c, Rex) for c in (0, 20, 50, 80, 100)]
print(pd.DataFrame(rows, columns=H).to_string(index=False))

print("\ngap days, normal: with-gap vs against-gap trades by day")
t = nd.assign(side=np.where(nd.f_gap_pts > 50, "with gap>50", np.where(nd.f_gap_pts < -50, "against gap>50", "small gap")))
print(t.groupby(["day", "side"]).agg(n=("ret_pct", "size"), win=("ret_pct", lambda s: int((s > 0).sum())), sum=("ret_pct", "sum")).round(1).to_string())

print("\nPIVOT: a floor pivot (S2 S1 P R1 R2 of yesterday) close ahead, normal days")
rows = [line(f"piv_next_ahead < {c} pts", nd, nd.f_piv_next_ahead < c, R) for c in (15, 20, 30, 40, 45, 50, 60, 80)]
rows += [line(f"piv_next_ahead_x10 < {c}", nd, nd.f_piv_next_ahead_x10 < c, R) for c in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0)]
print(pd.DataFrame(rows, columns=H).to_string(index=False))
print("\nPIVOT, all 13 days")
rows = [line(f"piv_next_ahead < {c} pts", df, df.f_piv_next_ahead < c, Rall) for c in (15, 20, 30, 40, 45, 50, 60, 80)]
rows += [line(f"piv_next_ahead_x10 < {c}", df, df.f_piv_next_ahead_x10 < c, Rall) for c in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0)]
print(pd.DataFrame(rows, columns=H).to_string(index=False))
print("\nPIVOT, expiry days only")
rows = [line(f"piv_next_ahead < {c} pts", ex, ex.f_piv_next_ahead < c, Rex) for c in (15, 20, 30, 40, 50)]
rows += [line(f"piv_next_ahead_x10 < {c}", ex, ex.f_piv_next_ahead_x10 < c, Rex) for c in (0.5, 1.0, 1.5, 2.0)]
print(pd.DataFrame(rows, columns=H).to_string(index=False))

print("\nleave one day out, normal days:")
for nm, m in (("gap_pts > 50", nd.f_gap_pts > 50), ("piv_next_ahead < 43", nd.f_piv_next_ahead < 43)):
    print(" ", nm, {d[5:]: (int((m & (nd.day == d)).sum()), round(nd.loc[m & (nd.day == d), "ret_pct"].sum(), 1)) for d in sorted(nd.loc[m, "day"].unique())})
