import json,glob
out=[]
first=True
for f in sorted(glob.glob('data/paper/2026-*.json')):
    d=json.load(open(f))
    b=d.get('noise_brk')
    if not b: continue
    day=f[-15:-5]
    if b['trades'] and first: print(json.dumps(b['trades'][0])[:2500]); first=False
    if day=='2026-12-24' : print({k:str(v)[:200] for k,v in b.items() if k!='trades'})
    for t in b['trades']: out.append(dict(t,day=day))
    print(day,'trades',len(b['trades']))
json.dump(out,open('research/live24dec/agents/12_work/trades.json','w'))
