# luck, fast version: SAME beam search on real and shuffled days. modes A F B as a4.py
from sim import *; import time,json
seed,lim=int(sys.argv[1]),float(sys.argv[2]); rg=np.random.default_rng(seed); K,_=world('C'); E0=events(K,L.L30); n=len(K)
mu=float(F[F.period=='last30'].drop_duplicates('trade').cost.mean())/100+1; EB=[]
for b in E0:
    x=[c for d in b for *_,c in d]; m=np.mean(x) if x else mu; EB.append([[(a,z,max(.02,c-m+mu)) for a,z,c in d] for d in b])
day=np.array([[np.prod([c for *_,c in d])-1 for d in b] for b in E0]); C=np.nan_to_num(np.corrcoef(day)); fam=np.arange(n)
for i in range(n):
    for j in range(i):
        if C[i,j]>.6: fam[fam==fam[i]]=fam[j]
P2=combos(n,2); m2=members(P2,n); P1=combos(n,1); m1=members(P1,n)
def go(E,perm=None):
    r={}; P=P1; M=matrix(E,m1,n,perm); 
    for k in(1,2,3,4):
        if k==2: P=P2; M=matrix(E,m2,len(P),perm)
        if k>2: P=beam(P,[f(M) for f in OBJ.values()],n,60); M=matrix(E,members(P,n),len(P),perm)
        r.update({f'{k}_{o}':float(f(M).max()) for o,f in OBJ.items()})
    return r
real=go(E0); print('REAL same search',{k:round(v) for k,v in real.items()},'mu',mu,'families',len(set(fam))); out=dict(A=[],F=[],B=[]); t0=time.time()
while time.time()-t0<lim:
    out['A'].append(go(E0,np.array([rg.permutation(30) for _ in range(n)])))
    if time.time()-t0>lim: break
    out['B'].append(go(EB,np.tile(rg.integers(0,30,30),(n,1))))
    json.dump(dict(real=real,**out),open(f'luck_{seed}.json','w'))
json.dump(dict(real=real,**out),open(f'luck_{seed}.json','w'))
for m,o in out.items():
  if o: print(m,len(o),{k:np.round(np.percentile([x[k] for x in o],[5,50,95])).tolist()+[round(float(np.mean([x[k]>=real[k]-1e-3 for x in o])),2)] for k in o[0]})
