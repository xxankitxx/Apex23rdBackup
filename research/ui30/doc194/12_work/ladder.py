# pull raw order-book and price packets for the traded contracts, 15 s before to 15 s after each fill
import gzip,json,csv,sys,datetime as D
d=sys.argv[1]; tr=list(csv.DictReader(open(f'data/paper/trades_2026-12-{d}.csv',encoding='utf-8')))
def ep(s):
    h,m,x=map(int,s.split(':')); return D.datetime(2026,12,int(d),h,m,x,tzinfo=D.timezone(D.timedelta(hours=5.5))).timestamp()
keys={f"NIFTY|OPT|2026-12-29|{int(float(t['strike']))}|{t['rr']}" for t in tr}
win=[]
for i,t in enumerate(tr):
    k=f"NIFTY|OPT|2026-12-29|{int(float(t['strike']))}|{t['rr']}"
    for leg in ('in','out'): win.append((i,leg,k,ep(t['time_'+leg])))
end=max(w[3] for w in win)+20
tok={};out=open(f'research/ui30/doc194/12_work/ladder_{d}.jsonl','w'); n=0
try:
    with gzip.open(f'data/ticks/2026-12-{d}.jsonl.gz','rt',encoding='utf-8') as f:
        for l in f:
            if l.startswith('{"k":"p","t":'):
                ts=int(l[13:32])/1e9
                if ts>end: break
                if not any(abs(ts-w[3])<=16 for w in win): continue
                r=json.loads(l); k=tok.get(r['d'][0].split('!')[-1])
                if not k: continue
                for i,leg,kk,t0 in win:
                    if kk==k and abs(ts-t0)<=16: out.write(json.dumps([i,leg,round(ts-t0,3),ts,r['d']])+'\n'); n+=1
            elif l.startswith('{"k":"reg"'):
                for x in json.loads(l)['d']:
                    if x['key'] in keys: tok[x['token'].split('!')[-1]]=x['key']
except EOFError: print('tape cut')
print(tok,n)
