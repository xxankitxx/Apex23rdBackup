"""Are the 'previous day' levels the engine showed really the previous session's high, low, close? No outcomes."""
from rebuild import *
import pickle,collections
P=pickle.load(open(H+'priors.pkl','rb')); t0=time.time(); prev=None; R=[]
for i,day in enumerate(DAYS):
    d=Day(day)
    if prev is not None:
        for key in d.keys:
            rec=P.get((day,key))
            if '|OPT|' not in key or key not in prev.ix or not rec: continue
            j=prev.ix[key]; L=Lev(prev.a[j][:,0],prev.age[j])
            if not L.ok: continue
            e=prev.a[j][:,0]; allp=np.flatnonzero(np.isfinite(e)); full_last=round(float(e[allp[-1]]),2) if len(allp) else None
            for q,v in (('hi',L.hi[-1]),('lo',L.lo[-1]),('close',L.x[-1])):
                if q in rec: r=min(rec[q]); R.append((day,prev.day,key,q,r,round(float(v),2),full_last,L.V[0],L.V[-1]))
    prev=d
D=collections.defaultdict(lambda:[0,0])
for r in R:
    D[(r[0],r[1],r[3])][0]+=1; D[(r[0],r[1],r[3])][1]+=abs(r[4]/r[5]-1)<.005
days=sorted({(r[0],r[1]) for r in R})
for a,b in days: print(a,'from',b,{q:tuple(int(x) for x in D[(a,b,q)]) for q in ('hi','lo','close') if (a,b,q) in D})
print([r for r in R if abs(r[4]/r[5]-1)>.02][:12]); print(f'{time.time()-t0:.0f}s')
