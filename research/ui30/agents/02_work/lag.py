import gzip,re,collections,sys
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30))
f=sys.argv[1]; 
idx=collections.Counter(); opt=collections.Counter(); per=collections.defaultdict(collections.Counter)
n=0
rt=re.compile(r'"t":(\d+)'); 
import json
import itertools
def lines():
    try:
        yield from itertools.islice(gzip.open(f,"rt",encoding="utf8",errors="ignore"),int(sys.argv[2]),int(sys.argv[3]))
    except EOFError: pass
for l in lines():
    if '"4.1!' not in l: continue
    n+=1
    ix='4.1!NIFTY 50"' in l
    if not ix and n%40: continue
    try: r=json.loads(l)
    except Exception: continue
    t=r['t']/1e9; h=datetime.fromtimestamp(t,IST).strftime('%H:%M')
    if not '09:15'<=h<='15:29': continue
    try: s=float(r['d'][-2])
    except Exception: continue
    lag=t-s
    b=round(lag,1)
    if ix: idx[b]+=1; per[h[:2]][b]+=1
    elif -10<lag<5: opt[b]+=1
def q(c):
    k=sorted(c); tot=sum(c.values()); a=0; out=[]
    qs=[.05,.25,.5,.75,.95]
    for x in k:
        a+=c[x]
        while qs and a>=qs[0]*tot: out.append(x); qs.pop(0)
    return tot,out
print(f,'index lag 5/25/50/75/95',q(idx),'share < -1.0:',round(sum(v for k,v in idx.items() if k< -1.0)/sum(idx.values()),3),'share<0',round(sum(v for k,v in idx.items() if k<0)/sum(idx.values()),3))
print(' options last trade < 5 s: ',q(opt),'share stamped ahead (<0):',round(sum(v for k,v in opt.items() if k<0)/sum(opt.values()),3))
for h in sorted(per): print('  ',h,q(per[h]))
