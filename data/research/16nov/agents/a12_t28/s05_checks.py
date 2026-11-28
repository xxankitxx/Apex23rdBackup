"""s05: checks before the scenario work: the owner's delta rule (|delta| >= 0.52) by book, dte by day, same-second ties
with the c20 books (does priority matter at all?), and the three kinds of trade by day for the representatives."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
df = lab.trades()
fam = df[df.family.isin(["t28", "lvl", "edge"])].copy()
fam["ad"] = fam.delta_in.abs()
g = fam.groupby("book").agg(n=("ad", "size"), min_d=("ad", "min"), p10=("ad", lambda s: s.quantile(0.1)), med=("ad", "median"),
                            below52=("ad", lambda s: int((s < 0.52).sum())), below50=("ad", lambda s: int((s < 0.50).sum())), nan=("ad", lambda s: int(s.isna().sum())))
print(g.round(3).to_string())
print(fam.groupby("day").agg(dte=("w_dte", "median"), dbe=("w_day_before_expiry", "max"), dte_in=("dte_in", "median"), exp=("expiry_day", "max"), wd=("w_weekday", "first")).to_string())

# same-second ties with a c20 trigger
c = df[df.book.isin(lab.LIVE_POOL)]
ctr = {d: set(gg.trigger_t.dropna().round().astype(int)) for d, gg in c.groupby("day")}
for b in ["lvl_trail_re", "t28_fill", "t28_dur20", "edge_gate_trail", "edge_breakout", "edge_bracket_only", "t28_fwd"]:
    gg = fam[fam.book == b]
    tie = sum(int(round(t)) in ctr.get(d, set()) for d, t in zip(gg.day, gg.trigger_t.fillna(gg.t_in)))
    print(b, "same-second ties with a c20 trigger:", tie, "of", len(gg))

# kinds by day for the representatives
for b in ["lvl_trail_re", "t28_dur20", "t28_fill", "edge_gate_trail", "edge_bracket_only", "edge_breakout", "t28_fwd", "t28_ivfall"]:
    gg = fam[fam.book == b]
    p = gg.pivot_table(index="ep_type", columns="day", values="ret_pct", aggfunc=["size", "sum"], fill_value=0).round(0)
    print("\n", b)
    print(p["size"].astype(int).to_string())
    print(p["sum"].astype(int).to_string())
