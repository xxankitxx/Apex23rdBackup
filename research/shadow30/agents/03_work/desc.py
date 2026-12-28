from sim import *
T=pd.concat([Q.t30().assign(w='30'),Q.early().assign(w='16')]); F=T[T.book.str.startswith('spot_dc12')].copy(); F['i']=0
rows=[];mv=[]
for day,g in F.groupby('day'):
    s=Day(day); D=s.D; H,L=s.hilo(720); br=np.flatnonzero((s.sp>H)); dn=np.flatnonzero(s.sp<L)
    for r in g.itertuples():
        i=int(r.t_in-D.base); d=1 if r.rr=='CE' else -1; k=D.ix[B.key(r)]; j=int(r.t_out-D.base)
        a=br if d>0 else dn; q=np.searchsorted(a,i-(330 if 'first' not in r.book else 1)); q0=a[q-1] if q else S0
        rows.append(dict(ix=r.Index,w=r.w,exp=s.zero,quiet=(i-q0)/60,er=s.er[i],erd=s.erd[i]*d,gross=(D.ltp[k,j]/D.ltp[k,i]-1)*100,mid=((D.bid[k,j]+D.ask[k,j])/(D.bid[k,i]+D.ask[k,i])-1)*100,rng=H[i]-L[i],nt=0,gain_pts=d*(s.sp[j]-s.sp[i]),best_pts=(np.max(s.sp[i:j+1]*d)-s.sp[i]*d)))
    z=s.sp[S0+600:s.end]; row=dict(day=day)
    for m in(1,2,3,5): row[f'n{m}']=np.median([z[u:u+60*m].max()-z[u:u+60*m].min() for u in range(0,len(z)-60*m,60)])
    ks=[(s.pick(i,1) or (0,None))[1] for i in range(S0+600,s.end,60)]
    row['opt1']=np.median([abs(D.ltp[k,i+60]/D.ltp[k,i]-1)*100 for k,i in zip(ks,range(S0+600,s.end,60)) if k is not None and D.ltp[k,i]>0])
    row['sprd']=np.median([(D.ask[k,i]/D.bid[k,i]-1)*100 for k,i in zip(ks,range(S0+600,s.end,60)) if k is not None and D.bid[k,i]>0]); row['zero']=s.zero; mv.append(row)
x=pd.DataFrame(rows).set_index('ix'); F=F.drop(columns='mid').join(x.drop(columns='w')); F['nt']=F.sort_values('t_in').groupby(['book','day']).cumcount()+1
F.to_pickle('desc.pkl'); M=pd.DataFrame(mv); M.to_pickle('mv.pkl'); print('median Nifty range in n minutes, option 1-min change %, spread %'); print(M[M.day.isin(Q.L30)].groupby('zero').median(numeric_only=True).round(2))
pd.set_option('display.width',220)
A=lambda g:pd.Series(dict(n=len(g),lost=(g.cost<=0).sum(),mid=g.mid.mean(),ltp=g.gross.mean(),cost=g.cost.mean(),sum=g.cost.sum(),win10=(g.cost>=10).sum()))
for w in('30','16'):
    W=F[F.w==w]; print('\n==',w); print(W.groupby('book').apply(A).round(2)); print(W.groupby(['book','exp']).apply(A).round(2))
    for b in('spot_dc12_t12','spot_dc12_t12_first'):
        g=W[W.book==b]; print(b); print(g.groupby(pd.cut(g.nt,[0,1,2,5,10,20,99])).apply(A).round(2)); print(g.groupby(pd.cut(g.quiet,[-9,2,10,20,40,60,999])).apply(A).round(2)); 
        print(g.groupby(pd.cut(g.best_pts,[-99,1,3,6,12,20,30,999])).apply(A).round(2)); print(g.groupby(pd.cut(g.hold_min,[-1,1,2,4,8,15,999])).apply(A).round(2))
        print(g.assign(gate=np.where(g.exp,'expiry',np.where((g.er>=.35)&(g.erd==1),'trend','no trend'))).groupby('gate').apply(A).round(2))
r=F[(F.book=='spot_dc12_t12_r002')]; ds=r.day.unique(); p=F[(F.book=='spot_dc12_t12')&F.day.isin(ds)]
print('r002 v parent same days'); print(pd.DataFrame({'r':Q.daily(r),'n':r.groupby('day').size(),'p':Q.daily(p),'pn':p.groupby('day').size(),'exp':r.groupby('day').exp.first()}).round(1))
P=F[F.book=='spot_dc12_t12'];key=lambda x:x.day+x.rr+x.strike.astype(str)
def shared(a,b,tol=3):
    n=0
    for q in a.itertuples(): n+=bool(((b.day==q.day)&(b.rr==q.rr)&(b.strike==q.strike)&((b.t_in-q.t_in).abs()<=tol)).any())
    return n,len(a)
W=F[F.w=='30']
for b in W.book.unique():
    print(b,{o:shared(W[W.book==b],W[W.book==o]) for o in('spot_dc12_t12','spot_dc12_t12_first') if o!=b})
