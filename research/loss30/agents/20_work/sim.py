import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, itertools
F=L.facts(); G=L._legs(); ACC={b for b in F.book.unique() if b.startswith(('conductor','trial_'))}
BOOKS=sorted(set(F.book.unique())-ACC)+['orb_right']
def sig(b,days): return {(d,t['rr'],t['strike'],t['a']//5,t['z']//10) for d in days for t in L.legs(b,d)}
def prune(books,days,th=.8):
    # largest book first; a smaller book is a copy only if sizes are close AND trades shared (Jaccard), result never looked at
    S={b:sig(b,days) for b in books}; keep=[]; copy={}
    for b in sorted(books,key=lambda b:(b not in('apex_edge','c20_9y','orb_right','spot_orb45'),-len(S[b]),b)):
        for k in keep:
            j=len(S[b]&S[k])/max(1,len(S[b]|S[k]))
            if j>=th: copy[b]=k; break
        else:
            if len(S[b])>=5: keep.append(b)
    return keep,copy
def day_ev(books,d):
    return [(t['a'],i,t['z'],1+t['cost']/100) for i,b in enumerate(books) for t in L.legs(b,d)]
def events(books,days): return [[[(a,z,c) for a,_,z,c in day_ev([b],d)] for d in days] for b in books]
def combos(n,k):
    return np.fromiter(itertools.chain.from_iterable(itertools.combinations(range(n),k)),np.int16).reshape(-1,k)
def members(P,n): return [np.flatnonzero((P==i).any(1)).astype(np.int32) for i in range(n)]
def matrix(E,mem,npool,perm=None):
    """E[book][day]=[(a,z,mult)]; perm[book][slot]=which real day; ties: book order. Returns pool x day %"""
    D=len(E[0]); out=np.empty((npool,D),np.float32)
    for j in range(D):
        ev=sorted((a,i,z,c) for i in range(len(E)) for a,z,c in E[i][j if perm is None else perm[i][j]])
        free=np.full(npool,-1,np.int32); m=np.ones(npool,np.float32)
        for a,i,z,c in ev:
            x=mem[i]; x=x[free[x]<=a]; free[x]=z; m[x]*=c
        out[:,j]=(m-1)*100
    return out

def world(w):
    B=[b for b in BOOKS if (not b.startswith('spot_orb45') if w=='C' else b!='orb_right')]
    return prune(B,L.L30)
FR=lambda M:M.sum(1)                                   # Rs 1 lakh fresh each day (sum of day %)
GR=lambda M:np.log1p(np.maximum(M,-99.9)/100).sum(1)*100      # one lakh growing (log)
OBJ=dict(fresh=FR,grow=GR)
def beam(P3,score3,n,top=200):
    T=set()
    for s in score3:
        for r in np.argpartition(-s,top)[:top]:
            for b in range(n):
                if b not in P3[r]: T.add(tuple(sorted((*P3[r],b))))
    return np.array(sorted(T),np.int16)
def small(E,perm=None):
    n=len(E); R={}
    for k in(1,2,3): P=combos(n,k); R[k]=(P,matrix(E,members(P,n),len(P),perm))
    return R
def quads(E,R,cols,perm=None):
    P=beam(R[3][0],[f(R[3][1][:,cols]) for f in OBJ.values()],len(E)); return P,matrix(E,members(P,len(E)),len(P),perm)
