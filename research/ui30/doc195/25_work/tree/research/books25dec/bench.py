"""Shared bench for the 25 Dec book study. Read only. Import it from your own NN_work script:
    import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
    T=B.trades()                       # every trade of every book, with the tape measures (pandas)
    D=B.day('2026-12-23')              # .ltp .bid .bidq .ask .askq .age arrays [contract, second from 09:00:00], .ix {key:row}, .spot
    r=D.sale(key,i_in,i_out)           # net % if bought at the ask at second i_in and sold at the bid at i_out, charges included
"""
import functools,os,numpy as np,pandas as pd
H='D:/ApexOptions/research/books25dec/'; N=24600; SPOT='NIFTY|SPOT'; FEES=0.30      # % of the trade, both sides together
class Day:
    def __init__(s,day):
        z=np.load(H+f'px/{day}.npz',allow_pickle=False); s.day=day; s.keys=[str(k) for k in z['keys']]; s.ix={k:i for i,k in enumerate(s.keys)}
        a=z['a']; s.ltp,s.bid,s.bidq,s.ask,s.askq=(a[:,:,c] for c in range(5)); s.age=z['age']; s.qage=z['qage'] if 'qage' in z.files else None; s.base=int(z['base']); s.spot=s.ltp[s.ix[SPOT]]
    def sec(s,t): return int(t)-s.base
    def known(s,key,t):
        """last, bid, bid units, ask, ask units a buyer could have known at time t. The archive keeps the LAST value of each second, so
        the second of t itself is up to one second in the future; the second before is the newest one that is safe."""
        k,i=s.ix[key],s.sec(t)-1; return tuple(float(c[k,i]) for c in (s.ltp,s.bid,s.bidq,s.ask,s.askq))
    def sale(s,key,i,j):
        k=s.ix[key]; return (s.bid[k,j]/s.ask[k,i]-1)*100-FEES
@functools.lru_cache(maxsize=2)
def day(d): return Day(d)
def days(): return sorted(f[:10] for f in os.listdir(H+'px') if f.endswith('.npz'))
def key(r): return f"NIFTY|OPT|{r.expiry}|{int(r.strike)}|{r.rr}"
def trades(distinct=False):
    d=pd.read_csv(H+'trades_tape.csv',low_memory=False)
    return d.drop_duplicates(['day','rr','strike','t_in','t_out']) if distinct else d
