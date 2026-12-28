import pandas as pd,numpy as np
d=pd.read_csv('rows.csv'); print(len(d),d.book.nunique(),d.day.nunique())
c=lambda x:print({k:round(float(v),4) for k,v in x.describe(percentiles=[.01,.05,.5,.95,.99]).items()})
print('ask<bid in',(d.ea<d.eb).sum(),'out',(d.xa<d.xb).sum()); print('sizes na',d.taq.isna().mean(),(d.taq<=0).mean())
x=(d.ea/d.entry-1)*100; print('ask over print');c(x); print((x.abs()>10).sum()); y=(d.xb/d.exit-1)*100;print('bid over exit print');c(y);print((y.abs()>10).sum())
print('saved ask vs tape ask');c((d.ea/d.ta-1)*100); print('saved bid vs tape');c((d.xb/d.tb-1)*100); print('tape ask+2 vs saved');c((d.ta2/d.ea-1)*100);print('tape bid+2');c((d.tb2/d.xb-1)*100)
bad=d[(x.abs()>10)|(y.abs()>10)]; print(bad.drop_duplicates(['key','t_in'])[['day','book','key','time_in','time_out','entry','ea','ta','exit','xb','tb','stale','xage']].head(30).to_string())
r=d[d.rr.notna()]; e=(d.exit/d.entry-1)*100; print('ret mismatch',((e-d.ret).abs()>.01).sum())
z=d[(d.fi=='sweep')]; print('sweep buys',len(z),'dist',len(z.drop_duplicates(['key','t_in','qty']))); q=z.drop_duplicates(['key','t_in','qty']); c((q.fe/q.ea-1)*100); print(np.corrcoef(q.qty/q.taq.clip(lower=1),(q.fe/q.ea-1)*100))
u=d.assign(b=(d.db/d.ea-1)*100,s=(d.ds/d.xb-1)*100,qa=d.qty/d.taq,qb=d.qty/d.tbq)
for a,b in(('qa','b'),('qb','s')):
    g=u[u[b].notna()&(u[a]>0)].drop_duplicates(['key','t_in' if b=='b' else 't_out','qty']); print(a,len(g)); print(g.groupby(pd.cut(g[a],[0,.25,.5,1,2,4,8,1e9]))[b].describe().round(3).to_string())
for a in('qa','qb'): print(a,u[a].describe(percentiles=[.25,.5,.75,.9]).round(2).to_dict())
