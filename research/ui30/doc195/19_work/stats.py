"""Shared by the result scripts: the tables of c2_events.py, whole-day redraws, the groups."""
from hdr import *
import pickle
B=10000; MIN=(1,3,10); EXP=['2026-11-03','2026-11-09','2026-11-17','2026-11-23','2026-12-01','2026-12-08','2026-12-15','2026-12-22']
DAYS=strike_days(); IX={d:i for i,d in enumerate(DAYS)}
def tab(p):
    F=[np.load(x) for x in sorted(glob.glob(W+p+'_*.npz'))]; z={k:np.concatenate([f[k] for f in F]) for k in F[0].files}
    z['di']=np.array([IX[d] for d in z['day']]); z['ce']=np.char.endswith(z['key'],'CE'); return z
U=tab('e2'); O=tab('o2'); assert sorted(set(U['day'][U['exp']]))==EXP and len(set(U['day']))==len(DAYS)==40
class Boot:
    """whole days drawn again: expiry days among expiry days, ordinary among ordinary"""
    def __init__(s,n=B,seed=19,only=None):
        r=np.random.default_rng(seed); w=np.zeros((n,len(DAYS)),np.float32); al=[i for i in range(len(DAYS)) if only is None or only(DAYS[i])]
        for part in ([i for i in al if DAYS[i] in EXP],[i for i in al if DAYS[i] not in EXP]):
            if part:
                k=np.array(part)[r.integers(0,len(part),(n,len(part)))]
                for j in range(len(part)): np.add.at(w,(np.arange(n),k[:,j]),1)
        s.w=w
    def __call__(s,di,v):
        S=np.bincount(di,v,len(DAYS)); N=np.bincount(di,minlength=len(DAYS)).astype(float); n=s.w@N
        return S.sum()/N.sum(),np.where(n>0,(s.w@S)/np.maximum(n,1),np.nan)
def has(z,*w): return np.any([np.char.find(z['names'],x)>=0 for x in w],axis=0)
def groups(z):
    e=z['exp']; c=z['ce']
    return [('All breaks',np.ones(len(e),bool)),('Calls, ordinary days',c&~e),('Puts, ordinary days',~c&~e),('Calls, expiry days',c&e),('Puts, expiry days',~c&e),
     ('Day high',has(z,'day high')),('Swing high',has(z,'swing high')),('Opening range, after 09:30',has(z,'OR high')),('Previous day',has(z,'prior')),('Two names or more',np.char.find(z['names'],'+')>=0)]
