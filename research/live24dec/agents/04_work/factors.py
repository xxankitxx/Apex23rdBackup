# which of the six factors carried weight, clean seconds only, before the cut and after 12:51
import json,collections,datetime as D
N=['AVWAP 15','stocks 20','queue 30','f4 12','f5 15','f6 8']
Z={'before':[0]*8,'after':[0]*8};M={'before':collections.Counter(),'after':collections.Counter()};C={'before':[],'after':[]};W=collections.defaultdict(collections.Counter)
for l in open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf-8'):
    try:d=json.loads(l)
    except Exception:continue
    t=d['at'];
    if not 1798084800<=t<=1798106400 or d['halted']:continue   # 09:30-15:30
    k='before' if t<1798097000 else 'after'
    Z[k][7]+=1;C[k].append(d['reading'][1])
    Z[k][6]+=d['reading'][2] is not None
    for i,x in enumerate(d['detail']):
        ok=x[1]>0; Z[k][i]+=ok
        if not ok:W[k,N[i]][str(x[4])[:60] if x[4] else str((d['votes'][i] or {}).get('scope') or (d['votes'][i] or {}).get('reason'))[:60] if d.get('votes') else '']+=1
for k in Z:
    n=Z[k][7];C[k].sort();print(k,'clean rows',n,'| scored',round(Z[k][6]/n,3),'| median covered',C[k][n//2],'|',{N[i]:round(Z[k][i]/n,2) for i in range(6)})
for k in W:print(k,W[k].most_common(4))
