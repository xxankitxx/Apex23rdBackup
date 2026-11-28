import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, pandas as pd
days = [d for d in arena.sessions("found") if not arena.is_expiry(d)][::15]
for gen, saved in (("gen_mid_ignite.py", "trades/s11__mid_ignite_v2_a1_def.parquet"), ("gen_d1_vel.py", "trades/s09__d1_v40_2_h2700.parquet")):
    T = arena.trades(r"D:\ApexOptions\data\research\14nov\agents\calculus\\" + gen, days)
    S = pd.read_parquet(saved); S = S[S.day.isin(days)]
    a = T[["day", "i_in", "ret"]].round(3).values.tolist() if len(T) else []
    b = S[["day", "i_in", "ret"]].round(3).values.tolist()
    print(gen, len(a), len(b), a == b)
