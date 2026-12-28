"""Ideas 5,6,7: new books on the one-second tape (46 days) and on two-year minute bars. arg: tape | bench"""
import sys,glob,os,pickle; sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/09_work')
from lib09 import *
W='D:/ApexOptions/research/loss30/agents/09_work/'; sp=spots(); bd=bands(sp); jb=jband(); R={}; add=lambda n,r:R.setdefault(n,[]).extend(r); rng=np.random.default_rng(9)
def trap_sq(S,mn):
    st=S.st; out=[]; f=S.f
    for i,sg,(bl,bh) in sq_sig(S):
        far=bl-1 if sg>0 else bh+1; e=min(S.N-1,i+mn*60//st)
        h=np.flatnonzero((f[i+1:e+1]-far)*sg<0)
        if len(h): j=i+1+int(h[0]); out.append((j,-sg,None))
    return sorted(out)
def nb_edges(S,band):
    w,pc,_=band; op=S.f[0]; return max(op,pc)*(1+w),min(op,pc)*(1-w)
def nb_sig(S,band,mode,x):
    """first readings as the book; mode trap: back inside at a minute close within x min -> other side; retest: within x points of the edge, still outside, within 30 min -> break side"""
    up,dn=nb_edges(S,band); c=S.mc; per=60//S.st; st=0; out=[]
    for b in range(5,345):
        s=1 if c[b]>up[b] else -1 if c[b]<dn[b] else 0
        if s and s!=st:
            for q in range(b+1,min(345,b+(x if mode=='trap' else 30)+1)):
                o=(c[q]-up[q]) if s>0 else (dn[q]-c[q])
                if o<=0:
                    if mode=='trap': out.append(((q+1)*per-1,-s,None))
                    break
                if mode=='retest' and o<=x: out.append(((q+1)*per-1,s,None)); break
        st=s
    return out
tape=sys.argv[1]=='tape'; ds=B.days() if tape else sorted(os.path.basename(f)[:10] for f in glob.glob(C09+'/20*.npz')); used=[]
for d in ds:
    S=Tape(d) if tape else Mins(d)
    if not tape and (not S.ok or d not in sp): continue
    used.append(d); z=S.dte0; X=sqx(z); m=M['sq'][z]; add('sq base',seq(S,sq_sig(S),X,m))
    for k in (10,20,40):
        t=trap_sq(S,k); add(f'sqtrap {k}',seq(S,t,X,m))
        r=[(int(i),int(sg),None) for i,sg in zip(sorted(rng.integers(2700//S.st,18900//S.st,len(t))),rng.choice([-1,1],len(t)))]; add(f'rnd sqtrap {k}',seq(S,r,X,m))
    band=(jb if tape else bd).get(d)
    if not z and band is not None:
        add('nb base',nb_run(S,band))
        for k in (10,20,40): add(f'nbtrap {k}',seq(S,nb_sig(S,band,'trap',k),LADN,46))
        for k in (5,10,15): add(f'nbretest {k}',seq(S,nb_sig(S,band,'retest',k),LADN,46))
        r=[(int(i),int(rng.choice([-1,1])),None) for i in sorted(rng.integers(600//S.st,20000//S.st,3))]; add('rnd nb',seq(S,r,LADN,46))
pickle.dump((R,used),open(W+f'w/new_{sys.argv[1]}.pkl','wb')); print(len(used),{k:len(v) for k,v in R.items()})
def line(x,ds):
    if not len(x): return '0 trades'
    a=Q.daily(x).reindex(ds).fillna(0); i=np.random.default_rng(1).integers(0,len(a),(2000,len(a))); g=a.values; qq=g[i].mean(1); c=x.groupby('day').cost.agg(['sum','size']); od=x[x.day.isin(ds[::2])].cost; ev=x[x.day.isin(ds[1::2])].cost
    return f"{len(x)} tr {x.day.nunique()}d lost {(x.cost<=0).sum()} avg {x.cost.mean():+.2f} (odd {od.mean():+.2f} even {ev.mean():+.2f}) no best 2 {(x.cost.sum()-x.cost.nlargest(2).sum())/max(1,len(x)-2):+.2f} | day {g.mean():+.2f} ({np.percentile(qq,5):+.2f},{np.percentile(qq,95):+.2f})"
for n,v in R.items():
    x=frame(v)
    for lab,q in ((('30',Q.L30),('E16',Q.E16)) if tape else (('2y',used),('2y 1st',used[:len(used)//2]),('2y 2nd',used[len(used)//2:]))): print(f"{n:14}{lab:7}",line(x[x.day.isin(q)],list(q)))
