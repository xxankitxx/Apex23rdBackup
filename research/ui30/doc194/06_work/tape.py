# Was the whole position covered by the visible five bids on the raw tape in the seconds the page called "unknown"?
import gzip,json,bisect
from collections import Counter,defaultdict
R=[json.loads(l) for l in open('research/ui30/doc194/06_work/held_2026-12-24.jsonl',encoding='utf8')]
reg={i['key']:i for i in json.load(open('data/instruments.json'))['items']}
keys={r['trade'][0] for r in R}
tok={reg[k]['depth_token']:k for k in keys if reg.get(k) and reg[k].get('depth_token')}
qt={reg[k]['token']:k for k in keys if reg.get(k)}
print(tok)
pat=[('"'+t+'"').encode() for t in list(tok)+list(qt)]
D=defaultdict(list);Q=defaultdict(list)
hi=max(r['at'] for r in R)
try:
  for l in gzip.open('data/ticks/2026-12-24.jsonl.gz','rb'):
    h=l[:75]
    if any(p in h for p in pat):
        x=json.loads(l);t=x['t']/1e9;d=x['d']
        if t>hi: break
        if d[0] in tok: D[tok[d[0]]].append((t,[(z[0],z[1]) for z in d[2]]))
        else: Q[qt[d[0]]].append((t,d[6],d[7]))
except EOFError: print('tape ends early')
c=Counter();ages=[];gap=[];diff=Counter()
for r in R:
    q=r['contract'][2]
    if not q: continue
    k=r['trade'][0];v=r['v'].get('exit_verdict');a=D[k]
    i=bisect.bisect_right(a,(r['at'],[(9e9,0)]))-1
    if i<0: c[v,'no frame']+=1;continue
    t,b=a[i];age=r['at']-t
    have=sum(z[1] for z in b if z[0] and z[1])
    c[v,'covers' if have>=q else 'short', '<=3s' if age<=3 else '>3s']+=1
    if v=='unknown': ages.append(age)
    j=bisect.bisect_right(Q[k],(r['at'],9e9,0))-1
    if v=='unknown' and j>=0: diff['latest quote bid '+('==' if abs(Q[k][j][1]-b[0][0])<=.011 else '!=')+' latest depth bid']+=1
for k,a in D.items():
    g=sorted(y[0]-x[0] for x,y in zip(a,a[1:]) if y[0]-x[0]<60); print(k,len(a),'depth gap med/p90/p99',[round(g[int(p*(len(g)-1))],2) for p in(.5,.9,.99)])
ages.sort();print(c);print('age of newest depth frame in unknown secs',[round(ages[int(p*(len(ages)-1))],2) for p in(.5,.9,.99,1)]);print(diff)
