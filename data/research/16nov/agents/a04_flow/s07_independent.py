"""s07: do the near-miss conditions mark worse trades in the OTHER books too? (an independent population)

For each condition and each family: how many trades it flags, their mean return against the unflagged, and the
day-clustered reading: each trade's return minus the mean return of the same book on the same day, averaged over the
flagged trades of a day; then the mean of those 13 daily numbers, its t-statistic, and on how many days it is negative.
A veto that is real for an option buyer should show a negative number on most days in most families.
"""
import numpy as np
import pandas as pd

import flowlib as F

pd.set_option("display.width", 300)
pd.set_option("display.max_rows", 500)
df = F.data()
df = df[~df.family.isin(["account", "raw", "control", "straddle", "apex"])].copy()
d = df["d"]
DR = ["DRAIN-SLOW", "DRAIN-FAST", "PULLED"]
q, o = df["w_fut_opp_q"].astype("string"), df["w_fut_opp_o"].astype("string")
CONDS = {
    "A pcr_chg30 with": df["w_pcr_chg30"] * d > 0,
    "B fut opp draining q&o": q.isin(DR) & o.isin(DR),
    "C fut opp refilling q&o": (q == "REFILLING") & (o == "REFILLING"),
    "E with_vol_share60>0.83": df["w_with_vol_share60"] > 0.83,
    "F with_vol_share300>0.63": df["w_with_vol_share300"] > 0.63,
    "G with_vol_share300>0.69": df["w_with_vol_share300"] > 0.69,
    "H kyle_lambda>0.00234": df["w_kyle_lambda"] > 0.00234,
    "J fut fresh AGAINST": df["w_fut_fresh_against"].fillna(False).astype(bool),
    "K fut_buildup_with False": df["w_fut_buildup_with"].astype("boolean").fillna(True) == False,  # noqa: E712
    "agg_net<0": df["w_agg_net"] < 0,
    "e_fut_ofi60<0": df["w_e_fut_ofi60"] < 0,
    "oi_net_help15<0": df["w_oi_net_help15"] < 0,
    "fut_imb_q<0": df["w_fut_imb_q"] < 0,
}
df["ret_dm"] = df["ret_pct"] - df.groupby(["day", "book"])["ret_pct"].transform("mean")
POPS = {"c20_live5": df.book.isin(F.LIVE), "non_c20": ~df.family.isin(["c20", "c20_twin"]), "spot": df.family == "spot", "t28": df.family == "t28",
        "lvl": df.family == "lvl", "gen2_n": df.family == "gen2_n", "gen2_p": df.family == "gen2_p", "gen2_s": df.family == "gen2_s",
        "fade_old": df.family == "fade_old", "v1_grid": df.family == "v1_grid", "edge": df.family == "edge", "thrust": df.family == "thrust"}
rows = []
for cn, m in CONDS.items():
    m = m.fillna(False).astype(bool)
    for pn, sel in POPS.items():
        g = df[sel]
        mg = m[sel]
        fl, un = g[mg], g[~mg]
        if len(fl) < 5:
            continue
        per_day = fl.groupby("day")["ret_dm"].mean()
        per_day = per_day[fl.groupby("day").size() >= 3]
        t = per_day.mean() / (per_day.std(ddof=1) / np.sqrt(len(per_day))) if len(per_day) >= 5 and per_day.std(ddof=1) > 0 else np.nan
        rows.append({"cond": cn, "pop": pn, "n": len(g), "flag": len(fl), "flag_mean": round(fl.ret_pct.mean(), 2), "unflag_mean": round(un.ret_pct.mean(), 2),
                     "flag_wr": round((fl.ret_pct > 0).mean(), 3), "unflag_wr": round((un.ret_pct > 0).mean(), 3),
                     "dm_day_mean": round(per_day.mean(), 2), "t_days": round(t, 2), "days_neg": f"{int((per_day < 0).sum())}/{len(per_day)}"})
T = pd.DataFrame(rows)
for cn in CONDS:
    print(f"\n== {cn} ==")
    print(T[T.cond == cn].drop(columns="cond").to_string(index=False))
T.to_csv("s07_independent.csv", index=False)
