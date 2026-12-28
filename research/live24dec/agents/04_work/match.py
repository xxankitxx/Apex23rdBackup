# does "lag below -1.0 (rounded to 0.1)" explain each unexplained halted second after 12:51?
import gzip,json,bisect,collections
A=[]
try:
    for l in gzip.open('D:/ApexOptions/data/ticks/2026-12-24.p2.jsonl.gz','rt',encoding='utf-8',errors='replace'):
        if l.startswith('{"k":"p"') and '"4.1!NIFTY 50"' in l[:60]:
            x=json.loads(l);v=[y for y in x['d'] if isinstance(y,(int,float)) and y>1.7e9]
            if v:A.append((x['t']/1e9,x['t']/1e9-v[0]))
except (EOFError,OSError):pass
T=[a[0] for a in A];g=[a[1] for a in A];s=sorted(g)
print('index packets',len(A),'lag pct 1/10/25/50/75/90/99',[round(s[int(len(s)*q)],2) for q in(.01,.1,.25,.5,.75,.9,.99)])
print('packets per lag bucket',sorted(collections.Counter(round(x,1) for x in g).items())[:60])
json.dump(A,open('D:/ApexOptions/research/live24dec/agents/04_work/idx_p2.json','w'))
R=[]
for l in open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf-8'):
    try:d=json.loads(l)
    except Exception:continue
    if d['at']>1798096860 and d['at']<1798106400:R.append((d['at'],bool(d['halted']),d.get('guard'),bool(d.get('trade'))))
for off in (0,.05,.1,.2,.3):
    m=collections.Counter()
    for at,h,gd,tr in R:
        if gd:continue
        i=bisect.bisect_right(T,int(at)+off)-1
        m[h,round(g[i],1)<-1.0]+=1
    print('offset',off,'(halted, lag<-1):',dict(m))
