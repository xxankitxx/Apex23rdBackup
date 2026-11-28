"""after the finalists: per-block breakdown, and A's found trades re-priced on the MODEL option (the pricing judged's
normal days get) to see how much of judged's sign could be the pricing."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import arena

for f in ("trades_A_found.parquet", "trades_A_judged_window.parquet"):
    T = pd.read_parquet(os.path.join(HERE, f))
    g = T.groupby(["split", "tag"]).ret.agg(["count", "mean", lambda r: (r > 0).mean() * 100]).round(2)
    print(f); print(g.to_string())
    print(T.groupby(["split", "side"]).ret.agg(["count", "mean"]).round(2).to_string())
    print(T.groupby(["split", "why"]).ret.agg(["count", "mean"]).round(2).to_string())
days = [d for d in arena.sessions("found") if not arena.is_expiry(d)]
Tm = arena.trades(os.path.join(HERE, "gen_A.py"), days, mode="model", day_types=("normal",))
Tr = pd.read_parquet(os.path.join(HERE, "trades_A_found.parquet"))
Tr = Tr[Tr.day.isin(days)]
print("found A model-priced:", arena.stats(Tm, days))
print("found A real-IV     :", arena.stats(Tr, days))
C = arena.champion_trades()
dj = [d for d in arena.sessions("judged") if not arena.is_expiry(d)]
print("champion judged normal by price:", C[C.day.isin(dj)].groupby("price").ret.agg(["count", "mean"]).to_string())
