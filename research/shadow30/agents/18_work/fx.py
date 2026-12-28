from lib import *
T=pd.read_pickle('T.pkl'); y=T[(T.book=='c20_9y')&(T.dte>0)&T.day.isin(L30)]; f=T[(T.book=='fx_c20_9y')&(T.dte>0)&T.day.isin(L30)]; R=[]
for r in y.itertuples():
    z=f[(f.day==r.day)&(f.key==r.key)&((f.i-r.i).abs()<=5)]
    if len(z): z=z.iloc[0]; R.append((r.day,r.i,r.key,r.j,z.j,r.c,z.c,z.reason))
P=pd.DataFrame(R,columns='day i key jy jf cy cf why'.split()); P['fc']=P.why.str.contains('FORECAST'); c=P[P.fc&(P.jf<P.jy)].copy()
print(len(P),'pairs;',len(c),'sold earlier by the forecast; its result',c.cf.mean().round(2),'min',c.cf.min().round(1),'own later result',c.cy.mean().round(2)); print('hold minutes',((c.jf-c.i)/60).describe().round(1).to_dict())
gain=[]; ctl=[]; rng=np.random.default_rng(2); draws=np.zeros(1000); base=c.cy.values
for n,r in enumerate(c.itertuples()):
    D=B.day(r.day); k=D.ix[r.key]; b=D.bid[k]; e=D.ask[k,r.i]; seg=(b[r.i+30:r.jy+1]/e-1)*100-.3; ok=np.flatnonzero(seg>0)      # any second in profit after costs
    draws+= (seg[rng.choice(ok,1000)] if len(ok) else r.cy)-r.cy
draws/=len(c); m=(c.cf-c.cy).mean(); print('change a trade: forecast %+.2f; sale at a random second when in profit %+.2f, as good %.0f %%'%(m,draws.mean(),100*(draws>=m).mean()))
# the forecast says sell at the first profit over x: how does it do against simply selling at that profit, over ALL pairs (losers without a forecast sale included)
def tgt(x):
    out=[]
    for r in P.itertuples():
        D=B.day(r.day); k=D.ix[r.key]; b=D.bid[k]; e=D.ask[k,r.i]; seg=(b[r.i+1:r.jy+1]/e-1)*100-.3; h=seg>=x; out.append(seg[min(int(h.argmax())+1,len(seg)-1)] if h.any() else r.cy)
    return np.array(out)
print('all pairs: own %.2f, forecast %.2f'%(P.cy.mean(),P.cf.mean()),{x:round(float(tgt(x).mean()),2) for x in (1,2,3,4,5,7,10)}); P['d']=P.cf-P.cy
g=P.groupby('day').d.sum(); print('days',len(g),'better',(g>0).sum(),'worse',(g<0).sum()); print(P[P.d.abs()>.01].groupby(P.day>='2026-12-01').d.agg(['size','mean','median']).round(2)); s=np.sort(P.d.values); print('mean change all pairs %.2f, without best two %.2f, without worst two %.2f, sd %.1f'%(s.mean(),s[:-2].mean(),s[2:].mean(),s[s!=0].std()))
ex=f[~f.index.isin([0])]; have=set(zip(P.day,P.i)); add=[r for r in f.itertuples() if not any(r.day==a and abs(r.i-b)<=5 for a,b in have)]; v=np.array([r.c for r in add]); print('extra buys',len(v),'avg',v.mean().round(2),'lost',(v<=0).sum())
# the forecast may only speak after the bid has been 5 % up. Fair control: same trades, sold after a wait drawn from the forecast's own waits since +5 %, shuffled between trades
Z=[]
for r in P.itertuples():
    D=B.day(r.day); k=D.ix[r.key]; b=D.bid[k]; e=D.ask[k,r.i]; w=b[r.i+1:r.jy+1]/e-1; h=w>=.05
    if h.any(): t0=r.i+1+int(h.argmax()); Z.append((r.day,t0,r.jy,r.jf if r.fc and r.jf<r.jy else 10**9,(b[t0:r.jy+1]/e-1)*100-.3,r.cy,r.cf if r.fc and r.jf<r.jy else r.cy))
wt=np.array([min(z[3],10**8)-z[1] if z[3]<10**9 else 10**8 for z in Z]); own=np.array([z[5] for z in Z]); me=np.array([z[6] for z in Z]); q=[]
for _ in range(3000):
    p=rng.permutation(wt); q.append(np.mean([z[4][min(max(x,0),len(z[4])-1)] if x<len(z[4]) else z[5] for x,z in zip(p,Z)]))
q=np.array(q); print('trades that were 5 %% up: %d, forecast sold %d, median wait %.0f s; result own %.2f, forecast %.2f, shuffled waits %.2f (as good in %.0f %%)'%(len(Z),(wt<10**8).sum(),np.median(wt[wt<10**8]),own.mean(),me.mean(),q.mean(),100*(q>=me.mean()).mean()))
print('sold at the first +5 %% second (next second): %.2f'%np.mean([z[4][min(1,len(z[4])-1)] for z in Z]))
