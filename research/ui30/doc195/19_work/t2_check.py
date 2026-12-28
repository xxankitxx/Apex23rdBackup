"""Slow, plain recomputation of random rows of the event table, by hand-like loops from the raw archive: purchase, three sales, the next equal moment, the average of all equal moments."""
from hdr import *
import random
day=sys.argv[1]; F=[np.load(p) for p in sorted(glob.glob(W+'e2_*.npz'))]; F=[f for f in F if day in set(f['day'])][0]; Z={k:F[k] for k in ('day','key','i','res0','res1','res2','N0','N1','N2','A0','A1','A2','LN1','Lres2','stay','level','ask','mv')}; w=Week(day)
fr=3510 if '2026-10-05'<=day<'2026-11-02' else 1755
def quotes(k):
    p=k.split('|'); j=w.K.index(int(p[3])); r=0 if p[4]=='CE' else 1; B=w.B[:,j,r]; A=w.A[:,j,r]; out=[]; last=None
    for s in range(w.N):
        b,a=float(B[s]),float(A[s])
        if b==b and a==a and b>0 and a>=b: last=(round(b,2),round(a,2),s)
        out.append(last)
    return out
def q(Q,s): x=Q[s] if 0<=s<w.N else None; return x if x and s-x[2]<=3 else None
def sale(Q,s):
    for t in range(s,min(s+61,w.N)):
        if q(Q,t): return q(Q,t)
def trade(Q,s,h):
    b=q(Q,s+1); e=sale(Q,s+1+h)
    if not b or not e: return None
    n=int(100000/(b[1]*65))*65 or 65; sl=-(-n//fr); fb=1.18*(20*sl+.0003563*n*b[1])+.00003*n*b[1]; fs=1.18*(20*sl+.0003563*n*e[0])+.0015*n*e[0]; return 100*(n*e[0]-n*b[1]-fb-fs)/(n*b[1])
def mv(Q,s): a,b=q(Q,s-60),q(Q,s); return 100*((b[0]+b[1])/(a[0]+a[1])-1) if a and b else None
rows=[j for j in range(len(Z['day'])) if Z['day'][j]==day and np.isfinite(Z['N1'][j])]; random.seed(5); ev=collections.defaultdict(list)
for e in breaks(day):
    if e['dir']=='UP' and w.has(e['key']) and not (e['label'].startswith('OR') and int(e['t'])-w.t0<900): ev[e['key']].append(int(e['t'])-w.t0)
bad=0; n=0; keys=sorted({str(Z['key'][j]) for j in rows}); random.shuffle(keys)
for k in keys[:3]:
    Q=quotes(k); M=[mv(Q,s) for s in range(w.N)]; T={}
    def tr(s):
        if s not in T: T[s]=[trade(Q,s,h) for h in (60,180,600)]
        return T[s]
    def ok(s): return 60<=s<=22501-632 and M[s] is not None and None not in tr(s) and not any(0<=s-e<=180 for e in ev[k])
    J=[j for j in rows if Z['key'][j]==k]; random.shuffle(J)
    for j in J[:6]:
        s=int(Z['i'][j]); x=M[s]; tol=max(.2,.1*abs(x)); r=tr(s); later=next((u for u in range(s+602,w.N) if M[u] is not None and abs(M[u]-x)<=tol and ok(u)),None); allm=[u for u in range(60,22501-631) if M[u] is not None and abs(M[u]-x)<=tol and ok(u)]
        A=[sum(tr(u)[h] for u in allm)/len(allm) for h in range(3)] if len(allm)>=30 else [float('nan')]*3
        mid=lambda t:(Q[t][0]+Q[t][1])/2; st=all(mid(t)>Z['level'][j] for t in range(s+1,s+61))
        mine=[*r,*tr(later),*A]; his=[float(Z[c][j]) for c in ('res0','res1','res2','N0','N1','N2','A0','A1','A2')]; d=max(abs(a-b) for a,b in zip(mine,his) if a==a or b==b); n+=1; b=d>2e-3 or st!=bool(Z['stay'][j]); bad+=b
        if b or n<=3: print(k,s,'mine',[round(v,3) for v in mine],'table',[round(v,3) for v in his],'stay',st,bool(Z['stay'][j]))
print(day,'rows compared',n,'different',bad)
