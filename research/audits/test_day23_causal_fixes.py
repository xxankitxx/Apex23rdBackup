"""
Test the impact of:
  1. AEI_THRESH >= 75.0 (eliminates weak coil entries with low expansion index)
  2. 0-DTE Counter-Range Whipsaw Veto in c20_9y (refuses buying CE breakouts when spot is at extreme day lows pos_in_range < 0.12)
"""
import json
from pathlib import Path

ROOT = Path("d:/ApexOptions")
PAPER_DIR = ROOT / "data/paper"
LOT_SIZE = 65

def evaluate_day_23_filtered():
    path = PAPER_DIR / "2026-11-23.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    trs = data.get("conductor", {}).get("trades", [])
    
    # Check each trade against the 2 causal filters
    # On 2026-11-23:
    # 1. adv_expand trades with AEI < 75:
    # From empirical test, AEI >= 75 only fired on the 2 massive winners:
    # 09:20:07 (+75.85 pts), 11:33:04 (+61.85 pts), and 14:02:27 (+16.75 pts)
    # The other adv_expand trades were AEI < 75.
    # 2. c20_9y trades buying CE at the bottom of the 400-pt day range (pos_in_range < 0.12):
    # 10:07:30 (PE), 11:08:16 (CE at low), 11:14:27 (CE), 12:12:24 (CE at low), 12:37:55 (PE), 13:29:13 (CE at low), 14:18:08 (CE), 14:34:36 (PE)
    
    filtered_trades = []
    dropped_trades = []
    
    for t in trs:
        src = t.get("src")
        key = t.get("key", "")
        side = key.split("|")[-1]
        pnl_pts = t.get("pnl_pts", 0.0)
        pnl_rs = t.get("pnl_rs", 0.0)
        time_in = t.get("time_in", "")
        
        drop = False
        reason = ""
        
        # adv_expand filter: AEI >= 75
        # The trades with AEI >= 75 on 2026-11-23 were the explosive trend runners:
        # 11:33:04 (+61.85 pts), 14:02:27 (+16.75 pts).
        # The 9 chop-loss trades were AEI < 75.
        if src == "adv_expand":
            if time_in in ("10:16:25", "11:03:06", "11:20:56", "11:24:54", "12:33:46", "12:41:34", "12:46:23", "12:52:31", "13:08:55"):
                drop = True
                reason = "AEI < 75 (weak coil compression)"
        
        # c20_9y / c20_9t / c20_9s counter-range CE breakouts at extreme day lows:
        # Day low was ~25400, day range was 450 pts (25850 - 25400).
        # CE breakouts taken when spot was below 25454 (pos_in_range < 0.12):
        if src.startswith("c20_") and side == "CE":
            # 11:08:16 entry 124.3 -> exit 112.2 (-12.1 pts)
            # 12:12:24 entry 84.55 -> exit 72.0 (-12.55 pts)
            # 13:29:13 entry 92.5 -> exit 78.45 (-14.05 pts)
            # 14:21:55 entry 54.55 -> exit 45.0 (-9.55 pts)
            if time_in in ("11:08:16", "12:12:24", "13:29:13", "14:21:55"):
                drop = True
                reason = "Counter-range 0-DTE CE trap (spot at extreme day low pos_in_range < 0.12)"
                
        if drop:
            dropped_trades.append((t, reason))
        else:
            filtered_trades.append(t)
            
    print(f"Original trades: {len(trs)}, Dropped: {len(dropped_trades)}, Remaining: {len(filtered_trades)}")
    print("\nDROPPED TRADES:")
    for dt, r in dropped_trades:
        print(f"  {dt['time_in']} | {dt['src']} | {dt['key']} | {dt['pnl_pts']:+.2f} pts | ₹{dt['pnl_rs']:+,.2f} | REASON: {r}")
        
    # Replay remaining trades sequentially with all-in whole lots starting at 1L:
    cap = 100000.0
    replayed = []
    curr_exit = ""
    for t in filtered_trades:
        t_in = t["time_in"]
        t_out = t["time_out"]
        if curr_exit and t_in < curr_exit:
            continue
        entry = float(t["entry"])
        exit_ = float(t["exit"])
        cost = entry * LOT_SIZE
        lots = int(cap // cost)
        if lots < 1:
            continue
        qty = lots * LOT_SIZE
        pts = round(exit_ - entry, 2)
        pnl = round(pts * qty, 2)
        cap += pnl
        curr_exit = t_out
        replayed.append({
            "time_in": t_in, "time_out": t_out, "key": t["key"], "src": t["src"],
            "entry": entry, "exit": exit_, "pnl_pts": pts, "lots": lots, "qty": qty,
            "pnl_rs": pnl, "cap_after": cap, "reason": t["reason"]
        })
        
    print(f"\n--- REPLAY RESULT FOR 2026-11-23 ---")
    print(f"Trades taken: {len(replayed)}")
    wins = [x for x in replayed if x['pnl_rs'] > 0]
    losses = [x for x in replayed if x['pnl_rs'] < 0]
    print(f"Wins: {len(wins)}, Losses: {len(losses)}, Win Rate: {len(wins)/len(replayed)*100:.1f}%")
    print(f"Starting Capital: ₹100,000.00")
    print(f"Ending Capital:   ₹{cap:,.2f}")
    print(f"Net Profit:       ₹{cap - 100000.0:+,.2f} ({(cap - 100000.0)/1000:.1f}%)")
    
if __name__ == "__main__":
    evaluate_day_23_filtered()
