import json

with open("data/paper/2026-11-23.json", encoding="utf-8") as f:
    d = json.load(f)

trades = d["conductor"]["trades"]
pe_trades = [t for t in trades if t.get("rr") == "PE" or "|PE" in str(t.get("key"))]

print(f"{'#':<3} | {'Time In':<8} | {'Time Out':<8} | {'Src':<10} | {'Strike':<6} | {'Entry':<6} | {'Exit':<6} | {'Pts':<6} | {'PnL (Rs)':<10} | {'Hold (s)':<8} | {'Reason'}")
print("-" * 110)

for i, t in enumerate(pe_trades, 1):
    tin = t.get("time_in")
    tout = t.get("time_out")
    src = t.get("src")
    k = t.get("strike")
    entry = float(t.get("entry", 0))
    exit_ = float(t.get("exit", 0))
    pts = round(exit_ - entry, 2)
    pnl = float(t.get("pnl_rs", 0))
    # calculate hold seconds
    t_in_s = float(t.get("t_in", 0))
    t_out_s = float(t.get("t_out", 0))
    hold_s = int(t_out_s - t_in_s) if t_out_s > t_in_s else 0
    reason = str(t.get("reason", ""))[:35]
    print(f"{i:02d}  | {tin:<8} | {tout:<8} | {src:<10} | {k:<6} | {entry:>6.2f} | {exit_:>6.2f} | {pts:>6.2f} | Rs {pnl:>7,.2f} | {hold_s:>6}s | {reason}")
