import numpy as np
import noise as N
from when import previous_loss
A,Z=N.datasets(); h=len(A)//2; S={"year 1":A[:h],"year 2":A[h:],"live":Z}; g=np.random.default_rng(3)
def ci(z): z=np.array(z); b=[g.choice(z,len(z)).mean() for _ in range(4000)]; return f"{z.mean():+5.2f} ({np.percentile(b,2.5):+.1f} to {np.percentile(b,97.5):+.1f})"
def big(a): return f"worst {min(a):+.0f}"
print("EXPIRY DAY, wider exit against today's 10/20, same trades, same bar rule")
for k,V in list(S.items())+[("older both",A)]:
    T=[t for _,_,q in V for t in q if t['b']=='apex_edge' and t['dte']==0]; a=[N.walk(t,20,10,30) for t in T]
    for sl,tg in((15,30),(20,40),(30,60)):
        base, b = N.paired(a, [N.walk(t,tg,sl,30) for t in T])
        if not len(b):
            print(k, sl, tg, "no complete pairs")
            continue
        print(f"{k:10} {sl}/{tg}: lost {sum(base<=0)} -> {sum(b<=0)} of {len(b)}; average {base.mean():+.2f} -> {b.mean():+.2f}; change {ci(b-base)}; unpaired {len(T)-len(b)}")
    if k=="older both":
        for V2,nm in((A,k),):
            d0=[];d1=[]
            for _,_,q in V2:
                e=[t for t in q if t['b']=='apex_edge' and t['dte']==0]
                if not e: continue
                base, wider = N.paired([N.walk(t,20,10,30) for t in e], [N.walk(t,40,20,30) for t in e])
                if len(base)==len(e):
                    d0.append(sum(base))
                    d1.append(sum(wider))
            if not d0: continue
            print(f"   days lost {sum(x<0 for x in d0)} -> {sum(x<0 for x in d1)} of {len(d0)}; worst day {min(d0):+.0f} -> {min(d1):+.0f} (trades overlap, so a guide only)")
print("\nOPENING RANGE by India VIX at the buy")
for lo,hi in((0,12.44),(12.44,14.82),(14.82,np.inf)):
    print(f"VIX {lo}-{hi}: "+" | ".join(f"{k} {N.s([t['ret'] for t in T]) if len(T:=[t for _,_,q in V for t in q if t['b']!='apex_edge' and lo<(t.get('g') or {}).get('vix',np.nan)<=hi])>1 else len(T)}" for k,V in S.items()))
print("\nPULLBACK, normal days, after its own losing trade the same day against not")
for k,V in S.items():
    a=[];b=[]
    for _,_,q in V:
        trades = [t for t in q if t['b']=='apex_edge']
        for t in trades:
            p = previous_loss(trades, t['i'])
            if t['dte']>0 and np.isfinite(p): (b if p else a).append(t['ret'])
    print(k,'after a loss',N.s(b),'| otherwise',N.s(a))
print("\nLIVE WEEKS: the engine's own regime and facts, normal days, Pullback")
P=[t for _,_,q in Z for t in q if t['b']=='apex_edge' and t['dte']>0]
import collections
for f in('regime','gex_regime','strad_state','phase_bucket'):
    c=collections.defaultdict(list); [c[str(t['w'].get(f))].append(t['ret']) for t in P]; print(f,{a:N.s(v) for a,v in c.items() if len(v)>=5})
