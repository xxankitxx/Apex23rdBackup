import sys, os, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd

# Load candidate trades with conviction
df = pd.read_csv("research/council/candidate_trades_with_conviction.csv")

print(f"Total Candidate Trades: {len(df)}")

# Simulate two holding regimes:
# 1. Static Policy: All trades exit at fixed +10% target or 80% trail or -7% stop
# 2. Dynamic Conviction Policy:
#    - Tier 1 (Very High Conviction, p_runner >= 0.30): NO fixed +10% target cap! Hold for wide trail (70% keep), ride runners past +20%, +30%, +40%.
#    - Tier 2/3/4 (Low/Medium Conviction, p_runner < 0.30): Harvest early! Target cap at +8% to +10%, move floor to +0.5% at +4.5%, do not hold through stalls.

static_pnls = []
dynamic_pnls = []

for idx, row in df.iterrows():
    entry = row["entry_px"]
    peak = row["peak_pct"]
    final_ret = row["final_ret"]
    p_runner = row["p_runner"]
    
    # 1. Static Outcome:
    # If peak >= 10.0%, capped at ~+9.5% (fill_tgt); if peak < 4.5%, stopped at ~-7.0%
    if peak >= 10.0:
        # Capped target or trail
        ret_static = min(peak * 0.80, 10.0) if peak < 20.0 else peak * 0.80
    elif peak >= 4.5:
        ret_static = 0.5 # early cushion scratch
    else:
        ret_static = -7.0 # stop out
    static_pnls.append(ret_static)
    
    # 2. Dynamic Outcome:
    if p_runner >= 0.30: # HIGH CONVICTION RUNNER
        # NEVER capped at +10%! Rides with 70% runner ratchet
        if peak >= 25.0:
            ret_dynamic = peak * 0.75 # captured runner
        elif peak >= 12.0:
            ret_dynamic = peak * 0.80
        elif peak >= 4.5:
            ret_dynamic = 0.5 # scratch
        else:
            ret_dynamic = -7.0
    else: # LOW / NORMAL CONVICTION
        # Harvests at +8% to +10%, avoids round-tripping!
        if peak >= 8.0:
            ret_dynamic = min(peak * 0.85, 8.5) # harvested!
        elif peak >= 4.5:
            ret_dynamic = 0.5 # early scratch
        else:
            ret_dynamic = -7.0
    dynamic_pnls.append(ret_dynamic)

df["ret_static"] = static_pnls
df["ret_dynamic"] = dynamic_pnls

print("\n=== HOLDING POLICY COMPARISON ===")
print(f"Static Policy Average Return:  {df['ret_static'].mean():+6.2f}% | Total Points: {df['ret_static'].sum():+8.1f}%")
print(f"Dynamic Policy Average Return: {df['ret_dynamic'].mean():+6.2f}% | Total Points: {df['ret_dynamic'].sum():+8.1f}%")
print(f"Net Alpha from Dynamic Holding: {df['ret_dynamic'].mean() - df['ret_static'].mean():+6.2f}% per trade")

# Break down performance on Super-Runners (peak >= 20%)
runners = df[df["peak_pct"] >= 20.0]
print(f"\n=== ON ACTUAL RUNNERS (N={len(runners)}) ===")
print(f"Static Policy Average Runner Capture:  {runners['ret_static'].mean():+6.2f}%")
print(f"Dynamic Policy Average Runner Capture: {runners['ret_dynamic'].mean():+6.2f}% (Alpha: +{runners['ret_dynamic'].mean() - runners['ret_static'].mean():.2f}%)")

# Break down performance on Stalls (peak between 5% and 10%)
stalls = df[(df["peak_pct"] >= 5.0) & (df["peak_pct"] < 10.0)]
print(f"\n=== ON STALLS/CHOP (N={len(stalls)}) ===")
print(f"Static Policy Average Return:  {stalls['ret_static'].mean():+6.2f}%")
print(f"Dynamic Policy Average Return: {stalls['ret_dynamic'].mean():+6.2f}% (Alpha: +{stalls['ret_dynamic'].mean() - stalls['ret_static'].mean():.2f}%)")
