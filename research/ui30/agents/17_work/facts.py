import json,gzip,collections,re
F=[json.loads(l) for l in gzip.open('tape/am.jsonl.gz','rt',encoding='utf-8')][1:]
s=F[159]['s'];print(json.dumps(s['voice'])[:1500]);print(json.dumps(s['conductor'])[:300])
v=F[79]['f']['shadow_books'];op=[r for r in v['rows'] if r.get('open')]
print('open',len(op),'distinct entries',collections.Counter((r['open']['k'],r['open']['rr'],r['open']['i']) for r in op).most_common(4))
R='../../../../'
d=json.load(open(R+'apex/static/live/shadow_books.json'));P=json.load(open(R+'data/paper/2026-12-24.json',encoding='utf-8'))
print(d['total'],len(d['rows']))
for n in('apex_edge','spot_orb45','n02_ctl_mr'):
    r=next((r for r in d['rows'] if r['name']==n),None);t=P[n]['trades'];print(n,{k:r[k] for k in('n','won','lost','pct','net','net_lost','pts','rec') if k in r},'file:',len(t),sum(x['pnl_pts']>0 for x in t),round(sum(x['pnl_pts'] for x in t),1),round((P[n]['capital']/1e5-1)*100,1))
pos=[k for k in range(len(d['rows'])) if d['rows'][k]['name'] in('apex_edge','spot_orb45')];print('rank of live books',pos)
c=collections.Counter(tuple(x['i'] for x in r['trades']) for r in d['rows'] if r['trades']);print('rows',len(d['rows']),'distinct trade lists',len(c),c.most_common(1)[0][1])
print("rows with net",sum(1 for r in d["rows"] if r.get("net") is not None), list(d["rows"][0]))
m=json.load(open(R+'apex/static/live/money_map.json'));print({k:m[k] for k in('F','maxpain','gap','cwall','pwall','n_quoted','n_strikes','t','chain_age')})
r=next(x for x in m['rows'] if x['k']==25800);print('worth check',r['c']['oi']*r['c']['px']/1e7,r['c']['worth_cr'],'pnl',(r['c']['cost']-r['c']['px'])*r['c']['oi']/1e7,r['c']['pnl_cr'],'be',25800+r['c']['cost'])
I=[json.loads(l) for l in open(R+'data/paper/ideas_2026-12-24.jsonl',encoding='utf-8')]
sn=[x for x in I if x['kind']=='snap']
for hh in('09:46','15:30','13:0'):
    x=next(x for x in sn if x['time'].startswith(hh));print(x['time'],x['spot'],x['ideas'])
n=sum(len(x['ideas']) for x in sn);w=sum(1 for x in sn for v in x['ideas'].values() if not v or v[0] in('WARMING','NO GREEKS'));q=sum(1 for x in sn for v in x['ideas'].values() if v and v[1])
print('cards',n,'waiting share',w/n,'names a side',q/n)
b=sum(1 for x in sn if any(v and v[1]=='CE' for v in x['ideas'].values()) and any(v and v[1]=='PE' for v in x['ideas'].values()));print('minutes with cards on both sides',b,len(sn))
print({k:v['text'] for k,v in ((c['name'] if 'name' in c else c['title'],c) for c in F[159]['s']['ideas']['ideas'])}.__repr__()[:900])
sw=F[159]['s']['straddle_watch'];print({k:sw[k] for k in sw if k!='series'})
