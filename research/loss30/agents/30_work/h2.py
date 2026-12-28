# headline figures that need the one-second prices: own code. arg = part 0..2
import sys,numpy as np,pandas as pd
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
W='D:/ApexOptions/research/loss30/agents/30_work/'; p=int(sys.argv[1]); F=L.facts(); F=F[F.period=='last30']; r=np.random.default_rng(30+p); O=[]; U=[]; Z=[]
acc=F.book.str.startswith(('conductor','trial_')); F=F.assign(acc=acc)
def leg(D,k,i,mode):
    a=D.ask[k,i]
    if not a>0: return None
    n={'b':1800,'t':600,'f':300}[mode]; x=D.bid[k,i+1:min(i+1+n,L.B.N-5)]/a*100-100
    j=len(x)-1
    if mode=='b':
        h=np.flatnonzero((x>=20)|(x<=-10)); j=h[0] if len(h) else j
    s=D.bid[k,i+2+j]/a*100-100-.3; pk=np.nanmax(x[:j+1]); return s,pk
def direct(D,k,i):
    x=D.bid[k,i+1:i+1801]/D.ask[k,i]*100-100; a=np.flatnonzero(x<=-5); b=np.flatnonzero(x>=1); return int(len(a)>0 and (not len(b) or a[0]<b[0]))
for d in L.L30[p::3]:
    D=L.B.day(d); g=F[F.day==d]; ix=D.ix
    b=g.drop_duplicates(['rr','strike','t_in']); av={}
    for k in D.keys:
        q=k.split('|')
        if len(q)==5: av.setdefault((q[2],q[4]),{})[int(q[3])]=ix[k]
    near=min(e for e,_ in av)
    for t in b.itertuples():
        k=ix.get(L.B.key(t)); i=int(t.t_in)-D.base
        if k is None or i>L.B.N-2500: continue
        opp=ix.get(f"NIFTY|OPT|{t.expiry}|{int(t.strike)}|{'PE' if t.rr=='CE' else 'CE'}")
        for m in 'btf':
            q=leg(D,k,i,m)
            if q: O.append((d,t.expiry==d,m,0,0,t.trade,q[0],q[1]))
        for kk,o in ((k,1),(opp,2)):
            if kk is None: O.append((d,t.expiry==d,'none',o,0,t.trade,0,0)); continue
            for s in range(2):
                h=min(i+int(r.integers(60,1801)),L.B.N-2500)
                for m in 'btf':
                    q=leg(D,kk,h,m)
                    if q: O.append((d,t.expiry==d,m,o,s,t.trade,q[0],q[1]))
        U.append((d,'real',t.book,t.dear,direct(D,k,i),t.trade))
        for s in range(2):       # random second within the hour, both sides, nearest in-the-money strike on tape
            h=int(np.clip(i+r.integers(-3600,3601),1560,L.B.N-2500)); sp=D.spot[h]
            for rr in ('CE','PE'):
                c=av.get((t.expiry,rr),{}); c={K:v for K,v in c.items() if (K<=sp if rr=='CE' else K>=sp)}
                if not c: continue
                kk=c[min(c,key=lambda K:abs(K-sp))]
                if abs(min(c,key=lambda K:abs(K-sp))-sp)<=100 and D.ask[kk,h]>0 and D.bid[kk,h]>0:
                    U.append((d,'rand',t.book,t.dear,direct(D,kk,h),t.trade)); q=leg(D,kk,h,'b'); Z.append((d,'b',t.rr==rr,t.trade,*q))
    # rest of the trade after the first +5 %
    for t in g[~g.acc].drop_duplicates(['rr','strike','t_in','t_out']).itertuples():
        k=ix.get(L.B.key(t)); i,j=int(t.t_in)-D.base,int(t.t_out)-D.base
        if k is None: continue
        x=D.bid[k,i+1:j+1]/t.ask*100-100; h=np.flatnonzero(x>=5)
        if len(h): U.append((d,'rest',t.book,False,t.cost+.3-(D.bid[k,min(i+2+h[0],j)]/t.ask*100-100),t.trade))
pd.to_pickle((O,U,Z),W+f'h2_{p}.pkl'); print(len(O),len(U),len(Z))
