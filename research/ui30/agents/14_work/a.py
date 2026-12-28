import json,collections,statistics as st
F=['AVWAP','Stocks','Queue','OI','SR','Sellers']
for d in ('2026-12-23','2026-12-24'):
    n=h=0;C=collections.Counter();H=collections.Counter();g=collections.Counter()
    vals=[[] for _ in F];pts=[[] for _ in F];sel=collections.Counter();lv=collections.Counter();why=collections.Counter();flips=[0]*6;prev=[None]*6
    slv=C.__class__();hb=0
    for l in open(f'D:/ApexOptions/data/evidence/{d}.jsonl',encoding='utf8'):
        try:r=json.loads(l)
        except Exception: continue
        if 'reading' not in r: continue
        n+=1;t=bool(r.get('trade'));h+=t
        if r.get('halted'):C['halted']+=1;H['halted']+=t;why[str(r.get('guard'))[:22]]+=1
        if r['reading'][2] is not None:C['score']+=1;H['score']+=t
        if r['reading'][1]>=25:C['cov25']+=1;H['cov25']+=t
        g[(t,r['reading'][3])]+=1
        for i,x in enumerate(r['detail']):
            if x[1]:
                C[F[i]]+=1;H[F[i]]+=t;vals[i].append(abs(x[2]));pts[i].append(abs(x[3]))
                s=(x[3]>0)-(x[3]<0)
                if t:
                    if prev[i] not in (None,0) and s and s!=prev[i]:flips[i]+=1
                    if s:prev[i]=s
        L=r.get('levels')
        if L and not r.get('halted'):
            slv['n']+=1;slv['sup']+=L[1] is not None;slv['res']+=L[2] is not None
        if t and (r.get('heldExit') or {}).get('bidSweep') is not None:hb+=1
    print(d,'rows',n,'held',h,'heldExit',hb)
    print(' all ',{k:round(v/n,3) for k,v in C.items()});print(' held',{k:round(v/max(h,1),3) for k,v in H.items()})
    print(' median|value|,share==0,median pts,max pts,held flips',[(F[i],round(st.median(vals[i]),1),round(sum(v<.5 for v in vals[i])/len(vals[i]),2),round(st.median(pts[i]),2),round(max(pts[i]),1),flips[i]) for i in range(6)])
    print(' ',g.most_common(10));print(' levels',dict(slv));print(' ',why.most_common(8))
