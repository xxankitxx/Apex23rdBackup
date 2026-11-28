"""
Refinement part 2: combining best BE (8%, 9%, 10%) with DD-25% and Whipsaw 15m
"""
import pandas as pd
from apex import fastlab as FL
from research.council.run_parallel_grid import step_session

CACHE = []
for day in FL.days():
    D = FL.load_day(day)
    if D.dte0:
        continue
    L = FL.live_day(D)
    CACHE.append((D, L))

CANDIDATES = [
    ("Baseline", {}, 0, None),
    ("BE-8% + Whip-15m + DD-25%", {"be": 0.08}, 900, 0.25),
    ("BE-9% + Whip-15m + DD-25%", {"be": 0.09}, 900, 0.25),
    ("BE-10% + Whip-15m + DD-25%", {"be": 0.10}, 900, 0.25),
    ("BE-9% + Whip-15m + DD-20%", {"be": 0.09}, 900, 0.20),
    ("BE-10% + Whip-15m + DD-20%", {"be": 0.10}, 900, 0.20),
    ("H. Whip-15m + DD-25% (BE-12%)", {}, 900, 0.25),
    ("BE-10% + Whip-15m (no DD stop)", {"be": 0.10}, 900, None),
]

results = {name: {"trades": [], "days": []} for name, _, _, _ in CANDIDATES}
for D, L in CACHE:
    for name, params, pause, dd in CANDIDATES:
        out = step_session(D, L, params, whipsaw_pause_s=pause, max_dd_stop=dd)
        results[name]["trades"].extend(out["trades"])
        results[name]["days"].append(out["day_summary"])

print("=" * 125)
print(f"{'Candidate Name':<45} | {'Tr':<4} | {'W':<3} | {'L':<3} | {'Win%':<6} | {'Gross PnL (Rs)':<15} | {'Net (50bp)':<14} | {'Worst Day':<12} | {'G/R'}")
print("=" * 125)

for name, _, _, _ in CANDIDATES:
    df_trades = pd.DataFrame(results[name]["trades"])
    df_days = pd.DataFrame(results[name]["days"])
    t = len(df_trades)
    w = int((df_trades.pnl_pts > 0).sum()) if t > 0 else 0
    l = int((df_trades.pnl_pts < 0).sum()) if t > 0 else 0
    win_pct = round(w / t * 100, 1) if t > 0 else 0
    gross = float(df_days.day_pnl.sum())
    fric = float((df_trades["e"] * df_trades["qty"] * 0.0050).sum()) if t > 0 else 0
    net = gross - fric
    worst = float(df_days.day_pnl.min())
    g = int((df_days.day_pnl > 0).sum())
    r = int((df_days.day_pnl < 0).sum())
    print(f"{name:<45} | {t:<4} | {w:<3} | {l:<3} | {win_pct:<5}% | Rs {gross:<12.2f} | Rs {net:<11.2f} | Rs {worst:<9.2f} | {g}/{r}")
print("=" * 125)
