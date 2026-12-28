import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
B=L.B; X=pd.read_pickle('X.pkl'); rng=np.random.default_rng(3)
def rg(x,c='cost'):
    g=x.groupby('day')[c].agg(['sum','size']); v=g.values
    if len(g)<2: return (len(x),len(g))
    i=rng.integers(0,len(v),(3000,len(v))); q=v[i].sum(1); q=q[:,0]/q[:,1]; b=g['sum'].idxmax(); y=x[x.day!=b][c]
    return f"n {len(x)} days {len(g)} losingdays {(g['sum']<=0).sum()} lost {(x[c]<=0).sum()} avg {x[c].mean():+.2f} ({np.percentile(q,5):+.2f},{np.percentile(q,95):+.2f}) nobestday {y.mean():+.2f}"
U=X.sort_values('cost').drop_duplicates('trade'); D=U[U.period=='last30']; fam={'s03':['s03_recruit'],'forecast(p02_clock,top1,p05)':['p02_clock','p02_top1','p05_adaptive'],'mom':['p02_ctl_mom'],'s01':['s01_transmit','s01_ctl_cash','s01_ctl_sfut']}
print('ALL',rg(D)); dl=sorted(D.day.unique())
for n in (4,6,8):
    q=D[D.burst>=n]; print('BURST',n,rg(q)); 
    for k,b in fam.items(): print('   ',k,rg(X[(X.period=='last30')&X.book.isin(b)&(X.burst>=n)].drop_duplicates('trade')))
    print('    expiry',rg(q[q.dte==0]),'| other',rg(q[q.dte>0]),'| odd',rg(q[q.day.isin(dl[::2])]),'| even',rg(q[q.day.isin(dl[1::2])])); print('    by day',q.groupby('day').cost.sum().round(0).to_dict())
print('expiry all',rg(D[D.dte==0]))
# dearness one measure at a time, dearest fifth against the rest, distinct trades
for m in ('prem30','prem60','prem300','vs_avg10','pos10','cap','spread_pct','iv_rise','iv_in','over_mid_pct'):
    c=D[m].quantile(.8); a=D[D[m]>=c]; print('dear by',m,round(c,2),rg(a),'| rest',round(D[D[m]<c].cost.mean(),2),'| lost',round(100*(a.cost<=0).mean()),round(100*(D[D[m]<c].cost<=0).mean()))
# burst alone, no signal
rows=[]
for d in L.ALL:
    T=B.day(d); sp=T.spot; ks=[k for k in T.keys if k.startswith('NIFTY|OPT|')]; exp=min(k.split('|')[2] for k in ks if k.split('|')[2]>=d); ks=[k for k in ks if k.split('|')[2]==exp]
    for side,s in (('CE',1),('PE',-1)):
        kk=[k for k in ks if k.endswith(side)]; 
        if not kk: continue
        st=np.array([float(k.split('|')[3]) for k in kk]); ix=np.array([T.ix[k] for k in kk])
        best=np.abs(st[:,None]-np.nan_to_num(sp)[None]).argmin(0); ok=np.abs(st[best]-sp)<=60
        for n in (4,6,8):
            t=1000; 
            while t<22200:
                if not ok[t]: t+=1; continue
                k=ix[best[t]]; a,b=T.ask[k,t],T.bid[k,t]
                if not(a>0 and b>0 and T.bid[k,t-30]>0) or ((a+b)/(T.ask[k,t-30]+T.bid[k,t-30])-1)*100<n: t+=1; continue
                i=t+1; a=T.ask[k,i]
                if not a>0: t+=1; continue
                e=i+300; bb=np.where(T.bid[k,i+1:e+1]>0,T.bid[k,i+1:e+1],np.nan); r=(bb/a-1)*100; h=np.nan_to_num((r>=5)|(r<=-5)); j=int(h.argmax()) if h.any() else 299
                f=T.bid[k,i+1+j+1]; f=f if f>0 else bb[j]
                x=(sp[i+1:e+1]-sp[i])*s; h=np.nan_to_num((x>=12)|(x<=-10)); jj=int(h.argmax()) if h.any() else 299; g=T.bid[k,i+2+jj]
                rows.append((d,side,n,i,(f/a-1)*100-.3,(g/a-1)*100-.3 if g>0 else np.nan,d==exp)); t=i+j+62
R=pd.DataFrame(rows,columns='day side n i cost pts expd'.split()); R.to_pickle('alone.pkl')
for n in (4,6,8):
    q=R[(R.n==n)]; l=q[q.day.isin(L.L30)]; print('NO SIGNAL burst',n,'last30',rg(l),'| pts exit',round(l.pts.mean(),2),'| expiry',round(l[l.expd].cost.mean(),2),'other',round(l[~l.expd].cost.mean(),2),'| early',rg(q[q.day.isin(L.E16)]))
