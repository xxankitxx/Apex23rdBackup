"""Leader v random entries: report 13 draws the random time from the whole day on the side the Leader took. A buy made BEFORE the signal on the side the market had not yet moved to uses the future.
Fixed before running: same data, same hold, prints; random time (a) any, (b) up to 30 min before the signal, (c) 1 to 30 min after, (d) any time after; also (e) same moment, other side."""
import numpy as np,pickle,os
R='D:/ApexOptions/research/';W=R+'live24dec/agents/13_work/';T,_=pickle.load(open(W+'t.pkl','rb'));rng=np.random.default_rng(20)
def ff(x):
    x=np.asarray(x,float);i=np.where(np.isfinite(x)&(x>0),np.arange(len(x)),0);np.maximum.accumulate(i,out=i);return x[i]
O=[]
for d in sorted({t['day'] for t in T['c20_9y']}):
    f=R+f'itm5dec/out/opt_{d}.npz';g=R+f'reprice7dec/out/spot_{d}.npz'
    if not(os.path.exists(f) and os.path.exists(g)):continue
    z=np.load(f,allow_pickle=True);K=[int(x) for x in z['K']];L=z['ltp'];t0=float(z['t_open']);sp=ff(np.load(g)['spot']);N=min(len(L),len(sp));ca={}
    def col(k,c):
        if (k,c) not in ca:ca[k,c]=ff(L[:N,K.index(k),c])
        return ca[k,c]
    for t in [t for t in T['c20_9y'] if t['day']==d]:
        s=int(round(t['t0']-t0));c=0 if t['side']=='CE' else 1;k=int(t['k']);h=max(int(t['hold']),1)
        if k not in K or not 0<s<N:continue
        l=col(k,c);off=k-sp[s];hi=19500 if t['exp'] else 20700
        def draw(a,b,cc=c,o=off,n=40):
            r=[]
            for u in rng.integers(max(1200,a),max(max(1200,a)+1,min(hi,b)),n):
                kk=int(round((sp[u]+o)/50)*50)
                if kk in K and u+h<N:
                    x=col(kk,cc)
                    if x[u]>5:r.append(100*(x[u+h]/x[u]-1))
            return np.mean(r) if len(r)>5 else np.nan
        O.append((d,t['exp'],100*(l[min(s+h,N-1)]/l[s]-1),t['ret'],draw(0,hi),draw(s-1800,s-60),draw(s+60,s+1800),draw(s+60,hi),draw(0,s-60)))
A=np.array([o[2:] for o in O],float);D=np.array([o[0] for o in O]);E=np.array([o[1] for o in O],bool);n=['own tape hold','any time','30m before','30m after','rest of day','earlier in day']
u=sorted(set(D))
for lab,m in(('all',E|True),('expiry',E),('other',~E)):
    print(lab,m.sum(),'trades',len(set(D[m])),'days | real record %.2f'%A[m,1].mean())
    for j,nm in((2,'any time'),(3,'30 min before'),(4,'30 min after'),(5,'rest of day'),(6,'earlier in day')):
        ok=m&np.isfinite(A[:,j]);df=A[ok,1]-A[ok,j];dd=D[ok];S={x:(df[dd==x].sum(),(dd==x).sum()) for x in set(dd)};v=np.array(list(S.values()));w=rng.integers(0,len(v),(4000,len(v)));b=v[w].sum(1);b=b[:,0]/b[:,1]
        print('   v random %-15s n %3d: random %+.2f, Leader better by %+.2f, 95%% by days %+.2f to %+.2f'%(nm,ok.sum(),A[ok,j].mean(),df.mean(),*np.quantile(b,[.025,.975])))
