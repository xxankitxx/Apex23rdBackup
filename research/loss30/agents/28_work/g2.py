# A and B with power, on the tape: every 10 s inside any "half given back" state (45-min move of 60+ points, 50 to 78 % given back), Pullback's exits; and any time any side
from lib import *
P=int(sys.argv[1])
def zs(p):
    r=np.full(len(p),np.nan); r[15:]=p[15:]-p[:-15]; v,n=4.,0; z=np.full(len(p),np.nan); A=1-2**(-1/1200)
    for i in range(930,len(p)):
        x=r[i]
        if x==x: n+=1; v+=max(1/(n+1),A)*(abs(x)-v); z[i]=x/max(v,5.)
    return z
if P<4:
    R=[]; ff=lambda a:pd.Series(a).ffill().to_numpy(); X=load(); X=X[X.book=='apex_edge']; ag=[]
    for d in L.ALL[P::4]:
        D=L.B.day(d); xs=sorted({k.split('|')[2] for k in D.keys if 'OPT' in k and k.split('|')[2]>=d})
        if not xs: continue
        ex=xs[0]; sp=ff(D.spot); z=zs(sp); M={}
        for r in X[X.day==d].itertuples(): ag.append((r.z,(1 if r.rr=='CE' else -1)*z[r.s],r.cost))
        def get(k):
            if k not in M: j=D.ix[k]; M[k]=(ff(D.bid[j]),ff(D.ask[j]),ff(D.ltp[j]))
            return M[k]
        for i in range(1500,20700,10):
            lo=max(900,i-2700); w=sp[lo:i+1]; h,l=int(np.nanargmax(w)),int(np.nanargmin(w)); rg=w[h]-w[l]; s=1 if h>l else -1; e=(h if s>0 else l); f=(w[e]-sp[i])*s/rg if rg>0 else 0; st=bool(rg>=60 and .5<=f<=.78 and len(w)-1-e>=30)
            if not st and i%60: continue
            for ss in ((s,) if st else (1,-1)):
                k=f"NIFTY|OPT|{ex}|{int(round(sp[i]/50)*50-ss*50)}|{'CE' if ss>0 else 'PE'}"
                if k not in D.ix: k=f"NIFTY|OPT|{ex}|{int(round(sp[i]/50)*50)}|{'CE' if ss>0 else 'PE'}"
                if k not in D.ix: continue
                b,a,lt=get(k)
                if not (a[i+1]>=20 and b[i]>0): continue
                E=lt[i+1]; q=lt[i+2:i+1801]; hh=np.flatnonzero((q>=E*1.2)|(q<=E*.9)); j=i+3+(hh[0] if len(hh) else len(q)-1); dl=np.nan
                if st:
                    o=lo+(l if s>0 else h); x=lo+e; u=np.flatnonzero((sp[o:x+1]-sp[i])*s<=0)
                    if len(u): dl=(lt[i]/lt[o+u[-1]]-1)*100
                R.append((d,i,ss,st,ss*z[i],dl,(b[j]/a[i+1]-1)*100-.3,ex==d,f))
    pd.DataFrame(R,columns='day i s st z dl cost exp f'.split()).to_pickle(W+f'g2_{P}.pkl'); pd.DataFrame(ag,columns=['z','zs','cost']).to_pickle(W+f'ag{P}.pkl'); print(P,len(R)); sys.exit()
R=pd.concat([pd.read_pickle(W+f'g2_{p}.pkl') for p in range(4)]); ag=pd.concat([pd.read_pickle(W+f'ag{p}.pkl') for p in range(4)]); R=R[np.isfinite(R.cost)&np.isfinite(R.z)].reset_index(drop=True)
print('recorded z against z from Nifty seconds: link',ag.corr().iloc[0,1].round(2),'both under -1.5',((ag.z<-1.5)&(ag.zs<-1.5)).sum(),'recorded',(ag.z<-1.5).sum(),'mine',(ag.zs<-1.5).sum(),'Pullback by mine: refused',ag.cost[ag.zs<-1.5].mean().round(2),'kept',ag.cost[~(ag.zs<-1.5)].mean().round(2))
def show(n,T,m):
    T=T.reset_index(drop=True); m=np.asarray(m); v=T.cost; a=T.day.isin(L.L30).to_numpy(); print(f"{n:40} in {m.sum():6} on {T.day[m].nunique():2} days {v[m].mean():+.2f} | out {(~m).sum():6} {v[~m].mean():+.2f} | gap {v[m].mean()-v[~m].mean():+.2f}",tuple(map(float,gap(T,m))),'30 / 16:',round(v[m&a].mean()-v[~m&a].mean(),2),round(v[m&~a].mean()-v[~m&~a].mean(),2))
s=R[R.st]; o=R[~R.st]
for c in (-1,-1.5,-2): show(f'any time any side z<{c}',o,o.z<c); show(f'half-back state z<{c}',s,s.z<c); show(f'half-back, ordinary days z<{c}',s[~s.exp],s.z[~s.exp]<c)
t=s[~s.exp&np.isfinite(s.dl)]
for c in (-3,0,1,3): show(f'half-back, ordinary: dearer>{c}',t,t.dl>c)
show('both',t,(t.dl>0)&(t.z<-1.5))
g=s.sort_values(['day','i']).copy(); g['new']=(g.i-g.groupby('day').i.shift()).fillna(999)>60; q=g[g.new]; show('first second of each such state z<-1.5',q,q.z<-1.5)
