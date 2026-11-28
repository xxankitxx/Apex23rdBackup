import json

d = json.load(open("data/paper/2026-10-19.json", encoding="utf-8"))
gap5 = d.get("gap5_s0.4", {}).get("trades", [])

cap = 100000.0
w = 0
l = 0
tot_pts = 0.0

print("SIMULATING GAP5 WITH SYNCHRONY >= 60%:")
for t in gap5:
    why = t.get("why", "")
    # extract synchrony
    sync = 0.0
    if "synchrony" in why:
        try:
            parts = why.split("synchrony")[1].split("%")[0].strip()
            sync = float(parts)
        except:
            pass
    
    if sync < 60.0:
        print(f"Filtered out low-synchrony trade: {t.get('rr')} {t.get('strike')} (sync: {sync}%)")
        continue
        
    entry = float(t.get("entry", 0))
    exit_ = float(t.get("exit", 0))
    pts = exit_ - entry
    lots = int(cap // (entry * 65))
    if lots > 0:
        pnl = lots * 65 * pts
        cap += pnl
        tot_pts += pts
        if pnl > 0: w += 1
        elif pnl < 0: l += 1
        print(f"Executed: {t.get('rr')} {t.get('strike')} @ {entry} -> {exit_} | Pts: {pts:+.2f} | PnL: Rs {pnl:+,.2f} | End Cap: Rs {cap:,.2f}")

print(f"\nFINAL ON 19 OCT: Net P&L: Rs {cap - 100000.0:+,.2f} | Trades: {w+l} (W:{w} L:{l})")
