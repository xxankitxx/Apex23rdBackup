import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec')
import numpy as np,pandas as pd,bench as B
u=pd.read_pickle('u.pkl'); u['old']=(u.t_in-u.tage)<np.floor(u.trig_t)-.02
print(u.groupby('day').old.mean().round(3).to_dict())
v=u[(u.xbid>0)&(u.xask>=u.xbid)]; e=100*(v.xbid-v.ex)/v.ex
print('sold below bid n',len(v),'share',(e>0).mean().round(3),'>1%',(e>1).mean().round(3),'>3%',(e>3).sum(),'mean',e.mean().round(3))
w=u[(u.ebid>0)&(u.eask>=u.ebid)]; f=100*(w.entry-w.eask)/w.entry; print('bought >3% above ask',(f>3).sum(),'>1% below bid',(100*(w.ebid-w.entry)/w.entry>1).mean().round(3))
print(w.assign(f=f).sort_values('f',ascending=False)[['day','book','key','t_in','trig_px','entry','ebid','eask','delay','page','tage','f','ret']].drop_duplicates(['day','key']).head(8).to_string())
print(v.assign(e=e).sort_values('e',ascending=False)[['day','book','key','t_out','xpx','ex','xbid','xask','xdelay','xage','tage_o','e','ret']].drop_duplicates(['day','key']).head(10).to_string())
for day,key,hms in(('2026-11-13','NIFTY|OPT|2026-11-17|25150|CE','12:23:17'),('2026-12-22','NIFTY|OPT|2026-12-22|25300|CE','13:32:55'),('2026-12-08','NIFTY|OPT|2026-12-08|25950|CE','14:29:07')):
    D=B.day(day); k=D.ix[key]; h,m,s=map(int,hms.split(':')); i=h*3600+m*60+s-32400
    print(day,key,hms); print(np.round(np.c_[np.arange(-4,8),D.ltp[k,i-4:i+8],D.bid[k,i-4:i+8],D.ask[k,i-4:i+8],D.age[k,i-4:i+8]],2).tolist())
