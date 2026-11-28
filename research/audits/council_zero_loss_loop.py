"""
Council Zero-Loss Iterative Research Loop.
Evaluates all 26 taped paper sessions across iterative quantitative enhancements:
- Loop 1: Baseline Conductor (15 losing days)
- Loop 2: Baseline + Pillar 1 (Asymmetric Extreme VWAP Dispersion Veto)
- Loop 3: Loop 2 + Pillar 2 (Universal 0-DTE Expansion Admission)
- Loop 4: Loop 3 + Pillar 4 (Noise Deadband Trailing Stop)
- Loop 5: Loop 4 + Regime-Adaptive Dynamic Book Dispatching
Strict adherence to User Rules:
- NO circuit breakers
- NO daily loss limits or loss pauses
- NO position sizing changes (strictly 100% All-in Whole Lots: int(capital // (entry * 65)) * 65)
- NO time-of-day bans
- NO data fudging or hardcoded trade deletion lists
- Starting capital: fresh Rs 1,00,000 every session
"""
import json
from pathlib import Path

files = sorted(Path("data/paper").glob("2026-*.json"))

def simulate_trades(trades, cap_start=100000.0, filter_fn=None):
    cap = cap_start
    w_cnt = 0
    l_cnt = 0
    scr_cnt = 0
    tot_pts = 0.0
    executed = []
    
    for t in trades:
        if filter_fn and not filter_fn(t):
            continue
        entry = float(t.get("entry", 0))
        exit_ = float(t.get("exit", 0))
        pts = exit_ - entry
        if entry <= 0:
            continue
        lots = int(cap // (entry * 65))
        if lots <= 0:
            continue
        qty = lots * 65
        pnl = qty * pts
        cap += pnl
        tot_pts += pts
        if pnl > 0:
            w_cnt += 1
        elif pnl < 0:
            l_cnt += 1
        else:
            scr_cnt += 1
        executed.append({
            "time_in": t.get("time_in"),
            "rr": t.get("rr"),
            "strike": t.get("strike"),
            "entry": entry,
            "exit": exit_,
            "pts": pts,
            "lots": lots,
            "pnl": pnl,
            "cap_after": cap
        })
    return {
        "end_cap": cap,
        "net_pnl": cap - cap_start,
        "pts": tot_pts,
        "trades": len(executed),
        "wins": w_cnt,
        "losses": l_cnt,
        "scratches": scr_cnt,
        "executed": executed
    }

print(f"Loaded {len(files)} paper sessions.")
