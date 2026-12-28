"""Controls: (1) A2 against moved copies of the same real levels; (2) A1, A2, floor G on buys at random times, same days, same sides, same kind of trade."""
from sets import *
import sys,os,time; T0=time.time(); X=pd.read_pickle(W+'tape.pkl'); E=dist(BK); E=E[E.day.isin(B.days())]; out=[]; ALL=[]
for n,r in enumerate(E.itertuples()):
    D=B.day(r.day)
    if r.key not in D.ix: continue
    k=D.ix[r.key]; d=1 if r.rr=='CE' else -1; i=D.sec(r.t_in); sp=spot(r.day); px=prem(r.day,k); lv=[tuple(a) for a in r.lv] if r.lv is not None else rebuilt(D,i,d); x0=float(sp[i]); rng=np.random.default_rng(1000+n); o=dict(day=r.day,t_in=r.t_in,exp=r.dte==0,books=' '.join(r.books))
    for b,p in BASE.items():
        o[b+':r2']=[net(D,k,i,leave(sp,px,i,r.entry,d,r.pb,moved(real(lv),rng,x0,d),dict(p,lvl=True),tol=.6)[0])[0] for _ in range(40)]
    ALL.append(o)
    for _ in range(3):
        j0=int(rng.integers(1500,20400))
        if not(D.ask[k,j0]>0) or D.age[k,j0]>30: continue
        dx=float(sp[j0]-x0); pb=None if not r.pb else dict(origin=r.pb['origin']+dx,ext_px=r.pb['ext_px']+dx,rng=r.pb['rng']); lv2=rebuilt(D,j0,d); q=dict(day=r.day,t_in=j0,exp=r.dte==0)
        for b,p in BASE.items():
            for nm,(pp,L) in {'none':(p,lv2),'A1':(dict(p,lvl=True),lv2),'A2':(dict(p,lvl=True),real(lv2)),'G':(dict(p,lvl=True,be=(8,2)),lv2)}.items():
                q[f'{b}:{nm}']=net(D,k,j0,leave(sp,px,j0,px[j0],d,pb,L,pp,tol=.6)[0])[0]
        out.append(q)
pd.DataFrame(ALL).to_pickle(W+'ctl_levels.pkl'); Z=pd.DataFrame(out); Z.to_pickle(W+'ctl_random.pkl'); print(len(Z),round(time.time()-T0))
for per,ds in(('30',Q.L30),('early',Q.E16)):
    z=Z[Z.day.isin(ds)]
    for b in BASE:
        print(per,b,'random buys',len(z),'none %.2f'%z[b+':none'].mean(),*(f"{s} change {(z[f'{b}:{s}']-z[f'{b}:{w}']).mean():+.3f} on {((z[f'{b}:{s}']-z[f'{b}:{w}']).abs()>.01).sum()}" for s,w in(('A1','none'),('A2','none'),('G','A1'))))
    for b,bk in(('RG','spot_dual_rg'),('LT','lvl_trail')):
        A=pd.DataFrame(ALL); m=A.day.isin(ds)&(A.books.str.split().apply(lambda v:bk in v) if per=='30' else True); g=np.array(A[m][b+':r2'].tolist())-X[m.values][b+':none'].values[:,None]; g=g.sum(0); a=(X[m.values][b+':A2']-X[m.values][b+':none']).sum(); print('  ',per,b,'A2 real %.1f; moved levels middle %.1f, 5-95 %%: %.1f to %.1f; real beats %.0f %%'%(a,np.median(g),*np.percentile(g,[5,95]),100*(g<a).mean()))
