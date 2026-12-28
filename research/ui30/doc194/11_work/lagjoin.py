import gzip,json,bisect,collections
C=collections.Counter
T=[];L=[]
try:
    for l in gzip.open('data/ticks/2026-12-24.p2.jsonl.gz','rb'):
        if b'4.1!NIFTY 50"' not in l: continue
        try:
            r=json.loads(l);t=r['t']/1e9;s=float(r['d'][-2])
        except Exception: continue
        T.append(t);L.append(round(t-s,1))
except EOFError: pass
print(len(T))
a=C();b=C();ex=[]
for l in open('data/evidence/2026-12-24.jsonl','rb'):
    o=json.loads(l)
    if o['at']<T[0] or o['trade']: continue
    i=bisect.bisect(T,o['at'])-1
    g=L[max(0,i-2):i+2]
    k=('paused, no guard text' if o.get('halted') and not o.get('guard') else 'paused, guard' if o.get('halted') else 'not paused')
    a[k,'index lag now < -1.0' if L[i]<-1 else 'ok now, < -1.0 within a tick either side' if min(g)<-1 else 'fine']+=1
for k,v in sorted(a.items()):print(k,v)
