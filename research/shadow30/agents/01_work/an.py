"""tables for every idea; writes rules.csv. py an.py"""
import sys,json,os; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, pandas as pd, numpy as np
rng=np.random.default_rng(1)
def load(f):
    L=[json.loads(l) for l in open(f)] if os.path.exists(f) else []; L=sorted([r for r in L if 'c' in r],key=lambda r:r['day'])
    H={}
    for r in L:
        for n,v in r['c'].items():
            H.setdefault(n,[]).extend([r['day'],r['exp']]+(t if len(t)==9 else t+[0]) for t in v)
    return [r['day'] for r in L],{n:pd.DataFrame(v,columns='day exp i o rr K cost why gt tag sd'.split()) for n,v in H.items()}
Dr,Hr=load('rec.jsonl');Dh,Hh=load('hist.jsonl')
P={'taped30':(Q.L30,Hr),'early16':(Q.E16,Hr)}
Dh=[d for d in Dh if d<'2026-10-19']   # one taped day is in both sources: it counts as taped
Hh={n:x[x.day<'2026-10-19'] for n,x in Hh.items()}
if Dh: P['twoyear']=(Dh,Hh)
base=lambda n:n.split('|')[2]
def dayv(x,ds): return x.sort_values('i').groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100).reindex(ds).fillna(0).values
def chg(o,n):
    a=set(zip(o.day,o.i,o.rr,o.K,o.o));b=set(zip(n.day,n.i,n.rr,n.K,n.o));return a^b
def line(o,n,ds):
    a,b=dayv(o,ds),dayv(n,ds);z=b-a;m=z[rng.integers(0,len(z),(2000,len(z)))].mean(1);x=chg(o,n)
    so,sn=o.cost.sum(),n.cost.sum();dz=n.groupby('day').cost.sum().reindex(ds).fillna(0).values-o.groupby('day').cost.sum().reindex(ds).fillna(0).values
    ko=set(zip(n.day,n.i,n.rr,n.K,n.cost.gt(0)));wl=sum((d,i,r,k,True) not in ko for d,i,r,k,c in zip(o.day,o.i,o.rr,o.K,o.cost) if c>0);ls=sum((d,i,r,k,False) not in ko for d,i,r,k,c in zip(o.day,o.i,o.rr,o.K,o.cost) if c<=0)
    return (f"avg {o.cost.mean():+5.2f}->{n.cost.mean():+5.2f} n {len(o)}->{len(n)} lost {(o.cost<=0).sum()}->{(n.cost<=0).sum()} losing days {(a<0).sum()}->{(b<0).sum()} | day gain {z.mean():+5.2f} ({np.percentile(m,5):+.1f} to {np.percentile(m,95):+.1f}) odd {z[::2].mean():+5.2f} even {z[1::2].mean():+5.2f} no-best-day {(z.sum()-z.max())/max(1,len(z)-1):+5.2f} | sum of trades {dz.sum():+.0f} odd {dz[::2].sum():+.0f} even {dz[1::2].sum():+.0f} | changed {len(x)} on {len({t[0] for t in x})} d, winners lost {wl}, losers gone {ls}")
if __name__=='__main__':
    out=[]
    for pn,(ds,H) in P.items():
        ds=[d for d in ds if d in (Dr if H is Hr else Dh)];print('=====',pn,len(ds),'sessions')
        F={n:x[x.day.isin(ds)] for n,x in H.items()}
        for n,x in F.items():
            if '|' not in n: a=dayv(x,ds);print(f"{n:22} n {len(x):5} avg {x.cost.mean():+5.2f} lost {(x.cost<=0).sum():4} losing days {(a<0).sum():3} day avg {a.mean():+6.2f} | expiry {x[x.exp].cost.mean():+5.2f} ({x.exp.sum()}) other {x[~x.exp].cost.mean():+5.2f}")
        for n,x in F.items():
            if '|' in n and n[0]!='R':
                o=F[base(n)];print(f"{n:28}",line(o,x,ds))
                if pn=='taped30':
                    a,b=dayv(o,ds),dayv(x,ds);c=pd.Series([t[0] for t in chg(o,x)],dtype=object).value_counts()
                    out+=[(n.split('|')[0],n.split('|')[1],base(n),d,round(p,3),round(q,3),int(c.get(d,0))) for d,p,q in zip(ds,a,b)]
        R=F['R|bracket'];print('random times and sides, per trade:');
        for n,x in F.items():
            if n[0]=='R':
                g=x.groupby('day').cost.agg(['sum','size']);i=rng.integers(0,len(g),(2000,len(g)));m=g['sum'].values[i].sum(1)/g['size'].values[i].sum(1);print(f"   {n:14} n {len(x):5} avg {x.cost.mean():+5.2f} ({np.percentile(m,5):+.2f} to {np.percentile(m,95):+.2f}) lost {(x.cost<=0).mean()*100:.0f} %",'added trades avg %+.2f (%d)'%(x[x.tag>0].cost.mean(),(x.tag>0).sum()) if (x.tag>0).any() else '')
        for n,x in F.items():
            if n[0] in 'EF' and (x.tag>0).any(): y=x[x.tag>0];g=y.groupby('day').cost.sum();print(f"   added trades only {n:24} n {len(y)} on {y.day.nunique()} d avg {y.cost.mean():+.2f} lost {(y.cost<=0).sum()} sum {y.cost.sum():+.0f} without best day {g.sum()-g.max():+.0f}")
    pd.DataFrame(out,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv('rules.csv',index=False)
