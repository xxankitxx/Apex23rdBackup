import pandas as pd, numpy as np
T = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\r2_harness_fix\h02_trades.parquet")
T = T[T.gen == "orb_late"]
def ds(x): return x.groupby("day").ret.apply(lambda r: 100*(np.prod(1+r.to_numpy()/100)-1)).sum()
for (m, sp), g in T.groupby(["mode", "split"]):
    print(m, sp, len(g), round(g.ret.mean(), 2), round(ds(g), 1))
# combined found+judged day-level t of the idea
I = pd.read_parquet("tr_idea.parquet")
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
days = [d for sp in ("found","judged") for d in arena.sessions(sp) if not arena.is_expiry(d)]
s = arena.stats(I[I.split.isin(["found","judged"])], days); print("found+judged normal:", s)
