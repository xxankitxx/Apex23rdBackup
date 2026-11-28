"""
Grid search across breakout window (1m, 2m, 3m, 5m), coil range (40, 50, 60),
and exit parameters on 18 non-expiry days to find the optimal high-conviction configuration.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
import pandas as pd
from apex import fastlab as FL
from collections import deque

all_days = FL.days()
non_expiry_days = [d for d in all_days if not FL.load_day(d).dte0]

print(f"Loaded {len(non_expiry_days)} non-expiry days.")

# Load days into memory for fast grid testing
day_cache = {}
for d in non_expiry_days:
    D = FL.load_day(d)
    L = FL.live_day(D)
    day_cache[d] = (D, L)

print("Preloaded all 18 days into memory.")

class CustomExpandStrategy:
    def __init__(self, w_coil=900, w_turn=120, max_rng15=55.0, bn_min=0.0004, be=0.10, gb=0.20, keep=0.50, trail=25.0):
        self.w_coil = w_coil
        self.w_turn = w_turn
        self.max_rng15 = max_rng15
        self.bn_min = bn_min
        self.be = be
        self.gb = gb
        self.keep = keep
        self.trail = trail
        self.dt = 0.52
        self.sl = 0.15
        self.cool = 60
        self.rearm = 600
        
    def run_day(self, D, L):
        q_coil = deque() # monotonic min/max
        q_turn = deque()
        fs_arr = np.full(len(D.T), np.nan)
        fnow = np.nan
        fprev = np.nan
        fage = 10**6
        last_sig = {"CE": -10**9, "PE": -10**9}
        last_exit = -10**9
        best = None
        pos = None
        trades = []
        
        N = len(D.T)
        for i in range(N - 2):
            f = L.fut[i] # forward / future
            if np.isfinite(f):
                fage = fage + 1 if f == fprev else 0
                fprev = f
                fnow = f if np.isnan(fnow) else fnow + (f - fnow) / 5.0
            else:
                fage += 1
                
            if np.isnan(fnow):
                continue
            fs_arr[i] = fnow
            
            # Update windows
            # Coil window (15m = 900s)
            lim_coil = i - self.w_coil
            # We track min/max of fs_arr[max(0, i-w_coil):i]
            # Simple slice is fast enough in numpy or deque
            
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
                    if b <= e * (1.0 - self.sl):
                        why = "SL"
                    elif g >= self.gb and b <= e * (1.0 + self.keep * g):
                        why = "GIVEBACK"
                    elif g >= self.be and b <= e * 1.02:
                        why = "BE"
                if why is None and give >= self.trail:
                    why = "FWD_TRAIL"
                if why is None and i - pos["i_in"] >= 5400:
                    why = "TIME"
                if why is None and i >= N - 3:
                    why = "TIME (flat)"
                    
                if why is not None:
                    bid_px = float(L.bid[i, pos["j"]]) if np.isfinite(L.bid[i, pos["j"]]) else e
                    ret = 100.0 * (bid_px / e - 1.0)
                    trades.append({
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
                    
            # Check entry signal if flat
            if pos is None:
                if i < 300 or i > 21000: # 09:20 to 15:05
                    continue
                if i - last_exit < self.cool or fage >= 5:
                    continue
                
                # Check 15m coil
                i_coil_start = max(0, i - self.w_coil)
                coil_win = fs_arr[i_coil_start:i]
                v_coil = coil_win[np.isfinite(coil_win)]
                if len(v_coil) < 60:
                    continue
                rng15 = np.ptp(v_coil)
                if rng15 > self.max_rng15:
                    continue # Not coiled
                    
                # Check turn window (e.g. 120s = 2 min)
                i_turn_start = max(0, i - self.w_turn)
                turn_win = fs_arr[i_turn_start:i]
                v_turn = turn_win[np.isfinite(turn_win)]
                if len(v_turn) < 10:
                    continue
                turn_max = np.max(v_turn)
                turn_min = np.min(v_turn)
                
                # BankNifty canary
                bn_now = L.bnf[i]
                bn_prev = L.bnf[max(0, i - 120)]
                bn_ret = (bn_now / bn_prev - 1.0) if (bn_now > 0 and bn_prev > 0) else 0.0
                
                # Check CE trigger
                sig_side = None
                if fnow > turn_max + 0.5 and bn_ret >= self.bn_min:
                    if i - last_sig["CE"] >= self.rearm:
                        sig_side = "CE"
                elif fnow < turn_min - 0.5 and bn_ret <= -self.bn_min:
                    if i - last_sig["PE"] >= self.rearm:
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
                        if not (np.isfinite(ask) and ask > 0) or L.age[i, j] > 5:
                            continue
                        dl = abs(float(L.delta[i, j]))
                        if not np.isfinite(dl) or dl < 0.45:
                            continue
                        diff = abs(dl - self.dt)
                        if diff < best_diff:
                            best_diff = diff
                            best_k = int(cand_k)
                            
                    if best_k is not None:
                        j_sel = L.col.get((best_k, sig_side))
                        ask_px = float(L.ask[i, j_sel])
                        bid_px = float(L.bid[i, j_sel]) if np.isfinite(L.bid[i, j_sel]) else ask_px
                        pos = {
                            "rr": sig_side, "strike": float(best_k), "j": j_sel,
                            "i_in": i, "entry": ask_px,
                            "peak_bid": bid_px,
                        }
                        best = fnow
        return trades

# Evaluate grid
grid = [
    # (w_turn, max_rng15, bn_min, trail, be, gb, keep)
    (60, 45.0, 0.0004, 25.0, 0.10, 0.20, 0.50),
    (90, 45.0, 0.0004, 25.0, 0.10, 0.20, 0.50),
    (120, 45.0, 0.0004, 25.0, 0.10, 0.20, 0.50),
    (120, 40.0, 0.0006, 25.0, 0.10, 0.20, 0.50),
    (120, 48.0, 0.0006, 25.0, 0.12, 0.22, 0.55),
    (150, 45.0, 0.0006, 25.0, 0.10, 0.20, 0.50),
    (180, 45.0, 0.0006, 25.0, 0.10, 0.20, 0.50),
]

results = []
for w_turn, max_rng15, bn_min, trail, be, gb, keep in grid:
    strat = CustomExpandStrategy(w_coil=900, w_turn=w_turn, max_rng15=max_rng15, bn_min=bn_min, be=be, gb=gb, keep=keep, trail=trail)
    all_tr = []
    for d in non_expiry_days:
        D, L = day_cache[d]
        tr = strat.run_day(D, L)
        all_tr.extend(tr)
    
    if all_tr:
        df = pd.DataFrame(all_tr)
        n = len(df)
        wins = (df["pts"] > 0).sum()
        wr = wins / n * 100.0
        tot_pts = df["pts"].sum()
        avg_pts = df["pts"].mean()
        gross_w = df[df["pts"] > 0]["pts"].sum()
        gross_l = abs(df[df["pts"] <= 0]["pts"].sum())
        pf = gross_w / gross_l if gross_l > 0 else np.nan
        results.append({
            "w_turn": w_turn, "max_rng15": max_rng15, "bn_min": bn_min,
            "trades": n, "win_rate": wr, "tot_pts": tot_pts, "avg_pts": avg_pts, "pf": pf
        })
        print(f"Turn={w_turn}s | Rng15<={max_rng15} | BN>={bn_min*100:.2f}% -> Trades: {n:2d} | Win: {wr:5.1f}% | PnL: {tot_pts:+7.2f} pts | Avg: {avg_pts:+5.2f} pts | PF: {pf:.2f}")

print("Grid search complete.")
