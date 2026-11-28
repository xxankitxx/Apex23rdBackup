"""
Targeted refinement on the top 4 candidates
"""
import pandas as pd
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

CANDIDATES = [
    ("A. Baseline", {}, 0, None),
    ("B. Whipsaw-15m (Max Net Profit)", {}, 900, None),
    ("C. BE-8% + Whipsaw-15m (Max Win Rate 56%)", {"be": 0.08}, 900, None),
    ("D. BE-8% + Whipsaw-15m + DD-25%", {"be": 0.08}, 900, 0.25),
    ("E. BE-8% + Whipsaw-15m + DD-20%", {"be": 0.08}, 900, 0.20),
    ("F. BE-9% + Whipsaw-15m", {"be": 0.09}, 900, None),
    ("G. BE-10% + Whipsaw-15m", {"be": 0.10}, 900, None),
    ("H. Whipsaw-15m + DD-25%", {}, 900, 0.25),
    ("I. Whipsaw-15m + DD-20%", {}, 900, 0.20),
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
