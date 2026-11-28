"""s14: the photograph of the ten entries c20_9y refused and the account took anyway (V1's removed trades), against
the account's other trades: is the implied vol rich (IV_RICH) or an open-interest wall close ahead (OI_WALL)?"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib
from s13_honour_veto import lead_refused, LEAD
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
base = lab.account(); B = lab.books_by_day()
A = tlib.acct_table(base)
A["refused"] = [(r.src != LEAD) and lead_refused(float(base[r.day]["trades"][r.i]["trigger_t"]), B[r.day]) for r in A.itertuples()]
cols = ["day", "time_in", "src", "rr", "ret", "w_iv_vs_med", "w_atm_iv_chg5", "w_opt_iv_chg5", "w_e_iv_rv", "w_wall_room", "w_gex_wall_ahead", "w_adv_vetoes", "w_mins_open"]
cols = [c for c in cols if c in A.columns]
print("== the ten refused entries =="); print(A[A.refused][cols].to_string())
print("\n== medians: refused vs the account's other trades, by day type ==")
A["kind"] = np.where(A.expiry, "expiry", "normal")
print(A.groupby(["kind", "refused"])[[c for c in cols if c.startswith("w_")]].median().round(2).to_string())
print("\n== c20_9t's own entries (kept by V1) ==")
print(A[(A.src == "c20_9t")][cols].to_string())
