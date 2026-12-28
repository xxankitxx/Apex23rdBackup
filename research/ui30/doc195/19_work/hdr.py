"""Common header of agent 19: one thread, low priority, paths, loaders. Reads only."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,glob,time,calendar,collections,sys
import numpy as np
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/19_work/'; PX=R+'research/books25dec/px/'
def strike_days(): return sorted(os.path.basename(p)[8:18] for p in glob.glob(R+'data/paper/strikes_*.jsonl'))
def px_days(): return sorted(os.path.basename(p)[:10] for p in glob.glob(PX+'20*.npz'))
def breaks(day):
    with open(R+f'data/paper/strikes_{day}.jsonl','rb') as f: return [json.loads(x) for x in f if x.strip()]
def base_of(day): y,m,d=map(int,day.split('-')); return calendar.timegm((y,m,d,9,0,0))-19800
class Day:
    """Archive of one day. ok = a usable quote at that second as document 195 defines it (packet of that very second, both sides and sizes, ask at most 1.05 x bid)."""
    def __init__(s,day):
        with np.load(PX+day+'.npz',allow_pickle=False) as z:
            s.day=day; s.keys=[str(k) for k in z['keys']]; s.ix={k:i for i,k in enumerate(s.keys)}; a=z['a']; s.age=z['age']; s.base=int(z['base'])
        assert s.base==base_of(day)
        s.ltp,s.bid,s.bidq,s.ask,s.askq=(np.round(a[:,:,c].astype(np.float64),2) for c in range(5)); s.N=a.shape[1]
        s.exp={k:(k.split('|')[2]==day if '|OPT|' in k else False) for k in s.keys}
O=R+'research/itm5dec/out/'
class Week:
    """Every option of the nearest expiry, one row a second from 09:15:00 to 15:30:00 (22,501), last packet of each second. Not only what books bought.
    q(key) -> bid, ask, mid, age: last known quote (carried forward) and its age in seconds."""
    def __init__(s,day):
        with np.load(O+f'opt_{day}.npz') as z:
            s.day=day; s.K=[int(k) for k in z['K']]; s.expiry=str(z['expiry']); s.t0=int(z['t_open']); s.B=z['bid']; s.A=z['ask']; s.L=z['ltp']
        s.N=s.B.shape[0]; s.c={}
    def has(s,key): p=key.split('|'); return p[2]==s.expiry and int(p[3]) in s.K
    def q(s,key):
        if key in s.c: return s.c[key]
        p=key.split('|'); j=s.K.index(int(p[3])); r=0 if p[4]=='CE' else 1
        b,a=s.B[:,j,r].astype(np.float64),s.A[:,j,r].astype(np.float64); ok=np.isfinite(b)&np.isfinite(a)&(b>0)&(a>=b)
        ix=np.maximum.accumulate(np.where(ok,np.arange(s.N),-1)); h=np.maximum(ix,0); age=np.where(ix<0,9999,np.arange(s.N)-ix)
        b=np.round(np.where(ix<0,np.nan,b[h]),2); a=np.round(np.where(ix<0,np.nan,a[h]),2)
        s.c[key]=(b,a,(a+b)/2,age); return s.c[key]
