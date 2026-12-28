"""What each candidate formula would have shown on the eight trades: at the fill, one minute in, five minutes in, last second."""
import json,re,bisect
exec(open('an.py').read().split("print('side now rebuilt")[0])
RS=dict(zip(X,[-10587,18860,-10194,7004,20810,13338,-13464,-2054]))
marks={}
for l in open(R+'data/evidence/2026-12-24.jsonl',encoding='utf8'):
    if '"stages"' in l:
        r=json.loads(l)
        def walk(o,p=''):
            if isinstance(o,dict):
                for a,b in o.items():
                    if a=='call' and b: marks[(o['at'],p)]=b['x']
                    else: walk(b,a)
            elif isinstance(o,list): [walk(b,p) for b in o]
        walk(r['stages'])
fam=[['conditions','sidenow','lab'],['sidewatch','premium'],['forecast'],['evidence'],['books'],['desks']]
mean=lambda v:sum(v)/len(v) if v else None
def now(x): return tot(x)
def fixed(x): return 100*sum(q for q in x.values() if q is not None)/9
def family(x):
    g=[mean([x[i] for i in f if x[i] is not None]) for f in fam]; return 100*mean([q for q in g if q is not None])
def five(x): return tot(x) if sum(q is not None and abs(q)>.05 for q in x.values())>=5 else None
def noed(x): return tot({k:v for k,v in x.items() if k!='desks'})
w=lambda t:'  grey ' if t is None else f"{t:+5.0f} {'G' if t>=20 else 'R' if t<=-20 else 'a'}"
col=lambda t:'g' if t>=20 else 'r' if t<=-20 else 'a'
F=[now,fixed,family,five,noed]
print('moment/trade'.ljust(38),*[f.__name__.rjust(9) for f in F],' answered/took a side')
for name,off in(('fill',0),('1 min',60),('5 min',300),('last',1e9)):
    for k,rs in X.items():
        t,at,x=min(rs,key=lambda r:abs(r[0]-off)); x=dict(x)
        if name=='fill':
            f=next((r[2]['forecast'] for r in rs if r[0]<=3 and r[2]['forecast'] is not None),None); x['forecast']=f
            for (a,p),m in marks.items():
                if p=='fill' and abs(a-(at-t))<.01: x.update({i:m[i] for i in IDS if m[i] is not None}); x['desks']=m['desks']
        print(f'{name:6}{k[5:]:22}{RS[k]:+7d}  ',*[w(f(x)).rjust(9) for f in F],sum(q is not None for q in x.values()),sum(q is not None and abs(q)>.05 for q in x.values()),'  ',{a[:5]:round(b,2) for a,b in x.items() if b is not None} if name=='fill' else '')
print('\nall held seconds: share green/amber/red/grey, sign flips and colour changes per trade-minute')
for f in F:
    c=C();ch=0;big=0
    for k,rs in X.items():
        p=None;pt=None
        for _,_,x in rs:
            t=f(x); q='n' if t is None else col(t); c[q]+=1; ch+=p is not None and p!=q; big+=pt is not None and t is not None and abs(t-pt)>=5; p=q; pt=t
    n=sum(c.values()); print(f.__name__,{a:f'{b/n:.0%}' for a,b in c.items()},'colour changes',ch,'jumps>=5',big)
