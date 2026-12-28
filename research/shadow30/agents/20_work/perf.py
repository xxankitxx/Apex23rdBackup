import json,csv,statistics as st
V={r['book']:r['verdict'] for r in csv.DictReader(open('all_verdicts.csv',encoding='utf-8'))}
R={b for b,v in V.items() if v=='RETIRE'}
for day in ('2026-12-18','2026-12-21','2026-12-22','2026-12-23','2026-12-24'):
    n=0;S=0;ph={};p50=[];cnt={}
    for l in open(f'D:/ApexOptions/data/logs/perf_{day}.jsonl',encoding='utf-8'):
        r=json.loads(l)
        if not '09:16'<=r['mkt']<='15:29': continue
        n+=r['n'];S+=r['sum_ms'];p50.append(r['p50'])
        for k,(m,mx) in r['ph'].items(): ph[k]=ph.get(k,0)+m*r['n'];cnt[k]=cnt.get(k,0)+1
    bk={k[5:]:v/n for k,v in ph.items() if k.startswith('book:')}
    print(day,'mins',len(p50),'steps',n,'mean step',round(S/n,2),'median p50',st.median(p50),'| books',round(ph['step:books']/n,2),'conductor',round(ph.get('conductor',0)/n,2),'pre-books',round(ph.get('step:pre-books',0)/n,2),
      '| seen book lines total',round(sum(bk.values()),3),'retire',round(sum(v for b,v in bk.items() if b in R),3))
    print('   top',[(b,round(v,3),V.get(b)) for b,v in sorted(bk.items(),key=lambda z:-z[1])[:10]], 'save', {k:round(v/n,3) for k,v in ph.items() if 'save' in k})
