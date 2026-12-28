"""Did the pair's trades do better when the Forecast Lab's 1 or 2 minute lean agreed at entry? (docs/187 G)
Leans from I/origins (each day from that morning's saved learning, so no look-ahead); trades from K/trades.csv."""
import csv,os,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows=list(csv.DictReader(open(R+"/K/trades.csv"))); O={}
def sec(t): h,m,s=map(int,t.split(":")[:3]); return h*3600+m*60+s
out=[]
for r in rows:
    f=f"{R}/I/origins/{r['day']}.npz"
    if not os.path.exists(f): continue
    if r['day'] not in O: O[r['day']]=np.load(f)['R']
    A=O[r['day']]; tod=(A[:,0]+19800)%86400; e=sec(r.get('t_in') or r.get('time_in') or r['entry_time'])
    i=np.searchsorted(tod,e-1)-1
    if i<0 or e-tod[i]>30: continue
    nh=(A.shape[1]-2)//4; mu=A[i,2:2+nh]; sd=A[i,2+nh:2+2*nh]; sg=1 if r['key'].endswith('CE') else -1
    out.append((r['day'],r['book'],sg*mu[0]/sd[0],sg*mu[1]/sd[1],float(r['net_ret'])))
print("trades with a lean",len(out),"days",len({o[0] for o in out}))
rng=np.random.default_rng(1)
for j,h in ((2,'1 min'),(3,'2 min')):
    z=np.array([o[j] for o in out]); y=np.array([o[4] for o in out]); d=np.array([o[0] for o in out])
    for nm,m in (("against (z<-0.2)",z<-.2),("no lean",abs(z)<=.2),("with (z>0.2)",z>.2)):
        if m.any(): print(h,nm,"n",m.sum(),"lost",(y[m]<0).sum(),"mean %.2f"%y[m].mean(),"median %.2f"%np.median(y[m]))
    a=np.corrcoef(np.argsort(np.argsort(z)),np.argsort(np.argsort(y)))[0,1]
    p=np.mean([abs(np.corrcoef(rng.permutation(len(y)),np.argsort(np.argsort(z)))[0,1])>=abs(a) for _ in range(4000)])
    print(h,"rank correlation %.3f, chance %.2f"%(a,p))
    for b in ('apex_edge','spot_orb45'):
        k=np.array([o[1]==b for o in out]); print("  ",b,"n",k.sum(),"with: lost",((y<0)&k&(z>0)).sum(),"of",(k&(z>0)).sum(),"| against: lost",((y<0)&k&(z<=0)).sum(),"of",(k&(z<=0)).sum())
