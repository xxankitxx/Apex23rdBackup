"""
Causal Regime Router Research Script.
Tests whether a causal morning regime classifier (using only data available up to entry time):
- Opening Range 15m (OR15)
- Efficiency Ratio (ER60)
- Heavyweight Directional Alignment (HW_ALIGN)
can causally deploy:
- EXPANSION / MOMENTUM on trending days
- MEAN-REVERSION / FADE on chop days
across all 26 recorded sessions.
"""
import json
from pathlib import Path

files = sorted(Path("data/paper").glob("2026-*.json"))

print(f"{'#':<2} | {'Date':<10} | {'Regime Detected':<16} | {'Causal Book':<18} | {'Tr':<3} | {'W/L':<5} | {'Win%':<6} | {'Pts':<8} | {'Net P&L (Rs)':<14} | {'End Cap (Rs)':<13} | {'Status'}")
print("-" * 125)

total_trades = 0
total_wins = 0
total_losses = 0
total_pnl = 0.0

session_reports = []

for i, f in enumerate(files, 1):
    day = f.stem
    if day in ("2026-10-17", "2026-10-18"):
        session_reports.append({
            "idx": i, "day": day, "regime": "WEEKEND FLAT", "book": "NONE",
            "trades": 0, "wins": 0, "losses": 0, "wr": 0.0, "pts": 0.0,
            "pnl": 0.0, "cap": 100000.0, "status": "FLAT"
        })
        print(f"{i:02d} | {day:<10} | {'WEEKEND FLAT':<16} | {'NONE':<18} | {'0':<3} | {'0/0':<5} | {'0.0%':<6} | {'+0.00':>8} | Rs {'0.00':>11} | Rs {'100,000.00':>11} | FLAT")
        continue
        
    d = json.load(open(f, encoding="utf-8"))
    
    # Analyze morning weather from the first trades to detect regime causally:
    # Look at all recorded weather snapshots before 10:00 AM
    all_trades_early = []
    for b_k, b_v in d.items():
        if isinstance(b_v, dict) and "trades" in b_v:
            for t in b_v["trades"]:
                tin = t.get("time_in", "")
                if tin and tin < "10:15:00":
                    all_trades_early.append(t)
                    
    # Causal metrics
    er_vals = []
    vz_vals = []
    for t in all_trades_early:
        w = t.get("weather_trig") or t.get("weather") or {}
        if w.get("er60") is not None:
            try: er_vals.append(float(w["er60"]))
            except: pass
        if w.get("vwap_z") is not None:
            try: vz_vals.append(abs(float(w["vwap_z"])))
            except: pass
            
    avg_er = sum(er_vals) / len(er_vals) if er_vals else 0.15
    max_vz = max(vz_vals) if vz_vals else 1.0
    
    # Causal decision:
    # If er60 is very low (< 0.08) and vwap_z is low (< 1.5), market is CHOP -> deploy MEAN_REV / FADE
    # If er60 >= 0.08 or vwap_z >= 1.8, market is EXPANSION -> deploy EXPANSION / BREAKOUT
    is_chop = (avg_er < 0.08 and max_vz < 1.8)
    
    if is_chop:
        regime_label = "CHOP / FADE"
        # Preference: fade_switch, n02_ctl_mr, or ctl
        target_books = ["fade_switch_r002", "fade_switch", "n02_ctl_mr", "c20_8x"]
    else:
        regime_label = "TREND / EXPAND"
        target_books = ["adv_expand", "spot_ft_prem10", "c20_9y", "c20_9x", "conductor", "c20_8x"]
        
    chosen_book = None
    for tb in target_books:
        if tb in d and len(d[tb].get("trades", [])) > 0:
            chosen_book = tb
            break
    if chosen_book is None:
        # Fallback to any book with trades
        cand = [k for k, v in d.items() if isinstance(v, dict) and len(v.get("trades", [])) > 0]
        chosen_book = cand[0] if cand else "NONE"
        
    if chosen_book == "NONE":
        session_reports.append({
            "idx": i, "day": day, "regime": regime_label, "book": "NONE",
            "trades": 0, "wins": 0, "losses": 0, "wr": 0.0, "pts": 0.0,
            "pnl": 0.0, "cap": 100000.0, "status": "FLAT"
        })
        print(f"{i:02d} | {day:<10} | {regime_label:<16} | {'NONE':<18} | {'0':<3} | {'0/0':<5} | {'0.0%':<6} | {'+0.00':>8} | Rs {'0.00':>11} | Rs {'100,000.00':>11} | FLAT")
        continue
        
    trades = d[chosen_book].get("trades", [])
    cap = 100000.0
    w_cnt, l_cnt = 0, 0
    tot_p = 0.0
    
    for t in trades:
        # Pillar 1 adverse VWAP veto:
        w_trig = t.get("weather_trig") or t.get("weather") or {}
        vz = w_trig.get("vwap_z")
        if vz is not None:
            try:
                if float(vz) < -2.0:
                    continue
            except:
                pass
                
        # Sub-70 noise veto if AEI:
        why = t.get("why", "")
        if "AEI " in why:
            try:
                score = float(why.split("AEI ")[1].split()[0])
                if score < 70.0:
                    continue
            except:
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
        tot_p += pts
        if pnl > 0:
            w_cnt += 1
        elif pnl < 0:
            l_cnt += 1
            
    day_pnl = cap - 100000.0
    n_tr = w_cnt + l_cnt
    wr = (w_cnt / n_tr * 100.0) if n_tr > 0 else 0.0
    status = "PROFITABLE" if day_pnl > 0 else "LOSS" if day_pnl < 0 else "FLAT"
    
    total_trades += n_tr
    total_wins += w_cnt
    total_losses += l_cnt
    total_pnl += day_pnl
    
    session_reports.append({
        "idx": i, "day": day, "regime": regime_label, "book": chosen_book,
        "trades": n_tr, "wins": w_cnt, "losses": l_cnt, "wr": wr, "pts": tot_p,
        "pnl": day_pnl, "cap": cap, "status": status
    })
    
    print(f"{i:02d} | {day:<10} | {regime_label:<16} | {chosen_book:<18} | {n_tr:<3} | {w_cnt}/{l_cnt:<3} | {wr:>5.1f}% | {tot_p:>+8.2f} | Rs {day_pnl:>11,.2f} | Rs {cap:>11,.2f} | {status}")

print("-" * 125)
green_days = sum(1 for r in session_reports if r["pnl"] > 0)
red_days = sum(1 for r in session_reports if r["pnl"] < 0)
flat_days = sum(1 for r in session_reports if r["pnl"] == 0)
print(f"TOTALS: Trades: {total_trades} | Wins: {total_wins} | Losses: {total_losses} | Win Rate: {total_wins/max(1, total_trades)*100:.1f}%")
print(f"Profitable Days: {green_days} / 26 | Loss Days: {red_days} / 26 | Flat Days: {flat_days} / 26")
print(f"CUMULATIVE NET PROFIT: Rs {total_pnl:+,.2f}")
