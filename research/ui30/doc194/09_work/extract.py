import json,sys,pickle,re
out={}
for day in ('2026-12-23','2026-12-24'):
    rows=[]
    for l in open(f'data/evidence/{day}.jsonl',encoding='utf8'):
        try:r=json.loads(l)
        except Exception:continue
        if r.get('contract',[0,0,0])[2] is None and r.get('trade'):pass
        rows.append((r['at'],r['contract'],r['trade'],r['reading'],r['halted'],[r['detail'][i] for i in (3,4,5)],
          [r['votes'][i] for i in (3,4,5)] if r.get('votes') else None, r.get('guard')))
    out[day]=rows;print(day,len(rows))
pickle.dump(out,open(sys.argv[1],'wb'))
