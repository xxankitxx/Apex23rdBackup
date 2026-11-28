"""why the bank's champion replica differs from arena's cached champion trades on found: re-run the champion's
generator through arena.trades now on a sample of found days and compare per day with the cache and the bank."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
import sched as S

B = pd.read_parquet(os.path.join(HERE, "bank_found.parquet"))
C = arena.champion_trades()
days = arena.sessions("found")
ex = [d for d in days if arena.is_expiry(d)][:8]
nm = [d for d in days if not arena.is_expiry(d)][:12]
T = arena.trades(os.path.join(r"D:\ApexOptions\data\research\14nov\work", "gen_champion.py"), ex + nm)
bank = S.Bank(B, {"normal": nm, "expiry": ex})
rows = []
for typ, u, dd in (("normal", [("pb", "def", "all")], nm), ("expiry", [("x10", "def", "all")], ex)):
    s, tk = bank.run(u, typ)
    bt = B.iloc[tk] if len(tk) else B.iloc[:0]
    bt = bank.B.iloc[tk]
    for d in dd:
        a = T[T.day == d]; c = C[C.day == d]; b = bt[bt.day == d]
        rows.append(dict(day=d, typ=typ, fresh_n=len(a), cache_n=len(c), bank_n=len(b),
                         fresh_ret=round(a.ret.sum(), 2), cache_ret=round(c.ret.sum(), 2), bank_ret=round(b.ret.sum(), 2),
                         fresh_px=",".join(sorted(a.price.unique())) if len(a) else "", cache_px=",".join(sorted(c.price.unique())) if len(c) else ""))
print(pd.DataFrame(rows).to_string(index=False))
