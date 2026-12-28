import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,gzip,math,numpy as np
W='D:/ApexOptions/research/ui30/doc195/20_work/'
T=pickle.load(open(W+'trades2.pkl','rb')); P=pickle.load(gzip.open(W+'paths.pkl.gz','rb'))
def key(r): return (r['day'],r['key'],round(r['t_in'],1),round(r['t_out'] or r['t_in']+r['hold_s'],1))
def valid(px,age,maxage=5):
    b,a=px[:,1],px[:,3]; return np.isfinite(b)&np.isfinite(a)&(b>0)&(a>=b)&(a<=b*1.05)&(age<=maxage)
def inside(r,maxage=5):
    """seconds after the purchase, bid, ask, bid units, for the seconds strictly between purchase and sale"""
    p=P[key(r)]; x0=p['i']-p['lo']; x1=p['j']-p['lo']; s=slice(x0+1,x1); px=p['px'][s]; v=valid(px,p['age'][s],maxage); k=np.flatnonzero(v); sec=k+p['i']+1+p['base']+1-r['t_in']
    return sec,px[k,1].astype(float),px[k,3].astype(float),px[k,2].astype(float)
def breaks(sec,bid,ask,S,hold=60.):
    """episodes of the option standing under a support S: it opens when the ask is under S (whole quote under), it closes when the bid is back at or over S.
    returns [(second it broke, second it was regained or None, last second seen)]"""
    out=[]; st=None
    for t,b,a in zip(sec,bid,ask):
        if st is None:
            if a<S-1e-6: st=t
        elif b>=S-1e-6: out.append((st,t,t)); st=None
    if st is not None: out.append((st,None,sec[-1]))
    return out
def cohorts():
    out={}
    def uniq(X):
        s=set(); y=[]
        for r in X:
            k=key(r)
            if k not in s: s.add(k); y.append(r)
        return y
    out['Pullback']=uniq([r for r in T if r['book']=='apex_edge']); out['Opening range']=uniq([r for r in T if r['book']=='spot_orb45']); out['Both live books']=uniq([r for r in T if r['book'] in ('apex_edge','spot_orb45')]); out['Account']=uniq([r for r in T if r['acct']])
    return out
def zopt(r): return min(max(.004*r['entry'],.15),3.)                                   # one zone of the option, rupees (document 195, 5.2)
def zn(r): return min(max(r['s_sigma15']/2,1.5),6.) if r['s_sigma15'] else 3.            # one zone of Nifty, points (same place)
def nifty_levels(r):
    """Nifty levels ahead of the purchase in the trade's direction: name -> points away. The opening-range book buys the break of the day's own
    extreme, so that extreme is not counted as a wall for it."""
    a=dict(r['ahead'])
    if r['book']=='spot_orb45' or r.get('src')=='spot_orb45' or r['ep_type']=='ORB': a.pop('day extreme')
    return {k:v for k,v in a.items() if v>0}
def q1(r):
    s=r['sr_in']
    if not s: return None
    return bool(s.get('res')) and s['room_up_pct']<2.5
def q2(r):
    if not r['delta_in']: return None
    z=zn(r); L=[v for v in nifty_levels(r).values() if v>z]
    return bool(L) and min(L)<.10*r['entry']/abs(r['delta_in'])
def q3parts(r):
    s=r['sr_in']; o=bool(s and s.get('res')) and s['res'][0][0]-r['entry']<=zopt(r); n=any(v<=zn(r) for v in nifty_levels(r).values()); w=r['wall'] is not None and abs(r['wall'])<=zn(r); return o,n,w
def q3(r): return any(q3parts(r))
