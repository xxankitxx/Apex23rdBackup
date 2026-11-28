import json
from pathlib import Path
from datetime import datetime

with open("research/audits/all_26_days_audit.json", encoding="utf-8") as f:
    audit = json.load(f)

for day_info in audit["days"]:
    d_str = day_info["day"]
    dt = datetime.strptime(d_str, "%Y-%m-%d")
    dow = dt.strftime("%A")
    print(f"Date: {d_str} ({dow}) | Book: {day_info['book']} | Trades: {day_info['trades']} | W/L: {day_info['wins']}/{day_info['losses']} | PnL: Rs {day_info['net_pnl_rs']:+,.2f} ({day_info['pnl_pts']:+.2f} pts) | Cap: Rs {day_info['end_cap']:,.2f}")
