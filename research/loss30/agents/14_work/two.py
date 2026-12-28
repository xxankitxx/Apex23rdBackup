import json,glob,pickle,numpy as np,pandas as pd,math
H='D:/ApexOptions/data/research/hist1s'; A=1-math.exp(-math.log(2)/1200); S0='D:/ApexOptions/research/shadow30/agents/'
def zser(p):
    n=len(p); r=np.full(n,np.nan); r[15:]=p[15:]-p[:-15]; v=4.; k=0; z=np.zeros(n)
    for i in range(15,n):
        if np.isfinite(r[i]): k+=1; a=max(1/(k+1),A); v+=a*(abs(r[i])-v); z[i]=r[i]/max(v,5.)
    return z
R=[]
for l in open(S0+'01_work/hist.jsonl'):
    r=json.loads(l); t=r['c'].get('apex_edge') or []
    if not t: continue
    f=glob.glob(f"{H}/fut_*_x_0_{r['day']}.parquet")
    if not f: continue
    f=pd.read_parquet(sorted(f)[0],columns=['datetime','close']); i=(pd.to_datetime(f.datetime)-pd.Timestamp(r['day']+' 09:15:00')).dt.total_seconds().to_numpy().astype(int); a=np.full(22501,np.nan); ok=(i>=0)&(i<22501); a[i[ok]]=f.close.to_numpy(float)[ok]; a=pd.Series(a).ffill().to_numpy(); z=zser(a)
    for x in t:
        sg=1 if x[2]=='CE' else -1; R.append((r['day'],x[0],x[4],x[5],sg*z[x[0]],sg*z[min(x[0]+1,22500)]))
R=pd.DataFrame(R,columns='day i cost why z z1'.split()); R.to_pickle('two.pkl'); rng=np.random.default_rng(1); ds=sorted(R.day.unique()); od={d:n%2==0 for n,d in enumerate(ds)}
def dayr(x): return x.sort_values('i').groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100).reindex(ds).fillna(0)
base=dayr(R); print('two years',len(R),'trades',len(ds),'days avg',R.cost.mean().round(2))
for c in (1.,1.5,2.):
    m=R.z<-c; a,b=R[m],R[~m]; g=dayr(b)-base; o=np.array([od[d] for d in ds]); q=[g.values[rng.integers(0,len(g),len(g))].mean() for _ in range(2000)]; rd=[b2.mean() for b2 in (R.cost.values[rng.permutation(len(R))[:m.sum()]] for _ in range(4000))]
    print(f"knife z<-{c}: refused {m.sum()} on {a.day.nunique()} days, lost {(a.cost<=0).sum()} won {(a.cost>0).sum()} avg {a.cost.mean():+.2f} | kept avg {b.cost.mean():+.2f} lost {100*(b.cost<=0).mean():.0f}% | day gain {g.mean():+.2f} ({np.percentile(q,5):+.2f} to {np.percentile(q,95):+.2f}) odd {g[o].mean():+.2f} even {g[~o].mean():+.2f} | random refusals this bad {np.mean(np.array(rd)<=a.cost.mean()):.2f}")
R['y']=R.day.str[:4]+R.day.str[5:7].astype(int).gt(6).map({True:'H2',False:'H1'}); m=R.z<-1.5; print(R[m].groupby('y').cost.agg(['size','mean']).round(2).join(R[~m].groupby('y').cost.agg(['size','mean']).round(2),rsuffix='_kept'))
O=pd.DataFrame(sum((pickle.load(open(f,'rb'))[0]['right'] for f in glob.glob(S0+'02_work/h_*.pkl')),[])); 
for c in (4.72,): m=O.pre>=c; print('ORB run-up>=4.72 two years: refused',m.sum(),'avg',O.cost[m].mean().round(2),'lost',(O.cost[m]<=0).sum(),'kept',(~m).sum(),O.cost[~m].mean().round(2))
# calibration on recorded days, Nifty seconds instead of the future
import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
T=pd.read_pickle('T2.pkl'); T=T[T.book=='apex_edge'].copy(); w=[]
for d,g in T.groupby('day'):
    z=zser(pd.Series(L.B.day(d).spot[900:]).ffill().to_numpy())
    for x in g.itertuples(): w.append((x.z,(1 if x.rr=='CE' else -1)*z[x.i-900-1],x.cost))
w=np.array(w,float); print('recorded z against z from Nifty seconds: corr',np.corrcoef(w[:,0],w[:,1])[0,1].round(2),'below -1.5: engine',(w[:,0]<-1.5).sum(),'mine',(w[:,1]<-1.5).sum(),'both',((w[:,0]<-1.5)&(w[:,1]<-1.5)).sum(),'mine avg refused',w[w[:,1]<-1.5,2].mean().round(2),'kept',w[w[:,1]>=-1.5,2].mean().round(2))
