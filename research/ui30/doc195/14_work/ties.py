"""Row by row: the document's rules with and without an allowance for exact ties. Same widths, same starts; only the comparison changes."""
from lib import *
import events as E, collections
m,B,A,U=E.read_ep()
def one(b,a,u,mid,z,w,sgn,tol):
    aft=np.flatnonzero(u[67:247])+1; far=sgn*(mid[66+aft]-z)/w; hol=np.flatnonzero(np.diff(np.r_[0,aft])>5); stop=hol[0] if len(hol) else len(aft)
    idx=np.flatnonzero(far<=1+tol)
    if len(idx) and idx[0]<stop and aft[idx[0]]<=90:
        ti=idx[0]; end=np.searchsorted(aft,aft[ti]+90,side='right'); sl=aft[ti:min(end,stop)]+66
        h=((b[sl]-z)>=2*w-tol) if sgn==1 else ((z-a[sl])>=2*w-tol); k=((z-a[sl])>=2*w-tol) if sgn==1 else ((b[sl]-z)>=2*w-tol); v=np.flatnonzero(h|k)
        if len(v): return ('held' if h[v[0]] else 'broke'), int(sl[v[0]]-66-aft[ti])
        return ('unresolved' if sl[-1]-66-aft[ti]>=86 else 'censored'), None
    return ('untouched' if stop and aft[stop-1]>=90 else 'censored'), None
C=collections.Counter(); later=0; n=0; close=0
for i,r in enumerate(m.itertuples()):
    b,a,u=B[i],A[i],U[i]; w=np.flatnonzero(u[6:66])+6
    if len(w)<25 or 66-w[-1]>3 or w[0]>16: continue
    mid=(a+b)/2; j=w[-1]
    if abs(mid[j]/r.px-1)>.03: continue
    p=np.searchsorted(w,w-5,side='right')-1; ok=(p>=0)&(w-w[np.maximum(p,0)]<=7)
    if ok.sum()<10: continue
    W=max(.10,a[j]-b[j],float(np.median(np.abs(mid[w[ok]]-mid[w[p[ok]]]))))
    for sgn,txt in ((1,r.sup),(-1,r.res)):
        L=levels(txt)
        if not L: continue
        z=L[0][0]; d=sgn*(mid[j]-z)/W
        if d<1.5: close+=(d>=1.5-1e-9); continue
        n+=1; o0,t0=one(b,a,u,mid,z,W,sgn,0.0); o1,t1=one(b,a,u,mid,z,W,sgn,1e-9)
        if o0!=o1: C[(o0,o1)]+=1
        elif t0!=t1: later+=1
print('visits',n,'changed outcome',dict(C),'| held<->broke',C[('held','broke')]+C[('broke','held')],'| same outcome, other second',later,'| kept out though exactly 1.5 away',close)
