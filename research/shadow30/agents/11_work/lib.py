import sys,os,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,bench as B
BK='straddle_spike futures_only random_entry premium_momentum fade_switch fade_switch_r002 fade20 fade60 fade60x fade3x'.split()
SEC=lambda h,m:(h-9)*3600+m*60            # index of a clock time (index 0 = 09:00:00)
class C:                                   # nearest-strike picker on what was recorded
    def __init__(s,D):
        s.D=D; s.e=sorted({k.split('|')[2] for k in D.keys if '|OPT|' in k}); s.e0=[x for x in s.e if x>=D.day][0]
        s.t={r:sorted((int(float(k.split('|')[3])),D.ix[k]) for k in D.keys if '|OPT|' in k and k.split('|')[2]==s.e0 and k.endswith('|'+r)) for r in('CE','PE')}
        s.dte=0 if s.e0==D.day else 1
    def atm(s,i,r,far=60):
        sp=s.D.spot[i]; b=None
        if not sp>0: return None
        for K,k in s.t[r]:
            if s.D.ask[k,i]>0 and s.D.bid[k,i]>0 and abs(K-sp)<=far and (b is None or abs(K-sp)<b[0]): b=(abs(K-sp),K,k)
        return b and (b[1],b[2])
def sell(D,k,s):
    while s<B.N-1 and not D.bid[k,s]>0: s+=1
    return s
def net(D,k,i,j): j=sell(D,k,j); return (D.bid[k,j]/D.ask[k,i]-1)*100-B.FEES
def bracket(D,k,i,up=20,dn=10,hold=1800,last=None):
    end=min(i+hold,last or SEC(15,25),B.N-3); e=D.ask[k,i]; r=(D.ltp[k,i+1:end]/e-1)*100
    h=np.where((r>=up)|(r<=-dn))[0]; j=i+1+h[0] if len(h) else end
    return net(D,k,i,j+1),j+1
def nifx(D,k,i,s,stop,tgt,hold,trail=False,last=None):
    """exit on Nifty points: target/stop bracket, or (trail) stop then a trail of the same distance once that far ahead"""
    end=min(i+hold,last or SEC(15,25),B.N-3); m=s*(D.spot[i+1:end]-D.spot[i])
    if trail:
        b=np.maximum.accumulate(np.nan_to_num(np.maximum(m,0))); lvl=np.where(b>=stop,b-stop,-stop); h=np.where(m<=lvl)[0]
    else: h=np.where((m>=tgt)|(m<=-stop))[0]
    j=i+1+h[0] if len(h) else end
    return net(D,k,i,j+1),j+1
def table(rows): return pd.DataFrame(rows)     # needs day,t_in,cost,peak_bid
def peak(D,k,i,j): return (np.nanmax(D.bid[k,i:j+1])/D.ask[k,i]-1)*100
LOG=[]
def log(idea,setting,book,old,new):
    """the luck-check rows, always all 30 sessions"""
    o=old[old.day.isin(Q.L30)]; n=new[new.day.isin(Q.L30)]; a=Q.daily(o) if len(o) else pd.Series(dtype=float); b=Q.daily(n) if len(n) else pd.Series(dtype=float)
    for d in Q.L30:
        x,y=o[o.day==d],n[n.day==d]; kx=set(zip(x.t_in.round(0),x.cost.round(2))); ky=set(zip(y.t_in.round(0),y.cost.round(2)))
        LOG.append((idea,setting,book,d,round(a.get(d,0),3),round(b.get(d,0),3),max(len(kx-ky),len(ky-kx))))
def flush(fn): pd.DataFrame(LOG,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(fn,index=False)
def J(old,new,seed=1):
    j=Q.judge(old,new,seed=seed); f=lambda v:float(v)
    o,n=j['old'],j['new']; g=lambda c:f"{c.get('lost',0)}/{c.get('trades',0)} avg {c.get('avg')} losing days {c.get('losing_days')}/{c.get('days')}"
    return f"{g(o)} -> {g(n)} | day gain {f(j['day_gain'])} ({f(j['range90'][0])} to {f(j['range90'][1])}) odd {f(j['odd'])} even {f(j['even'])} halves {f(j['first_half'])}/{f(j['second_half'])} better/worse {j['days_better']}/{j['days_worse']} w/o best {f(j['gain_without_best_day'])}"
