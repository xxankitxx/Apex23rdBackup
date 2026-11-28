import json
from pathlib import Path

# Check if option price data exists in 2026-11-23.json or ticks
p = Path("data/paper/2026-11-23.json")
data = json.loads(p.read_text(encoding="utf-8"))

# Check all trades in other books that traded 25650 PE after 11:53
all_books = data.keys()
print(f"Total books recorded in 2026-11-23.json: {len(all_books)}")

pe_25650_trades = []
for b, bdata in data.items():
    if isinstance(bdata, dict) and "trades" in bdata:
        for t in bdata["trades"]:
            if "25650|PE" in str(t.get("key", "")):
                pe_25650_trades.append((b, t))

print(f"Total 25650 PE trades across all books: {len(pe_25650_trades)}")
pe_25650_trades.sort(key=lambda x: float(x[1].get("t_in", 0)))

for b, t in pe_25650_trades:
    tin = t.get("time_in")
    tout = t.get("time_out")
    entry = t.get("entry")
    exit_ = t.get("exit")
    pnl = t.get("pnl_rs")
    why = str(t.get("why", ""))[:40]
    print(f"Book: {b:<15} | In: {tin} Out: {tout} | Entry: {entry} Exit: {exit_} | PnL: Rs {pnl} | {why}")
