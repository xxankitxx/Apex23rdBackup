# controls for the knife check over two years. Same z on: random purchases with Pullback's exits, sister books, z read 1 to 3 s earlier; random dropping, by day
import json,glob,numpy as np,pandas as pd
src=open('two.py').read().split("R=[]")[0]; exec(src); BK=['apex_edge','R|bracket','edge_gate_only','edge_bracket_only','spot_pb45','edge_breakout']; R=[]
import sys
P=int(sys.argv[1])
for l in (open(S0+'01_work/hist.jsonl').readlines()[P::3] if P<3 else []):
    r=json.loads(l); f=glob.glob(f"{H}/fut_*_x_0_{r['day']}.parquet")
    if not f: continue
    f=pd.read_parquet(sorted(f)[0],columns=['datetime','close']); i=(pd.to_datetime(f.datetime)-pd.Timestamp(r['day']+' 09:15:00')).dt.total_seconds().to_numpy().astype(int); a=np.full(22501,np.nan); ok=(i>=0)&(i<22501); a[i[ok]]=f.close.to_numpy(float)[ok]; a=pd.Series(a).ffill().to_numpy(); z=zser(a)
    for b in BK:
        for x in r['c'].get(b) or []:
            sg=1 if x[2]=='CE' else -1; R.append((b,r['day'],r['exp'],x[0],x[4],x[5],*(sg*z[x[0]-k] for k in (0,1,2,3))))
R=pd.DataFrame(R,columns='book day exp i cost why z0 z1 z2 z3'.split()); 
if P<3: R.to_pickle(f'two2_{P}.pkl'); sys.exit()
R=pd.concat([pd.read_pickle(f'two2_{k}.pkl') for k in range(3)]).reset_index(drop=True);  rng=np.random.default_rng(1)
def rep(n,x,m):
    a,b=x[m],x[~m]; ds=sorted(x.day.unique()); A=a.groupby('day').cost.agg(['sum','size']).reindex(ds).fillna(0).values; Bb=b.groupby('day').cost.agg(['sum','size']).reindex(ds).fillna(0).values; i=rng.integers(0,len(ds),(3000,len(ds))); q,p=A[i].sum(1),Bb[i].sum(1); d=q[:,0]/np.maximum(q[:,1],1)-p[:,0]/np.maximum(p[:,1],1)
    print(f"{n:34} refused {len(a)} avg {a.cost.mean():+.2f} lost {100*(a.cost<=0).mean():.0f}% | kept {len(b)} avg {b.cost.mean():+.2f} lost {100*(b.cost<=0).mean():.0f}% | diff {a.cost.mean()-b.cost.mean():+.2f} ({np.percentile(d,5):+.2f} to {np.percentile(d,95):+.2f}) P(diff>=0) {np.mean(d>=0):.3f}")
for b in BK: x=R[R.book==b]; rep(b,x,x.z0<-1.5)
x=R[R.book=='apex_edge']
for k in (1,2,3): rep(f'apex_edge, z read {k} s earlier',x,x[f'z{k}']<-1.5)
for e in (True,False): y=x[x.exp==e]; rep('apex_edge '+('expiry' if e else 'other days'),y,y.z0<-1.5)
ds=sorted(x.day.unique())
def tot(y): return y.sort_values('i').groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100).sum()/len(ds)
def losedays(y): d=y.sort_values('i').groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100); return int((d<=0).sum()),len(d)
m=x.z0<-1.5; g=tot(x[~m]); print('day avg all',round(tot(x),2),'without knives',round(g,2),'losing days',losedays(x),'->',losedays(x[~m])); n=int(m.sum()); r=[tot(x.iloc[np.sort(rng.permutation(len(x))[n:])]) for _ in range(200)]; print('random dropping gives',round(np.mean(r),2),'as good or better',np.mean(np.array(r)>=g))
wt=x.assign(m=m); print(wt.groupby('m').why.value_counts(normalize=True).round(2).unstack())
g=x.sort_values(['day','i']); print('without best day', round((g[~(g.z0<-1.5)].cost.sum()-g.cost.sum()),1))
