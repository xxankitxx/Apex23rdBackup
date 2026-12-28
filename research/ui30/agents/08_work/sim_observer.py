"""How often the page's 2.2 s limit on the observer snapshot is crossed, using the recorded 'at' and 'received' of each
snapshot. Page model = session-panel.js load(): a poll starts on the first publication >=0.92 s after the last one began,
reply after `rt`. Publications: every recorded 'at' plus an unrecorded one midway when the gap is .8-1.4 s (106-118 a minute in perf log)."""
import json,sys,collections
def load(d):
    out=[]
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf-8'):
        r=json.loads(l);out.append({k:r.get(k) for k in('at','received','contract','trade','halted')})
    return out
def run(R,rt,write,limit,period=.92,mid=True):
    snaps=[(r['received']+write,r['at'],r['contract'][0] if not r.get('trade') else None,bool(r.get('halted'))) for r in R]
    pubs=[]
    for i,r in enumerate(R):
        k=r['contract'][0] if not r.get('trade') else None
        pubs.append((r['at'],k,bool(r.get('halted'))))
        if mid and i+1<len(R) and .8<R[i+1]['at']-r['at']<1.4: pubs.append(((r['at']+R[i+1]['at'])/2,k,bool(r.get('halted'))))
    n=blank=sw=0;prev=None;by=collections.Counter()
    saved=None;pend=None;due=0;si=-1;busy=False
    for t,k,h in pubs:
        if pend and pend[0]<=t+.05: saved=pend[1];pend=None
        # state reaches page about .05 s after publication
        if pend is None and t>=due:
            due=t+period
            j=si
            while j+1<len(snaps) and snaps[j+1][0]<=t+.05: j+=1
            si=j
            if j>=0: pend=(t+.05+rt,snaps[j])
        if h or saved is None: prev=None;continue
        n+=1
        why='' 
        if t-saved[1]>limit: why='age'
        elif saved[2] is not None and k is not None and saved[2]!=k: why='atm changed'
        elif saved[3]: why='paused snap'
        ok=not why
        if not ok: blank+=1;by[why]+=1
        if prev is not None and ok!=prev: sw+=1
        prev=ok
    return n,blank,sw,dict(by)
for d in('23','24'):
    R=load(d)
    for lim in(2.2,3.0,3.5,4.5): print(d,'limit',lim,run(R,.03,.02,lim),flush=True)
    print(d,'limit 2.2, only recorded publications',run(R,.03,.02,2.2,mid=False),flush=True)
    print(d,'limit 2.2, poll every publication (0.45 s)',run(R,.03,.02,2.2,period=.45),flush=True)
