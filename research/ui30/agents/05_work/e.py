import json,collections,bisect
V=[json.loads(l) for l in open('data/paper/commentary_2026-12-24.jsonl',encoding='utf8')]
print(collections.Counter(v['kind'] for v in V))
vs=[v for v in V if v['kind']=='verdict']
print(collections.Counter(v['level'] for v in vs),collections.Counter(v['trade_id'] for v in vs))
for v in vs: print(v['time'],v['trade_id'],v['level'],v.get('score'),v['reason'][:80])
rows=json.load(open('research/ui30/agents/05_work/rows.json'))
def s(t):
    h,m,x=t.split(':');return int(h)*3600+int(m)*60+float(x)
last=None;C=collections.Counter();ex=[]
tid=[(s('09:28:57'),s('09:45:55')),(s('10:00:13'),s('10:26:49')),(s('11:06:54'),s('11:10:51')),(s('11:45:59'),s('12:16:00'))]
for r in rows:
    t=s(r[0]);a=[q for q in tid if q[0]<=t<=q[1]]
    if not a:continue
    c=[v for v in vs if a[0][0]-1<=s(v['time'])<=t]
    if not c:continue
    v=c[-1];b='HOLD' if r[4]>=20 else 'AWAY' if r[4]<=-20 else 'WEAK'
    C[v['level'],b]+=1;ex.append((r[0],v['level'],v['score'],r[4],r[7]))
print(C);print(ex)
