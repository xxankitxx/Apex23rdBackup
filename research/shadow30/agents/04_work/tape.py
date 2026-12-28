from sets import *
import time; T0=time.time(); E=dist(BK); E=E[E.day.isin(B.days())]; rows=[]; rl=[]; NR=40
for n,r in enumerate(E.itertuples()):
    D=B.day(r.day)
    if r.key not in D.ix: continue
    d=1 if r.rr=='CE' else -1; i=D.sec(r.t_in); sp=spot(r.day); px=prem(r.day,D.ix[r.key]); k=D.ix[r.key]
    lv=[tuple(a) for a in r.lv] if r.lv is not None else rebuilt(D,i,d); L0=level0(r.why); exp=r.dte==0; x0=float(sp[i])
    o=dict(day=r.day,key=r.key,t_in=r.t_in,i=i,exp=exp,rr=r.rr,books=' '.join(r.books),n1=(lv[0][0]-x0)*d if lv else None)
    for (b,nm),(p,L) in settings(lv,x0,d,r.pb,exp).items():
        j,w=leave(sp,px,i,r.entry,d,r.pb,L,p,tol=.6,L0=L0); v,s=net(D,k,i,j); o[f'{b}:{nm}']=round(v,3); o[f'{b}:{nm}:w']=w; o[f'{b}:{nm}:s']=s
    rows.append(o); rng=np.random.default_rng(n)
    for b,p in BASE.items():
        q=dict(p,lvl=True); z=[]
        for _ in range(NR):
            j,w=leave(sp,px,i,r.entry,d,r.pb,moved(lv,rng,x0,d),q,tol=.6); z.append((net(D,k,i,j)[0],w.startswith('BOOK')))
        o[b+':rand']=[a[0] for a in z]; o[b+':randb']=[a[1] for a in z]
pd.DataFrame(rows).to_pickle(W+'tape.pkl'); print(len(rows),time.time()-T0)
