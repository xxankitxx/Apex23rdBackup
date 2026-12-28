# luck. arg1 = A (independent day shuffle per book), F (family-tied shuffle), B (every book's own average removed, days resampled jointly); arg2 = seed, arg3 = seconds
from sim import *; import time,json
mode,seed,lim=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); t0=time.time(); rg=np.random.default_rng(seed); K,_=world('C'); E=events(K,L.L30); n=len(K); R={}
if mode=='B':
    allm=np.mean([c for b in E for d in b for *_,c in d]); mu=float(F[F.period=='last30'].drop_duplicates('trade').cost.mean())/100+1
    for i,b in enumerate(E):
        m=np.mean([c for d in b for *_,c in d]) if any(b) else mu; E[i]=[[(a,z,max(.02,c-m+mu)) for a,z,c in d] for d in b]
fam=None
if mode=='F':
    day=np.array([[ (np.prod([c for *_,c in d])-1) for d in b] for b in E]); C=np.nan_to_num(np.corrcoef(day)); fam=np.arange(n)
    for i in range(n):
        for j in range(i):
            if C[i,j]>.6: fam[fam==fam[i]]=fam[j]
    print('families',len(set(fam)))
if mode=='B': S=small(E)
out=[]; 
while time.time()-t0<lim:
    if mode=='B': q=rg.integers(0,30,30); perm=np.tile(q,(n,1)); R={k:(P,M[:,q]) for k,(P,M) in S.items()}
    else:
        ps={f:rg.permutation(30) for f in (set(fam) if fam is not None else range(n))}; perm=np.array([ps[fam[i] if fam is not None else i] for i in range(n)]); R=small(E,perm)
    r={f'{k}_{o}':float(f(M).max()) for k,(P,M) in R.items() for o,f in OBJ.items()}
    P=beam(R[3][0],[f(R[3][1]) for f in OBJ.values()],n,60); M=matrix(E,members(P,n),len(P),perm)
    r.update({f'4_{o}':float(f(M).max()) for o,f in OBJ.items()}); out.append(r)
json.dump(out,open(f'null_{mode}_{seed}.json','w')); print(mode,len(out),{k:np.round(np.percentile([x[k] for x in out],[5,50,95])).tolist() for k in out[0]})
