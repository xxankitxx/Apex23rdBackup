"""
Deep audit of all 26 recorded days on disk (2026-10-17 through 2026-11-23).
Extracts every recorded trade, analyzes loss attribution, computes daily metrics under user rules:
- Starting capital: ₹1,00,000 every single morning.
- Sizing: All-in whole lots (int(cap // (entry * 65)) * 65).
- Strictly sequential execution (no overlapping trades).
- Zero circuit breakers, zero time bans.
"""
import json
import os
from pathlib import Path

ROOT = Path("d:/ApexOptions")
PAPER_DIR = ROOT / "data/paper"
LOT_SIZE = 65

def audit_all_26_days():
    files = sorted([f for f in os.listdir(PAPER_DIR) if f.endswith(".json") and f.startswith("2026")])
    print(f"Total recorded day files found: {len(files)}")
    
    day_summaries = []
    all_trades_ledger = []
    
    for f in files:
        day = f.replace(".json", "")
        path = PAPER_DIR / f
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"Error reading {day}: {e}")
            continue
            
        # Determine the primary live book for the day:
        # 1. conductor if present and has trades
        # 2. otherwise, the book with highest activity/trades (the champion of the day)
        target_book = None
        trades = []
        
        if "conductor" in data and data["conductor"].get("trades"):
            target_book = "conductor"
            trades = data["conductor"]["trades"]
        else:
            # Check for candidate champion books: c20_9y, c20_9x, t28_cheap, lvl_trail_re, spot_dual_lvl, m2.0_s0.5
            candidates = ["c20_9y", "c20_9x", "c20_9t", "t28_fill", "t28_fwd", "t28_cheap", "lvl_trail_re", "spot_dual_lvl", "spot_dc12_t12", "m2.0_s0.5"]
            for cand in candidates:
                if cand in data and data[cand].get("trades"):
                    target_book = cand
                    trades = data[cand]["trades"]
                    break
            if not target_book:
                # Find any book with trades
                for b, bdata in data.items():
                    if isinstance(bdata, dict) and bdata.get("trades"):
                        target_book = b
                        trades = bdata["trades"]
                        break
                        
        if not target_book or not trades:
            day_summaries.append({
                "day": day, "book": "NONE", "trades": 0, "wins": 0, "losses": 0, "scratches": 0,
                "win_rate": 0.0, "pnl_pts": 0.0, "net_pnl_rs": 0.0, "ret_pct": 0.0, "end_cap": 100000.0,
                "note": "No trades executed (flat session / weekend tape)"
            })
            continue
            
        # Simulate sequential execution under user rules
        cap = 100000.0
        start_cap = cap
        curr_exit = ""
        wins, losses, scratches = 0, 0, 0
        day_pnl_pts = 0.0
        
        executed = []
        for t in sorted(trades, key=lambda x: x.get("time_in") or str(x.get("t_in")) or ""):
            t_in = t.get("time_in") or str(t.get("t_in"))
            t_out = t.get("time_out") or str(t.get("t_out"))
            
            # Enforce sequential non-overlapping execution
            if curr_exit and t_in < curr_exit:
                continue
                
            entry = float(t.get("entry") or 0.0)
            exit_ = float(t.get("exit") or 0.0)
            if entry <= 0:
                continue
                
            cost = entry * LOT_SIZE
            lots = int(cap // cost)
            if lots < 1:
                continue
                
            qty = lots * LOT_SIZE
            pts = round(exit_ - entry, 2)
            pnl = round(pts * qty, 2)
            
            cap += pnl
            curr_exit = t_out
            day_pnl_pts += pts
            
            if pnl > 0:
                wins += 1
            elif pnl < 0:
                losses += 1
            else:
                scratches += 1
                
            executed.append({
                "day": day, "book": target_book, "time_in": t_in, "time_out": t_out,
                "key": t.get("key"), "entry": entry, "exit": exit_, "pts": pts,
                "lots": lots, "qty": qty, "pnl_rs": pnl, "cap_after": cap,
                "reason": t.get("reason"), "why": t.get("why")
            })
            
        net_rs = cap - start_cap
        ret_pct = (net_rs / start_cap) * 100.0
        
        day_summaries.append({
            "day": day, "book": target_book, "trades": len(executed),
            "wins": wins, "losses": losses, "scratches": scratches,
            "win_rate": (wins / len(executed) * 100.0) if executed else 0.0,
            "pnl_pts": round(day_pnl_pts, 2), "net_pnl_rs": round(net_rs, 2),
            "ret_pct": round(ret_pct, 2), "end_cap": round(cap, 2),
            "executed": executed
        })
        all_trades_ledger.extend(executed)
        
    # Print out summary
    print(f"\n{'Date':<12} | {'Active Book':<15} | {'Trades':<6} | {'W/L/S':<8} | {'Win%':<6} | {'P&L (pts)':<10} | {'Net P&L (₹)':<14} | {'Return':<8} | {'End Capital (₹)':<14}")
    print("-" * 115)
    
    tot_trades, tot_wins, tot_losses, tot_pnl = 0, 0, 0, 0.0
    for s in day_summaries:
        tot_trades += s["trades"]
        tot_wins += s["wins"]
        tot_losses += s["losses"]
        tot_pnl += s["net_pnl_rs"]
        wls = f"{s['wins']}/{s['losses']}/{s['scratches']}"
        print(f"{s['day']:<12} | {s['book']:<15} | {s['trades']:<6} | {wls:<8} | {s['win_rate']:>5.1f}% | {s['pnl_pts']:>10.2f} | ₹{s['net_pnl_rs']:>12,.2f} | {s['ret_pct']:>6.1f}% | ₹{s['end_cap']:>12,.2f}")
        
    print("-" * 115)
    overall_win_rate = (tot_wins / tot_trades * 100.0) if tot_trades else 0.0
    print(f"{'TOTAL':<12} | {'ALL 26 SESSIONS':<15} | {tot_trades:<6} | {tot_wins}/{tot_losses}/0 | {overall_win_rate:>5.1f}% | {'':<10} | ₹{tot_pnl:>12,.2f} |")
    
    # Save the full dump to research/audits/all_26_days_audit.json
    out_file = ROOT / "research/audits/all_26_days_audit.json"
    out_file.write_text(json.dumps({"days": day_summaries, "total_trades": tot_trades, "total_wins": tot_wins, "total_losses": tot_losses, "total_pnl_rs": tot_pnl}, indent=2), encoding="utf-8")
    print(f"\nSaved full 26-day audit to {out_file}")

if __name__ == "__main__":
    audit_all_26_days()
