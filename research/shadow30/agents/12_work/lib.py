import sys,os,json,re,functools; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import numpy as np,pandas as pd,bench30 as Q,bench as B
W='D:/ApexOptions/research/shadow30/agents/12_work/'; F='D:/ApexOptions/data/research/fastlab/'
BK={'n01_absorb':'n01_rev','n01_release':'n01_rel','n01_ctl_price':'ctl_price_ind','n01_ctl_flow':'ctl_flow','n02_relax':'n02_relax','n02_ctl_mr':'ctl_mr','n06_lead':'n06_lead','n06_ctl_breadth':'ctl_breadth','n01_ctl_price_ind':'ctl_price_ind'}
END=22200                                   # 15:25:00 on the 09:15 clock
class Lab:
    def __init__(s,d):
        z=np.load(F+d+'.npz',allow_pickle=False); s.d=d; s.K=[int(k) for k in z['K']]; s.T=int(z['t_open'])
        f=z['fmid'].astype(float); s.f=pd.Series(f).ffill().values; s.fwd=pd.Series(z['fwd'].astype(float)).ffill().values; s.opt=z['opt']; s.dte0=bool(z['dte0'])
        s.c={}; s.o0=s.opt.astype(float)
    def ok(s,i,a): return a[i]>=30 and not(s.dte0 and i>19800)          # the live books' own limits
    def q(s,k,side):
        if (k,side) not in s.c: a=s.o0[:,s.K.index(int(k)),0 if side>0 else 1]; s.c[(k,side)]=(a[:,0].copy(),a[:,1].copy())
        return s.c[(k,side)]     # bid, ask
@functools.lru_cache(maxsize=1)
def lab(d): return Lab(d)
def strength(n,y):
    m=lambda p:abs(float(re.search(p,y)[1]))
    try:
        if n in('n01_ctl_price','n01_ctl_price_ind','n02_ctl_mr'): return m(r'move ([-+\d.]+)')
        if n=='n01_ctl_flow': return m(r'imbalance ([-+\d.]+)')
        if n=='n02_relax': return m(r'peak ([-+\d.]+)')
        if n=='n01_absorb': return m(r'expected ([-+\d.]+)')
        if n=='n06_lead': return m(r'\(([-+\d.]+) %')
        if n=='n06_ctl_breadth': return m(r'^(\d+)%')
    except TypeError: pass
    return np.nan
def bracket(L,i0,d,S,tight=True):           # the book's own sale rule, seconds after the fill
    f0=L.f[i0]; j=np.arange(i0+1,min(i0+int(S.hold)+1,END)); m=(L.f[j]-f0)*d; h=(m>=S.tp)|(m<=-S.sl)
    if tight and S.stop_px==S.stop_px and S.stop_px is not None: h|=(L.f[j]-S.stop_px)*d<=0
    return j[np.argmax(h)] if h.any() else min(i0+int(S.hold),END)
def timed(L,i0,bid,ask,mins):               # hold minutes, or -10 % on the bid
    e=min(i0+mins*60,END); j=np.arange(i0+1,e); 
    if not len(j): return e
    h=bid[j]<=ask[i0]*.9
    return j[np.argmax(h)] if h.any() else e
def cost(bid,ask,i0,j):                     # bought at the ask at i0, sold at the bid one second after the reason
    s=j+1
    while s<len(bid)-1 and not bid[s]>0: s+=1
    return (bid[s]/ask[i0]-1)*100-B.FEES if ask[i0]>0 and bid[s]>0 else np.nan
def daily(x): return x.sort_values('i').groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100)
