"""Agent 25: read the raw tape of 19 October (third part) once and print the packets of one contract around two flagged purchases."""
import hdr, gzip, json, time, sys
sys.stdout.reconfigure(encoding='utf-8'); K='NIFTY|OPT|2026-10-19|22950|PE'; tok=None; t0=time.time(); hits=[]
a=time.mktime(time.strptime('2026-10-19 13:42:19','%Y-%m-%d %H:%M:%S')); b=a+34
for part in ('.p3',):
    with gzip.open(f'D:/ApexOptions/data/ticks/2026-10-19{part}.jsonl.gz','rb') as f:
        for l in f:
            if l.startswith(b'{"k":"reg"'):
                for it in json.loads(l)['d']:
                    if it.get('key')==K: tok=it['token'].encode()
                continue
            if tok is None or tok not in l: continue
            r=json.loads(l); t=r['t']/1e9
            if t>b: break
            if t>=a and r.get('k')=='p' and len(r['d'])==23: d=r['d']; hits.append((round(t-a+19,2),d[2],d[6],d[8]))
print('token',tok,'read in',round(time.time()-t0,1),'s; packets',len(hits)); print('seconds after 13:42 (last, bid, ask):')
for h in hits: print('  ',h)
