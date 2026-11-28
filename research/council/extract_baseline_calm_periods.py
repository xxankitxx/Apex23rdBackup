"""
Extract baseline calm/non-expansion periods across the 18 non-expiry days
to serve as the control group for the 100-Agent Council autopsy.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
import pandas as pd
from apex import fastlab as FL

all_days = FL.days()
non_expiry_days = [d for d in all_days if not FL.load_day(d).dte0]
print(f"Scanning baseline periods across {len(non_expiry_days)} non-expiry days...")

baselines = []
np.random.seed(42)

for day in non_expiry_days:
    D = FL.load_day(day)
    fwd = D.fwd
    K = D.K
    opt = D.opt
    cmid = 0.5 * (opt[:, :, 0, 0] + opt[:, :, 0, 1])
    pmid = 0.5 * (opt[:, :, 1, 0] + opt[:, :, 1, 1])
    fbq = D.fbq
    faq = D.faq
    hw = D.hw
    w_hw = D.w
    sis = D.sis
    fmid = D.fmid
    
    # Sample candidate times between 10:00 (t=2700) and 14:30 (t=18900)
    t_candidates = np.random.randint(2700, 18900, size=60)
    
    count_day = 0
    for t0 in t_candidates:
        if count_day >= 25:
            break
        if not np.isfinite(fwd[t0]):
            continue
        
        # Find ATM strike
        k_idx = np.argmin(np.abs(K - fwd[t0]))
        atm_strike = K[k_idx]
        
        # Check CE and PE 30-min forward gain
        t_end = min(len(fwd) - 1, t0 + 1800)
        c_p0 = cmid[t0, k_idx]
        p_p0 = pmid[t0, k_idx]
        
        c_win = cmid[t0:t_end, k_idx]
        p_win = pmid[t0:t_end, k_idx]
        
        c_gain = np.nanmax(c_win) - c_p0 if np.any(np.isfinite(c_win)) else 0.0
        p_gain = np.nanmax(p_win) - p_p0 if np.any(np.isfinite(p_win)) else 0.0
        
        # If neither moved >= 15 pts, this is a calm/baseline window
        if c_gain < 15.0 and p_gain < 15.0:
            t_1m = t0 - 60
            t_5m = t0 - 300
            t_15m = t0 - 900
            
            # 1. rng15, rng5
            v15 = fwd[t_15m:t0][np.isfinite(fwd[t_15m:t0])]
            rng15 = float(np.ptp(v15)) if len(v15) > 10 else np.nan
            v5 = fwd[t_5m:t0][np.isfinite(fwd[t_5m:t0])]
            rng5 = float(np.ptp(v5)) if len(v5) > 5 else np.nan
            
            # 2. Depth skew
            fbq_win = fbq[t_5m:t0]
            faq_win = faq[t_5m:t0]
            tot_q = fbq_win + faq_win
            valid_q = np.isfinite(tot_q) & (tot_q > 0)
            depth_skew5m = float(np.nanmean((fbq_win[valid_q] - faq_win[valid_q]) / tot_q[valid_q])) if np.any(valid_q) else 0.0
            
            # 3. HW return & alignment
            hw_now = hw[t0]
            hw_5m_ago = hw[t_5m]
            valid_hw = np.isfinite(hw_now) & np.isfinite(hw_5m_ago) & (hw_5m_ago > 0)
            if np.any(valid_hw):
                hw_ret5m = (hw_now[valid_hw] / hw_5m_ago[valid_hw]) - 1.0
                weights_valid = w_hw[valid_hw]
                weights_norm = weights_valid / np.sum(weights_valid)
                weighted_hw_ret = float(np.sum(hw_ret5m * weights_norm)) * 10000.0
                aligned_ratio = float(max(np.mean(hw_ret5m > 0), np.mean(hw_ret5m < 0)))
            else:
                weighted_hw_ret = 0.0
                aligned_ratio = 0.5
                
            # 4. BankNifty return
            bn_now = sis[t0, 0]
            bn_5m_ago = sis[t_5m, 0]
            bn_ret5m = float((bn_now / bn_5m_ago - 1.0) * 100.0) if (np.isfinite(bn_now) and np.isfinite(bn_5m_ago) and bn_5m_ago > 0) else np.nan
            
            # 5. Basis
            basis = float(fmid[t0] - sis[t0, 2]) if (np.isfinite(fmid[t0]) and np.isfinite(sis[t0, 2])) else np.nan
            
            # 6. VIX
            vix_now = float(sis[t0, 3]) if np.isfinite(sis[t0, 3]) else np.nan
            vix_5m_ago = float(sis[t_5m, 3]) if np.isfinite(sis[t_5m, 3]) else np.nan
            vix_chg5m = (vix_now - vix_5m_ago) if (np.isfinite(vix_now) and np.isfinite(vix_5m_ago)) else 0.0
            
            baselines.append({
                'day': day,
                't0_s': t0,
                'rng15': rng15,
                'rng5': rng5,
                'depth_skew5m': depth_skew5m,
                'weighted_hw_ret_bps': abs(weighted_hw_ret),
                'aligned_ratio': aligned_ratio,
                'bn_ret5m_abs': abs(bn_ret5m) if np.isfinite(bn_ret5m) else 0.0,
                'basis': basis,
                'vix_now': vix_now,
                'vix_chg5m': vix_chg5m,
            })
            count_day += 1

df_base = pd.DataFrame(baselines)
df_base.to_csv("research/council/baseline_calm_periods.csv", index=False)
print(f"Sampled {len(df_base)} baseline calm periods successfully. Saved to research/council/baseline_calm_periods.csv")
