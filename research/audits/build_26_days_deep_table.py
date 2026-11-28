import json
from pathlib import Path
from datetime import datetime

audit_path = Path("research/audits/all_26_days_audit.json")
with open(audit_path, encoding="utf-8") as f:
    audit_data = json.load(f)

print(f"{'#':<2} | {'Date':<10} | {'Day':<3} | {'Active Book':<18} | {'Tr':<3} | {'W/L':<6} | {'Win%':<6} | {'Pts':<8} | {'Net P&L (Rs)':<14} | {'End Cap (Rs)':<13} | {'CE PnL':<11} | {'PE PnL':<11} | {'Best Trade (pts)'}")
print("-" * 135)

tot_pnl = 0.0
tot_trades = 0
tot_wins = 0

day_details = []

for i, day in enumerate(audit_data["days"], 1):
    d_str = day["day"]
    dt = datetime.strptime(d_str, "%Y-%m-%d")
    dow = dt.strftime("%a")
    b = day["book"]
    tr = day["trades"]
    w = day["wins"]
    l = day["losses"]
    pts = day["pnl_pts"]
    pnl = day["net_pnl_rs"]
    cap = day["end_cap"]
    wr = day["win_rate"]
    
    # Read trades from the paper json file
    p_file = Path("data/paper") / f"{d_str}.json"
    trades = []
    if p_file.exists():
        with open(p_file, encoding="utf-8") as f:
            p_data = json.load(f)
        if "conductor" in p_data and isinstance(p_data["conductor"], dict) and p_data["conductor"].get("trades"):
            trades = p_data["conductor"]["trades"]
        elif b in p_data and isinstance(p_data[b], dict) and p_data[b].get("trades"):
            trades = p_data[b]["trades"]
        elif "trades" in p_data and isinstance(p_data["trades"], list):
            trades = p_data["trades"]
            
    ce_trades = [t for t in trades if t.get("rr") == "CE"]
    pe_trades = [t for t in trades if t.get("rr") == "PE"]
    ce_pnl = sum(float(t.get("pnl_rs", 0)) for t in ce_trades)
    pe_pnl = sum(float(t.get("pnl_rs", 0)) for t in pe_trades)
    
    best_trade_pts = max([float(t.get("pnl_pts", 0)) for t in trades], default=0.0)
    best_trade_side = ""
    for t in trades:
        if float(t.get("pnl_pts", 0)) == best_trade_pts and best_trade_pts != 0:
            best_trade_side = f"{t.get('rr')} {t.get('strike')}"
            break
            
    best_str = f"{best_trade_pts:+.2f} ({best_trade_side})" if best_trade_pts != 0 else "—"
    
    tot_pnl += pnl
    tot_trades += tr
    tot_wins += w
    
    day_details.append({
        "idx": i,
        "date": d_str,
        "dow": dow,
        "book": b,
        "trades": tr,
        "wins": w,
        "losses": l,
        "wr": wr,
        "pts": pts,
        "pnl": pnl,
        "cap": cap,
        "ce_pnl": ce_pnl,
        "pe_pnl": pe_pnl,
        "best_str": best_str,
        "trades_list": trades
    })
    
    print(f"{i:02d} | {d_str:<10} | {dow:<3} | {b:<18} | {tr:<3} | {w}/{l:<4} | {wr:>5.1f}% | {pts:>+7.2f} | Rs {pnl:>11,.2f} | Rs {cap:>11,.2f} | Rs {ce_pnl:>9,.0f} | Rs {pe_pnl:>9,.0f} | {best_str}")

print("-" * 135)
ov_wr = (tot_wins / tot_trades * 100.0) if tot_trades > 0 else 0.0
print(f"TOTAL: {tot_trades} trades across {len(audit_data['days'])} sessions, {tot_wins} wins ({ov_wr:.1f}%), Net P&L: Rs {tot_pnl:+,.2f}")

with open("research/audits/all_26_days_detailed_cache.json", "w", encoding="utf-8") as f:
    json.dump(day_details, f, indent=2, default=str)
print("Saved detailed cache to research/audits/all_26_days_detailed_cache.json")
