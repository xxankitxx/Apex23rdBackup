import sys; sys.argv=['x']; import pickle, numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import noise as N
A,Z=N.A,N.Z; h=len(A)//2; S={"year 1":A[:h],"year 2":A[h:],"live":Z}; g=np.random.default_rng(3)
def ci(z): z=np.array(z); b=[g.choice(z,len(z)).mean() for _ in range(4000)]; return f"{z.mean():+5.2f} ({np.percentile(b,2.5):+.1f} to {np.percentile(b,97.5):+.1f})"
def big(a): return f"worst {min(a):+.0f}"
print("EXPIRY DAY, wider exit against today's 10/20, same trades, same bar rule")
for k,V in list(S.items())+[("older both",A)]:
    T=[t for _,_,q in V for t in q if t['b']=='apex_edge' and t['dte']==0]; a=[N.walk(t,20,10,30) for t in T]
    for sl,tg in((15,30),(20,40),(30,60)):
        b=[N.walk(t,tg,sl,30) for t in T]; print(f"{k:10} {sl}/{tg}: lost {sum(x<=0 for x in a)} -> {sum(x<=0 for x in b)} of {len(T)}; average {np.mean(a):+.2f} -> {np.mean(b):+.2f}; change {ci(np.array(b)-a)}")
    if k=="older both":
        for V2,nm in((A,k),):
            d0=[];d1=[]
            for _,_,q in V2:
                e=[t for t in q if t['b']=='apex_edge' and t['dte']==0]
                if e: d0.append(sum(N.walk(t,20,10,30) for t in e)); d1.append(sum(N.walk(t,40,20,30) for t in e))
            print(f"   days lost {sum(x<0 for x in d0)} -> {sum(x<0 for x in d1)} of {len(d0)}; worst day {min(d0):+.0f} -> {min(d1):+.0f} (trades overlap, so a guide only)")
print("\nOPENING RANGE by India VIX at the buy")
for lo,hi in((0,12.44),(12.44,14.82),(14.82,99)):
    print(f"VIX {lo}-{hi}: "+" | ".join(f"{k} {N.s([t['ret'] for t in T]) if len(T:=[t for _,_,q in V for t in q if t['b']!='apex_edge' and lo<t['g']['vix']<=hi])>1 else len(T)}" for k,V in S.items()))
print("\nPULLBACK, normal days, after its own losing trade the same day against not")
for k,V in S.items():
    a=[];b=[]
    for _,_,q in V:
        p=None
        for t in q:
            if t['dte']>0 and t['b']=='apex_edge': (b if p is not None and p<=0 else a).append(t['ret'])
            if t['b']=='apex_edge': p=t['ret']
    print(k,'after a loss',N.s(b),'| otherwise',N.s(a))
print("\nLIVE WEEKS: the engine's own regime and facts, normal days, Pullback")
P=[t for _,_,q in Z for t in q if t['b']=='apex_edge' and t['dte']>0]
import collections
for f in('regime','gex_regime','strad_state','phase_bucket'):
    c=collections.defaultdict(list); [c[str(t['w'].get(f))].append(t['ret']) for t in P]; print(f,{a:N.s(v) for a,v in c.items() if len(v)>=5})
