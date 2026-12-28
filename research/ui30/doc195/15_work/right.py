"""Which level names in the document's visits are right? The day's high/low, the opening range and the previous day's values are compared
with the option's own one-second prices (rebuild.py). One flag per real level of set 1, saved beside the tables. No outcomes used.
Usage: right.py <file number 0-4>"""
from rebuild import *
import pickle,collections
P=pickle.load(open(H+'priors.pkl','rb')); f=sorted(glob.glob(H+'out/v1_*.npz'))[int(sys.argv[1])]; t0=time.time()
z=np.load(f,allow_pickle=False); M=z['meta']; K=[str(k) for k in z['keys']]; F=np.full(len(M),-1); C=collections.Counter(); last=None
for i in np.lexsort((M[:,1],M[:,0])):
    m=M[i]
    if m[9]!=0: continue
    di=int(m[0]); key=K[int(m[1])]; ks=int(m[7]); price=round(float(m[12]),2); sec=int(m[4])
    if last!=di: d=Day(DAYS[di]); last=di; LL={}
    if key not in LL: j=d.ix[key]; LL[key]=Lev(d.a[j][:,0],d.age[j])
    L=LL[key]
    if not L.ok: continue
    real={n:v for v,n,_ in L.at(sec-1)[0] if not n.startswith('swing')}; good=True
    for bit,ns in ((1,('day high','day low')),(4,('OR high','OR low'))):
        if ks&bit:
            near=min((n for n in ns if n in real),key=lambda n:abs(price/real[n]-1),default=None); ok=near is not None and abs(price/real[near]-1)<=.005; inside=near is not None and not ok and (price<real[near])==(near in ('day high','OR high'))
            C[(bit,'right' if ok else 'wrong: the option had already been beyond it' if inside else 'wrong: beyond anything in my prices')]+=1; good&=ok
    F[i]=good
np.save(H+f'right_{sys.argv[1]}.npy',F); print(os.path.basename(f),{f'{ {1:"day",4:"opening"}[a]} {b}':v for (a,b),v in sorted(C.items())},f'{time.time()-t0:.0f}s')
