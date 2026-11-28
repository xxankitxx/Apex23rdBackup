"""
100-Agent Council: Pre-Move Micro-Pattern & Predictive Feature Autopsy
Analyzes the 173 Unified >=25pt ATM move episodes on non-expiry days.
Extracts 1-min, 5-min, and 15-min pre-move leading indicators.
"""
import os, sys, glob, datetime, json
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
import pandas as pd
from apex import fastlab as FL

df_ep = pd.read_csv("research/council/unified_atm_expansion_episodes.csv")
print(f"Loaded {len(df_ep)} episodes.")

results = []

# Group by day to load each day's fastlab file once
for day, day_episodes in df_ep.groupby("day"):
    D = FL.load_day(day)
    K = D.K
    fwd = D.fwd
    fmid = D.fmid
    opt = D.opt
    hw = D.hw # (22501, 14)
    w_hw = D.w # (14,)
    sym_hw = D.sym
    sis = D.sis # (22501, 4): [BANKNIFTY_FUT, FINNIFTY, SPOT, VIX]
    fbq = D.fbq
    faq = D.faq
    fvol = D.fvol
    
    # Pre-compute forward changes and moving averages
    N_rows = len(fwd)
    
    for _, ep in day_episodes.iterrows():
        t0 = int(ep["t_start_s"])
        t_peak = int(ep["t_peak_s"])
        side = ep["side"]
        strike = int(ep["strike_atm"])
        k_idx = np.where(K == strike)[0]
        if len(k_idx) == 0:
            k_idx = np.argmin(np.abs(K - strike))
        else:
            k_idx = k_idx[0]
            
        # Time windows preceding t0
        # 1-min: max(0, t0 - 60) to t0
        # 5-min: max(0, t0 - 300) to t0
        # 15-min: max(0, t0 - 900) to t0
        t_1m = max(0, t0 - 60)
        t_5m = max(0, t0 - 300)
        t_15m = max(0, t0 - 900)
        
        # 1. Price Geometry & Range Compression (Pre-Move Coil)
        fwd_win15 = fwd[t_15m:t0]
        valid_win15 = fwd_win15[np.isfinite(fwd_win15)]
        rng15 = float(np.ptp(valid_win15)) if len(valid_win15) > 10 else np.nan
        
        fwd_win5 = fwd[t_5m:t0]
        valid_win5 = fwd_win5[np.isfinite(fwd_win5)]
        rng5 = float(np.ptp(valid_win5)) if len(valid_win5) > 5 else np.nan
        
        # 1-min and 5-min velocity prior to onset
        fwd_vel1m = float(fwd[t0] - fwd[t_1m]) if (np.isfinite(fwd[t0]) and np.isfinite(fwd[t_1m])) else np.nan
        fwd_vel5m = float(fwd[t0] - fwd[t_5m]) if (np.isfinite(fwd[t0]) and np.isfinite(fwd[t_5m])) else np.nan
        
        # 2. Order Flow & LOB Depth Skew preceding t0
        fbq_win = fbq[t_5m:t0]
        faq_win = faq[t_5m:t0]
        tot_q = fbq_win + faq_win
        valid_q = np.isfinite(tot_q) & (tot_q > 0)
        if np.any(valid_q):
            depth_skew5m = float(np.nanmean((fbq_win[valid_q] - faq_win[valid_q]) / tot_q[valid_q]))
        else:
            depth_skew5m = 0.0
            
        # 3. Heavyweight Banking & Multi-Stock Synchrony
        # Look at hw price changes over past 5 min
        if t0 > 300:
            hw_now = hw[t0]
            hw_5m_ago = hw[t_5m]
            valid_hw = np.isfinite(hw_now) & np.isfinite(hw_5m_ago) & (hw_5m_ago > 0)
            if np.any(valid_hw):
                hw_ret5m = (hw_now[valid_hw] / hw_5m_ago[valid_hw]) - 1.0
                weights_valid = w_hw[valid_hw]
                weights_norm = weights_valid / np.sum(weights_valid)
                # Weighted return
                weighted_hw_ret = float(np.sum(hw_ret5m * weights_norm)) * 10000.0 # basis points
                # Count aligned
                if side == "CE":
                    aligned_count = int(np.sum(hw_ret5m > 0))
                    misaligned_count = int(np.sum(hw_ret5m < 0))
                else:
                    aligned_count = int(np.sum(hw_ret5m < 0))
                    misaligned_count = int(np.sum(hw_ret5m > 0))
                tot_hw_valid = int(np.sum(valid_hw))
                aligned_ratio = aligned_count / max(1, tot_hw_valid)
            else:
                weighted_hw_ret = 0.0
                aligned_ratio = 0.5
                aligned_count = 0
                tot_hw_valid = 0
        else:
            weighted_hw_ret = 0.0
            aligned_ratio = 0.5
            aligned_count = 0
            tot_hw_valid = 0
            
        # 4. BankNifty vs Nifty Lead-Lag
        # sis[:, 0] is BankNifty futures, sis[:, 2] is Nifty spot
        bn_now = sis[t0, 0]
        bn_5m_ago = sis[t_5m, 0]
        if np.isfinite(bn_now) and np.isfinite(bn_5m_ago) and bn_5m_ago > 0:
            bn_ret5m = float((bn_now / bn_5m_ago - 1.0) * 100.0)
        else:
            bn_ret5m = np.nan
            
        spot_now = sis[t0, 2]
        spot_5m_ago = sis[t_5m, 2]
        if np.isfinite(spot_now) and np.isfinite(spot_5m_ago) and spot_5m_ago > 0:
            spot_ret5m = float((spot_now / spot_5m_ago - 1.0) * 100.0)
        else:
            spot_ret5m = np.nan
            
        # Basis: Futures - Spot
        if np.isfinite(fmid[t0]) and np.isfinite(spot_now):
            basis = float(fmid[t0] - spot_now)
        else:
            basis = np.nan
            
        # 5. Volatility (VIX) and Option Premium at onset
        vix_now = float(sis[t0, 3]) if np.isfinite(sis[t0, 3]) else np.nan
        vix_5m_ago = float(sis[t_5m, 3]) if np.isfinite(sis[t_5m, 3]) else np.nan
        vix_chg5m = (vix_now - vix_5m_ago) if (np.isfinite(vix_now) and np.isfinite(vix_5m_ago)) else 0.0
        
        # 6. Session Timing / Phase
        hour = t0 // 3600 + 9
        minute = (t0 % 3600) // 60 + 15
        time_slot = (
            "1. MORNING_OPEN (09:15-10:15)" if t0 < 3600 else
            "2. MID_MORNING (10:15-11:30)" if t0 < 8100 else
            "3. EUROPEAN_PRE_LUNCH (11:30-13:00)" if t0 < 13500 else
            "4. AFTERNOON_IGNITION (13:00-14:15)" if t0 < 18000 else
            "5. CLOSING_RAMP (14:15-15:30)"
        )
        
        results.append({
            **ep.to_dict(),
            "time_slot": time_slot,
            "rng15": rng15,
            "rng5": rng5,
            "fwd_vel1m": fwd_vel1m,
            "fwd_vel5m": fwd_vel5m,
            "depth_skew5m": depth_skew5m,
            "weighted_hw_ret_bps": weighted_hw_ret,
            "aligned_ratio": aligned_ratio,
            "aligned_count": aligned_count,
            "tot_hw_valid": tot_hw_valid,
            "bn_ret5m": bn_ret5m,
            "spot_ret5m": spot_ret5m,
            "basis": basis,
            "vix_now": vix_now,
            "vix_chg5m": vix_chg5m,
        })

df_features = pd.DataFrame(results)
df_features.to_csv("research/council/atm_expansion_features_autopsy.csv", index=False)
print("Autopsy feature dataset written to research/council/atm_expansion_features_autopsy.csv")
print(f"Shape: {df_features.shape}")
print("\nTime Slot Breakdown:")
print(df_features["time_slot"].value_counts().sort_index())
