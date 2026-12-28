import gzip,json,re,datetime as D
f=lambda t:D.datetime.fromtimestamp(t/1e9).strftime('%H:%M:%S.%f')[:-3]
want={'NIFTY|OPT|2026-12-29|25300|CE','NIFTY|OPT|2026-12-29|25350|PE','NIFTY|FUT'};tok={}
A=1798103870*10**9;B=1798104045*10**9;last={};after={}
for l in gzip.open('data/ticks/2026-12-24.p2.jsonl.gz','rb'):
    if l[:9]==b'{"k":"reg':
        for r in json.loads(l)['d']:
            if r['key'] in want: tok[r['token'].encode()]=r['key']
        continue
    if l[:8]!=b'{"k":"p"': continue
    t=int(l[13:32])
    if t<A: continue
    if t>B: break
    d=json.loads(l)['d'];k=tok.get(str(d[0]).encode())
    if not k: continue
    if t<1798103890*10**9: last[k]=(f(t),d[:12])
    else: after.setdefault(k,[]).append((f(t),d[:8]))
for k in tok.values(): print(k,'\n before',last.get(k),'\n after',after.get(k,[])[:3])
