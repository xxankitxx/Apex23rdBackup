"""Real option packets (24 Dec 10:00-10:20, clock right within 0.2 s), 200 triggers each; shift the laptop clock by ERR
(+ = laptop slow) and run the real _post_trigger_print rule with the 3 s window (entries) and 10 s (exits). Also jump tests on the real DataGuard."""
import os,sys,gzip,json,collections,random,bisect
os.environ['APEX_PORT']='9550'; sys.path.insert(0,'D:/ApexOptions')
from apex.engine.paper import _post_trigger_print as rule
from apex.engine.guard import DataGuard
P=collections.defaultdict(list)
reg={}
with gzip.open('D:/ApexOptions/data/ticks/2026-12-24.jsonl.gz','rb') as g:
    for ln in g:
        if ln.startswith(b'{"k":"reg"'):
            for r in json.loads(ln)['d']:
                if r['kind']=='opt' and r.get('week')==0: reg[r['token']]=r['key']
            continue
        if not ln.startswith(b'{"k":"p"'): continue
        t=int(ln[13:ln.index(b',',13)])/1e9; s=(t+19800)%86400
        if s<36000: continue
        if s>37200: break
        if b'"4.1!' not in ln[33:50]: continue
        d=json.loads(ln)['d']
        if d[0] in reg and len(d)==23: P[d[0]].append((t,float(d[21])))
top=sorted(P,key=lambda k:-len(P[k]))[:10]
print('packets per s, ten busiest week options:',[(reg[k].split('|',3)[3],round(len(P[k])/1200,2)) for k in top])
random.seed(5); trig=[(random.choice(top),36000+random.random()*1150) for _ in range(200)]
base=(P[top[0]][0][0]+19800)//86400*86400-19800
for err in (-6,-4,-3,-2,-1.3,-.7,0,1,1.87,2.5,3,4,6.2):
    waits=[];lapse=0;ex=0
    for k,s0 in trig:
        T0=base+s0; A=P[k]; ts=[a[0] for a in A]; ok=None; n=0
        while n<101:
            now=T0+.1*n; j=bisect.bisect_right(ts,now)-1
            if j>=0 and rule({'ltp':1.,'age':now-ts[j],'ltt':A[j][1]},T0-err,now-err): ok=.1*n; break
            n+=1
        if ok is None or ok>3: lapse+=1
        else: waits.append(ok)
        if ok is None: ex+=1
    waits.sort(); print('laptop slow by %5.2f s: entries lapsed %3d/200, median wait of the rest %s; exits not filled in 10 s %d/200'%(err,lapse,'%.1f'%waits[len(waits)//2] if waits else '-',ex))
def jump(J,back=0):
    g=DataGuard(); now=0.;on=[];last=None
    for i in range(6000):
        now=i*.1+(J if i>=3000 else 0); f=lambda a: a+(J if i==3000 else 0)   # rows last written just before the jump are J s older for one step
        g.update(now,2,f(.6),True,25000.,step_gap=(now-last) if last is not None else 0,feed_age_s=f(.05)); last=now
        if i>=2990: on.append(g.on)
    return sum(on)*.1, g.gaps, g.settling(now)
for J in (1.87,-1.87,2.5,3.5,6.2,12,-6): r=jump(J); print('clock jumps %+.2f s: entries blocked %.1f s, recorded gaps %s'%(J,r[0],[x[2] for x in r[1]]))
