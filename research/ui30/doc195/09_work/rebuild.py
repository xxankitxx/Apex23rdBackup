# Rebuild, publication by publication, the clock of the futures chart the observer kept on 23 and 24 December, from the recorded
# futures packets (feed rule of feed_core.py) and the publication times in the evidence. Then compare with the evidence's own
# `watch_s`, `gaps` and price. Only when the watch began and why it began again.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,gzip,sys,pickle
from collections import Counter
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30))
T=lambda x:datetime.fromtimestamp(x,IST).strftime('%H:%M:%S')
def load(dd):
    day=f'2026-12-{dd}'; op=datetime.fromisoformat(day+'T09:15:00+05:30').timestamp()
    E=[json.loads(l) for l in gzip.open(f'ev_{dd}.jsonl.gz','rt')]
    P=[json.loads(l) for l in gzip.open(f'fut_{dd}.jsonl.gz','rt')]
    return day,op,E,P
class Fut:
    """The feed table's row for the future: price fields move unless the packet is over 2 s older; receipt always moves."""
    def __init__(s,P): s.P=P; s.i=0; s.ltt=None; s.ltp=None; s.recv=None
    def to(s,t):
        P=s.P
        while s.i<len(P) and P[s.i][1]<=t:
            r=P[s.i]; s.i+=1; l=r[6]; d=int((l+19800)//86400); ok=True
            if s.ltt is not None:
                od=int((s.ltt+19800)//86400)
                if d<od: continue
                ok=not(d==od and l<s.ltt-2)
            if ok:
                if r[2]>0: s.ltp=r[2]
                s.ltt=l
            s.recv=r[1]
def pubs(E,shift=None):
    """Every publication the observer took: the rows, and between them the ones it read without writing a row."""
    out=[]
    for k,r in enumerate(E):
        if k:
            a=E[k-1]
            if r[4]==a[4] and r[3]>a[3]:
                m=(r[3]-a[3])//2; missed=(r[14]-a[14])+(r[15]-a[15]); take=max(0,m-1-missed)
                if take:
                    step=(r[1]-a[1])/m
                    if missed: step=min((r[1]-a[1])/(take+1),.55)
                    for j in range(1,take+1): out.append((a[1]+j*step+((shift or {}).get(k,0)),None,a,r,k))
        out.append((r[1],r,r,r,k))
    return out
class Desk:
    """The reset rules of insight-levels.js `observe` and `structure`, and the model's interrupts, repair off."""
    def __init__(s,op): s.d=None; s.last=0; s.stream=None; s.worker=None; s.op=op; s.ev=[]
    def hold(s,why,t):
        if s.d is not None and not s.d['hold']: s.d['hold']=(why,t)
    def step(s,t,F,halted,key,worker,w0,why='paused'):
        if worker!=s.worker: s.d=None; s.last=0; s.stream=None; s.worker=worker
        if halted:
            s.hold(why,t); s.last=0; s.stream=None; return None
        if s.last and t-s.last>4.5: s.hold('publications stopped',t)
        elif s.stream is not None and key!=s.stream: s.hold('stream key',t)
        s.stream=key; s.last=t
        qa=t-F.recv if F.recv else None; ta=t-F.ltt if F.ltt else None
        fresh=qa is not None and -.02<=qa<=5 and ta is not None and 0<=ta<=5 and F.ltt>=s.op
        if not fresh:
            s.hold('quote old' if qa is None or qa>5 else 'stamp ahead' if ta is not None and ta<0 else 'no trade 5 s',t); return False
        x=int(F.ltt); d=s.d
        if d is None or x<d['t'] or d['w0']!=w0:
            s.ev.append((t,'start' if d is None else 'late print' if x<d['t'] else 'expiry',0 if d is None else d['t']-d['since'],True,None if d is None else d['t'],x,None if d is None else d['hold']))
            s.d=d=dict(t=-1,since=x,gaps=0,hold=None,soft=key,w0=w0,px=None)
        elif d['soft']!=key or x-d['t']>5 or d['hold']:
            why=d['hold'][0] if d['hold'] else 'stream key' if d['soft']!=key else 'print step over 5 s'
            s.ev.append((t,why,d['t']-d['since'],False,d['t'],x,d['hold'])); d.update(soft=key,hold=None,since=x); d['gaps']+=1
            if x==d['t']: d['t']=x-1
        if x!=d['t']: d['t']=x; d['px']=F.ltp
        return True
def run(E,P,op,shift=None,halts=None):
    F=Fut(P); D=Desk(op); chk=[]
    for t,r,a,b,k in pubs(E,shift):
        F.to(t)
        if r is not None: halted,key=bool(r[8]),tuple(r[7][:2])
        else: halted=bool(a[8]); key=tuple(b[7][:2]) if b[8] or a[8] else tuple(a[7][:2])
        f=D.step(t,F,halted,key,b[4],b[20])
        if r is not None and r[13] is not None and not halted:
            s=r[13]; got=s.get('fut') is not None
            d=D.d
            same=got==bool(f) and (not got or (s['watch_s']==d['t']-d['since'] and s['gaps']==d['gaps']))
            chk.append((k,t,got,bool(f),same,None if not got else (s['watch_s'],s['gaps'],s['fut']),None if d is None else (d['t']-d['since'],d['gaps'],d['px'])))
    return D,chk
if __name__=='__main__':
    dd=sys.argv[1]; day,op,E,P=load(dd)
    D,chk=run(E,P,op)
    n=len(chk); print(day,'rows with a breakdown',n,'agree',sum(c[4] for c in chk),'fresh differs',sum(c[2]!=c[3] for c in chk),
        'price differs',sum(1 for c in chk if c[2] and c[3] and abs(c[5][2]-c[6][2])>.01))
    print(Counter(x[1] for x in D.ev),len(D.ev))
    bad=[c for c in chk if not c[4]]
    # first of each run of disagreements
    lastk=None
    for i,c in enumerate(chk):
        if not c[4] and (i==0 or chk[i-1][4]): print(T(c[1]),'fresh',c[2],c[3],'evidence',c[5],'rebuilt',c[6])
