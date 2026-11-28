import json
from pathlib import Path

files = sorted(Path("data/paper").glob("2026-11-*.json"))

print(f"{'Date':<12} | {'Trades':<6} | {'W/L':<6} | {'Win%':<6} | {'Pts':<8} | {'Net P&L (Rs)':<14} | {'End Cap (Rs)':<14} | {'Vetoed CE'}")
print("-" * 85)

tot_pnl = 0.0
tot_trades = 0
tot_wins = 0

for p in files:
    d = json.load(open(p, encoding="utf-8"))
    b = d.get("adv_expand")
    if not b:
        continue
    trades = b.get("trades", [])
    if not trades:
        continue
    
    cap = 100000.0
    w_cnt = 0
    l_cnt = 0
    day_pts = 0.0
    vetoed_ce = 0
    
    for t in trades:
        w = t.get("weather_trig") or {}
        vz = w.get("vwap_z")
        side = t.get("rr")
        entry = float(t.get("entry", 0))
        exit_ = float(t.get("exit", 0))
        pts = exit_ - entry
        
        # Pillar 1 veto:
        if side == "CE" and vz is not None and float(vz) < -2.0:
            vetoed_ce += 1
            continue
        
        lots = int(cap // (entry * 65))
        if lots > 0:
            qty = lots * 65
            pnl = qty * pts
            cap += pnl
            day_pts += pts
            if pnl > 0:
                w_cnt += 1
            else:
                l_cnt += 1
                
    n_tr = w_cnt + l_cnt
    wr = (w_cnt / n_tr * 100.0) if n_tr > 0 else 0.0
    day_pnl = cap - 100000.0
    tot_pnl += day_pnl
    tot_trades += n_tr
    tot_wins += w_cnt
    
    print(f"{p.stem:<12} | {n_tr:<6} | {w_cnt}/{l_cnt:<4} | {wr:>5.1f}% | {day_pts:>+7.2f} | Rs {day_pnl:>11,.2f} | Rs {cap:>11,.2f} | {vetoed_ce} calls")

print("-" * 85)
ov_wr = (tot_wins / tot_trades * 100.0) if tot_trades > 0 else 0.0
print(f"TOTAL: {tot_trades} trades, {tot_wins} wins ({ov_wr:.1f}%), Net P&L: Rs {tot_pnl:+,.2f}")
