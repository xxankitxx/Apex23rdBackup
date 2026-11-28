import json
from pathlib import Path

# Check if conductor_2026-11-23.jsonl exists
log_file = Path("data/paper/conductor_2026-11-23.jsonl")
if log_file.exists():
    print(f"Found {log_file}")
    with open(log_file, encoding="utf-8") as f:
        lines = [f.readline() for _ in range(50)]
    for line in lines[:20]:
        print(line.strip())
else:
    print(f"{log_file} does not exist.")

with open("data/paper/2026-11-23.json", encoding="utf-8") as f:
    d = json.load(f)

print("\n--- ALL TRADES FIRED BEFORE 10:08:00 IN ANY BOOK ---")
early_trades = []
for book_name, b in d.items():
    if not isinstance(b, dict):
        continue
    for t in b.get("trades", []):
        tin = t.get("time_in", "")
        if tin and tin < "10:08:00":
            early_trades.append((tin, book_name, t.get("rr"), t.get("strike"), t.get("entry"), t.get("exit"), t.get("pnl_rs"), t.get("reason"), t.get("why")))

early_trades.sort(key=lambda x: x[0])
print(f"Total early trades found: {len(early_trades)}")
for et in early_trades:
    print(f"[{et[0]}] {et[1]:<20} | {et[2]} {et[3]} | @ {et[4]:.2f} -> {et[5]:.2f} | PnL: Rs {et[6]:+,.2f} | Reason: {et[7]} | Why: {str(et[8])[:30]}")
