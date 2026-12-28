import sys,json,collections; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
n=collections.Counter(); 
for d in B.days():
    J=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf-8')); a=[len((J.get(b) or {}).get('trades',[])) if b in J else None for b in('apex_edge','spot_orb45')]; print(d,a,end=' | ')
t=J['apex_edge']['trades'][0]; print(); print({k:(v if len(str(v))<80 else '..') for k,v in t.items()})
L=[json.loads(l) for l in open('D:/ApexOptions/research/live23dec/M/out2/hist.jsonl')]; ok=[r for r in L if 'skip' not in r]; print(len(L),len(ok),min(r['day'] for r in ok),max(r['day'] for r in ok))
for lo,hi in(('2000','2026-10-18'),('2026-10-19','2027')): z=[r for r in ok if lo<=r['day']<=hi]; print(lo,len(z),sum(len(r['apex_edge:path']) for r in z),sum(len(r['spot_orb45:path']) for r in z))
import csv; c=collections.Counter((r['mode'],r['book']) for r in csv.DictReader(open('D:/ApexOptions/research/live23dec/M/trades_hist2.csv'))); print(c)
