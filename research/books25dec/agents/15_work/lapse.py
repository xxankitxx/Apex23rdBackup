import json,glob,collections,re,os
C=collections.defaultdict(collections.Counter); K=collections.Counter(); L=[]
for p in sorted(glob.glob('D:/ApexOptions/data/paper/conductor*_2026-*.jsonl')):
    n=os.path.basename(p)[:-17]; d=p[-16:-6]
    if d<'2026-12-11': continue
    for l in open(p,encoding='utf-8'):
        e=json.loads(l); k=e.get('event'); K[k]+=1
        w=e.get('why') or ''
        if k in('rule_block','refuse','refused','skip'):
            C[n]['BENCH '+e.get('book','') if 'BENCHED' in w else (e.get('book') or '')+' '+re.sub(r'[-+\d.]+','#',w.split(':')[0])[:40]]+=1
        if 'laps' in l: L.append((n,d,e.get('time'),e.get('book'),w[:110]))
print(K.most_common(40))
for n in sorted(C): print(n,C[n].most_common(5))
print('LAPSES',len(L)); u={x[1:]:0 for x in L}
for x in L: u[x[1:]]+=1
for x,c in list(u.items())[:40]: print(c,x)
