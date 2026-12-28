import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, numpy as np, pandas as pd, json, functools, warnings; warnings.filterwarnings('ignore')
L30,E16=Q.L30,Q.E16; ODD=set(L30[::2]); EVEN=set(L30[1::2])
def comp(v): return ((1+np.asarray(v)/100).prod()-1)*100
def daily(x,ds,c='c'):
    g={d:comp(v) for d,v in x.sort_values('i').groupby('day')[c]}
    return np.array([g.get(d,0.) for d in ds])
def one(x):
    v=x.c.values
    if not len(v): return 'none'
    s=np.sort(v); w2=(v.sum()-s[-2:].sum())/max(1,len(v)-2)
    dd=x.groupby('day').c.sum(); bd=dd.idxmax(); r=x[x.day!=bd].c
    return f'n={len(v)} lost={int((v<=0).sum())} avg={v.mean():+.2f} no2={w2:+.2f} noBestDay={r.mean() if len(r) else np.nan:+.2f}({bd[5:]}) days={x.day.nunique()}'
def cmp(old,new,ds=L30,tag=''):
    a,b=daily(old,ds),daily(new,ds); z=b-a; r=np.random.default_rng(1); n=len(z)
    m=z[r.integers(0,n,(4000,n))].mean(1)
    print(f'  {tag}: day gain {z.mean():+.2f} ({np.percentile(m,5):+.2f},{np.percentile(m,95):+.2f}) odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} noBestDay {(z.sum()-z.max())/(n-1):+.2f} better/worse {(z>0).sum()}/{(z<0).sum()} | day avg {a.mean():+.2f}->{b.mean():+.2f}')
    return z
def full(old,new,tag):
    print(tag); print('  old30',one(old[old.day.isin(L30)])); print('  new30',one(new[new.day.isin(L30)])); cmp(old,new,L30,'30')
    if old.day.isin(E16).any(): print('  newE ',one(new[new.day.isin(E16)])); cmp(old,new,E16,'early')
def rdrop(old,keep,ds=L30,n=3000,seed=3):
    """keep: bool mask. Share of equal-count random drops that give a day gain at least as good; and per-trade version."""
    o=old[old.day.isin(ds)].sort_values('i'); k=keep[o.index].values; c=o.c.values; di=o.day.map({d:i for i,d in enumerate(ds)}).values
    lg=np.log1p(np.clip(c,-99.9,None)/100); f=lambda m:np.expm1(np.bincount(di,lg*m,minlength=len(ds))).mean()*100
    r=np.random.default_rng(seed); base=f(np.ones(len(c))); me=f(k)-base; nn=int(k.sum()); q=[]; av=[]
    for _ in range(n):
        m=np.zeros(len(c)); s=r.choice(len(c),nn,replace=False); m[s]=1; q.append(f(m)-base); av.append(c[s].mean())
    print(f'  random drop of {len(c)-nn}: day gain {np.mean(q):+.2f} (mine {me:+.2f}), as good in {100*np.mean(np.array(q)>=me):.0f} %; per trade kept {c[k].mean():+.2f}, as good in {100*np.mean(np.array(av)>=c[k].mean()):.0f} %; dropped avg {c[~k].mean():+.2f}, winners lost {(c[~k]>0).sum()}')
def load(lag=0):
    """all trades; c = ask at the buy second to bid at the sale second, less 0.30; c1 = both one second later (from the tape)."""
    T=B.trades(); T=T[T.t_out.notna()&T.real_net.notna()].copy(); T['i']=0; T['j']=0; T['c1']=np.nan; T['key']=[B.key(r) for r in T.itertuples()]
    out=[]
    for d,g in T.groupby('day'):
        D=B.day(d); g=g.copy(); g['i']=[D.sec(t) for t in g.t_in]; g['j']=[D.sec(t) for t in g.t_out]
        k=np.array([D.ix[x] for x in g.key]); i=np.clip(g.i.values+1,0,B.N-1); j=np.clip(g.j.values+1,0,B.N-1)
        g['c1']=(D.bid[k,j]/D.ask[k,i]-1)*100-B.FEES; out.append(g)
    T=pd.concat(out); T['c']=T.real_net; T.index=range(len(T)); return T
