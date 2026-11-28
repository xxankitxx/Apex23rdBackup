import json

with open("data/paper/2026-11-23.json", encoding="utf-8") as f:
    d = json.load(f)

for acct in ["conductor", "conductor_rg", "conductor_alt", "conductor_v1"]:
    rec = d.get(acct, {})
    trades = rec.get("trades", [])
    pnl = sum(t.get("pnl_rs", 0) for t in trades)
    cap = rec.get("capital", 100000)
    print(f"{acct:<15}: trades={len(trades):<2} | PnL=Rs {pnl:>10,.2f} | End Cap=Rs {cap:>10,.2f}")
