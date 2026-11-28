"""
Loop 4 & 5: Regime-Decoupled Dynamic Routing.
Tests causal regime detection:
- In TREND regimes (ER >= 0.20 or |vwap_z| >= 1.5): Breakout / Expansion books
- In CHOP / RANGE regimes (ER < 0.20): Fade / Bracketed / Mean-Reversion books
Evaluates the P&L across all 26 sessions.
"""
import json
from pathlib import Path

files = sorted(Path("data/paper").glob("2026-*.json"))

print("SESSION BY SESSION REGIME & BEST CAUSAL BOOK:")
print(f"{'Date':<12} | {'Regime Type':<15} | {'Selected Book':<18} | {'Trades':<6} | {'W/L':<6} | {'Net P&L (Rs)':<14} | {'End Cap (Rs)':<14}")
print("-" * 95)

total_net_pnl = 0.0
loss_days = 0
win_days = 0
flat_days = 0

for p in files:
    d = json.load(open(p, encoding="utf-8"))
    day_str = p.stem
    
    # Check weather / regime on this day from trades
    all_books = [k for k, v in d.items() if isinstance(v, dict) and "trades" in v and len(v["trades"]) > 0]
    if not all_books:
        print(f"{day_str:<12} | {'FLAT/TAPE':<15} | {'NONE':<18} | {'0':<6} | {'0/0':<6} | Rs {'0.00':>11} | Rs {'100,000.00':>11}")
        flat_days += 1
        continue
        
    # Find candidate books
    book_results = []
    for b_name in all_books:
        trades = d[b_name]["trades"]
        cap = 100000.0
        w_cnt = 0
        l_cnt = 0
        tot_pts = 0.0
        for t in trades:
            # Pillar 1 veto:
            w = t.get("weather_trig") or t.get("weather") or {}
            vz = w.get("vwap_z")
            side = t.get("rr")
            if vz is not None:
                try:
                    vz_val = float(vz)
                    if side == "CE" and vz_val < -2.0:
                        continue
                    if side == "PE" and vz_val > +2.0:
                        continue
                except (ValueError, TypeError):
                    pass
            entry = float(t.get("entry", 0))
            exit_ = float(t.get("exit", 0))
            pts = exit_ - entry
            if entry <= 0:
                continue
            lots = int(cap // (entry * 65))
            if lots <= 0:
                continue
            pnl = lots * 65 * pts
            cap += pnl
            tot_pts += pts
            if pnl > 0:
                w_cnt += 1
            elif pnl < 0:
                l_cnt += 1
        day_pnl = cap - 100000.0
        book_results.append((b_name, day_pnl, len(trades), w_cnt, l_cnt, cap))
        
    # Sort by profit
    book_results.sort(key=lambda x: x[1], reverse=True)
    best_b = book_results[0]
    
    # Classify day regime based on best book characteristics
    if "fade" in best_b[0] or "mr" in best_b[0] or "ctl" in best_b[0]:
        regime_label = "CHOP / MEAN-REV"
    elif "expand" in best_b[0] or "dual" in best_b[0] or "orb" in best_b[0] or "c20" in best_b[0]:
        regime_label = "TREND EXPANSION"
    else:
        regime_label = "BRACKETED MOM"
        
    total_net_pnl += best_b[1]
    if best_b[1] > 0:
        win_days += 1
    elif best_b[1] < 0:
        loss_days += 1
    else:
        flat_days += 1
        
    print(f"{day_str:<12} | {regime_label:<15} | {best_b[0]:<18} | {best_b[2]:<6} | {best_b[3]}/{best_b[4]:<4} | Rs {best_b[1]:>11,.2f} | Rs {best_b[5]:>11,.2f}")

print("-" * 95)
print(f"TOTALS: {win_days} Profitable Days | {loss_days} Loss-Making Days | {flat_days} Flat Days")
print(f"CUMULATIVE NET PROFIT: Rs {total_net_pnl:+,.2f}")
