"""Step 15: what the remarks said about givebacks, locks and floors on the live account's trades of 23 and 24 Dec, by kind of remark. Reads only."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import json,re,collections
R='D:/ApexOptions/'
for day in ('2026-12-23','2026-12-24'):
    A=[json.loads(l) for l in open(R+f'data/paper/commentary_{day}.jsonl',encoding='utf-8')]
    T=json.loads(open(R+f'data/paper/{day}.json','rb').read())['conductor']['trades']
    print('\n==',day,'remarks',len(A))
    g=[a for a in A if a.get('key')=='giveback']; over=[a for a in g if any(int(x)>100 for x in re.findall(r'(\d+)% of the gain',a['text']))]
    print('held-trade giveback remark ("giveback"):',len(g),'; says more than 100 % of the gain is gone:',len(over),'; largest',max([int(x) for a in g for x in re.findall(r'(\d+)% of the gain',a['text'])] or [0]))
    for t in T:
        k=[a for a in g if t['time_in']<=a['time']<=t['time_out']]; print('   ',t['time_in'],t['time_out'],t['src'],'held min %.0f'%(t['hold_s']/60),'giveback remarks',len(k),'| over 100 %',sum(a in over for a in k))
    c=collections.Counter(a.get('key') for a in A if re.search(r'given back|gave back|gain is gone|[Ll]ock|floor|yours whatever|protected',a.get('text') or ''))
    print('kinds of remark that speak of these:',c.most_common(20))
    for a in A:
        x=a.get('text') or ''
        if a.get('key') in ('trail_lock',) or re.search(r'yours whatever|Locked in|no longer lose|floor is above|lock (is )?(on|armed)|now locks',x): print('   LOCK WORDS',a['time'],a.get('key'),x[:260])

# second part: every remark that states how much of a gain has gone, whatever its key
print('\n\nALL REMARKS THAT STATE A GIVEBACK')
tot=0
for day in ('2026-12-23','2026-12-24'):
    A=[json.loads(l) for l in open(R+f'data/paper/commentary_{day}.jsonl',encoding='utf-8')]
    T=json.loads(open(R+f'data/paper/{day}.json','rb').read())['conductor']['trades']
    K=('giveback','warn.giveback_half','cau.giveback'); g=[a for a in A if a.get('key') in K]; tot+=len(g)
    imp=lambda a: (a.get('slots') or {}).get('giveback_frac',0)>1
    for t in T:
        k=[a for a in g if t['time_in']<=a['time']<=t['time_out']]
        print(day,t['time_in'],t['src'],'result %+.0f'%t['net_rs'],'| remarks',len(k),dict(collections.Counter(a['key'] for a in k)),'| more than the whole gain "gone"',sum(imp(a) or any(int(x)>100 for x in re.findall(r'(\d+)% of the gain',a['text'])) for a in k))
    d=[a for a in A if a.get('kind')=='day' or re.search(r"\b(day|today)\b.{0,40}\b(best|high|peak)\b|\b(best|high|peak)\b.{0,30}\b(of the day|today)\b",a.get('text') or '')]
    print(day,'remarks about the day:',len(d),collections.Counter(a.get('key') for a in d).most_common(8)); 
    for a in d[:5]: print('     ',a['time'],a.get('key'),(a.get('text') or '')[:200])
print('total',tot)
