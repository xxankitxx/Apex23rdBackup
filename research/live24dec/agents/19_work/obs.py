import json,datetime as dt
p=None
for l in open('D:/ApexOptions/data/logs/observer.log',encoding='utf8'):
    try:d=json.loads(l)
    except: continue
    t=dt.datetime.fromtimestamp(d['at'])
    if t.strftime('%Y-%m-%d')<'2026-12-23':continue
    s=d['stats']
    if p is None or t.minute%15==0 or (p and s['accepted']<p['accepted']) :
        dl={k:s[k]-(p or s).get(k,0) for k in s}
        print(t.strftime('%d %H:%M:%S'),d['status'][:26],'att',d['attempts'],'fresh',d['fresh'],d['fresh_weight'],{k:v for k,v in dl.items() if v})
        p=s
