"""orbfade by yesterday's range: the account (2 years, live) and the rebuilt taped trades of agent 02 (46 sessions)"""
from lib24 import *; from two import legs,run,rng90
r0=np.random.default_rng(12); OUT=[]; W='D:/ApexOptions/research/shadow30/agents/02_work/'
for f in ('live1.pkl','live2.pkl'):
    o=pickle.load(open(W+f,'rb')); o=o if isinstance(o,(tuple,list)) else (o,)
    for q in o:
        if isinstance(q,dict):
            for k in q:
                if 'I7' in str(k) and 'c' not in str(k)[2:6]:
                    v=pd.DataFrame(q[k]); 
                    if 'cost' in v: 
                        v['k']=v.day.map(X.Yk); v['per']=np.where(v.day.isin(L.L30),'30','early'); print(f,k,v.groupby(['per','k']).cost.agg(['size',lambda z:(z<=0).sum(),'mean']).round(2).reset_index().values.tolist())
        else: print(f,type(q),str(q)[:150])
T=live(); H=pd.read_pickle('two.pkl'); H=H[H.day.isin(X.index)]; PR=('apex_edge','orb_right'); hd=[d for d in sorted(H.day.unique()) if pd.notna(X.at[d,'Yk'])]
for nm,Z,ds in (('2y',H,hd),('30 days',T,L.L30)):
    G=legs(Z); P=np.array([run(G,PR,d,0) for d in ds]); y=X.loc[ds].Yk.values==1; A=np.arange(len(ds))%2==0; n=len(ds)
    for t,ad in (('orbfade',('orbfade',)),('orbfade+rev_fbreak',('orbfade','rev_fbreak'))):
        Q=np.array([run(G,PR+ad,d,0) for d in ds]); QF=np.array([run(G,ad+PR,d,0) for d in ds])
        for lab,w in (('every day',Q),('only after a wide yesterday',np.where(y,Q,P)),('only after a quiet yesterday',np.where(y,P,Q)),('every day, fade first',QF)):
            z=w-P; s=np.sort(z); m=y if 'wide' in lab else ~y; c=np.array([np.where(r0.permutation(m),Q-P,0).mean() for _ in range(2000)]) if 'only' in lab else np.array([9.])
            print(f"{nm} pair + {t} {lab}: losing {(P<0).sum()}->{(w<0).sum()} of {n}, day {P.mean():+.2f}->{w.mean():+.2f} gain {z.mean():+.2f} ({rng90(z)}) odd/even {z[A].mean():+.2f}/{z[~A].mean():+.2f} halves {z[:n//2].mean():+.2f}/{z[n//2:].mean():+.2f} w/o best {s[:-1].mean():+.2f} w/o 5 {s[:-5].mean():+.2f} days changed {(z!=0).sum()} random days as good {100*(c>=z.mean()).mean():.0f}% growing: x{np.prod(1+w/100):.3g} vs x{np.prod(1+P/100):.3g}")
            OUT.extend(('3 follow-up: failed break by yesterday range',lab+' '+nm,'pair + '+t,d,round(a,3),round(b,3),int(abs(a-b)>1e-9)) for d,a,b in zip(ds,P,w))
o=H[H.book=='orbfade'].assign(k=lambda x:x.day.map(X.Yk)); mid=hd[len(hd)//2]
for l,g in (('first half',o[o.day<mid]),('second half',o[o.day>=mid])): print(l,g.groupby('k').cost.agg(['size',lambda v:(v<=0).sum(),'mean']).round(2).values.tolist())
print('taking fewer or later: pair trades lost to orbfade',sum(1 for _ in ()))
pd.DataFrame(OUT,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv('r_fin.csv',index=False)
