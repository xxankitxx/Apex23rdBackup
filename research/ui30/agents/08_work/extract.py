import json
for d in('23','24'):
    out=[]
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf-8'):
        r=json.loads(l);out.append([r['at'],r['received'],r['contract'][0] if not r.get('trade') else 0,int(bool(r.get('halted')))])
    json.dump(out,open(f'D:/ApexOptions/research/ui30/agents/08_work/at_{d}.json','w'))
