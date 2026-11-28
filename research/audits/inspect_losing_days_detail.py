import json
from pathlib import Path

losing_days = ['2026-10-19', '2026-10-21', '2026-10-28', '2026-11-02', '2026-11-03', '2026-11-05', '2026-11-13', '2026-11-16', '2026-11-18', '2026-11-20', '2026-11-23']

for day in losing_days:
    p = Path(f'data/paper/{day}.json')
    if not p.exists():
        continue
    d = json.load(open(p, encoding='utf-8'))
    b_name = 'conductor' if 'conductor' in d else ('c20_9y' if 'c20_9y' in d else list(d.keys())[0])
    trades = d[b_name].get('trades', [])
    print(f"=== {day} [{b_name}] Total Trades: {len(trades)} ===")
    for i, t in enumerate(trades[:8], 1):
        w = t.get('weather_trig') or t.get('weather') or {}
        vz = w.get('vwap_z')
        er60 = w.get('er60')
        rng15 = w.get('rng15')
        tin = t.get("time_in")
        tout = t.get("time_out")
        rr = t.get("rr")
        k = t.get("strike")
        ent = t.get("entry")
        ex = t.get("exit")
        pnl = float(t.get("pnl_rs", 0))
        rsn = t.get("reason", "")
        why = t.get("why", "")
        print(f"  Tr {i:02d} [{tin}->{tout}] {rr} {k} @ {ent}->{ex} | PnL: Rs {pnl:+,.2f} ({rsn[:18]}) | er60={er60}, rng15={rng15}, vwap_z={vz} | why={why[:30]}")
