import gzip,json,re,pickle,time
P='D:/ApexOptions/data/ticks/2026-12-08.jsonl.gz'; want={'NIFTY|SPOT','NIFTY|OPT|2026-12-08|25900|CE','NIFTY|OPT|2026-12-08|25950|CE'}
base=1796700600; A=3600; Z=5300; out=[]; tok={}; rx=None; t0=time.time(); done=0
with gzip.open(P,'rb') as fh:
    for line in fh:
        if line.startswith(b'{"k":"reg"'):
            r=json.loads(line); tok={x['token']:x['key'] for x in r['d'] if x.get('key') in want and x.get('token')}; rx=re.compile(b'"d":\\["(?:'+b'|'.join(re.escape(t.encode()) for t in tok)+b')"'); continue
        if rx is None or not rx.search(line): continue
        r=json.loads(line); s=int(r['t'])/1e9-base
        if s<A: continue
        if s>Z: break
        v=r['d']
        if r.get('k')=='p' and isinstance(v,list): out.append((round(s,3),tok[v[0]],float(v[2] or 0),v[6],v[8]))
pickle.dump(out,open('tick8.pkl','wb')); print(len(out),time.time()-t0)
