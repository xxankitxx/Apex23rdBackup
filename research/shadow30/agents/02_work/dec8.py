from lib import *
d=Live('2026-12-08'); S=d.D.spot[900:]; a=d.D.age[d.D.ix['NIFTY|SPOT']][900:]
print('first',[(i,round(float(S[i]),1),round(float(a[i]),1)) for i in range(0,40,3)])
print('last min',[(i,round(float(S[i]),1)) for i in range(2670,2760,3)]); print('max to 2700',np.nanmax(S[:2701]),int(np.nanargmax(S[:2701])),[ (n,round(float(np.nanmax(S[:n])),1)) for n in(2701,2705,2710,2715,2720,2725,2730,2740,2760)])
for k in ('25900','25950'):
    q=d.px(int(k),'CE'); print(k,[(i,round(float(q[0][i]),1)) for i in range(2715,3300,40)])
import collections
for day in ('2026-12-07','2026-12-08','2026-12-09','2026-12-18','2026-11-11','2026-12-10'):
    t=json.load(open(f'D:/ApexOptions/data/paper/{day}.json',encoding='utf-8'))['spot_orb45']['trades'][0]; print(day,t.get('orb'),t.get('trigger_time'),t.get('t_in'),[k for k in t if 'or' in k][:10])
T=pd.concat([Q.early(),Q.t30()]); T=T[T.book.isin(['spot_orb45','spot_ft_prem10','spot_dc12_t12','apex_edge'])]; o=[]
for r in T.itertuples():
    s=S0[r.day] if 0 else None
for day,g in T.groupby('day'):
    D=B.day(day); sp=ff(D.spot)
    for r in g.itertuples(): x=sp[int(r.t_in-D.base)-1]; o.append((r.dte,(x-r.strike)*(1 if r.rr=='CE' else -1),(r.t_in-D.base)//3600+9))
o=pd.DataFrame(o,columns=['dte','itm','h']); print(o.groupby('dte').itm.describe(percentiles=[.05,.25,.5,.75,.95]).round(0)); print(o[o.dte==0].groupby('h').itm.describe(percentiles=[.05,.5,.95]).round(0))
