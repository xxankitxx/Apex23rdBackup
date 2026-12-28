# every trade with mid-to-mid result, plus 20 slid copies of each book's day (same sides, gaps, holding times, strike distance)
import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np
T=B.trades(); T=T[~T.book.str.startswith(('conductor','trial_','summit'))].copy(); T=T.sort_values(['day','book','t_in']).reset_index(drop=True)
rng=np.random.default_rng(14); LO,HI=1500,22800; NG=20; real=[];gh=[]
for day,g in T.groupby('day'):
    D=B.day(day); g=g.copy(); k=g.apply(B.key,axis=1).map(D.ix).values; i=(g.t_in-D.base).astype(int).values; j=(g.t_out-D.base).astype(int).clip(upper=B.N-1).values
    m0=(D.bid[k,i]+D.ask[k,i])/2; m1=(D.bid[k,j]+D.ask[k,j])/2
    g['i'],g['j']=i,j; g['mid']=(m1/m0-1)*100; g['buy_ask']=D.ask[k,i]; g['sell_bid']=D.bid[k,j]; sp=D.spot
    w=np.array([np.nanmax(sp[max(0,a-1800):a+1])-np.nanmin(sp[max(0,a-1800):a+1]) if np.isfinite(sp[max(0,a-1800):a+1]).any() else np.nan for a in i]); g['rng30']=w; real.append(g)
    # contract table
    P=[x.split('|') for x in D.keys]; tab={}
    for q,x in enumerate(P):
        if x[1]=='OPT': tab.setdefault((x[2],x[4]),[]).append((float(x[3]),q))
    tab={a:(np.array([z[0] for z in sorted(b)]),np.array([z[1] for z in sorted(b)])) for a,b in tab.items()}
    off=g.strike.values-sp[i]; bk=g.book.values; ub,inv=np.unique(bk,return_inverse=True)
    dur=j-i; ex=g.expiry.values; rr=g.rr.values
    for r in range(NG):
        s=rng.integers(600,HI-LO-600,len(ub))[inv]; a=LO+(i-LO+s)%(HI-LO); b=a+dur; ok=(b<B.N-300)&np.isfinite(off)&np.isfinite(sp[a]); c=np.full(len(g),-1); dist=np.full(len(g),999.)
        for key,(ks,qs) in tab.items():
            m=np.where(ok&(ex==key[0])&(rr==key[1]))[0]
            if len(m)==0: continue
            want=(sp[a[m]]+off[m])[:,None]; z=np.abs(ks[None,:]-want); n=z.argmin(1); c[m]=qs[n]; dist[m]=z[np.arange(len(m)),n]
        ok&=(c>=0)&(dist<=75); b=np.where(ok,b,0); a2=np.where(ok,a,0); A=D.ask[c,a2]; Bd=D.bid[c,b]; ok&=np.isfinite(A)&np.isfinite(Bd)&(A>0)&(Bd>0)&(D.age[c,a2]<10)
        gh.append(pd.DataFrame(dict(day=day,book=bk,r=r,rr=rr,strike=c,i=a,j=b,real_net=(Bd/np.where(A>0,A,1)-1)*100-B.FEES,mid=((Bd+D.ask[c,b])/(A+D.bid[c,a2])-1)*100,buy_ask=A,sell_bid=Bd))[ok])
R=pd.concat(real); G=pd.concat(gh)
f=(R.day=='2026-12-24')&(((R.i<13888-28800+28800)&(R.i<12810)&(R.j>12808))|((R.i<20910)&(R.j>20886)))
R['fault']=f; R.to_pickle('R.pkl'); G.to_pickle('G.pkl'); print(len(R),len(G),f.sum(),R[['mid','real_net']].mean().round(2).to_dict(),G[['mid','real_net']].mean().round(2).to_dict())
