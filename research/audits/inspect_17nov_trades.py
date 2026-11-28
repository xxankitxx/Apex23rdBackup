import json

with open("data/paper/2026-11-17.json", encoding="utf-8") as f:
    d = json.load(f)

trades = d["conductor"]["trades"]
print(f"Total trades on 2026-11-17: {len(trades)}")
print(f"{'#':<3} | {'Time In':<8} | {'Time Out':<8} | {'Src':<10} | {'Side':<4} | {'Strike':<6} | {'Entry':<6} | {'Exit':<6} | {'Pts':<6} | {'PnL (Rs)':<11} | {'Reason'}")
print("-" * 105)

for i, t in enumerate(trades, 1):
    tin = t.get("time_in")
    tout = t.get("time_out")
    src = t.get("src")
    side = t.get("rr")
    k = t.get("strike")
    entry = float(t.get("entry", 0))
    exit_ = float(t.get("exit", 0))
    pts = round(exit_ - entry, 2)
    pnl = float(t.get("pnl_rs", 0))
    reason = str(t.get("reason", ""))[:35]
    print(f"{i:02d}  | {tin:<8} | {tout:<8} | {src:<10} | {side:<4} | {k:<6} | {entry:>6.2f} | {exit_:>6.2f} | {pts:>6.2f} | Rs {pnl:>8,.2f} | {reason}")
