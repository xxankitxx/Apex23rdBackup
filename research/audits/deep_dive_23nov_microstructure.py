import json
from pathlib import Path

p = Path("data/paper/2026-11-23.json")
data = json.loads(p.read_text(encoding="utf-8"))
trades = data["conductor"]["trades"]

ce_trades = [t for t in trades if t.get("rr") == "CE" or "|CE" in str(t.get("key"))]
pe_trades = [t for t in trades if t.get("rr") == "PE" or "|PE" in str(t.get("key"))]

print(f"Total trades: {len(trades)}")
print(f"CE trades count: {len(ce_trades)}, Net PnL: Rs {sum(t.get('pnl_rs', 0) for t in ce_trades):,.2f}")
print(f"PE trades count: {len(pe_trades)}, Net PnL: Rs {sum(t.get('pnl_rs', 0) for t in pe_trades):,.2f}")

print("\n--- ALL 30 TRADES CHRONOLOGICAL ---")
for i, t in enumerate(trades, 1):
    side = "CE" if (t.get("rr") == "CE" or "|CE" in str(t.get("key"))) else "PE"
    entry = float(t.get("entry", 0))
    exit_ = float(t.get("exit", 0))
    pts = round(exit_ - entry, 2)
    pnl = float(t.get("pnl_rs", 0))
    src = t.get("src", "unknown")
    t_in = t.get("time_in", "")
    t_out = t.get("time_out", "")
    reason = t.get("reason", "")
    strike = t.get("strike", "")
    print(f"{i:02d}. [{t_in} - {t_out}] {src:<10} {side} {strike:<5} | In: {entry:>6.2f} Out: {exit_:>6.2f} | Pts: {pts:>6.2f} | PnL: Rs {pnl:>10,.2f} | Reason: {reason}")
