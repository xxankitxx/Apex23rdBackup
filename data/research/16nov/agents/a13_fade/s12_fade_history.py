"""s12: the fades on two years of research history (14-15 Nov search, causal real-IV prices), by scenario.
Rows BEFORE 2026-10-19 only (filter applied when the file is read: no sealed and no discovery session is loaded).
gen: orb_late (the late opening-range fade, normal days), fade3x (the three fades, expiry days), champion (the pullback).
Splits: holdout = 14 Nov 2024-13 Nov 2025, judged = 14 Nov 2025-6 May 2026, found = 7 May-16 Oct 2026.
Hypotheses, fixed before looking (count: 7): dte, entry time, side, fade3x trigger kind, own recent results (last 5 days),
champion's recent results, first-hour day state proxies are NOT in this file (so not tested here)."""
import json
import os

import numpy as np
import pandas as pd

import common as C  # noqa: F401

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 200)
P = r"D:\ApexOptions\data\research\14nov\agents\_finalists\fixed_trades_champ_fade60_champion_fade3x_orb_late.parquet"
df = pd.read_parquet(P, filters=[("day", "<", "2026-10-19")])
assert df.day.max() < "2026-10-19"
print("rows", len(df), "days", df.day.nunique(), df.day.min(), df.day.max())
print(df.groupby(["gen", "split"]).agg(n=("ret", "size"), days=("day", "nunique"), win=("ret", lambda s: round(100 * (s > 0).mean(), 1)),
                                       mean=("ret", "mean"), sum=("ret", "sum")).round(2).to_string())
print(df[df.gen == "orb_late"].head(5).to_string())
print(df[df.gen == "fade3x"].head(5).to_string())
print("dte values:", sorted(df.dte.unique())[:12], " price:", df.price.unique())


def tab(g, by):
    t = g.groupby(by, observed=True).agg(n=("ret", "size"), days=("day", "nunique"), win=("ret", lambda s: round(100 * (s > 0).mean(), 1)),
                                         mean=("ret", "mean"), sum=("ret", "sum"),
                                         t=("ret", lambda s: round(s.mean() / (s.std(ddof=1) / np.sqrt(len(s))), 2) if len(s) > 2 and s.std(ddof=1) > 0 else np.nan)).round(2)
    return t


o = df[df.gen == "orb_late"].copy()
o["hh"] = pd.cut(o.minute, [0, 30, 45, 60, 90, 150, 400], labels=["<=0945", "0945-1000", "1000-1015", "1015-1045", "1045-1145", "later"])
o["dteb"] = np.where(o.dte <= 1, "d1", np.where(o.dte <= 3, "d2-3", "d4+"))
print("\n=== orb_late (normal days): by split x days to expiry (H1)")
print(tab(o, ["split", "dteb"]).to_string())
print(tab(o, ["dteb"]).to_string())
print(tab(o, ["dte"]).to_string())
print("\n=== orb_late: by entry time (H2)")
print(tab(o, ["hh"]).to_string())
print(tab(o, ["split", "hh"]).to_string())
print("\n=== orb_late: by side (H3)")
print(tab(o, ["split", "side"]).to_string())

# H5: own recent results. sum of the book's last 5 trades (earlier days only) > 0
o = o.sort_values("day").reset_index(drop=True)
o["prev5"] = o.ret.shift(1).rolling(5, min_periods=5).sum()
o["hot"] = np.where(o.prev5.isna(), "na", np.where(o.prev5 > 0, "last5>0", "last5<=0"))
print("\n=== orb_late: by its own last 5 trades (earlier days only) (H5)")
print(tab(o, ["hot"]).to_string())
print(tab(o, ["split", "hot"]).to_string())

# H6: champion's recent results on normal days: sum of the champion's day results over the last 5 normal days
c = df[(df.gen == "champion") & (~df.dte0)].groupby("day").ret.sum().sort_index()
c5 = c.shift(1).rolling(5, min_periods=5).sum()
o["champ5"] = o.day.map(c5)
o["champ_state"] = np.where(o.champ5.isna(), "na", np.where(o.champ5 > 0, "champion last5 days>0", "champion last5 days<=0"))
print("\n=== orb_late: by the champion's last 5 normal days (H6)")
print(tab(o, ["champ_state"]).to_string())
print(tab(o, ["split", "champ_state"]).to_string())

f = df[df.gen == "fade3x"].copy()
f["kind"] = np.where(f.tag.str.contains("ORB|orb"), "orb", np.where(f.tag.str.contains("20"), "f20", "f60"))
f["hh"] = pd.cut(f.minute, [0, 45, 90, 150, 240, 400], labels=["<=1000", "1000-1045", "1045-1145", "1145-1315", "later"])
print("\n=== fade3x (expiry days): tags", f.tag.str.slice(0, 22).value_counts().head(8).to_dict())
print(tab(f, ["kind"]).to_string())
print(tab(f, ["split", "kind"]).to_string())
print(tab(f, ["hh"]).to_string())
print(tab(f, ["split", "side"]).to_string())

# the expiry-style switch history (data/learning/expiry_switch.json): what it holds for the last expiry days
x = json.load(open(r"D:\ApexOptions\data\learning\expiry_switch.json", encoding="utf-8"))
ks = sorted(k for k in x if k[:2] == "20")
print("\nexpiry_switch.json:", len(ks), "expiry days; other keys:", [k for k in x if k[:2] != "20"])
for k in ks[-10:]:
    print("  ", k, x[k])
