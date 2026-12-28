import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, pandas as pd, numpy as np, pickle, json, functools
W='D:/ApexOptions/research/shadow30/agents/04_work/'; FLAT=(15*60-9*60)*60
BK='spot_dual spot_dual_rg spot_dual_lvl lvl_trail lvl_trail_re lvl_trail_rx lvl_trail_rx_c10 lvl_trail_rx_be lvl_trail_be'.split()
def raw(books=BK):
    R=pd.DataFrame(pickle.load(open(W+'raw.pkl','rb'))); return R[R.book.isin(books)]
LV=json.load(open('D:/ApexOptions/data/learning/day_levels.json',encoding='utf-8'))
def ladder(hi,lo,orh,orl,prior,sp,d):
    L=[(prior.get(k),n) for k,n in (('hi','PDH'),('lo','PDL'),('close','PDC')) if prior.get(k)]+[(hi,'DAY HIGH'),(lo,'DAY LOW')]
    if orh is not None: L+=[(orh,'OR HIGH'),(orl,'OR LOW')]
    c=round(sp/100.)*100.; L+=[(c+k*100.,'%.0f'%(c+k*100)) for k in(-2,-1,0,1,2)]
    return sorted([(float(p),n) for p,n in L if (p-sp)*d>=5.],key=lambda x:(x[0]-sp)*d)
def rebuilt(D,i,d):
    s=D.spot[900:i+1]; s=s[np.isfinite(s)&(s>0)]; o=D.spot[900:min(i,3600)+1]; o=o[np.isfinite(o)&(o>0)]; ks=[k for k in sorted(LV) if k<D.day]
    return ladder(s.max(),s.min(),o.max(),o.min(),LV[ks[-1]] if ks else {},float(D.spot[i]),d)
def dist(books=BK,days=None):
    """distinct buys of the family: one row each, with levels and pullback frame"""
    R=raw(books); R=R[R.t_out.notna()]
    if days is not None: R=R[R.day.isin(days)]
    R=R.sort_values(['day','t_in']); out=[]
    for (day,key),g in R.groupby(['day','key']):
        cur=None
        for r in g.itertuples():
            if cur is None or r.t_in-cur['t_in']>3: cur=dict(day=day,key=key,rr=r.rr,strike=r.strike,t_in=r.t_in,entry=r.entry,pb=r.pb,lv=r.lv_ahead,ep=r.ep_type,why=r.why,dte=r.dte_in,books=[r.book],spot_in=r.spot_in); out.append(cur)
            else:
                cur['books'].append(r.book); cur['lv']=cur['lv'] if cur['lv'] is not None else r.lv_ahead
    return pd.DataFrame(out).sort_values(['day','t_in']).reset_index(drop=True)
P0=dict(lvl=False,stop=0,gt=False,be=None,trail=12.,maxhold=None,lost=None)
RG=dict(P0); LVL=dict(P0,lvl=True); LT=dict(LVL,stop=10,gt=True)
def leave(sp,px,i0,e,d,pb,lv,p,flat=FLAT,**kw):
    """as _leave, looking 10 minutes ahead first, then 1 hour, then to the end (same answer, faster)"""
    for h in(600,3600):
        if i0+h<min(flat,len(px)-3):
            j,w=_leave(sp,px,i0,e,d,pb,lv,p,flat=i0+h,**kw)
            if j<i0+h: return j,w
    return _leave(sp,px,i0,e,d,pb,lv,p,flat=flat,**kw)
def _leave(sp,px,i0,e,d,pb,lv,p,flat=FLAT,tol=0.,near=5.,rej=10.,brk=5.,L0=None):
    """first second at which the book sells (decision second), reason. sp,px whole-day seconds; decisions start at i0+1"""
    j1=min(flat,len(px)-3,i0+p['maxhold'] if p.get('maxhold') else 10**9)
    if j1<=i0+1: return i0+1,'TIME'
    s=sp[i0:j1+1]; x=px[i0+1:j1+1]; best=np.fmax.accumulate(s*d)[1:]; s=s[1:]; ev=[(j1-i0-1,9,'TIME')]
    def add(m,o,w):
        z=np.flatnonzero(m)
        if len(z): ev.append((int(z[0]),o,w))
    give=best-s*d
    if pb: add((s-pb['origin'])*d<=0,0,'ORIGIN'); add((s-(pb['ext_px']+d*pb['rng']))*d>=0,0,'TARGET')
    else: add(give>=p["trail"]-tol,0,'TRAIL')
    if p.get('lost') is not None and L0 is not None and not pb: add((s-L0)*d<=-p['lost'],0,'LOST')
    if p['lvl'] and lv:
        act=np.ones(len(s),bool)
        for a in lv:
            g=best-a[0]*d; add(act&(g>=-near)&(g<=brk)&(give>=rej-tol),1,'BOOK %s %.1f'%(a[1],a[0])); act&=g>brk
    if p['stop']: add(x<=e*(1-p['stop']/100),2,'HARD')
    if p['gt'] or p['be']:
        c=np.cumsum(np.r_[0,x]); n=np.arange(1,len(x)+1); lo=np.maximum(0,n-30); av=100*((c[n]-c[lo])/(n-lo)/e-1); pk=np.maximum(0,np.maximum.accumulate(av))
        if p['gt']: add((pk>=20)&(av<=pk*.8),3,'GAINTRAIL')
        if p['be']: add((pk>=p['be'][0])&(av<=p['be'][1]),3,'FLOOR')
    if p.get('lock',True): bp=np.maximum.accumulate(np.r_[e,x])[1:]; add((bp>=e*1.18)&(x<=bp*.9),4,'LOCK')
    t,_,w=min(ev); return i0+1+t,w
def net(D,k,i0,j): 
    s=j+1
    while s<B.N-1 and not D.bid[k,s]>0: s+=1
    return (D.bid[k,s]/D.ask[k,i0]-1)*100-B.FEES,s
def clean(D):
    f=lambda a:pd.Series(np.where(a>0,a,np.nan)).ffill().bfill().to_numpy(); return f(D.spot)
@functools.lru_cache(maxsize=1)
def spot(day): return clean(B.day(day))
@functools.lru_cache(maxsize=4)
def prem(day,k): D=B.day(day); return pd.Series(np.where(D.ltp[k]>0,D.ltp[k],np.nan)).ffill().bfill().to_numpy()
def run(r,p,lv='own',i0=None,**kw):
    """r = row of dist(); returns net %, sale second, reason"""
    D=B.day(r.day); k=D.ix[r.key]; i=D.sec(r.t_in) if i0 is None else i0; d=1 if r.rr=='CE' else -1; e=r.entry if i0 is None else prem(r.day,k)[i0]
    j,w=leave(spot(r.day),prem(r.day,k),i,e,d,r.pb,r.lv if lv=='own' else lv,p,**kw); v,s=net(D,k,i,j); return v,s,w
def table(E,res,name=''):
    """trade table in bench30 form"""
    return pd.DataFrame(dict(day=E.day.values,t_in=E.t_in.values,cost=[a[0] for a in res],why=[a[2] for a in res],s=[a[1] for a in res],peak_bid=np.nan))
