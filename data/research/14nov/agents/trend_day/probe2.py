import sys, time
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import arena, numpy as np, pandas as pd
d = arena.sessions("found")
t=time.time(); c = arena.context(d[0]); print("first", time.time()-t)
for k in (5, 20, 40):
    t=time.time(); c = arena.context(d[k]); t1=time.time()-t
    M=c["M"]
    print(d[k], "ctx", round(t1,2), "M", None if M is None else M[["hw_brd15","hw_mv15","sis_ban15","f_vwap_d","o_iv"]].isna().mean().round(2).to_dict())
    D=c["D"]; i=7200
    t=time.time(); K=arena.pick_strike(D,i,"CE",0.52); s=arena.realiv_series(D,K,"CE"); print(" realiv", round(time.time()-t,3), K, s is None)
    t=time.time(); T=arena.run_day(c,[(7200,"CE","x"),(12000,"PE","y")]); print(" run_day", round(time.time()-t,3), [ (x["ret"],x["why"]) for x in T])
C = arena.champion_trades(); print(C.shape, C.columns.tolist()); print(C.groupby(C.day.isin(arena.sessions("found"))).size())
