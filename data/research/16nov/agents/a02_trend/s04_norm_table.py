"""s04: the 32 normal-day pullback trades of c20_9y with every trend item, to read by eye; simple splits."""
from common import *

df = load()
g = book(df, "c20_9y")
g = g[~g.expiry_day.astype(bool)].copy()
cols1 = ["day", "time_in", "rr", "ret_pct", "w_mins_open", "w_er_day", "w_er60", "w_er30", "w_dir60", "w_regime", "w_regime_ext_pct", "w_regime_broke",
         "w_hmm_state", "w_hmm_p", "w_hmm_drift"]
cols2 = ["day", "time_in", "rr", "ret_pct", "w_reversals60", "w_ma_stack", "w_ma20_slope", "w_vwap_ext", "w_vwap_z", "w_vwap_side_with", "w_vwap_cross_n",
         "w_pos_in_range", "w_pos_dir", "w_give"]
cols3 = ["day", "time_in", "rr", "ret_pct", "w_new_highs", "w_new_lows", "w_day_move_share", "w_hh_hl5", "w_with_share30", "w_rsi14_1m", "w_z20",
         "w_imp_depth", "w_imp_with", "w_imp_age_min", "w_dte"]
for c in (cols1, cols2, cols3):
    print(g[c].round(2).to_string(index=False))
    print()

print("flags on NORM trades:")
for it in ("vwap_side_with", "imp_with", "regime_with", "dir60", "regime", "hmm_state", "ma_stack", "hh_hl5", "regime_broke"):
    x = g["w_" + it].astype(object)
    t = g.groupby(x.astype(str)).agg(n=("ret_pct", "size"), w=("ret_pct", lambda v: int((v > 0).sum())), s=("ret_pct", "sum"),
                                     mean=("ret_pct", "mean"), days=("day", "nunique")).round(1)
    print(it)
    print(t.to_string())
    print()

# sign of the day's move relative to the trade
g["dms"] = num(g.w_day_move_share)
for name, m in (("day_move_share < 0 (against the day's move)", g.dms < 0), ("day_move_share >= 0", g.dms >= 0),
                ("pos_dir < 0.5", num(g.w_pos_dir) < 0.5), ("pos_dir >= 0.5", num(g.w_pos_dir) >= 0.5),
                ("vwap_ext < 0", num(g.w_vwap_ext) < 0), ("vwap_ext >= 0", num(g.w_vwap_ext) >= 0)):
    print(f"{name:45s}", stats(g[m]))
