from lib import *
import pickle
rng=np.random.default_rng(3); E=pd.read_pickle(W+'e.pkl'); E=E[E.exp].reset_index(drop=True)     # chase exists on expiry days only
V=[('now',0,0)]+[(m,x,T) for m in('R1','R2') for x in(3,5,8) for T in(60,120,300)]+[('R3',x,300) for x in(3,5,8)]
def var(D,k,i,ce,m,x,T,exp=True):
    a=D.ask[k]
    if m=='now': return net(D,k,i,a[i],ce,exp)[0]
    w=a[i+1:i+1+T]
    if m=='R3': h=w<=np.maximum.accumulate(np.r_[a[i],w])[:-1]*(1-x/100)
    else: h=w<=a[i]*(1-x/100)
    if h.any(): s=i+1+int(np.argmax(h)); return net(D,k,s,a[s],ce,exp)[0]
    if m=='R2': s=i+T; return net(D,k,s,a[s],ce,exp)[0]
    return np.nan
R=[]
for r in E.itertuples():
    D=B.day(r.day); k=D.ix[B.key(r)]; R.append([var(D,k,r.i,r.rr=='CE',*v) for v in V])
R=np.array(R)
# random seconds, same day, bought contracts, prior 2-minute run within 3 points (or 15 % of it), not within 3 min of a real entry, 25 each
Z=[]; zr=[]
for d,g in E.groupby('day'):
    D=B.day(d); cs=[(k,q.split('|')) for q,k in D.ix.items() if '|OPT|' in q]; pool=[]
    for k,q in cs:
        if q[2]!=d: continue
        L=D.ltp[k]; ce=q[4]=='CE'; itm=(D.spot-float(q[3]))*(1 if ce else -1); t=np.arange(1320,20400,5)
        run=(L[t]/L[t-120]-1)*100; ok=(itm[t]>-40)&(itm[t]<130)&(L[t]>15)&np.isfinite(run)&(D.age[k,t]<5)
        near=np.zeros(len(t),bool)
        for ii in g.i: near|=abs(t-ii)<180
        ok&=~near; pool.append(np.c_[np.full(ok.sum(),k),t[ok],run[ok],np.full(ok.sum(),ce)])
    P=np.concatenate(pool)
    for r in g.itertuples():
        c=P[abs(P[:,2]-r.prem120)<=max(3,.15*abs(r.prem120))]
        if len(c)<5: continue
        for k,i,run,ce in c[rng.integers(0,len(c),25)]:
            Z.append([var(D,int(k),int(i),bool(ce),*v) for v in V]); zr.append((r.Index,run))
Z=np.array(Z); zr=np.array(zr); pickle.dump((V,R,Z,zr,E),open(W+'r.pkl','wb'))
