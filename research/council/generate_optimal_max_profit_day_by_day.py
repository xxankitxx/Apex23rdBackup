"""
Generate day-by-day performance for the #1 Balanced Optimum:
BE-9% + GB-20% + KP-55% + P-15m + DD-20%
and compare against BE-10% + GB-20% + KP-55% + P-15m + DD-20%
"""
import pandas as pd
from apex import fastlab as FL
from research.council.run_parallel_grid import step_session

CACHE_NORM = []
for day in FL.days():
    D = FL.load_day(day)
    if D.dte0:
        continue
    L = FL.live_day(D)
    CACHE_NORM.append((D, L))

# 1. BE-9% Optimum
res_be9 = []
for D, L in CACHE_NORM:
    out = step_session(D, L, {"be": 0.09, "gb": 0.20, "keep": 0.55}, whipsaw_pause_s=900, max_dd_stop=0.20)
    res_be9.append(out["day_summary"])

# 2. BE-10% Max Gross
res_be10 = []
for D, L in CACHE_NORM:
    out = step_session(D, L, {"be": 0.10, "gb": 0.20, "keep": 0.55}, whipsaw_pause_s=900, max_dd_stop=0.20)
    res_be10.append(out["day_summary"])

df9 = pd.DataFrame(res_be9)
df10 = pd.DataFrame(res_be10)

print("=" * 80)
print("BE-9% OPTIMUM (NORMAL SESSIONS DAY-BY-DAY):")
print("=" * 80)
for _, r in df9.iterrows():
    print(f"{r['day']:<12} | Tr={int(r['trades']):<3} | W={int(r['wins']):<2} | L={int(r['losses']):<2} | Pts={r['pts']:<7.1f} | PnL=Rs {r['day_pnl']:<10.2f} | End=Rs {r['end_cap']:<10.2f}")
print("-" * 80)
print(f"TOTAL: Trades={df9.trades.sum()}, W={df9.wins.sum()}, L={df9.losses.sum()}, PnL=Rs {df9.day_pnl.sum():.2f}")

print("\n" + "=" * 80)
print("BE-10% MAX GROSS (NORMAL SESSIONS DAY-BY-DAY):")
print("=" * 80)
for _, r in df10.iterrows():
    print(f"{r['day']:<12} | Tr={int(r['trades']):<3} | W={int(r['wins']):<2} | L={int(r['losses']):<2} | Pts={r['pts']:<7.1f} | PnL=Rs {r['day_pnl']:<10.2f} | End=Rs {r['end_cap']:<10.2f}")
print("-" * 80)
print(f"TOTAL: Trades={df10.trades.sum()}, W={df10.wins.sum()}, L={df10.losses.sum()}, PnL=Rs {df10.day_pnl.sum():.2f}")
print("=" * 80)
