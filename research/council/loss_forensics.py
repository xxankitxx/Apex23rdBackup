"""
Loss forensics: deep dive into the 111 baseline losses vs Candidate H (Whip-15m + DD-25%)
"""
import pandas as pd
import numpy as np
from apex import fastlab as FL
from research.council.run_parallel_grid import step_session

# Preload days
CACHE = []
for day in FL.days():
    D = FL.load_day(day)
    if D.dte0:
        continue
    L = FL.live_day(D)
    CACHE.append((D, L))

# Run baseline
baseline_trades = []
for D, L in CACHE:
    out = step_session(D, L, {}, whipsaw_pause_s=0, max_dd_stop=None)
    baseline_trades.extend(out["trades"])

df = pd.DataFrame(baseline_trades)
losers = df[df.pnl_pts < 0].copy()
winners = df[df.pnl_pts > 0].copy()

print("=" * 60)
print(f"TOTAL BASELINE TRADES: {len(df)}")
print(f"WINNERS: {len(winners)}, LOSERS: {len(losers)}")
print(f"WINNER AVG HOLD: {((winners.i_out - winners.i_in)).mean():.1f}s, MEDIAN: {((winners.i_out - winners.i_in)).median():.1f}s")
print(f"LOSER AVG HOLD: {((losers.i_out - losers.i_in)).mean():.1f}s, MEDIAN: {((losers.i_out - losers.i_in)).median():.1f}s")
print(f"LOSER AVG PEAK GAIN: {losers.peak.mean():.2f}%, MEDIAN: {losers.peak.median():.2f}%")
print(f"LOSERS WITH PEAK >= +5%: {(losers.peak >= 5.0).sum()} ({(losers.peak >= 5.0).mean()*100:.1f}%)")
print(f"LOSERS WITH PEAK >= +8%: {(losers.peak >= 8.0).sum()} ({(losers.peak >= 8.0).mean()*100:.1f}%)")
print(f"LOSERS WITH PEAK >= +10%: {(losers.peak >= 10.0).sum()} ({(losers.peak >= 10.0).mean()*100:.1f}%)")
print("=" * 60)
print("EXIT REASON DISTRIBUTION ON LOSERS:")
print(losers.why.value_counts())
print("=" * 60)
print("DAY-BY-DAY LOSER CLUSTERING (DAYS WITH >= 5 LOSSES):")
day_counts = losers.groupby("day").size().sort_values(ascending=False)
print(day_counts[day_counts >= 5])
print("=" * 60)
