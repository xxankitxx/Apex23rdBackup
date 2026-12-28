import json,statistics as st,collections
d=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json',encoding='utf8'))
A=1798082522; CUT=1798095808.; BACK=1798096833.
g=collections.defaultdict(list); x=collections.defaultdict(list); rq=collections.defaultdict(int); names=collections.Counter()
last=[]
for n,b in d.items():
    if not isinstance(b,dict): continue
    for t in b.get('trades') or []:
        w='before' if t['t_in']<CUT else 'after'
        if t.get('fill_delay_s') is not None: g[w].append((t['fill_delay_s'],n))
        w2='before' if t['t_out']<CUT else 'after'
        if t.get('exit_fill_delay_s') is not None: x[w2].append(t['exit_fill_delay_s'])
        last.append((t['t_in'],n,t.get('fill_delay_s')))
    c=b.get('ctl') or {}
    for r in b.get('req_log') or c.get('req_log') or []:
        rq['before' if r[0]<CUT else 'after']+=1; names[n]+=1
q=lambda a,p: sorted(a)[int(p*(len(a)-1))]
for w in ('before','after'):
    f=[a for a,_ in g[w]]; print(w,'entries',len(f),'delay p50 %.2f p90 %.2f p99 %.2f max %.2f share>1s %.2f'%(q(f,.5),q(f,.9),q(f,.99),max(f),sum(v>1 for v in f)/len(f)), 'books',len({b for _,b in g[w]}))
    f=x[w]; print('   exits',len(f),'p50 %.2f p90 %.2f p99 %.2f max %.2f'%(q(f,.5),q(f,.9),q(f,.99),max(f)))
print('req_log lapses',dict(rq),names.most_common(8))
print(list(b.keys()), list((b.get('trades') or last)[0])[:200] if b.get('trades') else '')
