from fast import *
from collections import defaultdict
fam=[('pair',lambda b:b in('apex_edge','spot_orb45')),('c20',lambda b:'c20_' in b),('all',lambda b:True)]
E=['own','sell +5','sell +10','sell +15','sell +20','stop -10','stop -5','after +5 keep +1','after +10 keep +3','wait for +5, stop -30','wait for +10, stop -30']
I=[B.EI[e] for e in E]
def conds(d,r):
    f=r[5]; F=P['data'][d]['facts']; t=r[0]//60; D=P['data'][d]; sp=D['spot'][:t]; st=D['straddle'][:t]
    yield 'day', 'expiry' if F['expiry'] else 'eve' if F['eve'] else 'other'
    yield 'hour', '0<45' if t<45 else '1<105' if t<105 else '2<195' if t<195 else '3<285' if t<285 else '4late'
    for k,c in (('rv15_spot',(8,12,18)),('vix',(13,15,17)),('er60',(.1,.25,.4)),('range_vs_norm',(.7,1,1.4)),('mv300',(-15,0,15)),('day_move',(-80,0,80)),('agree_same',(3,8,15)),('agree_other',(1,4,10)),('breadth_dir',(-.2,0,.3,.6)),('spread_pct',(.15,.3))):
        v=f.get(k)
        if v is not None:
            if k in('mv300','day_move') : v=v*(1 if r[2]=='CE' else -1)
            yield k,str(sum(v>x for x in c))+f' of {c}'
    yield 'vw',str(f.get('vwap_side_with')); yield 'gex',str(f.get('gex_regime')); yield 'reg',str(f.get('regime'))
    yield 'gap',str(sum(abs(F['gap'] or 0)>x for x in(40,90)))
    if t>16 and np.isfinite(st[-1]) and np.isfinite(st[-15]): yield 'strad15',str(sum((st[-1]/st[-15]-1)*100>x for x in(-3,-1,1,3)))
for n,fn in fam:
    A=defaultdict(lambda:defaultdict(list))
    for d in P['days']:
        for r in P['data'][d]['rows']:
            if fn(r[1]) and r[0]<21600:
                for c in conds(d,r): A[c][d].append([r[3][i] for i in I])
    print(n,E)
    for c in sorted(A):
        m=np.array([np.mean(v,0) for v in A[c].values()]); N=sum(len(v) for v in A[c].values()); w=np.concatenate([np.array(v) for v in A[c].values()]); x=w.mean(0)
        if N>=8: print(f"{c[0][:11]:11} {c[1][:22]:22} n{N:6} d{len(m):3} won {100*(w[:,0]>0).mean():3.0f} |"," ".join(f"{q:+6.2f}" for q in x))
