"""The breakout books of docs/193 with THEIR OWN results (after spread and charges, own sales), last 30 sessions, split: had the option itself broken one of its own lines upward
in the 60 seconds before the purchase? A purchase of the same option in the same second by several books counts once in the groups. Needs no price files."""
from hdr import *
import pandas as pd
F=pd.read_pickle(W+'books_raw.pkl'); DD=strike_days(); F=F[F.day.isin(DD)].copy(); ev={}
for d in DD:
    b0=base_of(d)
    for e in breaks(d):
        if e['dir']=='UP' and not (e['label'].startswith('OR') and e['t']-b0<1800): ev.setdefault((d,e['key']),[]).append(e['t'])
F['key']=[f"NIFTY|OPT|{r.expiry}|{int(r.strike)}|{r.rr}" for r in F.itertuples()]
def gap(r):
    v=[r.t_in-t for t in ev.get((r.day,r.key),()) if -1<=r.t_in-t<=60]; return min(v) if v else np.nan
F['since']=[gap(r) for r in F.itertuples()]; F['own']=F.since.notna(); F['di']=[DD.index(d) for d in F.day]; EXP=set(F[F.expiry==F.day].day)
w=np.zeros((10000,40),np.float32); r=np.random.default_rng(6); E=np.array([DD.index(d) for d in sorted(EXP)]); N=np.setdiff1d(np.arange(40),E)
for part in (E,N):
    k=part[r.integers(0,len(part),(10000,len(part)))]
    for j in range(len(part)): np.add.at(w,(np.arange(10000),k[:,j]),1)
def boot(x): S=np.bincount(x.di,x.cost,40); n=np.bincount(x.di,minlength=40).astype(float); m=w@n; return S.sum()/n.sum(),np.where(m>0,(w@S)/np.maximum(m,1),np.nan)
f=lambda v:'%+.2f'%v
def show(nm,x,once=True):
    if once: x=x.groupby(['day','key','sec'],as_index=False).agg(cost=('cost','mean'),own=('own','max'),di=('di','first'))      # same purchase in several books: once, average of their results
    a,b=x[x.own],x[~x.own]; e,B=boot(x); t=f"{nm:32s} n {len(x):4d} lost {int((x.cost<=0).sum()):4d} avg {f(e)} ({f(np.nanpercentile(B,2.5))} to {f(np.nanpercentile(B,97.5))})"
    if min(len(a),len(b))>4:
        e1,b1=boot(a); e2,b2=boot(b); z=b1-b2; t+=f" | own line just broken: n {len(a)} lost {int((a.cost<=0).sum())} avg {f(e1)} | not: n {len(b)} lost {int((b.cost<=0).sum())} avg {f(e2)} | difference {f(e1-e2)} ({f(np.nanpercentile(z,2.5))} to {f(np.nanpercentile(z,97.5))})"
    else: t+=f" | own line just broken: n {len(a)}"
    print(t)
F['sec']=F.t_in.astype(int); L=F[F.period=='last30']; FIRST=['spot_dc12_t12_first','spot_ft_prem10','ch_break','noise_brk','ec_noise_brk','spot_orb45','sq_expand','adv_expand']; RE=['spot_dc12_t12','edge_breakout']; A=FIRST+RE
print('sessions',L.day.nunique(),'| whole 40 days',F.day.nunique())
show('ALL breakout books, last 30',L[L.book.isin(A)]); show(' on the break itself',L[L.book.isin(FIRST)]); show(' on the retest',L[L.book.isin(RE)]); show(' ordinary days',L[L.book.isin(A)&~L.day.isin(EXP)]); show(' expiry days',L[L.book.isin(A)&L.day.isin(EXP)])
show('ALL breakout books, 40 days',F[F.book.isin(A)])
for b in A+['mem_brk','apex_edge','c20_9y','premium_momentum','straddle_spike','random_entry']:
    x=L[L.book==b]
    if len(x): show(b,x,False)
print('THE SAME SPLIT ON THE TEN EARLIER DAYS (28 Oct to 11 Nov), not looked at before')
P=F[F.period!='last30']; print('days',P.day.nunique()); show('ALL breakout books',P[P.book.isin(A)]); show(' on the break itself',P[P.book.isin(FIRST)])
for b in ('spot_dc12_t12_first','spot_ft_prem10','spot_dc12_t12','ch_break','premium_momentum'):
    x=P[P.book==b]
    if len(x): show(b,x,False)
