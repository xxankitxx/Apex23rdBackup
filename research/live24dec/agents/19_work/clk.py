import gzip,json,collections,statistics as s
for fn in('2026-12-24.jsonl.gz','2026-12-24.p2.jsonl.gz'):
    d=collections.defaultdict(list)
    with gzip.open('D:/ApexOptions/data/ticks/'+fn,'rt') as f:
        try:
            for i,l in enumerate(f):
                if i%7: continue
                if '"NIFTY 50"' in l or '!NIFTY 50"' in l:
                    try:r=json.loads(l)
                    except: continue
                    if r['k']!='p':continue
                    t=r['t']/1e9; e=r['d'][-2]
                    if isinstance(e,(int,float)) and abs(t-e)<60: d[int(t//1800)].append(t-e)
        except EOFError: print('truncated end')
    import datetime as dt
    for k,v in d.items(): v.sort(); print(fn[11:14],dt.datetime.fromtimestamp(k*1800).strftime('%H:%M'),len(v),'p1 %.2f med %.2f p99 %.2f'%(v[len(v)//100],s.median(v),v[int(len(v)*.99)]))
