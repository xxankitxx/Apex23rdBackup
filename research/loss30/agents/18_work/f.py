from a import *
X,F=load(); BK=X[(X.kind=='book')&X.day.isin(L.L30)]; RD=X[(X.kind=='random')&X.day.isin(L.L30)]; C=cuts(X,.8); C9=cuts(X,.9)
print('SPREAD on expiry by option price (last30)'); 
for n,x in (('book',BK[BK.exp]),('random',RD[RD.exp])):
    x=x.assign(px=pd.cut(x.ask,[0,60,100,150,1000]),w=x.spread>=C['spread',True]); print(n,x.groupby(['px','w'],observed=True).cost.agg(['size','mean']).round(2).unstack().to_string())
R=pd.read_pickle(W+'late.pkl'); print('wait one second when the ask is out of line')
for k in ('book','random'):
    for e in (True,False):
        for th in (.25,.5,1.):
            x=R[(R.kind==k)&(R.exp==e)&(R.gap>=th)&R.j1.notna()]; g=(x.j1-x.j0); l=x.day.isin(L.L30); od=x.day.map({d:i%2 for i,d in enumerate(L.ALL)})==1; dd=g[l].groupby(x.day[l]).mean(); print(k,'EXP' if e else 'oth',th,'n',int(l.sum()),'last30 %.2f'%g[l].mean(),'odd %.2f even %.2f early %.2f'%(g[l&od].mean(),g[l&~od].mean(),g[~l].mean()),'days better',(dd>0).sum(),'of',len(dd),'cheaper in %.0f%% dearer in %.0f%%'%(100*(g[l]>.01).mean(),100*(g[l]<-.01).mean()))
FF=F.drop_duplicates(['trade','book']).groupby('trade').book.agg(lambda v:', '.join(list(v)[:4])+(f' +{len(v)-4}' if len(v)>4 else '')); B=BK.set_index('trade'); B['books']=FF.reindex(B.index); tm=lambda i:f'{9+int(i)//3600:02d}:{int(i)//60%60:02d}:{int(i)%60:02d}'
B['at']=B.i.map(tm); B['held']=(B.z-B.i)/60; c=['day','at','strike','rr','ask','cost','peak','dip','run60','avg10','slip','spread','ivjump','lead','local','smile','fairgap','held','books']; pd.set_option('display.width',330,'display.max_colwidth',70)
lab={}
for m in ('avg10','ivjump','local','spread','run60','slip'): lab[m]=[(B[m]>=np.where(B.exp,C9[m,True],C9[m,False]))]
B['nf']=sum(lab[m][0].astype(int) for m in lab)
B['mv']=B.day+B.rr+(B.i//600).astype(str)
def top(x,k=6): return x.drop_duplicates('mv').head(k)[c+['nf']].round(2).to_string(index=False)
print('\nWORST straight losers with 3+ dear flags'); print(top(B[(B.nf>=3)&(B.peak<1)].sort_values('cost'),8))
print('\nBEST winners with 3+ dear flags'); print(top(B[(B.nf>=3)].sort_values('cost',ascending=False),8))
for m in ('ivjump','local','avg10','spread'):
    f=lab[m][0]; print('\n',m,'dearest tenth, WORST'); print(top(B[f&(B.peak<1)].sort_values('cost'),3)); print(m,'dearest tenth, BEST'); print(top(B[f].sort_values('cost',ascending=False),2))
print('\nflag count vs result'); print(B.groupby(['exp','nf']).cost.agg(['size','mean',lambda v:(v<=0).mean()]).round(2)); E=X[(X.kind=='book')&~X.day.isin(L.L30)].copy(); E['nf']=sum((E[m]>=np.where(E.exp,C9[m,True],C9[m,False])).astype(int) for m in lab); print('early'); print(E.groupby(['exp','nf']).cost.agg(['size','mean']).round(2)); q=RD.copy(); q['nf']=sum((q[m]>=np.where(q.exp,C9[m,True],C9[m,False])).astype(int) for m in lab if m!='slip'); print('random'); print(q.groupby(['exp','nf']).cost.agg(['size','mean']).round(2))
big=B[B.cost>=20]; print('big winners 20%+',len(big),'by exp',big.groupby('exp').size().to_dict()); 
for m in lab: print(m,'share of the big winners in dearest tenth: exp %.0f%% other %.0f%%'%tuple(100*lab[m][0][B.index][(B.cost>=20)&(B.exp==e)].mean() for e in (True,False)))
