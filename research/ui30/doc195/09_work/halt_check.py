# 24 December after 12:50: is every paused second without a data-guard reason explained by the index's stamp being
# more than 1 s ahead of the laptop's clock (the page's own rule that day: feed delay must be -1.0 to +5.0 s)?
import json,gzip
from collections import Counter
from rebuild import load,T
day,op,E,P=load('24')
S=sorted([json.loads(l) for fn in ('t24b.jsonl.gz','t24c.jsonl.gz') for l in gzip.open(fn,'rt') if l.startswith('["s"')],key=lambda r:r[1])
seen=set(); Q=[]
for r in S:
    if r[1] in seen: continue
    seen.add(r[1]); Q.append((r[1]/1e9,r[3]))
print('index packets',len(Q),T(Q[0][0]),T(Q[-1][0]))
i=0; lt=rn=None; c=Counter(); ex=[]
lags=[]
for r in E:
    t=r[1]
    if t<Q[0][0]: continue
    while i<len(Q) and Q[i][0]<=t+.004:
        a,b=Q[i]; i+=1
        if lt is None or not b<lt-2: lt=b
        rn=a
    lag=round(rn-lt,1)
    pred=lag<-1 or lag>5
    guard=bool(r[9])
    if guard: c['guard rows']+=1; continue
    c[(bool(r[8]),pred)]+=1; lags.append(lag)
    if bool(r[8])!=pred: ex.append((T(t),round(t%1,2),r[8],lag,round(t-rn,2)))
print(c); print(ex[:20])
print('feed delay as published, share',{k:round(v/len(lags),3) for k,v in sorted(Counter(lags).items())})
json.dump(Q,gzip.open('idx_24.json.gz','wt'))
