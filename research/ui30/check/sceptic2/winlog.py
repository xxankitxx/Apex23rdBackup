# The engine's own win chance of the held trade as it was published on the day (minute rows), beside what the tapes publish at the same second.
import json,gzip,sys
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
R='D:/ApexOptions/'
clock=lambda t:datetime.fromtimestamp(t).strftime('%H:%M:%S')
rows=[json.loads(l) for l in open(R+'data/paper/readings_2026-12-24.jsonl',encoding='utf-8')]
held=[r for r in rows if r['held']]
print(len(rows),'rows',len(held),'held; ages of rows',min(b['ts']-a['ts'] for a,b in zip(rows,rows[1:])),max(b['ts']-a['ts'] for a,b in zip(rows,rows[1:])))
print(json.dumps(held[3]['held'],ensure_ascii=False)[:900])
seen=None
for r in held:
    w=r['held']['win_chance'] or {}
    k={q:w.get(q) for q in ('p','p_show','book_won','book_n','book','n','won')}
    if seen!=(r['held']['t_in'],k['book_won'],k['book_n']): print(clock(r['ts']),r['held']['src'],r['held']['side'],k); seen=(r['held']['t_in'],k['book_won'],k['book_n'])
