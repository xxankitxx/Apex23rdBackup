"""Description only: same-dip facts on more trades, and what happened after Nifty was back at the buying level. No rule chosen here."""
import pickle,numpy as np,pandas as pd,sys
sys.argv=['x']; P=pickle.load(open('paths.pkl','rb')); H=pickle.load(open('histL.pkl','rb'))
def auc(x,y):
    ok=np.isfinite(x); x,y=pd.Series(x[ok]),y[ok]; r=x.rank().to_numpy(); n1=y.sum(); n0=(~y).sum(); return (r[y].sum()-n1*(n1+1)/2)/(n1*n0)
for nm,L in (('apex_edge',P['apex_edge']),('others',P['others same exits']),('two years',H)):
    R=[]; back=[];up=0;lo=0; Q=[]
    for d,k,b,sp,bs,gp,n in L:
        b=b[:n+1]; sp=sp[:n+1]; rb=np.fmax.accumulate(b); fin=b[n]-.3
        if not rb[-1]>=5: continue
        up+=1; lo+=fin<=0; arm=int(np.argmax(rb>=5))
        z=np.flatnonzero((np.arange(n+1)>arm)&(sp<=0)&(np.arange(n+1)<n-2))
        if len(z): back.append((b[z[0]],fin))
        d_=np.flatnonzero((rb>=5)&(rb-b>=5)); 
        if len(d_) and d_[0]<n-2:
            t=d_[0]; pk=int(np.nanargmax(b[:t+1])); sk=int(np.nanargmax(sp[:t+1])); w=slice(max(0,t-30),t+1)
            R.append(dict(lost=fin<=0,fin=fin,now=b[t],best=b[pk],peak_min=pk/60,since_prem=t-pk,since_nif=t-sk,spike60=b[pk]-np.nanmin(b[max(0,pk-60):pk+1]),nif_best=sp[sk],nif_back=sp[sk]-sp[t],nif30=sp[max(0,t-30)]-sp[t],nif120=sp[max(0,t-120)]-sp[t],
              size=np.nanmean(bs[w]) if gp is not None else np.nan,futlead=(np.nanmean(gp[w])-np.nanmean(gp[max(0,pk-10):pk+1])) if gp is not None else np.nan))
    x=pd.DataFrame(R); y=x.lost.to_numpy(bool); print(f"\n{nm}: up5 {up} lost {lo}; dipped 5 points {len(x)} lost {y.sum()}; won after the same dip {(~y).sum()} of {up-lo} winners | mean bid at the dip {x.now.mean():+.2f}, mean end {x.fin.mean():+.2f}")
    bk=np.array(back); print(f"   Nifty back at the buying level after +5: {len(bk)} trades, won {(bk[:,1]>0).sum()}, bid then {np.nanmean(bk[:,0]):+.2f}, end {np.nanmean(bk[:,1]):+.2f}")
    print('   '+' | '.join(f"{c} L {x[c][y].median():.1f} W {x[c][~y].median():.1f} rank {auc(x[c].to_numpy(float),y):.2f}" for c in x.columns[2:] if x[c].notna().any()))
    print('   by minute of the best: '+' | '.join(f"{a}-{c} min n {len(q)} lost {100*q.lost.mean():.0f}% bid {q.now.mean():+.1f} end {q.fin.mean():+.1f}" for a,c in ((0,2),(2,5),(5,10),(10,31)) for q in [x[(x.peak_min>=a)&(x.peak_min<c)]] if len(q)))
