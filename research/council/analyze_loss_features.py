import sys, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()

quant_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

all_trades = []
for day in sorted(days_books):
    rec = quant_sim[day]
    for t in rec["trades"]:
        t["_day"] = day
        all_trades.append(t)

wins = [t for t in all_trades if t["pnl_rs"] > 0]
losses = [t for t in all_trades if t["pnl_rs"] < 0]

print(f"Total Trades: {len(all_trades)} | Wins: {len(wins)} | Losses: {len(losses)}")

# Check weather availability
has_wt_wins = sum(1 for t in wins if t.get("weather_trig"))
has_wt_losses = sum(1 for t in losses if t.get("weather_trig"))
print(f"Weather Trig present: Wins={has_wt_wins}/{len(wins)}, Losses={has_wt_losses}/{len(losses)}")

# Let's check other features present on all trades:
# 1. Delta
# 2. Time of day
# 3. Holding duration
# 4. Entry price
# 5. Strike distance / OTM-ITM
# 6. Preceding trade outcome
# 7. Consecutive losses so far today

# Let's inspect holding duration
avg_hold_win = sum(t.get("hold_s", 0) for t in wins) / len(wins) if wins else 0
avg_hold_loss = sum(t.get("hold_s", 0) for t in losses) / len(losses) if losses else 0
print(f"Avg Hold Duration: Wins={avg_hold_win:.1f}s ({avg_hold_win/60:.1f}m), Losses={avg_hold_loss:.1f}s ({avg_hold_loss/60:.1f}m)")

# Let's inspect entry hour
win_hours = [int(t.get("time_in", "00:00:00")[:2]) for t in wins]
loss_hours = [int(t.get("time_in", "00:00:00")[:2]) for t in losses]

from collections import Counter
print("\nWins by Entry Hour:", sorted(Counter(win_hours).items()))
print("Losses by Entry Hour:", sorted(Counter(loss_hours).items()))

# Let's check win rates by hour
for h in range(9, 16):
    w_h = sum(1 for x in win_hours if x == h)
    l_h = sum(1 for x in loss_hours if x == h)
    tot_h = w_h + l_h
    if tot_h > 0:
        print(f"  Hour {h:02d}:00: {w_h:2d}W / {l_h:2d}L | WinRate={w_h/tot_h*100:5.1f}% | Total={tot_h:2d}")
