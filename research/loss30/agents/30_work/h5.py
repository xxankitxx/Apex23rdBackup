import sys,numpy as np,pandas as pd
sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/loss30/agents/16_work']; import tools as L, ext
W='D:/ApexOptions/research/loss30/agents/30_work/'; p=int(sys.argv[1]); F=L.facts(); F=F[F.period=='last30']; r=np.random.default_rng(77+p); O=[]
def leg(D,k,i,n,br):
    a=D.ask[k,i]; x=D.bid[k,i+1:i+1+n]/a*100-100
    if not a>0 or not np.isfinite(x).any(): return None
    j=len(x)-1
    if br:
        h=np.flatnonzero((x>=20)|(x<=-10)); j=h[0] if len(h) else j
    return D.bid[k,i+2+j]/a*100-100.3,np.nanmax(x[:j+1])
for d in L.L30[p::3]:
    D=ext.day(d)
    for t in F[F.day==d].drop_duplicates('trade').itertuples():
        i=int(t.t_in)-D.base; k=D.ix.get(L.B.key(t))
        if k is None or i>24600-1850: continue
        m=ext.mirror(D,i,int(t.strike),t.rr,t.expiry)
        if not m: continue
        for n,br,lab in ((1800,1,'b'),(300,0,'f')):
            q=leg(D,k,i,n,br)
            if q: O.append((t.expiry==d,lab,0,t.trade,*q))
            for w,kk in ((1,k),(2,m[2])):
                for _ in range(2):
                    h=min(i+int(r.integers(60,1801)),24600-1850); q=leg(D,kk,h,n,br)
                    if q: O.append((t.expiry==d,lab,w,t.trade,*q))
pd.to_pickle(O,W+f'h5_{p}.pkl')
if p==2:
    O=pd.DataFrame(sum((pd.read_pickle(W+f'h5_{x}.pkl') for x in range(3)),[]),columns='exp m who trade c pk'.split()); O['st']=100*((O.c<=0)&(O.pk<1)); print(O.groupby(['exp','m','who']).agg(n=('c','size'),st=('st','mean'),avg=('c','mean')).round(2))
    f=F[~F.book.str.startswith(('conductor','trial_'))].drop_duplicates('trade')
    for x in (.35,1,2,3): q=f[f.slip_pct>=x]; print('paid',x,'% over the recorded signal price',len(q),(q.cost<=0).sum(),(q.cost>0).sum(),round(q.cost.mean(),2))
