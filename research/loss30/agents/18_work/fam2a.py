import glob,numpy as np,pandas as pd
W='D:/ApexOptions/research/loss30/agents/18_work/'; X=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'fam[0-3].pkl')]); X=X[X.cost.notna()]; D=sorted(X.day.unique()); X['di']=X.day.map({d:i for i,d in enumerate(D)}); r=np.random.default_rng(1); print(len(D)); O=[]; rows=[]
M='run1 run5 avg10 ivjump lead local smile unexp'.split(); X['fam']=X.book.map(lambda b:{'spot_pb45':'PULLBACK','apex_edge':'PULLBACK live','spot_dc12_t12':'12-MINUTE','orb_right':'OPENING RANGE','t28_pb':'T28 pullback','t28_ret':'T28 retest','leader_expiry':'LEADER','leader_normal':'LEADER','sq_expand':'EXPANSION','spot_dual':'DUAL'}.get(b)); X=X[X.fam.notna()]
for (fam,e),x in X.groupby(['fam','exp']):
    for m in M:
        y=x[x[m].notna()]
        if len(y)<100: continue
        for q in (.95,.9,.8):
            f=(y[m]>=y[m].quantile(q)).values; c=y.cost.values; n=len(D); g=np.stack([np.bincount(y.di,c*f,n),np.bincount(y.di,f,n),np.bincount(y.di,c*~f,n),np.bincount(y.di,~f,n)],1); g=g[g[:,1]+g[:,3]>0]; s=g[r.integers(0,len(g),(1000,len(g)))].sum(1); z=s[:,0]/np.maximum(1,s[:,1])-s[:,2]/np.maximum(1,s[:,3]); od=(y.di%2==1).values; dd=lambda k:c[f&k].mean()-c[~f&k].mean()
            O.append((fam,e,m,q,int(f.sum()),int((c[f]>0).sum()),c[f].mean(),c[~f].mean(),*np.percentile(z,[5,95]),dd(od),dd(~od)))
            a=y.assign(nw=np.where(f,0,c)).groupby('day').agg(o=('cost','sum'),n=('nw','sum')); a['c']=y.assign(f=f).groupby('day').f.sum(); rows+=[('two years: refuse dear '+m,f'top{100-100*q:.0f}% '+('expiry' if e else 'other'),fam,d,round(t.o,2),round(t.n,2),int(t.c)) for d,t in a.iterrows() if t.c>0]
O=pd.DataFrame(O,columns='fam exp m q refused won ref_avg kept_avg lo hi odd even'.split()); O.to_pickle(W+'fam2a.pkl'); pd.DataFrame(rows,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(W+'rules_two_years.csv',index=False)
print(X.groupby(['fam','exp']).cost.agg(['size','mean']).round(2)); print('settings',len(O),'dear clearly worse (whole 90% range below 0)',(O.hi<0).sum(),'dear clearly better',(O.lo>0).sum())
print(O[(O.hi<0)|(O.lo>0)].round(2).to_string(index=False)); print(O[O.q==.8].pivot_table(index=['fam','exp'],columns='m',values='ref_avg').round(2)-O[O.q==.8].pivot_table(index=['fam','exp'],columns='m',values='kept_avg').round(2))
