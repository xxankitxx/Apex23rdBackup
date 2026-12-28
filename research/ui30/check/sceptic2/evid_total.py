# after the gap of 24 Dec: does the page's own record show the forecast reading missing? (observer rows only keep six rows; the nine-reading calls are in the marks) - and the 10:45, 12:33, 14:45 silences: were they gaps too?
import json
from datetime import datetime
D='2026-12-24';ep=lambda h:datetime.fromisoformat(f'{D}T{h}+05:30').timestamp();clock=lambda t:datetime.fromtimestamp(t).strftime('%H:%M:%S')
T=sorted({int(json.loads(l)['issued_t']) for l in open(f'D:/ApexOptions/data/paper/forecasts_{D}.jsonl',encoding='utf-8')})
print('silent for more than 16 s (any record):',[(clock(a),clock(b),b-a) for a,b in zip(T,T[1:]) if b-a>16])
rows=[json.loads(l) for l in open(f'D:/ApexOptions/data/paper/readings_{D}.jsonl',encoding='utf-8')]
print('minute rows without a forecast:',[clock(r['ts']) for r in rows if not r['forecast']])
