"""
Test adding Heavyweight Synchrony, 10% Max Risk, and 15-min Time Stop
on top of the Turn=90s, Rng15<=45.0 model.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path: sys.path.insert(0, _ROOT)

import numpy as np
import pandas as pd
from apex import fastlab as FL

all_days = FL.days()
non_expiry_days = [d for d in all_days if not FL.load_day(d).dte0]

# Preload days
day_cache = {}
for d in non_expiry_days:
    D = FL.load_day(d)
    L = FL.live_day(D)
    day_cache[d] = (D, L)

def run_test(max_risk=0.10, max_hold=1200, hw_align=0.55, hw_bps=5.0, trail=20.0, be=0.10, gb=0.20):
    all_trades = []
    
    for d in non_expiry_days:
        D, L = day_cache[d]
        N = len(D.T)
        fs_arr = np.full(N, np.nan)
        fnow = np.nan
        fprev = np.nan
        fage = 10**6
        last_sig = {"CE": -10**9, "PE": -10**9}
        last_exit = -10**9
        best = None
        pos = None
        
        for i in range(N - 2):
            f = L.fut[i]
            if np.isfinite(f):
                fage = fage + 1 if f == fprev else 0
                fprev = f
                fnow = f if np.isnan(fnow) else fnow + (f - fnow) / 5.0
            else:
                fage += 1
            if np.isnan(fnow): continue
            fs_arr[i] = fnow
            
            # Position management
            if pos is not None:
                b = L.bid[i, pos["j"]]
                if np.isfinite(b):
                    pos["peak_bid"] = max(pos["peak_bid"], float(b))
                    
                ce = pos["rr"] == "CE"
                if best is None: best = fnow
                best = max(best, fnow) if ce else min(best, fnow)
                give = (best - fnow) if ce else (fnow - best)
                e = pos["entry"]
                why = None
                
                if np.isfinite(b):
                    g = pos["peak_bid"] / e - 1.0
                    if b <= e * (1.0 - max_risk):
                        why = "SL"
                    elif g >= gb and b <= e * (1.0 + 0.50 * g):
                        why = "GIVEBACK"
                    elif g >= be and b <= e * 1.02:
                        why = "BE"
                if why is None and give >= trail:
                    why = "FWD_TRAIL"
                if why is None and (i - pos["i_in"]) >= max_hold:
                    why = "TIME_STALL"
                if why is None and i >= N - 3:
                    why = "TIME (flat)"
                    
                if why is not None:
                    bid_px = float(L.bid[i, pos["j"]]) if np.isfinite(L.bid[i, pos["j"]]) else e
                    ret = 100.0 * (bid_px / e - 1.0)
                    all_trades.append({
                        "day": D.day, "i_in": pos["i_in"], "i_out": i,
                        "side": pos["rr"], "K": pos["strike"],
                        "e": e, "x": bid_px, "pts": bid_px - e,
                        "ret": ret, "why": why,
                        "peak": 100.0 * (pos["peak_bid"] / e - 1.0)
                    })
                    last_exit = i
                    best = None
                    pos = None
                    continue
                    
            # Entry logic
            if pos is None:
                if i < 300 or i > 21000: continue
                if i - last_exit < 60 or fage >= 5: continue
                
                # Coil check (15m = 900s)
                c_win = fs_arr[max(0, i - 900):i]
                v_coil = c_win[np.isfinite(c_win)]
                if len(v_coil) < 60 or np.ptp(v_coil) > 45.0: continue
                
                # Turn check (90s)
                t_win = fs_arr[max(0, i - 90):i]
                v_turn = t_win[np.isfinite(t_win)]
                if len(v_turn) < 10: continue
                t_max = np.max(v_turn)
                t_min = np.min(v_turn)
                
                # BankNifty canary
                bn_now = L.bnf[i]
                bn_prev = L.bnf[max(0, i - 120)]
                bn_ret = (bn_now / bn_prev - 1.0) if (bn_now > 0 and bn_prev > 0) else 0.0
                
                # Heavyweight synchrony
                hw_ok = {"CE": True, "PE": True}
                if i >= 300 and hasattr(L, "hwl") and L.hwl is not None:
                    d_log = L.hwl[i] - L.hwl[max(0, i - 300)]
                    val = np.isfinite(d_log)
                    if np.any(val):
                        d_v = d_log[val]
                        w_norm = L.hww[val] / np.sum(L.hww[val])
                        ret_bps = float(np.sum(d_v * w_norm)) * 10000.0
                        align_ce = np.mean(d_v > 0)
                        align_pe = np.mean(d_v < 0)
                        hw_ok["CE"] = (align_ce >= hw_align) and (ret_bps >= hw_bps)
                        hw_ok["PE"] = (align_pe >= hw_align) and (-ret_bps >= hw_bps)
                
                sig_side = None
                if fnow > t_max + 0.5 and bn_ret >= 0.0004 and hw_ok["CE"]:
                    if i - last_sig["CE"] >= 600:
                        sig_side = "CE"
                elif fnow < t_min - 0.5 and bn_ret <= -0.0004 and hw_ok["PE"]:
                    if i - last_sig["PE"] >= 600:
                        sig_side = "PE"
                        
                if sig_side is not None:
                    last_sig[sig_side] = i
                    # Pick strike
                    k0 = L.fwd[i]
                    if not np.isfinite(k0): continue
                    atm_k = round(k0 / 50.0) * 50
                    best_k = None
                    best_diff = 9.0
                    for off in (-2, -1, 0, 1, 2):
                        cand_k = atm_k + 50 * off
                        j = L.col.get((int(cand_k), sig_side))
                        if j is None: continue
                        ask = L.ask[i, j]
                        if not (np.isfinite(ask) and ask > 0) or L.age[i, j] > 5: continue
                        dl = abs(float(L.delta[i, j]))
                        if not np.isfinite(dl) or dl < 0.45: continue
                        diff = abs(dl - 0.52)
                        if diff < best_diff:
                            best_diff = diff
                            best_k = int(cand_k)
                    if best_k is not None:
                        j_sel = L.col.get((best_k, sig_side))
                        ask_px = float(L.ask[i, j_sel])
                        bid_px = float(L.bid[i, j_sel]) if np.isfinite(L.bid[i, j_sel]) else ask_px
                        pos = {
                            "rr": sig_side, "strike": float(best_k), "j": j_sel,
                            "i_in": i, "entry": ask_px, "peak_bid": bid_px,
                        }
                        best = fnow
    return pd.DataFrame(all_trades)

# Test combinations of max_risk and max_hold
for mr in [0.08, 0.10, 0.12]:
    for mh in [900, 1200, 1800]: # 15m, 20m, 30m
        for hw_bps in [3.0, 5.0, 8.0]:
            df = run_test(max_risk=mr, max_hold=mh, hw_align=0.52, hw_bps=hw_bps, trail=20.0, be=0.08, gb=0.18)
            if len(df) > 0:
                n = len(df)
                wins = (df['pts'] > 0).sum()
                wr = wins / n * 100.0
                tot_pts = df['pts'].sum()
                gross_w = df[df['pts'] > 0]['pts'].sum()
                gross_l = abs(df[df['pts'] <= 0]['pts'].sum())
                pf = gross_w / gross_l if gross_l > 0 else np.nan
                if tot_pts > 50.0:
                    print(f"Risk={mr*100:.0f}% | Hold={mh//60}m | HWBps>={hw_bps} -> Trades: {n:2d} | Win: {wr:5.1f}% | PnL: {tot_pts:+7.2f} pts | PF: {pf:.2f} | Avg: {tot_pts/n:+5.2f} pts")
