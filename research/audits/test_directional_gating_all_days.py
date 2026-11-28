import json
from pathlib import Path

# Load all 10 Conductor recorded sessions
paper_dir = Path("data/paper")
conductor_files = sorted([f for f in paper_dir.glob("2026-*.json")])

print(f"Auditing directional trend gating across all sessions on disk...")

sessions = []
for p in conductor_files:
    data = json.loads(p.read_text(encoding="utf-8"))
    c = data.get("conductor", {})
    trades = c.get("trades", [])
    if not trades:
        continue
    day = p.stem
    sessions.append((day, trades))

print(f"Total active conductor sessions found: {len(sessions)}\n")

for day, trades in sessions:
    ce_trades = [t for t in trades if t.get("rr") == "CE" or "|CE" in str(t.get("key"))]
    pe_trades = [t for t in trades if t.get("rr") == "PE" or "|PE" in str(t.get("key"))]
    ce_pnl = sum(t.get("pnl_rs", 0) for t in ce_trades)
    pe_pnl = sum(t.get("pnl_rs", 0) for t in pe_trades)
    tot_pnl = sum(t.get("pnl_rs", 0) for t in trades)
    print(f"Session {day}: Total Trades: {len(trades):>2} | PnL: Rs {tot_pnl:>10,.2f} | CE: {len(ce_trades):>2} (Rs {ce_pnl:>10,.2f}) | PE: {len(pe_trades):>2} (Rs {pe_pnl:>10,.2f})")
