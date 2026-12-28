"""How often would the owner's rule complete if every input were present? Real minute bars (exchange OHLC and volume),
the live producer's own stages() (apex/option_swings._Day) and a line-for-line port of setup() 'chart' branch. No holes, no pauses.
Usage: sim.py STEP OFFSET"""
import sys,sqlite3,json,collections as C
sys.path.insert(0,'D:/ApexOptions'); sys.dont_write_bytecode=True
from apex.option_swings import _Day,clock
step,off=int(sys.argv[1]),int(sys.argv[2]); OUT=f'D:/ApexOptions/research/ui30/doc194/07_work/sim_{step}_{off}.jsonl'
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
days=con.execute("select day,expiry from expiries where expiry not like 'FUT%' order by day").fetchall(); NB=375
KEYS={}
def load(kind,exp,d,near=None):
    out={}
    if (kind,exp) not in KEYS:
        if kind=='spot': KEYS[kind,exp]=[(0.0,'')]
        else: KEYS[kind,exp]=con.execute("select distinct strike,right from bars where kind=? and expiry=?",(kind,exp)).fetchall()
    rows=[]
    for k,r in KEYS[kind,exp]:
        rows+=con.execute("select strike,right,ts,o,h,l,c,v from bars where kind=? and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(kind,exp,k,r,d+" 09:15",d+" 15:30")).fetchall()
    for k,r,ts,*v in rows:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: out.setdefault((int(k),{'call':'CE','put':'PE'}.get(r,r)),{})[m]=v
    return out
def fill(b):
    if 0 not in b and (not b or min(b)>5): return None
    f=min(b); o=b[f][0]; out=[]; last=o
    for m in range(NB):
        x=b.get(m); 
        if x is None: x=(last,last,last,last,0)
        out.append(x); last=x[3]
    return out
def total(bs):
    q=sum(x[4] for x in bs); return (sum((x[1]+x[2]+x[3])/3*x[4] for x in bs)/q,q) if q>0 else None
def m_(t): return int(t[:2])*60+int(t[3:])-555
FX=[x for (x,) in con.execute("select distinct expiry from bars where kind='fut' and strike=0 order by expiry")]
T0=__import__('time').time(); f=open(OUT,'w')
for i in range(1+off,len(days),step):
    d,E=days[i]; p,_=days[i-1]
    sp=load('spot','',d).get((0,'')); 
    if not sp or len(sp)<370: continue
    now,old=load('opt',E,d),load('opt',E,p); D={}
    for k,b in now.items():
        b=fill(b); 
        if b is None or sum(x[4]>0 for x in b)<200: continue
        ob=old.get(k); pr=total([ob[m] for m in sorted(ob)]) if ob and len(ob)>200 else None
        dd=_Day('x'); dd.prior=pr; dd.since=0; q=t=0.; pl=[];tl=[]
        for m,(o,h,l,c,v) in enumerate(b):
            q0=q; q+=v; t+=(h+l+c)/3*v; av=t/q if q else c; line=(pr[0]*pr[1]+t)/(pr[1]+q) if pr else None
            g=None if line is None else (o-line,c-line,l-line,h-line)
            dd.bars[m]=(h,l,o,c,q,t,0,60,v>0,q0,g,(o-av,c-av,l-av,h-av)); pl.append(line); tl.append(av)
        D[k]=(dd,pl,tl,[x[3] for x in b])
    fx=[next((x for x in FX if x>=d),None)]
    F=load('fut',fx[0],d); P=load('fut',fx[0],p); F=fill(next(iter(F.values()))) if F else None; P=next(iter(P.values()),None) if P else None
    fl=[]
    if F:
        pq=total([P[m] for m in sorted(P)]) if P and len(P)>200 else None; q=t=0.
        for o,h,l,c,v in F:
            q+=v;t+=(h+l+c)/3*v; av=t/q if q else c; s=(c>av)-(c<av)
            if pq: L=(pq[0]*pq[1]+t)/(pq[1]+q); s+=(c>L)-(c<L)
            fl.append(s)
    cache={}
    def st(k,e):
        if (k,e) not in cache: cache[k,e]=D[k][0].stages(e)
        return cache[k,e]
    R=C.Counter(); ev=set(); mem={}; last=None
    for e in range(21,NB+1):
        x=sp.get(e-1) or last; last=x; atm=round(x[3]/50)*50
        for side,o,sg in (('CE','PE',1),('PE','CE',-1)):
            anyc=0
            for pi,s in enumerate((0,1,2,-1)):
                a=(atm-s*50 if side=='CE' else atm+s*50,side); z=(atm+s*50 if side=='CE' else atm-s*50,o)
                nm='atm' if pi==0 else 'oth'
                if a not in D or z not in D or not D[a][0].prior or not D[z][0].prior: R[nm,'unseen']+=1; continue
                b,oo=st(a,e),st(z,e); by=D[a]; sl=D[z]; R[nm,'seen']+=1
                c15=[m_(c[0]) for c in oo.get('c15',[])]; c5=b.get('c5') or None
                before=[c for c in c15 if c5 and c<=m_(c5['t'])-5]
                F_=(fl[e-1]*sg>0) if fl else None
                R[nm,'15']+=bool(c15); R[nm,'15&5']+=bool(before); 
                ok=False
                if before and c5['follow'] and c5['held']:
                    line=(by[2] if c5['ref']=='today' else by[1])[e-1]
                    ok=by[3][e-1]>line and sl[3][e-1]<sl[1][e-1]
                if ok:
                    ev.add((pi,side,c5['t'])); mem[a,z]=(e,c5['ref']); anyc=1
                R[nm,'done']+=ok; R[nm,'done&fut']+=ok and bool(F_)
                # not a looser rule: the same completed event, remembered until the sold leg trades back to its line or the bought leg closes under its own
                if (a,z) in mem:
                    r=mem[a,z][1]; ln=(by[2] if r=='today' else by[1])[e-1]
                    if sl[0].bars[e-1][10][3]>=0 or by[3][e-1]<=ln: del mem[a,z]
                    else: R[nm,'standing']+=1
                if pi==0: R['L',(1 if c15 else 0),(1 if F_ else 0),(1 if before else 0),(1 if ok else 0)]+=1
            R['any','min']+=1; R['any','done']+=anyc
    f.write(json.dumps(dict(d=d,exp=E==d,R=[[str(k),v] for k,v in R.items()],ev=sorted(ev)))+'\n'); f.flush()
print('done',round(__import__('time').time()-T0))
