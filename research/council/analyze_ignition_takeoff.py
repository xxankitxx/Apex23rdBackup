"""
Analyze takeoff velocity (first 60s and 120s) across all 173 ATM expansion episodes.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
import pandas as pd
from apex import fastlab as FL

episodes = pd.read_csv("research/council/unified_atm_expansion_episodes.csv")

ignition_stats = []
for day, day_eps in episodes.groupby('day'):
    D = FL.load_day(day)
    fwd = D.fwd
    K = D.K
    opt = D.opt
    cmid = 0.5 * (opt[:, :, 0, 0] + opt[:, :, 0, 1])
    pmid = 0.5 * (opt[:, :, 1, 0] + opt[:, :, 1, 1])
    
    for _, ep in day_eps.iterrows():
        t0 = int(ep['t_start_s'])
        t1 = min(len(fwd) - 1, t0 + 60)
        t2 = min(len(fwd) - 1, t0 + 120)
        t5 = min(len(fwd) - 1, t0 + 300)
        side = ep['side']
        strike = int(ep['strike_atm'])
        k_idx = np.argmin(np.abs(K - strike))
        mids = cmid if side == 'CE' else pmid
        
        p0 = mids[t0, k_idx]
        p60 = mids[t1, k_idx]
        p120 = mids[t2, k_idx]
        p300 = mids[t5, k_idx]
        
        gain60 = p60 - p0 if (np.isfinite(p0) and np.isfinite(p60)) else np.nan
        gain120 = p120 - p0 if (np.isfinite(p0) and np.isfinite(p120)) else np.nan
        gain300 = p300 - p0 if (np.isfinite(p0) and np.isfinite(p300)) else np.nan
        
        fwd_move60 = (fwd[t1] - fwd[t0]) * (1 if side == 'CE' else -1)
        fwd_move120 = (fwd[t2] - fwd[t0]) * (1 if side == 'CE' else -1)
        fwd_move300 = (fwd[t5] - fwd[t0]) * (1 if side == 'CE' else -1)
        
        ignition_stats.append({
            'day': day,
            'side': side,
            'strike': strike,
            't0': t0,
            'p0': p0,
            'gain60': gain60,
            'gain120': gain120,
            'gain300': gain300,
            'fwd_move60': fwd_move60,
            'fwd_move120': fwd_move120,
            'fwd_move300': fwd_move300,
            'total_gain': ep['atm_pts_gain'],
            'duration_min': ep['duration_min'],
        })

df_ign = pd.DataFrame(ignition_stats)
df_ign.to_csv("research/council/ignition_dynamics.csv", index=False)

print("Ignition Dynamics across 173 episodes:")
print("\nGain in first 60 seconds (pts):")
print(df_ign['gain60'].describe())
print("\nGain in first 120 seconds (pts):")
print(df_ign['gain120'].describe())
print("\nGain in first 300 seconds (5 min) (pts):")
print(df_ign['gain300'].describe())
print("\nForward move in first 60 seconds (pts in direction):")
print(df_ign['fwd_move60'].describe())
print("\nFraction with positive gain within 60s:", f"{(df_ign['gain60'] > 0).mean()*100:.1f}%")
print("Fraction with positive gain within 120s:", f"{(df_ign['gain120'] > 0).mean()*100:.1f}%")
print("Fraction with positive gain within 300s:", f"{(df_ign['gain300'] > 0).mean()*100:.1f}%")
