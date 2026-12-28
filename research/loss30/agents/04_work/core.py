import sys,inspect; sys.path[:0]=['D:/ApexOptions/research/shadow30/agents/04_work']
import lib as A, numpy as np, pandas as pd, re
src=inspect.getsource(A._leave).replace("add(x<=e*(1-p['stop']/100),2,'HARD')","""
        if p.get('sm'):
            c0=np.cumsum(np.r_[0,x]); n0=np.arange(1,len(x)+1); l0=np.maximum(0,n0-p['sm']); add(((c0[n0]-c0[l0])/(n0-l0)<=e*(1-p['stop']/100))|(x<=e*.8),2,'HARD')
        else: add(x<=e*(1-p['stop']/100),2,'HARD')""").replace('def _leave','def _leave2')
exec(src,A.__dict__); A._leave=A._leave2
from lib import *
BASE={'LT':LT,'RG':RG}
def level0(w):
    m=re.search(r'min (?:high|low) ([\d.]+)',w or ''); return float(m[1]) if m else None
def facts(sp,px,opp,ask,i,d,zero,ext,day0):
    """known at second i-1"""
    r={}; w=px[max(day0,i-600):i]; w=w[np.isfinite(w)]; r['str']=100*(ask/w.mean()-1) if len(w)>120 else np.nan
    if opp is not None:
        s=(px+opp)[max(day0,i-600):i]; s=s[np.isfinite(s)]; r['strad']=100*(s[-1]/s.mean()-1) if len(s)>120 else np.nan
    else: r['strad']=np.nan
    a=slice(max(day0,i-300),i); x,y=sp[a],px[a]; ok=np.isfinite(x)&np.isfinite(y)
    if ok.sum()>60 and x[ok].std()>1: 
        x0=x[ok].mean(); b=np.polyfit(x[ok]-x0,y[ok],1); r['fair']=100*(ask/np.polyval(b,sp[i-1]-x0)-1)
    else: r['fair']=np.nan
    q=px[max(day0,i-600):i][::60]; r['noise']=100*np.nanmedian(np.abs(np.diff(q)/q[:-1])) if len(q)>4 else np.nan
    h=sp[day0:i]; r['fromext']=(np.nanmax(h)-ext if d>0 else ext-np.nanmin(h)) if ext is not None else np.nan
    return r
def held(sp,i,d,L0,X,lim=120):
    m=1e9
    for u in range(i,i+lim):
        v=(sp[u]-L0)*d
        if v<-3: return None
        m=min(m,v)
        if v-m>=X: return u+1
    return None
def variants(sp,px,i,e,d,pb,lv,zero,L0,f,sell,flat):
    """sell(i,j)->net %. Returns {base:setting:(net,in,out)} for the settings that change the sale or the buying second"""
    o={}
    def one(p,i,e,lab): j,w=leave(sp,px,i,e,d,pb,lv,p,flat=flat); o[lab]=(round(sell(i,j),3),int(i),int(j)+1,w[:6])
    for b,p in BASE.items():
        one(p,i,e,b+':base')
        if zero and L0 is not None:
            for X in(2,4,6):
                u=held(sp,i,d,L0,X)
                if u is None or u>=flat-60: o[f'{b}:1/{X}']=None
                else: one(p,u,px[u],f'{b}:1/{X}')
        if p['stop']:
            for s in(10,20,30): one(dict(p,sm=s),i,e,f'{b}:3/{s}')
            for m in(1.5,2,2.5):
                n=f['noise']; one(dict(p,stop=max(10.,m*n) if n==n else 10.),i,e,f'{b}:7/{m}')
    return o
