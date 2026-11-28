import json
from pathlib import Path

with open("research/audits/all_26_days_audit.json", encoding="utf-8") as f:
    audit = json.load(f)

print("LOSING DAYS DEEP DIVE:")
for day in audit["days"]:
    pnl = day["net_pnl_rs"]
    if pnl < 0:
        trades = day.get("executed", [])
        ce_trades = [t for t in trades if t.get("rr") == "CE"]
        pe_trades = [t for t in trades if t.get("rr") == "PE"]
        ce_pnl = sum(float(t.get("pnl_rs", 0)) for t in ce_trades)
        pe_pnl = sum(float(t.get("pnl_rs", 0)) for t in pe_trades)
        print(f"{day['day']} | Book: {day['book']:<16} | PnL: Rs {pnl:>10,.2f} | Tr: {day['trades']:<2} (W:{day['wins']} L:{day['losses']}) | CE: Rs {ce_pnl:>9,.0f} | PE: Rs {pe_pnl:>9,.0f}")
