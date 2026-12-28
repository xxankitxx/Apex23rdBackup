import gzip,json,sys,collections
from datetime import datetime
p,start=sys.argv[1],sys.argv[2]
d=p[:10];t0=datetime.fromisoformat(f"{d}T{start}+05:30").timestamp()
sec=collections.OrderedDict()
prev=None
with gzip.open(p,'rb') as f:
    for l in f:
        if l[6:9]!=b'p",':
            r=json.loads(l)
            if t0-5<r['t']/1e9<t0+25: print('  other',r['k'],round(r['t']/1e9-t0,2))
            continue
        t=int(l[13:32])/1e9
        if t<t0-4: prev=t;continue
        if t>t0+22:break
        r=json.loads(l)['d']; s=int(t-t0+100)-100
        e=sec.setdefault(s,[0,set(),[],0]);e[0]+=1;e[1].add(r[0])
        if len(r) in(21,23): e[2].append(t-float(r[-2]))
        if t-prev>1:print('gap',round(t-prev,2),'at',round(prev-t0,2),'->',round(t-t0,2))
        prev=t
for s,e in sec.items():
    a=sorted(e[2]);print(s,'packets',e[0],'streams',len(e[1]),'trade age min/med',round(a[0],2) if a else None,round(a[len(a)//2],2) if a else None)
