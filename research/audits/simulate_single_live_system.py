import json
from pathlib import Path

d = json.load(open('data/paper/2026-11-23.json', encoding='utf-8'))
all_candidates = []
for src_name, b_key in [('adv_expand', 'adv_expand'), ('c20_9y', 'c20_9y'), ('conductor', 'conductor')]:
    if b_key in d:
        for t in d[b_key].get('trades', []):
            item = dict(t)
            item['origin'] = src_name
            all_candidates.append(item)

unique_candidates = {}
for c in all_candidates:
    k = (c.get('time_in'), c.get('strike'), c.get('rr'))
    if k not in unique_candidates:
        unique_candidates[k] = c

sorted_triggers = sorted(unique_candidates.values(), key=lambda x: x.get('time_in'))
print(f"Total unique triggers fired on 2026-11-23: {len(sorted_triggers)}")

cap = 100000.0
pos = None
trades_taken = []

for t in sorted_triggers:
    tin = t.get('time_in')
    tout = t.get('time_out')
    w = t.get('weather_trig') or t.get('weather') or {}
    vz = w.get('vwap_z')
    if vz is not None:
        try:
            if float(vz) < -2.0:
                continue
        except: pass
    
    if pos is not None:
        if tin < pos['time_out']:
            continue
        else:
            pos = None
            
    ent = float(t.get('entry', 0))
    ex = float(t.get('exit', 0))
    pts = ex - ent
    if ent <= 0: continue
    lots = int(cap // (ent * 65))
    if lots <= 0: continue
    pnl = lots * 65 * pts
    cap += pnl
    pos = t
    trades_taken.append({
        'tin': tin, 'tout': tout, 'strike': t.get('strike'), 'side': t.get('rr'),
        'ent': ent, 'ex': ex, 'pts': pts, 'lots': lots, 'pnl': pnl, 'cap': cap,
        'origin': t.get('origin'), 'reason': t.get('reason')
    })

print(f"Trades taken by Single Live Account: {len(trades_taken)}")
print(f"Final Capital: Rs {cap:,.2f} | Net P&L: Rs {cap - 100000.0:,.2f}")
for tr in trades_taken:
    print(f"{tr['tin']} -> {tr['tout']} | {tr['strike']} {tr['side']} | ent={tr['ent']:6.2f} ex={tr['ex']:6.2f} | pts={tr['pts']:+6.2f} | PnL=Rs {tr['pnl']:+10,.2f} | via {tr['origin']}")
