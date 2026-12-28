import numpy as np,pandas as pd,sys
sys.path.insert(0,'../..'); import bench as B
T=pd.read_pickle('T.pkl'); q=T[T.book=='sq_expand'].copy(); q['said']=q.why.str.extract(r'day ([+\-]\d+)')[0].astype(float)
def par(D,exp):
    ks=sorted({int(k.split('|')[3]) for k in D.keys if k.startswith(f'NIFTY|OPT|{exp}|')}); F=[]
    for K in ks:
        c=D.ix.get(f'NIFTY|OPT|{exp}|{K}|CE');p=D.ix.get(f'NIFTY|OPT|{exp}|{K}|PE')
        if c is None or p is None: continue
        a,b,c1,d=D.bid[c],D.ask[c],D.bid[p],D.ask[p]; ok=(a>0)&(b>=a)&(c1>0)&(d>=c1)&(D.age[c]<5)&(D.age[p]<5); F.append(np.where(ok&(np.abs(K-D.spot)<220),K+(a+b)/2-(c1+d)/2,np.nan))
    return np.nanmedian(np.array(F),0)
o=[]
for day,x in q.groupby('day'):
    D=B.day(day); f=par(D,x.expiry.iloc[0]); s=pd.Series(f).ewm(span=9,ignore_na=True).mean().values
    for r in x.itertuples():
        t=D.sec(r.trigger_t); u=np.nanmedian(f[t-5:t+1])-r.said
        o.append((day,r.time_in,r.rr,r.said,round(np.nanmedian(f[t-5:t+1])-np.nanmedian(f[915:925]),0),round(D.spot[t]-np.nanmedian(D.spot[905:915]),0),round(u,0),round(np.nanmedian(f[900:903]),0),round(np.nanmedian(f[915:925]),0),round(np.nanmedian(f[960:965]),0),round(.0015*u,0),r.real_net))
o=pd.DataFrame(o,columns='day tin rr said par_move spot_move open_used par0 par20s par60s need rn'.split()); pd.set_option('display.width',250); print(o.to_string()); o.to_pickle('sq.pkl')
