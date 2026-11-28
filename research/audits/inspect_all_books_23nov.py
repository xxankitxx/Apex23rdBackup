import json

with open("data/paper/2026-11-23.json", encoding="utf-8") as f:
    d = json.load(f)

print(f"{'Book':<22} | {'Trades':<6} | {'CE PnL':<12} | {'PE PnL':<12} | {'Total PnL':<12} | {'Win Rate'}")
print("-" * 80)

for name, b in d.items():
    if not isinstance(b, dict):
        continue
    trades = b.get("trades", [])
    if not trades or len(trades) < 2:
        continue
    ce_trades = [t for t in trades if t.get("rr") == "CE"]
    pe_trades = [t for t in trades if t.get("rr") == "PE"]
    ce_pnl = sum(t.get("pnl_rs", 0) for t in ce_trades)
    pe_pnl = sum(t.get("pnl_rs", 0) for t in pe_trades)
    tot_pnl = sum(t.get("pnl_rs", 0) for t in trades)
    wins = sum(1 for t in trades if t.get("pnl_rs", 0) > 0)
    wr = wins / len(trades) * 100.0
    print(f"{name:<22} | {len(trades):<6} | Rs {ce_pnl:>9,.0f} | Rs {pe_pnl:>9,.0f} | Rs {tot_pnl:>9,.0f} | {wr:.1f}%")
