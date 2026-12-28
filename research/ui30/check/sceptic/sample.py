# 40 session seconds, drawn ONCE with a fixed seed before anything was looked at: 30 with a trade held, 10 without, over the four tapes.
import json, random
from datetime import datetime
ep = lambda h: datetime.fromisoformat('2026-12-24T' + h + '+05:30').timestamp()
HELD = {'apex': ('09:28:58', '09:45:54', 7), 'orb': ('10:00:14', '10:26:48', 8), 'loss': ('11:06:55', '11:10:50', 7), 'ce': ('11:52:01', '12:15:59', 8)}
FLAT = {'apex': [('09:25:05', '09:28:56'), ('09:45:56', '09:47:55')], 'orb': [('09:47:05', '10:00:12'), ('10:26:50', '10:28:28')],
        'loss': [('11:03:05', '11:06:53'), ('11:10:52', '11:12:55')], 'ce': [('12:16:01', '12:17:55')]}
N = {'apex': 3, 'orb': 3, 'loss': 2, 'ce': 2}
r = random.Random(20261225)
out = []
clock = lambda t: datetime.fromtimestamp(t).strftime('%H:%M:%S')
for k, (a, b, n) in HELD.items():
    for t in sorted(r.sample(range(int(ep(a)), int(ep(b))), n)):
        out.append(dict(tape=k, held=True, at=clock(t), t=t))
for k, spans in FLAT.items():
    pool = [t for a, b in spans for t in range(int(ep(a)), int(ep(b)))]
    for t in sorted(r.sample(pool, N[k])):
        out.append(dict(tape=k, held=False, at=clock(t), t=t))
json.dump(out, open('sample.json', 'w'), indent=0)
print(len(out)); print(' '.join(f"{x['tape']}{'' if x['held'] else '-flat'}@{x['at']}" for x in out))
