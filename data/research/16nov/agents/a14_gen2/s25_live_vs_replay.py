"""s25: 16 Nov is the only LIVE session in the data; the other twelve are replays. Does the fade book look the same
live? Fill delay, where the fill sat in the quote, and the range-mode cell, live against replay."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import pandas as pd

pd.set_option("display.width", 220)
d = pd.read_pickle(r"D:\ApexOptions\data\research\16nov\agents\a14_gen2\o_cells.pkl")
g = d[d.book == "n02_ctl_mr"].copy()
g["rm"] = g.c_rm_on.fillna(False).astype(bool)
g["pos_in"] = ((g.entry - g.entry_bid) / (g.entry_ask - g.entry_bid).replace(0, float("nan"))).clip(-1, 2)
print(g.groupby("src").agg(days=("day", "nunique"), trades=("ret_pct", "size"), fill_delay=("fill_delay_s", "mean"), delay_p90=("fill_delay_s", lambda s: s.quantile(0.9)),
                           late=("late_entry", lambda s: s.fillna(False).astype(bool).mean()), pos_in_quote=("pos_in", "mean"),
                           ret_ltp=("ret_pct", "mean"), ret_askbid=("ret_ab", "mean")).round(3).to_string())
print(g.groupby(["src", "rm"]).agg(trades=("ret_pct", "size"), ret_ltp=("ret_pct", "mean"), ret_askbid=("ret_ab", "mean"), win=("win", "mean")).round(3).to_string())
