import json,glob,collections
C=collections.Counter(); D=collections.defaultdict(set); H=collections.Counter(); n=0
for p in sorted(glob.glob('D:/ApexOptions/data/paper/events_2026-1[12]-*.jsonl')):
    d=p[-16:-6]
    if d<'2026-11-11': continue
    n+=1
    for l in open(p,encoding='utf-8'):
        e=json.loads(l)
        if e['k']=='GAP' and e['x'].startswith('data gap') and '09:16'<e['t']<'15:15': m=int(e['t'][3:5]); C[m]+=1; D[m].add(d); H[e['t'][:5]]+=1
print(n,'days; gap starts by minute of the hour',[(m,c,len(D[m])) for m,c in C.most_common(6)],'of',sum(C.values())); print([(k,v) for k,v in sorted(H.items()) if k.endswith(':45')])
