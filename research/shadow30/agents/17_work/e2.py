import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from e1 import *
import json
W='D:/ApexOptions/research/shadow30/agents/01_work/'
SM={r['day']:[(t[0]+901,t[1]+900,0,t[4]) for t in r['c']['apex_edge']] for r in map(json.loads,open(W+'rec.jsonl')) if 'c' in r}
BAD=('2026-11-25','2026-12-01','2026-12-08','2026-12-10','2026-12-14')
for d in BAD: print(d,'real',[(hms(D.sec(r.t_in)),r.rr,round(r.cost,1)) for D in [B.day(d)] for r in Ax[Ax.day==d].itertuples()],'sim',[(hms(a),round(c,1)) for a,b,_,c in SM[d]])
def mkp(which):
    def pair2(day,orb):
        a=SM[day] if which=='all' or day in which else [(B.day(day).sec(r.t_in),B.day(day).sec(r.t_out),0,float(r.cost)) for r in Ax[Ax.day==day].itertuples()]
        free=-1; out=[]
        for i,o,k,c in sorted(a+orb):
            if i<free: continue
            out.append((k,c)); free=o
        return out
    return pair2
import e1
for nm,w in (('Pullback redone on 5 faulty mornings',BAD),('both books simulated, all days','all')):
    e1.pair=mkp(w); e1.rep(nm,mk(1))
R=[json.loads(l) for l in open(W+'hist.jsonl')]; D=sorted(r['day'] for r in R if 'c' in r); X={r['day']:r for r in R}
s=np.array([sum(t[4] for t in X[d]['c']['apex_edge']) for d in D]); n=np.array([len(X[d]['c']['apex_edge']) for d in D])
q=np.array([(lambda j:s[j].sum()/n[j].sum())(rng.choice(len(s),30,replace=False)) for _ in range(20000)]); w=np.array([s[j:j+30].sum()/n[j:j+30].sum() for j in range(len(s)-29)])
print('live weeks through the same minute-bar rebuild +1.53: random 30 days reach it %.1f %%; overlapping %d of %d'%((q>=1.53).mean()*100,(w>=1.53).sum(),len(w)))
