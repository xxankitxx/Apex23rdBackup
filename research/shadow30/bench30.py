"""Shared bench, last-30-sessions study of the shadow books. Read only. In your script:
    import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, bench as B
    T=Q.t30()            # all book trades of the last 30 taped sessions (columns as in books25dec, plus `cost` = net result used here)
    E=Q.early()          # the 16 sessions before them, for a check on days you did NOT choose the rule on
    Q.card(x)            # one line for any set of trades
    Q.judge(old,new)     # a rule: result per trade before and after, two halves, day-resampled range, losing trades and days
    Q.sim(day,key,i,exit)# replay another exit: exit(D,k,i,j)->True to sell at second j; bought at the ask, sold at the bid ONE second later
`cost` = real_net: bought at the ask, sold at the bid, 0.30 % charges. Days are all-in, compounded, starting equal each day."""
import numpy as np,pandas as pd,bench as B
DAYS=B.days(); L30=DAYS[-30:]; E16=DAYS[:-30]
def _t(ds):
    d=B.trades(); d=d[d.day.isin(ds)].copy(); d['cost']=d.real_net; return d[d.cost.notna()&d.t_out.notna()]
def t30(): return _t(L30)
def early(): return _t(E16)
def daily(x,c='cost'): return x.sort_values('t_in').groupby('day')[c].apply(lambda v:((1+v/100).prod()-1)*100)
def card(x,c='cost'):
    if not len(x): return dict(trades=0)
    d=daily(x,c); v=x[c]
    return dict(days=len(d),losing_days=int((d<=0).sum()),trades=len(v),lost=int((v<=0).sum()),avg=round(v.mean(),2),mid=round(v.median(),2),best=round(v.max(),1),worst=round(v.min(),1),
        avg_without_best2=round((v.sum()-v.nlargest(2).sum())/max(1,len(v)-2),2),day_avg=round(d.mean(),2),was10_lost=int(((x.peak_bid>=10)&(v<=0)).sum()),was10=int((x.peak_bid>=10).sum()))
def judge(old,new,c='cost',n=2000,seed=1):
    """old,new = trade tables (new may have fewer, more or re-priced trades). Compares the DAY result; days with no trade count 0."""
    ds=sorted(set(old.day)|set(new.day)); a=daily(old,c).reindex(ds).fillna(0); b=daily(new,c).reindex(ds).fillna(0); z=(b-a).values
    r=np.random.default_rng(seed); m=np.array([z[r.integers(0,len(z),len(z))].mean() for _ in range(n)])
    odd,even=z[::2].mean(),z[1::2].mean(); h=len(z)//2
    return dict(old=card(old,c),new=card(new,c),day_gain=round(z.mean(),2),range90=(round(np.percentile(m,5),2),round(np.percentile(m,95),2)),odd=round(odd,2),even=round(even,2),
        first_half=round(z[:h].mean(),2),second_half=round(z[h:].mean(),2),days_better=int((z>0).sum()),days_worse=int((z<0).sum()),gain_without_best_day=round((z.sum()-z.max())/max(1,len(z)-1),2))
def sim(day,key,i,exit,last=None):
    """Bought at the ask at second i. Returns (net %, second sold). Forced out at `last` (default 15:25)."""
    D=B.day(day); k=D.ix[key]; last=min(last or (15*60+25-9*60)*60,B.N-3)
    for j in range(i+1,last):
        if exit(D,k,i,j): break
    else: j=last
    s=j+1
    while s<B.N-1 and not D.bid[k,s]>0: s+=1
    return (D.bid[k,s]/D.ask[k,i]-1)*100-B.FEES,s
