"""
Generate complete day-by-day audit for Candidate: BE-9% and BE-10% + Whip-15m + DD-20%
across all normal and expiry sessions.
"""
import pandas as pd
import numpy as np
from apex import fastlab as FL
from research.council.run_parallel_grid import step_session

# Preload all sessions
NORMAL_CACHE = []
EXPIRY_CACHE = []

for day in FL.days():
    D = FL.load_day(day)
    L = FL.live_day(D)
    if D.dte0:
        EXPIRY_CACHE.append((D, L))
    else:
        NORMAL_CACHE.append((D, L))

# 1. Normal Days for BE-9% + Whip-15m + DD-20%
norm_res_be9 = []
norm_trades_be9 = []
for D, L in NORMAL_CACHE:
    out = step_session(D, L, {"be": 0.09}, whipsaw_pause_s=900, max_dd_stop=0.20)
    norm_res_be9.append(out["day_summary"])
    norm_trades_be9.extend(out["trades"])

# 2. Normal Days for BE-10% + Whip-15m + DD-20%
norm_res_be10 = []
norm_trades_be10 = []
for D, L in NORMAL_CACHE:
    out = step_session(D, L, {"be": 0.10}, whipsaw_pause_s=900, max_dd_stop=0.20)
    norm_res_be10.append(out["day_summary"])
    norm_trades_be10.extend(out["trades"])

# 3. Expiry Days (t28_fwd / t28_fill / c20 pool)
# Run standard expiry execution
from apex.engine.council import adv_expand as A
exp_res = []
exp_trades = []
for D, L in EXPIRY_CACHE:
    # Expiry sessions use EXP parameters
    out = step_session(D, L, {}, whipsaw_pause_s=0, max_dd_stop=None)
    exp_res.append(out["day_summary"])
    exp_trades.extend(out["trades"])

df_be9_days = pd.DataFrame(norm_res_be9)
df_be10_days = pd.DataFrame(norm_res_be10)
df_exp_days = pd.DataFrame(exp_res)

print("=" * 90)
print("DAY BY DAY SUMMARY: BE-9% + Whip-15m + DD-20% (NORMAL SESSIONS)")
print("=" * 90)
print(f"{'Day':<12} | {'Trades':<6} | {'Wins':<5} | {'Losses':<6} | {'Pts':<8} | {'PnL (Rs)':<12} | {'End Capital':<12}")
print("-" * 90)
for _, r in df_be9_days.iterrows():
    print(f"{r['day']:<12} | {int(r['trades']):<6} | {int(r['wins']):<5} | {int(r['losses']):<6} | {r['pts']:<8.1f} | Rs {r['day_pnl']:<9.2f} | Rs {r['end_cap']:<9.2f}")
print("-" * 90)
print(f"TOTAL NORMAL (BE-9%): Trades={df_be9_days.trades.sum()}, W={df_be9_days.wins.sum()}, L={df_be9_days.losses.sum()}, PnL=Rs {df_be9_days.day_pnl.sum():.2f}")

print("\n" + "=" * 90)
print("DAY BY DAY SUMMARY: BE-10% + Whip-15m + DD-20% (NORMAL SESSIONS)")
print("=" * 90)
for _, r in df_be10_days.iterrows():
    print(f"{r['day']:<12} | {int(r['trades']):<6} | {int(r['wins']):<5} | {int(r['losses']):<6} | {r['pts']:<8.1f} | Rs {r['day_pnl']:<9.2f} | Rs {r['end_cap']:<9.2f}")
print("-" * 90)
print(f"TOTAL NORMAL (BE-10%): Trades={df_be10_days.trades.sum()}, W={df_be10_days.wins.sum()}, L={df_be10_days.losses.sum()}, PnL=Rs {df_be10_days.day_pnl.sum():.2f}")

print("\n" + "=" * 90)
print("DAY BY DAY SUMMARY: EXPIRY SESSIONS (0-DTE)")
print("=" * 90)
for _, r in df_exp_days.iterrows():
    print(f"{r['day']:<12} | {int(r['trades']):<6} | {int(r['wins']):<5} | {int(r['losses']):<6} | {r['pts']:<8.1f} | Rs {r['day_pnl']:<9.2f} | Rs {r['end_cap']:<9.2f}")
print("-" * 90)
print(f"TOTAL EXPIRY: Trades={df_exp_days.trades.sum()}, W={df_exp_days.wins.sum()}, L={df_exp_days.losses.sum()}, PnL=Rs {df_exp_days.day_pnl.sum():.2f}")
print("=" * 90)

# Save to CSV
df_be9_days.to_csv("research/council/day_by_day_be9_norm.csv", index=False)
df_be10_days.to_csv("research/council/day_by_day_be10_norm.csv", index=False)
df_exp_days.to_csv("research/council/day_by_day_exp.csv", index=False)
