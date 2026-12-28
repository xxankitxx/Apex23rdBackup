import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np
o=pd.read_pickle('spot.pkl'); l=o[(o.cls=='LATE/MISSED')&((o.day>='2026-11-23')|(o.day=='2026-11-13')|(o.time>'15:00:00'))&(o.kind!='TIME')].drop_duplicates(['day','key','tin','kind','held']); x=pd.read_pickle('raw.pkl')
for r in l.sort_values(['day','time']).itertuples():
    D=B.day(r.day); k=D.ix[r.k]; a=r.i+int(r.s); L=D.ltp[k]; S=D.ix[B.SPOT]
    q=x[(x.day==r.day)&(x.book==r.book)&(x.t_in==r.tin)].iloc[0]
    hh=pd.Timestamp(D.base+a+19800,unit='s').strftime('%H:%M:%S')
    print(f"{r.day} {r.book} {r.key} in {r.time} rule {r.kind} at {hh} +{r.s:.0f}s late {r.late:.0f} | entry {r.entry} ltp {np.round(L[a-2:a+6],2).tolist()} pct {100*(L[a]/r.entry-1):.1f} sp {np.round(D.spot[a-2:a+4],1).tolist()} spage {D.age[S,a-1:a+12:4].tolist()} best_spot {q.best_spot} spot_in {q.spot_in} | out {r.out} {r.ret:.1f} {r.full[:70]} | lv {[z[0] for z in (q.lv_ahead or [])][:3]}")
