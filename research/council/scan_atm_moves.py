"""
100-Agent Council: Scanner for >=25-30pt ATM CE/PE Expansion Episodes
on Non-Expiry Days across the 1-Month Taped Dataset.
"""
import os, sys, glob, datetime, json
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
import pandas as pd
from apex import fastlab as FL

all_days = FL.days()
non_expiry_days = []
for d in all_days:
    D = FL.load_day(d)
    if not D.dte0:
        non_expiry_days.append(d)

print(f"Total non-expiry days: {len(non_expiry_days)}")
print(non_expiry_days)

# We want to find all episodes where an ATM CE or PE moved >= 25 points.
# Let's define the scan:
# For each non-expiry day:
# We look at the ATM strike at each time t (or all active strikes within +-100 pts of ATM).
# For each contract, we find sustained upward swings where px rises from trough to peak by >= 25 pts.

episodes = []

for day in non_expiry_days:
    D = FL.load_day(day)
    K = D.K
    fwd = D.fwd
    fmid = D.fmid
    opt = D.opt # shape: (22501, len(K), 2, 2)
    # opt[..., 0, 0] = call bid, opt[..., 0, 1] = call ask
    # opt[..., 1, 0] = put bid, opt[..., 1, 1] = put ask
    # mid price:
    cmid = 0.5 * (opt[:, :, 0, 0] + opt[:, :, 0, 1])
    pmid = 0.5 * (opt[:, :, 1, 0] + opt[:, :, 1, 1])
    
    # Identify ATM strike index over time
    # K is shape (num_k,)
    # For each row t, find k index closest to fwd[t]
    valid_fwd = np.isfinite(fwd)
    
    # We can track swings on all strikes that were ATM or within 1 strike of ATM during the day
    for side_idx, side_name in [(0, "CE"), (1, "PE")]:
        mids = cmid if side_name == "CE" else pmid
        
        for k_idx, strike in enumerate(K):
            series = mids[:, k_idx]
            # Clean series
            if np.all(np.isnan(series)):
                continue
                
            # Filter rows where this strike was near ATM (abs(strike - fwd) <= 150)
            near_atm = np.abs(strike - fwd) <= 150
            if not np.any(near_atm):
                continue
                
            # Find swings >= 25 points within a window of up to 45 minutes (2700s)
            # A swing from t_start to t_peak where:
            # series[t_peak] - series[t_start] >= 25.0
            # and series[t_start] was a local minimum within the preceding 5-15 mins.
            
            # Simple, robust swing detector:
            # rolling minimum in past 15 min (900s)
            # rolling maximum in future 30 min (1800s)
            # Let's scan using a fast 5-second stride to avoid noise
            step = 5
            s_sampled = series[::step]
            t_sampled = np.arange(0, len(series), step)
            fwd_sampled = fwd[::step]
            
            # Forward-fill NaNs
            ok_mask = np.isfinite(s_sampled)
            if np.sum(ok_mask) < 100:
                continue
                
            # For each point, find max gain in next 45 min (540 sampled steps)
            max_horizon = 540 # 45 min
            n_pts = len(s_sampled)
            
            i = 0
            while i < n_pts - 12: # at least 1 min left
                if not ok_mask[i]:
                    i += 1
                    continue
                
                # Check if strike was near ATM at start
                if abs(strike - fwd_sampled[i]) > 125: # within ~2 strikes of ATM
                    i += 1
                    continue
                    
                p0 = s_sampled[i]
                if p0 < 25.0 or p0 > 450.0: # filter deep OTM junk or huge deep ITM
                    i += 1
                    continue
                    
                # Look forward up to max_horizon
                end_idx = min(n_pts, i + max_horizon)
                window = s_sampled[i:end_idx]
                
                # Find maximum in window
                valid_win = np.where(np.isfinite(window))[0]
                if len(valid_win) == 0:
                    i += 1
                    continue
                    
                max_rel_idx = valid_win[np.argmax(window[valid_win])]
                peak_p = window[max_rel_idx]
                gain = peak_p - p0
                
                if gain >= 25.0:
                    peak_idx = i + max_rel_idx
                    t_start_s = t_sampled[i]
                    t_peak_s = t_sampled[peak_idx]
                    dur_s = t_peak_s - t_start_s
                    
                    if dur_s >= 60: # at least 1 minute duration
                        # Check if this move doesn't heavily overlap an already found episode for this strike
                        episodes.append({
                            "day": day,
                            "side": side_name,
                            "strike": strike,
                            "t_start_s": t_start_s,
                            "t_peak_s": t_peak_s,
                            "time_start": FL.hm(t_start_s),
                            "time_peak": FL.hm(t_peak_s),
                            "duration_min": round(dur_s / 60.0, 1),
                            "p_start": round(float(p0), 2),
                            "p_peak": round(float(peak_p), 2),
                            "pts_gain": round(float(gain), 2),
                            "ret_pct": round(float(gain / p0 * 100.0), 1),
                            "fwd_start": round(float(fwd_sampled[i]), 1) if np.isfinite(fwd_sampled[i]) else None,
                            "fwd_peak": round(float(fwd_sampled[peak_idx]), 1) if np.isfinite(fwd_sampled[peak_idx]) else None,
                            "fwd_move": round(float(fwd_sampled[peak_idx] - fwd_sampled[i]), 1) if (np.isfinite(fwd_sampled[i]) and np.isfinite(fwd_sampled[peak_idx])) else None,
                            "dist_from_atm": round(float(strike - fwd_sampled[i]), 1) if np.isfinite(fwd_sampled[i]) else None,
                        })
                        # Skip forward past this move to avoid duplicate micro-slices
                        i = peak_idx
                        continue
                        
                i += 6 # advance 30 seconds

df_episodes = pd.DataFrame(episodes)
print(f"\nTotal raw expansion candidates found: {len(df_episodes)}")
if len(df_episodes) > 0:
    print(df_episodes.head(20))
    # Deduplicate overlapping moves across adjacent strikes into unified market episodes
    df_episodes.to_csv("research/council/all_atm_expansion_candidates.csv", index=False)
