"""Shared pieces of agent 15. Reads only; quotes = research/books25dec/px, levels = sr_in, taken by
levels.py from the original ledgers (48,993 records; first checked row by row against a second extraction of three days)."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import calendar,csv,glob,gzip,math,sys,time
import numpy as np
H='D:/ApexOptions/research/ui30/doc195/15_work/'; PX='D:/ApexOptions/research/books25dec/px/'; LV=H+'lev/'
N=24600; TICK=.05; CLEAR=1.5
def lv(s): return [(float(p.split('|')[0]),p.split('|')[1]) for p in s.split(';')] if s else []
def rows(day):
    out=[]
    for r in csv.DictReader(gzip.open(LV+day+'.csv.gz','rt',encoding='utf-8')):
        if r['has_sr']!='1' or not r['px']: continue
        out.append((r['key'],float(r['t_in']),r['book'],int(r['row']),float(r['px']),lv(r['sup']),lv(r['res'])))
    return out
def spaced(rs,gap=180.):
    """One start per option per 180 s; equal times resolved by book name."""
    g={}
    for r in rs: g.setdefault(r[0],[]).append(r)
    keep=[]
    for k,l in g.items():
        last=-1e18
        for r in sorted(l,key=lambda x:(x[1],x[2],x[3])):
            if r[1]-last<gap: continue
            last=r[1]; keep.append(r)
    return keep
class Day:
    def __init__(s,day):
        z=np.load(PX+day+'.npz',allow_pickle=False); s.day=day; s.keys=[str(k) for k in z['keys']]; s.ix={k:i for i,k in enumerate(s.keys)}
        s.a=z['a']; s.age=z['age']; s.base=int(z['base']); y,m,d=map(int,day.split('-')); assert s.base==calendar.timegm((y,m,d,9,0,0))-19800
        s.c={}
    def opt(s,key):
        """seconds with a usable quote, and bid, ask, sizes, last at every second (2 decimals)"""
        if key in s.c: return s.c[key]
        i=s.ix.get(key)
        if i is None: return None
        l,b,q,a,u=np.round(s.a[i].astype(float).T,2)
        with np.errstate(invalid='ignore'):
            ok=(s.age[i]==0)&np.isfinite(b)&np.isfinite(a)&(b>0)&(a>=b)&(a<=b*1.05)&(q>0)&(u>0)
        r=dict(ok=ok,T=np.flatnonzero(ok),l=l,b=b,a=a,q=q,u=u,mid=(a+b)/2,fresh=s.age[i]==0)
        s.c[key]=r; return r
def start(o,sec):
    """What was known just before the purchase second: last middle price, width, or None if the minute before is not usable."""
    T=o['T']; l0,l1=np.searchsorted(T,[sec-60,sec]); h=T[l0:l1]
    if len(h)<25 or sec-h[-1]>3 or h[0]>sec-50: return None
    j=h[-1]; m=o['mid'][j]; sp=o['a'][j]-o['b'][j]
    e=np.searchsorted(h,h-5,side='right')-1; p=h[np.maximum(e,0)]; ok=(e>=0)&(h-p<=7)
    if ok.sum()<10: return None
    w=max(.10,sp,float(np.median(np.abs(o['mid'][h[ok]]-o['mid'][p[ok]]))))
    return m,w,sp,(m-o['mid'][h[0]])/w
def kind(label): return 'swing' if 'swing' in label else 'opening' if label.startswith('OR') else 'prior' if 'prior' in label else 'day'
DAYS=[os.path.basename(f)[:-4] for f in sorted(glob.glob(PX+'2026*.npz'))]
