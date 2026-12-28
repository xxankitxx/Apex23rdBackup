import json,re,bisect,collections,sys
import numpy as np
R='D:/ApexOptions/'; C=collections.Counter
IDS=['evidence','forecast','conditions','sidenow','books','sidewatch','premium','desks','lab']
X=json.load(open('x.json')); M=[json.loads(l) for l in open(R+'data/paper/readings_2026-12-24.jsonl')]; MT=[m['ts'] for m in M]
tot=lambda x:(lambda v:100*sum(v)/len(v) if v else None)([q for q in x.values() if q is not None])
# 24 Dec: side now from the engine's own minute line; how good was the rebuild while held
same=nn=0
for k,rs in X.items():
    if '12-24' not in k: continue
    side=k.split()[1][-2:]
    for t,at,x in rs:
        q=bisect.bisect_right(MT,at)-1; m=M[q]['now']
        v=0 if not m['side'] else (1 if m['side']==side else -1)*min(4,abs(m['score']))/4
        nn+=1; same+=abs(v-x['sidenow'])<=.25; x['sidenow']=v
print('side now rebuilt within one step of the minute line while held',same,nn)
print('\n1 COUNTS PER TRADE (held seconds)')
A=C();S=C();N=0
for k,rs in X.items():
    n=C(sum(v is not None for v in x.values()) for _,_,x in rs); s=C(sum(v is not None and abs(v)>.05 for v in x.values()) for _,_,x in rs)
    print(k,len(rs),'answered',dict(sorted(n.items())),'took a side',dict(sorted(s.items())))
    if '12-24' in k: A+=n;S+=s;N+=len(rs)
print('24 Dec answered',{a:f'{b/N:.0%}' for a,b in sorted(A.items())},'took a side',{a:f'{b/N:.0%}' for a,b in sorted(S.items())})
print('\n2 TOP TWO CARRY; BAND')
z=C();n=0
def band(x,of=9):
    v=[q for q in x.values() if q is not None]; s=sum(v); m=of-len(v); return 100*(s-m)/of,100*(s+m)/of
col=lambda t:'g' if t>=20 else 'r' if t<=-20 else 'a'
for k,rs in X.items():
    if '12-24' not in k: continue
    for _,_,x in rs:
        n+=1; t=tot(x); v=sorted((abs(q) for q in x.values() if q is not None),reverse=True); z['two readings make >=60% of all pull']+=sum(v[:2])>=.6*sum(v)
        lo,hi=band(x); z['colour could change whatever the missing say']+=not(col(lo)==col(hi)); z['sign could change']+=lo<0<hi
        z['strong for and strong against together']+=any((q or 0)>=.5 for q in x.values()) and any((q or 0)<=-.5 for q in x.values())
        z['green']+=t>=20; z['red']+=t<=-20
        f=sum((q or 0)>.05 for q in x.values());g=sum((q or 0)<-.05 for q in x.values()); z['green or red with |for-against|<2']+=abs(t)>=20 and abs(f-g)<2; z['coloured']+=abs(t)>=20
print({a:f'{b} {b/n:.0%}' for a,b in z.items()},n)
print('\n3 LEFT / CAME BACK, second to second (same trade)')
for d in('12-23','12-24'):
    ev=[];real=[];ids=C();flips=C()
    for k,rs in X.items():
        if d not in k: continue
        for (t0,a0,x0),(t1,a1,x1) in zip(rs,rs[1:]):
            s0={i for i in IDS if x0[i] is not None}; s1={i for i in IDS if x1[i] is not None}; T0,T1=tot(x0),tot(x1)
            m=lambda x,s:100*sum(x[i] for i in s)/len(s)
            c=s0&s1
            if s0!=s1:
                comp=(m(x0,c)-T0)+(T1-m(x1,c)); re_=m(x1,c)-m(x0,c)
                ev.append((k[5:],round(t1),sorted(s0-s1),sorted(s1-s0),round(T0,1),round(T1,1),round(comp,1),round(re_,1),round(sum(x0[i] for i in s0-s1),2)))
                for i in s0^s1: ids[i]+=1
                flips['colour changed by membership']+=col(T0)!=col(T0+comp)
                if s0-s1 and not s1-s0: flips['left & total rose']+=comp>0; flips['left']+=1; flips['opposing left']+=sum(x0[i] for i in s0-s1)<m(x0,c)/100*len(s0-s1)
            else: real.append(abs(T1-T0))
            flips['colour']+=col(T0)!=col(T1)
    c=[abs(e[6]) for e in ev]
    print(d,'events',len(ev),'median jump',np.median(c),'max',max(c),'>=5:',sum(q>=5 for q in c),'| steps with fixed set: median',round(float(np.median(real)),2),'>=5:',sum(q>=5 for q in real),'sum of membership moves',round(sum(c)),'sum of real',round(sum(real)),dict(ids),dict(flips))
    for e in ev: print('   ',e)
