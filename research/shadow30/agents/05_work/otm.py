"""Every normal-day trade of the five out-of-the-money books: the same two seconds, other strikes."""
from lib import *
X=pd.read_csv('x.csv',low_memory=False); X=X[X.book.isin(['t28_d46','t28_core','t28_all','t28_core_fill','t28_d46_fill'])&~X.exp&X.cost.notna()]
X=X.drop_duplicates(['day','rr','strike','k','t_out']); o=[]
for day,z in X.groupby('day'):
    M=Day2(day); D=M.D
    for r in z.itertuples():
        i,j=D.sec(r.k),D.sec(r.t_out); a=M.side(r.rr,i); d=1 if r.rr=='CE' else -1
        if not a: continue
        sale=lambda k:(D.bid[k,j]/D.ask[k,i]-1)*100-B.FEES if D.bid[k,j]>0 and D.ask[k,i]>0 else np.nan
        n=min(a,key=lambda y:abs(y['K']-D.spot[i])); n=n if abs(n['K']-D.spot[i])<=26 else None; b=M.band(r.rr,i); it=next((y for y in a if y['K']==r.strike-50*d),None)
        ow=D.ix[B.key(r)]; sp=lambda k:(D.ask[k,i]/D.bid[k,i]-1)*100
        o.append(dict(day=day,l30=r.l30,fill=r.fill,own=sale(ow),delta=abs(r.delta_in),otm=(r.strike-D.spot[i])*d,near=sale(n['k']) if n else np.nan,ndelta=abs(n['delta']) if n else np.nan,samek=bool(n and n['K']==r.strike),band=sale(b['k']) if b else np.nan,onein=sale(it['k']) if it else np.nan,sown=sp(ow),snear=sp(n['k']) if n else np.nan,ltp=D.ltp[ow,i]))
o=pd.DataFrame(o); o.to_csv('otm.csv',index=False); print('distinct',len(o),'days',o.day.nunique(),'really out of the money',(o.otm>0).mean().round(2),'delta',o.delta.mean().round(3),'nearest strike is the same contract',o.samek.mean().round(2))
rng=np.random.default_rng(1)
def line(n,z,c):
    z=z[z[c].notna()&z.own.notna()]; df=(z.own-z[c]); s=df.groupby(z.day).sum(); m=df.groupby(z.day).size()
    if len(z)<5: return
    q=[(lambda ii:s.values[ii].sum()/m.values[ii].sum())(rng.integers(0,len(s),len(s))) for _ in range(2000)]
    print(f"{n:24} vs {c:6} n {len(z):4} days {len(s)} own {z.own.mean():+.2f} other {z[c].mean():+.2f} diff {df.mean():+.2f} ({np.percentile(q,5):+.2f} to {np.percentile(q,95):+.2f}) lost own {(z.own<=0).sum()} other {(z[c]<=0).sum()} | winners own {z.own[z.own>0].mean():.1f} other {z[c][z[c]>0].mean():.1f} losers {z.own[z.own<=0].mean():.1f} {z[c][z[c]<=0].mean():.1f}")
for l in(True,False):
    for f in(False,True):
        for c in('near','band','onein'): line(('L30' if l else 'E16')+(' filler' if f else ' pullback'),o[(o.l30==l)&(o.fill==f)],c)
z=o[~o.samek&o.near.notna()&o.l30]
for c in('near',): line('L30 all, other contract',z,c)
