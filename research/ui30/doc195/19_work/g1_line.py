"""The document's own yardstick (still beyond the line? further than at the break?) beside what the same option does from the same distance at an equal moment.
UP and DOWN breaks, signs turned so that plus = further in the break's direction. Middle of bid and ask at the break second, 60 s and 180 s later. Control as in the design, by direction.
   py g1_line.py FROM TO"""
from core import *
import pickle
a,z=int(sys.argv[1]),int(sys.argv[2]); t0=time.time(); out=[]; DD=strike_days()
DOC={(r[0],r[1],int(r[2])) for r in pickle.load(open(W+'b1_rows.pkl','rb'))}
for day in DD[a:z]:
    w=Week(day); up=up_events(day,w); dn=up_events(day,w,'DOWN'); by={1:collections.defaultdict(list),-1:collections.defaultdict(list)}
    for x in up: by[1][x[1]].append(x[0])
    for x in dn: by[-1][x[1]].append(x[0])
    allv=sorted([x+(1,) for x in up]+[x+(-1,) for x in dn],key=lambda x:x[0]); last={}; C={}
    for i,k,lev,names,px,sg in allv:
        if i-last.get(k,-10**9)<180: continue
        last[k]=i
        if i<60 or i>=w.N-240: continue
        if (k,sg) not in C:
            b,ak,m,age=w.q(k); mv=move(m,age,60); n=w.N; f60=np.full(n,np.nan); f180=np.full(n,np.nan); g=age<=3
            f60[:n-60]=np.where(g[:n-60]&g[60:],m[60:]/m[:n-60],np.nan); f180[:n-180]=np.where(g[:n-180]&g[180:],m[180:]/m[:n-180],np.nan)
            el=np.flatnonzero(np.isfinite(mv)&np.isfinite(f60)&np.isfinite(f180)&~recent(by[sg].get(k,[]),n)); o=el[np.argsort(mv[el],kind='stable')]; C[k,sg]=(m,mv,f60,f180,o,mv[o],age)
        m,mv,f60,f180,o,mo,age=C[k,sg]
        if not (np.isfinite(mv[i]) and np.isfinite(f60[i]) and np.isfinite(f180[i])): continue
        x=mv[i]; tol=max(.2,.1*abs(x)); p,q=np.searchsorted(mo,x-tol,'left'),np.searchsorted(mo,x+tol,'right')
        if q-p<30: continue
        s=o[p:q]; dist=m[i]/lev; r=[day,w.expiry==day,k[-2:]=='CE',sg,(day,k,i+w.t0) in DOC,100*sg*(dist-1),100*sg*(m[i]/px-1)]
        for f in (f60,f180): r+=[sg*(f[i]*dist-1)>0,np.mean(sg*(f[s]*dist-1)>0),sg*(f[i]-1)>0,np.mean(sg*(f[s]-1)>0),100*sg*(f[i]-1),np.median(100*sg*(f[s]-1))]
        out.append(tuple(r))
np.save(W+'line_%02d.npy'%a,np.array([[DD.index(r[0])]+[float(v) for v in r[1:]] for r in out],np.float32)); print(a,z,len(out),round(time.time()-t0,1),'s')
