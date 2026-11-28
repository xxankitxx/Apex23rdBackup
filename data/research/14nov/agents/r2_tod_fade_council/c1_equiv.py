"""check: bank replay == arena's own run_day on the F2 generator (all its streams), on 12 found sessions."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pandas as pd, numpy as np
import council as C, arena
B = pd.read_parquet(os.path.join(HERE, "bank_found.parquet"))
import importlib.util
g = arena.load_gen(os.path.join(HERE, "gen_council_am_pm.py"))
spec = {"normal": [("orbL", "10:15", "13:00"), ("f3rt", "09:45", "13:00"), ("thr", "09:45", "13:00"), ("s10", "09:45", "13:00"), ("xf", "09:45", "13:00"), ("s60f", "13:00", "14:30")],
        "expiry": [("f3rt", "09:45", "13:00"), ("s10", "09:45", "13:00"), ("s60f", "13:00", "14:30")]}
days = arena.sessions("found")
pick = days[::10][:12]
A = arena.trades(g, pick)
R = pd.concat([C.replay(B[B.day.isin(pick)], spec[t], t) for t in ("normal", "expiry")])
a = A[["day", "i_in", "i_out", "side", "ret"]].sort_values(["day", "i_in"]).reset_index(drop=True)
b = R[["day", "i_in", "i_out", "side", "ret"]].sort_values(["day", "i_in"]).reset_index(drop=True)
print("arena", len(a), "bank", len(b))
m = a.merge(b, on=["day", "i_in", "side"], how="outer", suffixes=("_a", "_b"), indicator=True)
print(m._merge.value_counts().to_dict())
both = m[m._merge == "both"]
print("max |ret diff|", float(np.abs(both.ret_a - both.ret_b).max()) if len(both) else None, "i_out equal", bool((both.i_out_a == both.i_out_b).all()))
print(m[m._merge != "both"].to_string())
