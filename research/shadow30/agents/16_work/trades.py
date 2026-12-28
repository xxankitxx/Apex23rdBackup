from sim import *
hm=lambda i:f"{9+int(i)//3600:02d}:{int(i)%3600//60:02d}:{int(i)%60:02d}"
T=pd.read_pickle(W+'T30.pkl'); X=pd.read_pickle(W+'X30.pkl')
# money by day: which single buys were shared by most books, and their result; checked against the tape
T=T[~T.fam.isin(['ACCOUNT','CONTROL'])]; T['m']=(T.t_in//60).astype(int)
g=T.groupby(['day','rr','strike','m']).agg(books=('book','nunique'),fams=('fam','nunique'),avg=('cost','mean'),lo=('cost','min'),hi=('cost','max'),t=('t_in','min'),out=('t_out','median'),e=('entry','median')).reset_index()
g=g[g.books>=12]; print('shared buys by 12+ books:',len(g),'lost',(g.avg<=0).sum(),'avg',g.avg.mean().round(2))
for nm,x in(('worst',g.sort_values('avg').head(8)),('best',g.sort_values('avg').tail(6))):
    print(nm)
    for r in x.itertuples():
        D=B.day(r.day); i,j=int(r.t-D.base),int(r.out-D.base); k=[n for n,q in enumerate(D.keys) if f"|{int(r.strike)}|{r.rr}" in q][0]; print(r.day,hm(i),int(r.strike),r.rr,'books',r.books,'fams',r.fams,f"avg {r.avg:+.1f} ({r.lo:+.1f} to {r.hi:+.1f}) tape ask {D.ask[k,i]:.2f} -> {hm(j)} bid {D.bid[k,j]:.2f}; best bid in hour after {np.nanmax(D.bid[k,i:i+3600]):.2f}; Nifty {D.spot[i]:.1f} -> {D.spot[j]:.1f}")
# gross, before cost
print('all family entries before cost',round((X.own+.30).mean(),2),'(charges only removed; spread stays)')
b=T.groupby('book').agg(n=('cost','size'),avg=('cost','mean'),ret=('ret','mean')); big=b[b.n>=200]; print('books with 200+ trades',len(big),'before-cost avg>0:',(big.ret>0).sum(),'after >0:',(big.avg>0).sum(),'mean before',big.ret.mean().round(2),'after',big.avg.mean().round(2)); print('books <100 trades',(b.n<100).sum(),'mean after',b[b.n<100].avg.mean().round(2))
for q,x in X[X.fam.isin(['orb','swing','leader','sq_expand','orbfade','dc12'])].groupby('fam'): v=x.own; print(q,len(v),'lost',(v<=0).sum(),'avg',v.mean().round(2),'w/o best 2',round((v.sum()-v.nlargest(2).sum())/(len(v)-2),2))

from ana_exits import walk,dayp; from agree_j import judge
rng=np.random.default_rng(9); RU=[]
for ds,L in(('30',Q.L30),('early',Q.E16)):
    X=pd.read_pickle(W+f'X{ds}.pkl').sort_values(['day','i']).reset_index(drop=True); X30=pd.read_pickle(W+'X30.pkl').fam.value_counts(); slow=X30.index[X30<1000]; Y=X[X.fam.isin(slow)].reset_index(drop=True); sess=(960,22800); span=21840
    def count(x,shift):
        c=np.zeros(len(x),int); i=x.i.values; rr=x.rr.values
        for q,g in x.groupby('fam'):
            off=rng.integers(900,span-900) if shift else 0
            for s in('CE','PE'):
                t=np.sort((g.i.values[g.rr.values==s]-960+off)%span+960); m=(rr==s)&(x.fam.values!=q); c[m]+=(np.searchsorted(t,i[m],'left')>np.searchsorted(t,i[m]-300,'left'))
        return c
    G=[g for _,g in Y.groupby('day')]; real=np.concatenate([count(g,0) for g in G]); sh=[np.concatenate([count(g,1) for g in G]) for _ in range(200)]
    print('=== slow families',ds,list(slow)); 
    for k in range(5): m=(np.minimum(real,4)==k); print(k,'others:',m.sum(),'own',Y.own[m].mean().round(2),'lost',(Y.own[m]<=0).mean().round(2),'30 min',Y.E1_30[m].mean().round(2),'bracket',Y.E2_20[m].mean().round(2))
    for k in(1,2,3):
        z=Y.own[real>=k].mean()-Y.own[real<k].mean(); d=np.array([Y.own[s>=k].mean()-Y.own[s<k].mean() for s in sh]); print('>=',k,'gap',round(z,2),'shifted',d.mean().round(2),'p',(d>=z).mean())
    O=[];N=[];C=[]
    for q,x in Y.groupby('fam'):
        a=dayp(walk(x,'own'),L); y=x[real[x.index]>=1]; b=dayp(walk(y,'own'),L) if len(y) else a*0; O.append(a);N.append(b); c=x[real[x.index]<1].groupby('day').size().reindex(L).fillna(0)
        rd=[dayp(walk(x.loc[np.sort(rng.choice(x.index,len(y),replace=False))],'own'),L).mean() for _ in range(20)] if len(y) else [0]; C.append(np.mean(rd))
        if ds=='30': RU+=[dict(idea='A1',setting='slow1',book='family:'+q,day=d,old_day_pct=round(a[d],3),new_day_pct=round(b[d],3),changed_trades=int(c[d])) for d in L]
    m=real>=1; a=pd.concat(O,axis=1).mean(axis=1); b=pd.concat(N,axis=1).mean(axis=1); print('slow1 winners dropped',((Y.own>0)&~m).sum(),'losers',((Y.own<=0)&~m).sum(),'family day',a.mean().round(2),'->',b.mean().round(2),'random drop',np.mean(C).round(2),judge(a,b,L))
pd.DataFrame(RU).to_csv(W+'rules_slow.csv',index=False)