print('\n4 LIKENESS (minute lines, 24 Dec, all day, call side; signs)')
E=[]
for l in open(R+'data/evidence/2026-12-24.jsonl',encoding='utf8'):
    r=json.loads(l)
    if r.get('halted'): continue
    dd={r['contract'][1]:r['reading'][:2]}
    if r.get('other'): dd.setdefault(r['other']['contract'][1],r['other']['reading'][:2])
    E.append((r['at'],dd,[q[3] for q in r['detail']],r['contract'][1],bool(r.get('trade'))))
ET=[e[0] for e in E]
rows=[]; flat=C();fn=C();fprev={};fe=[];fcol=C()
for j,m in enumerate(M):
    i=bisect.bisect_right(ET,m['ts'])-1; e=E[i] if i>=0 and m['ts']-ET[i]<=5 else None
    def rd(side):
        x={}; sg=1 if side=='CE' else -1; o='PE' if side=='CE' else 'CE'
        q=(e[1].get(side) if e else None); x['evidence']=max(-1,min(1,q[0]/q[1])) if q and q[1]>=25 else None
        f=(m['forecast'] or {}).get(side); x['forecast']=max(-1,min(1,(f['up']-f['down'])/.25)) if f and f['up'] is not None else None
        w=m['now']; x['sidenow']=None if not w else 0 if not w['side'] else (1 if w['side']==side else -1)*min(4,abs(w['score']))/4
        x['sidewatch']={'clear':1,'away':-1,'unsettled':0}.get((m['watch'] or {}).get(side))
        p=m['premium']; x['premium']=None if not p or not(p[side] or p[o]) else 0 if p[side] and p[o] else .5 if p[side] else -.5
        w=re.search(r'(no lean|(slight|clear) lean (up|down))',m['lab'] or '',re.I); x['lab']=None if not w else 0 if not w[2] else (1 if (w[3].lower()=='up')==(side=='CE') else -1)*(1 if w[2].lower()=='clear' else .5)
        return x
    x=rd('CE'); h=m['held']; y=dict(x)
    if x['forecast'] is not None:
        p=rd('PE')['forecast']; y['forecast']=(x['forecast']-p)/2 if p is not None else None
    y['conditions']=(1 if h['side']=='CE' else -1)*sum(c[1] for c in h['conditions'])/5 if h and h['conditions'] else None
    g=lambda n:(m['spot']-M[j-n]['spot']) if j>=n else None
    y['Nifty 5m']=g(5); y['Nifty 20m']=g(20); y['Nifty since open']=m['spot']-M[1]['spot']
    rows.append(y)
    if not h and e:
        side=e[3]; x=rd(side); v=[q for q in x.values() if q is not None]; fn['n']+=1; flat[len(v)]+=1; fn['sides %d'%sum(abs(q)>.05 for q in v)]+=1
        if len(v)>=3:
            t=tot(x); fcol[col(t)]+=1; lo,hi=band(x,6); fn['colour open']+=col(lo)!=col(hi); fn['>=3']+=1
            if abs(t)>=20: fn['coloured']+=1; fn['coloured with <=3 taking a side']+=sum(abs(q)>.05 for q in v)<=3; fn['coloured on <=4 answers']+=len(v)<=4
print('flat minutes: answered of 6',dict(sorted(flat.items())),dict(fn),dict(fcol))
Kk=['evidence','forecast','conditions','sidenow','sidewatch','premium','lab','Nifty 5m','Nifty 20m','Nifty since open']
def rank(a): return np.argsort(np.argsort(a)).astype(float)
def sp(a,b):
    q=[(r[a],r[b]) for r in rows if r[a] is not None and r[b] is not None]
    if len(q)<20: return ''
    a,b=np.array(q,float).T
    from scipy.stats import rankdata
    if a.std()==0 or b.std()==0: return 'const'
    return f'{np.corrcoef(rankdata(a),rankdata(b))[0,1]:+.2f}'
print('%-17s'%'',*('%9s'%q[:9] for q in Kk))
for a in Kk: print('%-17s'%a,*('%9s'%sp(a,b) for b in Kk))
def sign(a,b):
    q=[(r[a],r[b]) for r in rows if r[a] and r[b] and abs(r[a])>.05 and abs(r[b])>.05]; return f'{sum(u*v>0 for u,v in q)}/{len(q)}'
for a,b in(('sidenow','sidewatch'),('sidenow','conditions'),('sidenow','evidence'),('sidewatch','evidence'),('conditions','evidence'),('sidenow','Nifty since open'),('sidewatch','Nifty since open'),('conditions','Nifty 5m'),('lab','Nifty 5m'),('premium','sidenow')): print('same way',a,b,sign(a,b))
Z=np.array([[r[k] for k in('evidence','sidenow','sidewatch','forecast','lab')] for r in rows if all(r[k] is not None for k in('evidence','sidenow','sidewatch','forecast','lab'))],float)
w=np.linalg.eigvalsh(np.corrcoef(Z.T)); print('independent opinions among 5 (minutes %d): %.1f'%(len(Z),w.sum()**2/(w**2).sum()))
q=[r['sidenow'] for r in rows]; print('side now changed side',sum(1 for a,b in zip(q,q[1:]) if (a>0)-(a<0)!=(b>0)-(b<0)),'side watch',sum(1 for a,b in zip(rows,rows[1:]) if a['sidewatch']!=b['sidewatch']))
