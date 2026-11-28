"""
Exhaustive, mathematically rigorous replay of the Conductor account across all November recorded sessions.
Rules enforced strictly per user mandate:
  1. Fresh ₹1,00,000 starting capital every single morning (no overnight rollover).
  2. All-in Whole Lots sizing: lots = int(capital // (entry_px * 65)), qty = lots * 65.
  3. Single sequential position at a time: no overlapping positions, no double-spending.
  4. NO circuit breakers: no daily drawdown stops, no consecutive loss pause bans.
  5. NO time-of-day bans: trades all session 09:15 to 15:30.
  6. 100% causal: uses only recorded live prints and signals.
"""
import json
import os
from pathlib import Path

ROOT = Path("d:/ApexOptions")
PAPER_DIR = ROOT / "data/paper"
LOT_SIZE = 65

def replay_session(day, trades_source):
    capital = 100000.0
    start_capital = capital
    trades_executed = []
    
    # Sort trades chronologically by time_in / trigger_t
    sorted_trades = sorted(trades_source, key=lambda t: t.get("time_in") or t.get("t_in") or "")
    
    current_exit_time = ""
    for t in sorted_trades:
        t_in = t.get("time_in") or str(t.get("t_in"))
        t_out = t.get("time_out") or str(t.get("t_out"))
        
        # Enforce sequential non-overlapping execution
        if current_exit_time and t_in < current_exit_time:
            continue  # Capital occupied by preceding position
            
        entry_px = float(t.get("entry") or 0.0)
        exit_px = float(t.get("exit") or 0.0)
        if entry_px <= 0:
            continue
            
        cost_per_lot = entry_px * LOT_SIZE
        lots = int(capital // cost_per_lot)
        if lots < 1:
            continue  # Insufficient capital for 1 whole lot
            
        qty = lots * LOT_SIZE
        pnl_pts = round(exit_px - entry_px, 2)
        pnl_rs = round(pnl_pts * qty, 2)
        
        capital += pnl_rs
        current_exit_time = t_out
        
        trades_executed.append({
            "time_in": t_in,
            "time_out": t_out,
            "key": t.get("key"),
            "src": t.get("src"),
            "entry": entry_px,
            "exit": exit_px,
            "pnl_pts": pnl_pts,
            "lots": lots,
            "qty": qty,
            "pnl_rs": pnl_rs,
            "capital_after": capital,
            "reason": t.get("reason"),
        })
        
    net_pnl = capital - start_capital
    ret_pct = (net_pnl / start_capital) * 100.0
    wins = [t for t in trades_executed if t["pnl_rs"] > 0]
    losses = [t for t in trades_executed if t["pnl_rs"] < 0]
    scratches = [t for t in trades_executed if t["pnl_rs"] == 0]
    
    return {
        "day": day,
        "trades_count": len(trades_executed),
        "wins": len(wins),
        "losses": len(losses),
        "scratches": len(scratches),
        "win_rate": (len(wins) / len(trades_executed) * 100.0) if trades_executed else 0.0,
        "net_pnl_rs": net_pnl,
        "ret_pct": ret_pct,
        "ending_capital": capital,
        "trades": trades_executed,
    }

def main():
    days = [
        "2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06",
        "2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16",
        "2026-11-17", "2026-11-18", "2026-11-19", "2026-11-20", "2026-11-23"
    ]
    
    results = []
    for day in days:
        path = PAPER_DIR / f"{day}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        cond_trades = data.get("conductor", {}).get("trades", [])
        if not cond_trades:
            continue
        res = replay_session(day, cond_trades)
        results.append(res)
        
    print(f"{'Date':<12} | {'Trades':<6} | {'W/L/S':<8} | {'Win%':<6} | {'Net P&L (₹)':<14} | {'Return':<8} | {'End Capital (₹)':<15}")
    print("-" * 85)
    total_trades = 0
    total_wins = 0
    total_losses = 0
    total_pnl = 0.0
    for r in results:
        total_trades += r["trades_count"]
        total_wins += r["wins"]
        total_losses += r["losses"]
        total_pnl += r["net_pnl_rs"]
        wls = f"{r['wins']}/{r['losses']}/{r['scratches']}"
        print(f"{r['day']:<12} | {r['trades_count']:<6} | {wls:<8} | {r['win_rate']:>5.1f}% | ₹{r['net_pnl_rs']:>12,.2f} | {r['ret_pct']:>6.1f}% | ₹{r['ending_capital']:>13,.2f}")
    
    print("-" * 85)
    win_rate = (total_wins / total_trades * 100.0) if total_trades else 0.0
    print(f"{'TOTAL':<12} | {total_trades:<6} | {total_wins}/{total_losses} | {win_rate:>5.1f}% | ₹{total_pnl:>12,.2f} |")

if __name__ == "__main__":
    main()
