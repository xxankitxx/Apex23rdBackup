import sys, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()

quant_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

losing_trades = []
for day in sorted(days_books):
    rec = quant_sim[day]
    for t in rec["trades"]:
        if t["pnl_rs"] < 0:
            losing_trades.append((day, t))

print(f"Total Losing Trades in Quant Protected: {len(losing_trades)}")

# Group by exit reason
by_reason = {}
for day, t in losing_trades:
    r = t.get("reason", "unknown")
    # Simplify reason
    key = r.split("(")[0].strip()
    by_reason[key] = by_reason.get(key, 0) + 1

print("\nLosing Trades by Exit Reason:")
for k, v in sorted(by_reason.items(), key=lambda x: -x[1]):
    print(f"  {k:30s}: {v:2d} trades")

# Group by book/source
by_src = {}
for day, t in losing_trades:
    s = t.get("src", "unknown")
    by_src[s] = by_src.get(s, 0) + 1

print("\nLosing Trades by Book/Source:")
for k, v in sorted(by_src.items(), key=lambda x: -x[1]):
    print(f"  {k:30s}: {v:2d} trades")

# Print first 20 losing trades in detail
print("\nSample of Losing Trades Detail:")
for day, t in losing_trades[:20]:
    side = cond._side_of(t)
    src = t["src"]
    tin = t.get("time_in")
    pnl = t["pnl_rs"]
    ret = t.get("ret_pct", 0.0)
    why = t.get("why", "")
    reason = t.get("reason", "")
    print(f"  {day} | {src:8s} {side} {tin} | ret={ret:+6.2f}% pnl={pnl:+9.2f} | why: {why[:60]} | reason: {reason[:40]}")
