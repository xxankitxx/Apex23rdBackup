"""Correct the two-year result by the error the minute-bar rebuild makes on our own taped days (same rules, same signals)."""
import json,glob,numpy as np,collections
rng=np.random.default_rng(9)
def load(fs,kind): 
    o={}
    for f in fs:
        for l in open(f):
            r=json.loads(l)
            if r['kind']==kind: o[(r['day'],r['d'],r['i'] if kind=='any' else 0)]=r
    return o
def v(r,k,m):
    x=r['o'][k]; return None if x=='nostrike' else (0. if x is None else x[m])
def ch(r,k,m):
    a=v(r,k,m); return None if a is None else a-r['o']['base'][m]
def boot(d):
    s=np.array([sum(x) for x in d.values()]); n=np.array([len(x) for x in d.values()]); i=rng.integers(0,len(s),(6000,len(s))); return s.sum()/n.sum(), s[i].sum(1)/n[i].sum(1)
KS=['R1_0','R1_1','R1_2','R1_4','R2_5','R2_10','R2_15','R3_5','R3_7.5','R3_10','R4_itm','R4_otm']
for kind in('book','any'):
    H=load(sorted(glob.glob('h_*.jsonl')),kind); A=load(['x_rec.jsonl'],kind); Z=load(['x_deg.jsonl'],kind)
    C=[k for k in A if k in Z and abs(A[k]['i']-Z[k]['i'])<120]; print(kind,'two-year',len(H),'taped pairs',len(C),'days',len({c[0] for c in C}))
    for k in KS:
        for m,nm in((0,'middle'),(1,'pessimistic')):
            d=collections.defaultdict(list); e=collections.defaultdict(list)
            for q,r in H.items():
                x=ch(r,k,m); x is not None and d[q[0]].append(x)
            for c in C:
                x,y=ch(Z[c],k,m),ch(A[c],k,0); x is not None and y is not None and e[c[0]].append(x-y)
            a,b=boot(d); f,g=boot(e); z=b-g; p=np.percentile(z,[.5,99.5]); print(f"  {k:7}{nm:12} two years {a:+.2f} | false gain of the rebuild {f:+.2f} | corrected {a-f:+.2f} (99 % {p[0]:+.2f} to {p[1]:+.2f})")
