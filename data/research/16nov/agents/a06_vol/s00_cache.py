"""s00: a slim copy of the trade table (only the columns this agent uses) so each script loads in a second. Written
inside this agent's own folder. Also times the lab loaders."""
import time
t0 = time.time()
from common import lab, ITEMS
import pandas as pd
df = lab.trades()
print("lab.trades()", round(time.time() - t0, 1), "s", df.shape)
EXTRA = ["atm_iv_chg5", "atm_iv_chg1", "opt_iv_chg5", "iv_vs_med", "mins_open", "dte", "mv300", "mv60", "mv900", "vega", "theta_pct", "gearing",
         "premium", "extrinsic_pct", "er_day", "regime_with", "phase_bucket", "n_today", "delta", "gamma", "theta_be15", "speed15",
         "day_before_expiry", "prem_chg5_pct", "norm_days"]
base = ["day", "src", "expiry_day", "book", "family", "sod_in", "win", "key", "strike", "rr", "entry", "exit", "t_in", "t_out", "trigger_t",
        "ret_pct", "pnl_rs", "reason", "why", "delta_in", "iv_in", "hold_s", "peak_pts", "worst_pts", "dte_in", "owner_book"]
cols = [c for c in base if c in df.columns] + ["w_" + i for i in ITEMS + EXTRA if "w_" + i in df.columns]
print("missing extras:", [i for i in EXTRA if "w_" + i not in df.columns])
df[cols].to_pickle(__file__.replace("s00_cache.py", "slim.pkl"))
t1 = time.time()
B = lab.books_by_day()
print("lab.books_by_day()", round(time.time() - t1, 1), "s")
t1 = time.time()
res = lab.account()
print("lab.account()", round(time.time() - t1, 1), "s")
t1 = time.time()
res = lab.account()
print("lab.account() again", round(time.time() - t1, 1), "s")
