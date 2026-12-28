# 1-second last prices of the Nifty and Bank Nifty futures from the recorded ticks (read only)
import gzip,json,sys
day=sys.argv[1]; out={}
tok={}
try:
    for l in gzip.open(f'D:/ApexOptions/data/ticks/{day}.jsonl.gz','rt'):
        if l.startswith('{"k":"reg"'):
            for r in json.loads(l)['d']:
                if r['key'] in('NIFTY|FUT','BANKNIFTY|FUT','NIFTY|SPOT'): tok[r['token']]=r['key']; pats=tuple('["%s"'%t for t in tok)
        elif l.startswith('{"k":"p"') and tok and l[l.find('"d":["')+4:].startswith(pats):
            r=json.loads(l); d=r['d']; t=int(r['t']/1e9)
            # last price is the second number for index rows and field 21/22 elsewhere: keep both, choose later
            out.setdefault(tok[d[0]],{})[t]=(d[2],d[-1],d[1])
except EOFError: print('part file ends early')
json.dump(out,open(f'tape_{day}.json','w')); print(day,{k:len(v) for k,v in out.items()},{k:list(v.values())[-1] for k,v in out.items()})
