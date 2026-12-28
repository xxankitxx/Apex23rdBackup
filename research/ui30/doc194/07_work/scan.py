import json,sys,collections as C
for d in ('23','24'):
    S=C.defaultdict(C.Counter); trades=C.OrderedDict(); ex={}
    pend=C.Counter(); ev=set()
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf-8'):
        r=json.loads(l); held='held' if r.get('trade') else 'flat'
        pend[held,r['reading'][3],r['reading'][5]]+=1
        o=r.get('other')
        if o: pend['other',o['reading'][3],o['reading'][5]]+=1
        v=r.get('votes'); 
        if not v: continue
        a=v[0]; S[held]['rows']+=1
        for k in ('sel_state','sel_seq','chart_confirmed','rolling_seen','sel_wait','why','sel_why','available'):
            S[held][k,str(a.get(k))[:70]]+=1
        ex[held]=a
        if a.get('chart_confirmed') or a.get('sel_seq') : ev.add((r['at']//60,held,str(r['contract'][:2]),a.get('sel_seq'),r['reading'][5],r['halted']))
        if r.get('trade'):
            t=trades.setdefault((r['trade'][0],r['trade'][1]),C.Counter()); t[a.get('sel_state'),a.get('sel_wait')]+=1
    print('=====',d,dict(pend))
    for h in S:
        print(h); 
        for k,n in S[h].most_common(45): print('  ',k,n)
    print(sorted(ev)[:40],len(ev)); print(json.dumps(ex)[:2500])
    for t,c in trades.items(): print(t,c.most_common(5))
