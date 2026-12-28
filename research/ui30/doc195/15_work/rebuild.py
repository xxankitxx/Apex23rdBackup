"""The engine's rule for an option's own levels (apex/engine/strike_levels.py) rebuilt from the one-second prices, whole day."""
from lib15 import *
import json
KEEP=6
class Lev:
    def __init__(s,l,age,prior=None):
        """l = last price carried forward, age = seconds since the last packet; prior = {'hi','lo','close'} or None"""
        sec=np.arange(N); v=(age<=5)&np.isfinite(l)&(l>0)&(sec>=900)&(sec<23400); s.V=np.flatnonzero(v); s.prior=prior or {}
        x=np.round(l[s.V].astype(float),2); s.x=x; s.ok=len(x)>0
        if not s.ok: return
        s.hi=np.maximum.accumulate(x); s.lo=np.minimum.accumulate(x)
        ch=np.r_[True,s.hi[1:]>s.hi[:-1]]; s.hit=s.V[np.maximum.accumulate(np.where(ch,np.arange(len(x)),0))]
        cl=np.r_[True,s.lo[1:]<s.lo[:-1]]; s.lot=s.V[np.maximum.accumulate(np.where(cl,np.arange(len(x)),0))]
        k=np.searchsorted(s.V,1800); s.orh=s.hi[k-1] if k else None; s.orl=s.lo[k-1] if k else None
        m=s.V//60; first=np.r_[0,np.flatnonzero(np.diff(m))+1]; bh=np.maximum.reduceat(x,first); bl=np.minimum.reduceat(x,first); bt=m[first]; n=len(first)
        s.ph=[];s.pl=[]
        for j in range(2,n-3):
            t=s.V[first[j+3]]                                        # the first price of the minute after the two confirming ones
            if bh[j]>max(bh[j-2],bh[j-1],bh[j+1],bh[j+2]): s.ph.append((t,bh[j],bt[j]*60+60))
            if bl[j]<min(bl[j-2],bl[j-1],bl[j+1],bl[j+2]): s.pl.append((t,bl[j],bt[j]*60+60))
        s.pht=np.array([p[0] for p in s.ph]); s.plt=np.array([p[0] for p in s.pl])
    def at(s,sec):
        """[(price, name, second it was set)] known at the end of second `sec`, and the last price"""
        k=np.searchsorted(s.V,sec,side='right')-1
        if k<0: return [],None
        out=[(s.hi[k],'day high',s.hit[k]),(s.lo[k],'day low',s.lot[k])]
        a=np.searchsorted(s.pht,sec,side='right'); out+=[(p[1],'swing high',p[2]) for p in s.ph[max(0,a-KEEP):a]]
        a=np.searchsorted(s.plt,sec,side='right'); out+=[(p[1],'swing low',p[2]) for p in s.pl[max(0,a-KEEP):a]]
        if s.orh is not None or sec<1800:
            if sec<1800: out+=[(s.hi[k],'OR high',s.hit[k]),(s.lo[k],'OR low',s.lot[k])]
            else: out+=[(s.orh,'OR high',1800),(s.orl,'OR low',1800)]
        for q,n in (('hi','prior high'),('lo','prior low'),('close','prior close')):
            if s.prior.get(q): out.append((s.prior[q],n,0))
        return out,s.x[k]
def priors():
    """What the engine itself showed as yesterday's high, low and close of each contract that day: sr_in and the break log."""
    P={}
    for day in DAYS:
        for r in rows(day):
            for v,n in r[5]+r[6]:
                if n.startswith('prior'): P.setdefault((day,r[0]),{}).setdefault({'prior high':'hi','prior low':'lo','prior close':'close'}[n],set()).add(v)
        f=f'D:/ApexOptions/data/paper/strikes_{day}.jsonl'
        if os.path.exists(f):
            with open(f,encoding='utf-8') as h:
                for line in h:
                    if '"prior' not in line: continue
                    e=json.loads(line); P.setdefault((day,e['key']),{}).setdefault({'prior high':'hi','prior low':'lo','prior close':'close'}[e['label']],set()).add(e['level'])
    return P
if __name__=='__main__':
    import collections,pickle
    t0=time.time(); P=priors(); C=collections.Counter(); print('option-days with a recorded previous-day level',len(P),'more than one value',sum(len(v)>1 for p in P.values() for v in p.values()),f'{time.time()-t0:.0f}s')
    pickle.dump(P,open(H+'priors.pkl','wb'))
    for i,day in enumerate(DAYS):
        d=Day(day)
        # previous session's own prices, where the same option is in both files
        prev=Day(DAYS[i-1]) if i else None
        for key in d.keys:
            if '|OPT|' not in key: continue
            C['option-days']+=1; rec=P.get((day,key)); have=prev is not None and key in prev.ix
            C['recorded']+=rec is not None; C['full record of three']+=rec is not None and len(rec)==3; C['in the previous file']+=have; C['either']+=have or (rec is not None)
            C['neither, with levels record']+=(not have) and rec is None and day>='2026-10-28'
            if rec and have:
                j=prev.ix[key]; L=Lev(prev.a[j][:,0],prev.age[j])
                if L.ok:
                    for q,v in (('hi',L.hi[-1]),('lo',L.lo[-1]),('close',L.x[-1])):
                        if q in rec: C['compared']+=1; C['equal within 0.5%']+=abs(min(rec[q],key=lambda y:abs(y-v))/v-1)<.005
        del d,prev
        if time.time()-t0>52: print('stopped at',day); break
    print(dict(C),f'{time.time()-t0:.0f}s')
