import json,collections,datetime as dt
B=collections.OrderedDict();last=None;big=[]
with open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf8') as f:
    for l in f:
        try:r=json.loads(l)
        except: print('bad line');continue
        if 'reading' not in r: 
            B.setdefault('kinds',collections.Counter())[tuple(sorted(r))[:4]]+=1; continue
        t=dt.datetime.fromtimestamp(r['at']);k=t.strftime('%H:')+('00' if t.minute<30 else '30')
        b=B.setdefault(k,collections.defaultdict(float));b['n']+=1
        b['lag']+=(r['received'] or r['at'])-r['at']
        rd=r['reading'];b['null']+=rd is None or rd[0] is None
        for i,d in enumerate(r['detail'] or []):
            if d: b['q%d'%i]+=(d[1] or 0)
            if d and d[4]: b.setdefault('w%d'%i,collections.Counter()); 
        if last and r['at']-last>2.5: big.append((t.strftime('%H:%M:%S'),round(r['at']-last)))
        last=r['at']; end={x:r[x] for x in('sequence','gaps','ageRejected','skipped','recovery','seqResets')}
        b['skipped']=r['skipped'];b['ageRej']=r['ageRejected'];b['gaps']=r['gaps']
for k,b in B.items():
    if k=='kinds':print(b);continue
    n=b['n'];print(k,int(n),'lag %.2f'%(b['lag']/n),'null %.0f%%'%(100*b['null']/n),' '.join('%s=%.2f'%(q,b[q]/n) for q in sorted(b) if q[0]=='q'),'skip',b['skipped'],'ageRej',b['ageRej'],'gaps',b['gaps'])
print(end,sum(x[1] for x in big),sorted(big,key=lambda x:-x[1])[:15])
