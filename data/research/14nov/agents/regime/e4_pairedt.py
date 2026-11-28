"""E4: is the pooled gain real? Daily (pooled - champion alone) differences per split and day type, their sum and t."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena, rlab
C = arena.champion_trades()
def daily(T, ds):
    if not len(T):
        return pd.Series(0.0, index=ds)
    return T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(ds).fillna(0.0)
for g in sys.argv[1:]:
    T = pd.concat([pd.read_parquet(f"trades_found_{g}.parquet"), pd.read_parquet(f"trades_final_{g}.parquet")], ignore_index=True)
    for sp in ("found", "judged", "window"):
        dd = rlab.days_of(sp)
        for typ in ("normal", "expiry"):
            ds = [d for d, t in dd.items() if t == typ]
            Ti = T[T.day.isin(ds)]; Tc = C[C.day.isin(ds)]
            if not len(Ti) or not len(Tc):
                continue
            P = arena.pool(Tc, Ti)
            dc, dp = daily(Tc, ds), daily(P, ds)
            x = dp - dc
            t = x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if x.std() > 0 else np.nan
            print(f"{g:18s} {sp:6s} {typ:6s} days {len(ds):3d} champ {dc.sum():+7.1f} pooled {dp.sum():+7.1f} gain {x.sum():+7.1f} "
                  f"t {t:+.2f} days better {(x > 0).sum()} worse {(x < 0).sum()} | pooled trades/day {len(P)/len(ds):.2f} champ {len(Tc)/len(ds):.2f} "
                  f"pooled t {dp.mean()/(dp.std(ddof=1)/np.sqrt(len(dp))):+.2f} champ t {dc.mean()/(dc.std(ddof=1)/np.sqrt(len(dc))):+.2f} pooled win% {100*(P.ret>0).mean():.1f}")
