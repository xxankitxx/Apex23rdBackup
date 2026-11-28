import json
from pathlib import Path

audit_file = Path("research/audits/all_26_days_audit.json")
with open(audit_file, encoding="utf-8") as f:
    d = json.load(f)

print(f"Total days audited: {len(d['days'])}")
print(f"Total trades: {d['total_trades']}, Wins: {d['total_wins']}, Losses: {d['total_losses']}, Net PnL: Rs {d['total_pnl_rs']:,.2f}\n")

overall_reasons = {}

for day in d["days"]:
    ex = day.get("executed", [])
    if not ex:
        print(f"{day['day']}: No trades executed ({day.get('note', '')})")
        continue
    
    losses = [t for t in ex if t["pnl_rs"] < 0]
    reasons = {}
    for l in losses:
        r = l.get("reason") or l.get("why") or "unknown"
        # Simplify reason string
        r_short = r.split("(")[0].strip()
        reasons[r_short] = reasons.get(r_short, 0) + 1
        overall_reasons[r_short] = overall_reasons.get(r_short, 0) + 1
        
    print(f"{day['day']} [{day['book']}]: {day['trades']} trades | W/L: {day['wins']}/{day['losses']} | PnL: Rs {day['net_pnl_rs']:>10,.2f} | Loss Types: {dict(reasons)}")

print("\n--- OVERALL LOSS REASONS SUMMARY ---")
for r, cnt in sorted(overall_reasons.items(), key=lambda x: x[1], reverse=True):
    print(f"  {r:<35}: {cnt:>3} trades")
