"""Named day high/low that was not the day's: when was the real extreme set? Bid and ask are used too, so a stale first print cannot fool this."""
from lib import *
v=pd.read_csv(H+'visits_checked.csv'); L=v.label; d=v[L.str.contains('day ')&(v.day_off>.01*v.level)]
rows=[]
for day,g in d.groupby('day'):
    keys,a,age,base=load(day); ix={k:i for i,k in enumerate(keys)}
    for r in g.itertuples():
        x=a[ix[r.key]].astype(float); u=usable(x,age[ix[r.key]]); hi='day high' in r.label
        t=np.arange(N); k=u&(t>=960)&(t<=r.sec)                       # from 09:16, quotes only
        mid=(x[:,1]+x[:,3])/2; i=np.flatnonzero(k); 
        if not len(i): continue
        e=i[mid[i].argmax()] if hi else i[mid[i].argmin()]
        real=mid[e]; off=(real-r.level) if hi else (r.level-real)
        rows.append((day,r.key[-8:],r.sec,r.side,r.label,r.level,round(real,2),e,round(off,2),round(100*off/r.level,1)))
t=pd.DataFrame(rows,columns='day key sec side label level real_extreme set_at off off_pct'.split())
z=t[t.off_pct>1]; f=lambda s:f'{9+s//3600:02d}:{s%3600//60:02d}'
z=z.assign(at=z.sec.map(f),extreme_at=z.set_at.map(f)); print('confirmed by quotes from 09:16',len(z),'of',len(t))
print(z.groupby('day').agg(n=('sec','size'),first_purchase=('at','min'),last_purchase=('at','max'),extreme_first=('extreme_at','min'),extreme_last=('extreme_at','max'),median_off_pct=('off_pct','median'),max_off=('off','max')).to_string())
print(z[z.day.isin(['2026-11-23','2026-12-09','2026-12-24'])].groupby('day').head(4).to_string())
