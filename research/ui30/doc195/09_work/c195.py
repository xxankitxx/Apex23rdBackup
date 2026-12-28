# My own recount of file 195C from the wording of section 5.3 (approach from 2.5 bands within 120 s, inside a fixed band, data continuity).
# "path" = the futures price of the evidence rows themselves (as the document did). "ticks" = the recorded futures trades, which have no holes
# every fifth second, so an encounter need not be left open merely because the page was flat.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,sys
from collections import Counter
from rebuild import load,T
def rows(dd):
    day,op,E,P=load(dd); out=[]
    for r in E:
        s=r[13]
        if s is None or r[8] or s.get('fut') is None: continue
        out.append((r[1],s['fut'],s,bool(r[10])))
    return day,op,out,P
def encounters(R,band,side):
    sg=1 if side=='sup' else -1; out=[]; last=-1e9
    for i,(t,px,s,held) in enumerate(R):
        L=s.get(side+'_level')
        if L is None or t-last<90: continue
        if abs(px-L)>band: continue
        k=i-1; far=False
        while k>=0 and t-R[k][0]<=120:
            if sg*(R[k][1]-L)>=2.5*band: far=True; break
            k-=1
        if not far: continue
        res='censored'; el=None; prev=t
        for (t2,p2,_,_) in R[i+1:]:
            if t2-prev>2.5 or t2-t>90: break
            prev=t2; d=sg*(p2-L)
            if d>=2.5*band: res='held'; el=t2-t; break
            if d<=-2*band: res='broke'; el=t2-t; break
        out.append((t,px,L,s.get(side+'_strength'),res,el,held)); last=t
    return out
def by_ticks(P,op,t,L,side,band):
    sg=1 if side=='sup' else -1; ltt=None; prev=t
    for r in P:
        if r[1]<=t: continue
        if r[1]-t>90 : return 'open after 90 s',None
        if r[1]-prev>5: return 'censored',None
        prev=r[1]; d=sg*(r[2]-L)
        if d>=2.5*band: return 'held',r[1]-t
        if d<=-2*band: return 'broke',r[1]-t
    return 'open after 90 s',None
doc=list(csv.DictReader(open('D:/ApexOptions/docs/195C_LOGGED_FUTURES_APPROACHES_25DEC.csv',encoding='utf-8-sig')))
mine=[]
for dd in ('23','24'):
    day,op,R,P=rows(dd)
    for band in (1.5,3.0):
        for side in ('sup','res'):
            for e in encounters(R,band,side): mine.append((day,band,side)+e+by_ticks(P,op,e[0],e[2],side,band))
D={(d['session'],float(d['band']),d['side'],round(float(d['observed_epoch']))):d for d in doc}
M={(m[0],m[1],m[2],round(m[3])):m for m in mine}
print('document',len(doc),'mine',len(mine),'same encounters',len(set(D)&set(M)),'same result',sum(D[k]['result']==M[k][7] for k in set(D)&set(M)))
for b in (1.5,3.0):
    x=[m for m in mine if m[1]==b]; print('band',b,len(x),Counter(m[7] for m in x),'strengths',min(m[6] for m in x),'to',max(m[6] for m in x),'| while holding',sum(m[9] for m in x),'| from the trades themselves',Counter(m[10] for m in x))
for k in sorted(set(D)^set(M)): print('only in','document' if k in D else 'mine',k,(D.get(k) or M.get(k)))
for m in mine: print(m[0][-2:],m[1],m[2],T(m[3]),m[4:8],None if m[8] is None else round(m[8],2),'held trade' if m[9] else 'flat','| ticks:',m[10],None if m[11] is None else round(m[11],1))
print('\n== the document\'s own rule (its level already on show when the price was 2.5 bands away; near side only; one count per level in 90 s)')
E2=[]
for dd in ('23','24'):
    day,op,E,P=load(dd); R=[(r[1],r[4],r[13]['fut'],r[13],bool(r[10])) for r in E if r[13] is not None and not r[8] and r[13].get('fut') is not None]
    for band in (1.5,3.0):
        far={}; ok={}
        for i,(t,w,px,s,held) in enumerate(R):
            for side,sg in (('sup',1),('res',-1)):
                L=s.get(side+'_level'); q=s.get(side+'_strength')
                if not L or q is None: continue
                me=(w,side,L,s.get(side+'_found')); d=(px-L)*sg
                if d>=2.5*band: far[me]=t
                if d>band or d<0 or t-far.get(me,0)>120 or t<ok.get(me,0): continue
                far.pop(me); ok[me]=t+90; res='censored'; prev=t; el=None; why='records stopped'
                for t2,w2,p2,_,h2 in R[i+1:i+165]:
                    if w2!=w or t2-prev>2.5 or t2<=prev: why='next record %.1f s later'%(t2-prev); break
                    if t2-t>90: res='unresolved'; break
                    prev=t2; v=(p2-L)*sg
                    if v>=2.5*band or v<=-2*band: res='held' if v>0 else 'broke'; el=round(t2-t,2); break
                E2.append((day,band,side,t,L,px,q,res,el,held,why)+by_ticks(P,op,t,L,side,band))
D2={(d['session'],float(d['band']),d['side'],round(float(d['observed_epoch']),2)):(d['result'],int(float(d['logged_strength'])),d['elapsed_s']) for d in doc}
M2={(e[0],e[1],e[2],round(e[3],2)):(e[7],e[6],'' if e[8] is None else str(e[8])) for e in E2}
print('rows equal in every field compared:',sum(D2.get(k)==v for k,v in M2.items()),'of',len(D2),'| extra',len(set(M2)-set(D2)))
for b in (1.5,3.0):
    x=[e for e in E2 if e[1]==b]
    print('band',b,len(x),dict(Counter(e[7] for e in x)),'| settled by the recorded trades',dict(Counter(e[11] for e in x)),'| open ones: while flat',sum(e[7]=='censored' and not e[9] for e in x),'while holding',sum(e[7]=='censored' and e[9] for e in x))
    print('   strength of those that held',sorted(e[6] for e in x if e[11]=='held'),'broke',sorted(e[6] for e in x if e[11]=='broke'))
    print('   where both agree or not',Counter((e[7],e[11]) for e in x))
for e in E2: print(e[0][-2:],e[1],e[2],T(e[3]),e[4:8],e[8],'trade held' if e[9] else 'flat','|',e[10] if e[7]=='censored' else '','| trades say',e[11],None if e[12] is None else round(e[12],1))
levels={(e[0],e[2],e[4]) for e in E2}; print('different levels in the 28 rows:',len(levels))
