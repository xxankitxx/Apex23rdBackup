"""My code with the document's three unwritten details: history at least 25 quotes, last within 3 s, first within the first 10 s of the minute, and no allowance for rounding of exact ties."""
from lib import *
import events as E
m,B,A,U=E.read_ep()
def run(tol,hist_rule):
    C={}; starts=close=0; per={}
    for n,r in enumerate(m.itertuples()):
        b,a,u=B[n],A[n],U[n]; q=E.scale(b,a,u)
        if q is None: continue
        m0,sp0,mv,nq=q
        if hist_rule:
            w=np.flatnonzero(u[6:66])+6
            if len(w)<25 or 66-w[-1]>3 or w[0]>16: continue
        if abs(m0/r.px-1)>.03: continue
        starts+=1; w=max(.10,sp0,mv); mid=(b+a)/2
        for side,sgn,txt in (('support',1,r.sup),('resistance',-1,r.res)):
            L=levels(txt)
            if not L: continue
            z=L[0][0]
            if sgn*(m0-z)/w<1.5-tol: close+=1; continue
            aft=np.flatnonzero(u[67:247])+1; far=sgn*(mid[66+aft]-z)/w; hol=np.flatnonzero(np.diff(np.r_[0,aft])>5); stop=hol[0] if len(hol) else len(aft)
            o='censored'; idx=np.flatnonzero(far<=1+tol); rs=None
            if len(idx) and idx[0]<stop and aft[idx[0]]<=90:
                ti=idx[0]; end=np.searchsorted(aft,aft[ti]+90,side='right'); sl=aft[ti:min(end,stop)]+66
                h=((b[sl]-z)>=2*w-tol) if sgn==1 else ((z-a[sl])>=2*w-tol); k=((z-a[sl])>=2*w-tol) if sgn==1 else ((b[sl]-z)>=2*w-tol)
                v=np.flatnonzero(h|k)
                if len(v): o='held' if h[v[0]] else 'broke'; rs=sl[v[0]]-66-aft[ti]
                elif sl[-1]-66-aft[ti]>=86: o='unresolved'
            elif stop and aft[stop-1]>=90: o='untouched'
            C[o]=C.get(o,0)+1
            if o in('held','broke'): per[(side,o)]=per.get((side,o),0)+1; C['through']=C.get('through',0)+(rs==0)
    return starts,close,sum(C[k] for k in ('untouched','held','broke','censored','unresolved')),C,per
print('document rules, no allowance  ',run(0.0,True)); print('document rules, ties counted  ',run(1e-9,True))
