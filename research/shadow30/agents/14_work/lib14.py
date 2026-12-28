import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, numpy as np, pandas as pd
A="conductor conductor_sl conductor_wp60 conductor_d1 conductor_fd conductor_fo conductor_xs conductor_rt conductor_v1 conductor_candidate conductor_m conductor_g1 conductor_g2 conductor_g3 conductor_g4 conductor_f1 conductor_f2 conductor_f3 conductor_f4 conductor_f5 conductor_f6 conductor_ts conductor_alt".split()
C=['day','book','rr','strike','expiry','t_in','t_out','hold_min','entry','bid','ask','spread_pct','reason','real_net','peak_bid','low_bid','ret','net','dte']
def T(days=None):
    d=pd.read_csv(B.H+'trades_tape.csv',usecols=C); d=d[d.day.isin(days or Q.L30)].copy(); d['cost']=d.real_net
    d['key']='NIFTY|OPT|'+d.expiry.astype(str)+'|'+d.strike.astype(int).astype(str)+'|'+d.rr
    return d[d.cost.notna()&d.t_out.notna()].reset_index(drop=True)
def match(ev,t):
    """each event -> its book's own trade of the same contract, filled -1..15 s after the event"""
    g={k:v.sort_values('t_in') for k,v in t.groupby(['day','book','key'])}; out=[]
    for r in ev.itertuples():
        v=g.get((r.day,r.book,r.key)); i=None
        if v is not None:
            w=v[(v.t_in>=r.t-1.5)&(v.t_in<=r.t+15)]
            if len(w): i=w.index[0]
        out.append(i)
    return out
