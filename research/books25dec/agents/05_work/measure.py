import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec')
import numpy as np,pandas as pd,bench as B
d=pd.read_pickle('rows.pkl'); d=d[d.trig_t.notna()&d.delay.notna()].copy()
for c in ['ask0','ask1','bid0','bid1','ltp0']: d[c]=np.nan
def at(a,k,x):       # value at time x (seconds from base): last known quote of the previous full second (no look ahead)
    s=int(np.floor(x))-1; return a[k,s] if 0<=s<B.N else np.nan
def itp(a,k,x):
    s=x-1; i=int(np.floor(s)); return a[k,i]*(1-(s-i))+a[k,i+1]*(s-i) if 0<=i<B.N-1 else np.nan
for day,g in d.groupby('day'):
    if day not in B.days(): continue
    D=B.day(day); out={c:[] for c in ['ask0','ask1','bid0','bid1']}
    for r in g.itertuples():
        k=D.ix.get(r.key)
        out['ask0'].append(itp(D.ask,k,r.trig_t-D.base) if k is not None else np.nan)
        out['ask1'].append(itp(D.ask,k,r.t_in-D.base) if k is not None else np.nan)
        out['bid0'].append(itp(D.bid,k,r.xt-D.base) if k is not None and r.xt==r.xt and r.xt else np.nan)
        out['bid1'].append(itp(D.bid,k,r.t_out-D.base) if k is not None and r.xt==r.xt and r.xt else np.nan)
    for c in out: d.loc[g.index,c]=out[c]
mid1=(d.ebid+d.eask)/2; mid0=d.trig_px-d.lvm
d['c_ltp']=100*(d.entry-d.trig_px)/d.entry
d['c_mid']=np.where((d.qok==True)&(d.ebid>0)&(d.eask>=d.ebid),100*(mid1-mid0)/d.entry,np.nan)
d['c_ask']=100*(d.ask1-d.ask0)/d.entry
d['x_ltp']=100*(d.xpx-d.ex)/d.entry; d['x_bid']=100*(d.bid0-d.bid1)/d.entry     # + = worse
d['rs_e']=(mid1-mid0)*d.qty; d['rs_x']=(d.bid0-d.bid1)*d.qty
d['tod']=((d.t_in+19800)%86400)//3600
d.to_pickle('m.pkl')
