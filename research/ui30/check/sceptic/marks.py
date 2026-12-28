"""The nine-reading calls the real observer stored on a day (stages), straight from data/evidence, and per second the six-row reading of held seconds."""
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import json, sys, re
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
day = sys.argv[1]
clock = lambda t: datetime.fromtimestamp(t).strftime('%H:%M:%S.%f')[:10] if t else None
marks, secs, n, bad = {}, [], 0, 0
with open(f'D:/ApexOptions/data/evidence/{day}.jsonl', encoding='utf-8', errors='replace') as f:
    for l in f:
        n += 1
        held = '"trade":["' in l[:3000]
        st = '"stages":[[' in l
        if not held and not st: continue
        try: r = json.loads(l)
        except ValueError: bad += 1; continue
        if r.get('trade'): secs.append([r['at'], r['trade'][0], r['trade'][1], r['trade'][3], (r.get('reading') or [None] * 5)[:5], bool(r.get('halted')), r.get('received')])
        for i, s in r.get('stages') or []:
            for k, v in s.items():
                if isinstance(v, dict) and v.get('call'): marks[(i, k)] = dict(id=i, stage=k, at=v.get('at'), clock=clock(v.get('at')), call=v['call'], rest={a: b for a, b in v.items() if a not in ('call',) and not isinstance(b, (dict, list))})
json.dump(dict(lines=n, bad=bad, marks=list(marks.values()), secs=secs), open(f'marks_{day}.json', 'w'))
print(n, 'lines', bad, 'unreadable', len(secs), 'held seconds', len(marks), 'marks')
for m in sorted(marks.values(), key=lambda x: x['at']): print(m['clock'], m['stage'], m['id'][:60], json.dumps(m['call']), json.dumps(m['rest'])[:300])
