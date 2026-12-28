from sim import *
import pickle
V,E,out,rnd=pickle.load(open('s1.pkl','rb')); N=np.array([[x[0] for x in o] for o in out]); Wy=np.array([[x[2] for x in o] for o in out]); rd=np.array([r[0] for r in rnd]); rx=np.array([r[1] for r in rnd]); RN=np.array([r[2] for r in rnd])
ok=np.isfinite(N[:,0]); y=V.index(('y',None)); E['pk']=np.nan
m=(ok&E.main).values; a=N[m,y]; b=E.y_real_net[m]; w=E.day[m]<'2026-11-21'
print('copy check y: n',m.sum(),'same win/loss %.0f%%'%(100*((a>0)==(b>0)).mean()),'mean copy %.2f real %.2f'%(a.mean(),b.mean()),'from 21 Nov: same %.0f%% copy %.2f real %.2f, median gap %.2f'%(100*((a>0)==(b>0))[~w].mean(),a[~w].mean(),b[~w].mean(),np.median(abs(a-b)[~w])))
rng=np.random.default_rng(1)
def bt(d,g):
    u,i=np.unique(g,return_inverse=True); S=np.bincount(i,d); C=np.bincount(i); j=rng.integers(0,len(u),(3000,len(u))); return np.percentile(S[j].sum(1)/C[j].sum(1),[2.5,97.5])
for nm,ex in(('EXPIRY',True),('OTHER',False)):
  for pop in('WIDE','MAIN'):
    q=ok&(E.exp==ex).values&(E.main.values if pop=='MAIN' else True); g=E.day.values[q]; u=np.unique(g); odd=np.isin(g,u[::2]); Y=N[q,y]; z=RN[rx==ex]; z=z[np.isfinite(z).all(1)]
    print('\n%s %s n %d days %d'%(nm,pop,q.sum(),len(u)))
    for j,v in enumerate(V):
        x=N[q,j]; d=x-Y; c=abs(d)>.01; ds=pd.Series(d).groupby(g).sum(); lo,hi=bt(d,g) if c.any() else (0,0)
        print('%-14s lost %3d mean %+5.2f sum %+5.0f | vs y %+5.2f (%+.2f to %+.2f) odd %+5.2f even %+5.2f | better %3d worse %3d | losers turned %2d winners lost %2d | days up %d dn %d | rnd %+.2f chg %+.2f'%((v[0] if v[1] is None else str(v[1])),(x<=0).sum(),x.mean(),x.sum(),d.mean(),lo,hi,d[odd].mean(),d[~odd].mean(),(d>.01).sum(),(d<-.01).sum(),((Y<=0)&(x>0)).sum(),((Y>0)&(x<=0)).sum(),(ds>.01).sum(),(ds<-.01).sum(),z[:,j].mean(),(z[:,j]-z[:,y]).mean()))
    sib=[j for j,v in enumerate(V) if v[1] is None]
    for a_,b_,l in((odd,~odd,'odd->even'),(~odd,odd,'even->odd')):
        h=max(sib,key=lambda j:N[q,j][a_].mean()); print('  best sibling %s: %s, there %+.2f vs y %+.2f'%(l,V[h][0],N[q,h][b_].mean(),Y[b_].mean()), 'rank corr n/a')
        for R in('R1','R2','R3','R4','R5'):
            js=[j for j,v in enumerate(V) if v[1] and v[1][0]==R]; h=max(js,key=lambda j:N[q,j][a_].mean()); print('     %s chosen %s change there %+.2f'%(R,V[h][1],(N[q,h]-Y)[b_].mean()),end='')
        print()
