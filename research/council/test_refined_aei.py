"""
Test refined AEI ignition parameters on 18 non-expiry days:
1. Breakout must clear the 15-minute coil box (b15[0] + 0.5 for CE, b15[1] - 0.5 for PE).
2. Tighten FWD_TRAIL from 35 pts to 25 pts (prevents large givebacks on failed tests).
3. Breakeven arm at +10% peak gain (arms earlier to protect capital).
4. AEI threshold tuned to 70.0.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
import pandas as pd
from apex import fastlab as FL

# We test with different candidate parameters
from apex.engine.council import adv_expand

# Let's test candidate parameter sets
configs = [
    {"name": "v1_baseline", "AEI_THRESH": 65.0, "trail": 35.0, "be": 0.12, "box_break": "5m"},
    {"name": "v2_box15m", "AEI_THRESH": 65.0, "trail": 25.0, "be": 0.10, "box_break": "15m"},
    {"name": "v3_box15m_aei70", "AEI_THRESH": 70.0, "trail": 25.0, "be": 0.10, "box_break": "15m"},
]

all_days = FL.days()
non_expiry_days = [d for d in all_days if not FL.load_day(d).dte0]

print(f"Testing refined models across {len(non_expiry_days)} sessions...")

# Test v2 and v3
def run_model(thresh=70.0, trail=25.0, be=0.10, box15_break=True):
    # Dynamically patch Strategy parameters
    adv_expand.P["AEI_THRESH"] = thresh
    adv_expand.NORM["trail"] = trail
    adv_expand.NORM["be"] = be
    
    # Redefine _compute_aei and _signal
    orig_compute = adv_expand.Strategy._compute_aei
    
    def patched_compute(self, i, D, side):
        q = self.q
        b15 = self.box15.ext(i)
        b5 = self.box5.ext(i)
        if b15 is None or b5 is None:
            return 0.0

        rng15 = b15[0] - b15[1]
        rng5 = b5[0] - b5[1]
        coil_rat = (rng5 / rng15) if rng15 > 0 else 1.0

        # 1. Coil Score (0 to 30)
        s_coil = 0.0
        if rng15 <= 35.0:
            s_coil += 20.0
        elif rng15 <= q["RNG15_MAX"]:
            s_coil += 12.0
        elif rng15 <= 60.0:
            s_coil += 5.0

        if coil_rat <= 0.50:
            s_coil += 10.0
        elif coil_rat <= q["COIL_RATIO_MAX"]:
            s_coil += 5.0

        # 2. BankNifty Canary Velocity (0 to 25)
        s_bn = 0.0
        i_5m = max(0, i - 300)
        bn_now = D.bnf[i]
        bn_prev = D.bnf[i_5m]
        bn_ret = 0.0
        if bn_now > 0 and bn_prev > 0:
            raw_bn_ret = (bn_now / bn_prev) - 1.0
            bn_ret = raw_bn_ret if side == "CE" else -raw_bn_ret
            if bn_ret >= 0.0015:
                s_bn = 25.0
            elif bn_ret >= q["BN_MIN"]:
                s_bn = 18.0
            elif bn_ret >= 0.0004:
                s_bn = 10.0

        # 3. Heavyweight Synchrony (0 to 25)
        s_hw = 0.0
        if i >= 300 and hasattr(D, "hwl") and D.hwl is not None:
            hw_now = D.hwl[i]
            hw_prev = D.hwl[i_5m]
            d_log = hw_now - hw_prev
            valid = np.isfinite(d_log)
            if np.any(valid):
                d_log_v = d_log[valid]
                w_v = D.hww[valid]
                w_norm = w_v / np.sum(w_v)
                weighted_ret_bps = float(np.sum(d_log_v * w_norm)) * 10000.0
                hw_ret_dir = weighted_ret_bps if side == "CE" else -weighted_ret_bps
                aligned_ratio = np.mean(d_log_v > 0) if side == "CE" else np.mean(d_log_v < 0)

                if aligned_ratio >= 0.65:
                    s_hw += 15.0
                elif aligned_ratio >= q["HW_ALIGN_MIN"]:
                    s_hw += 8.0

                if hw_ret_dir >= 12.0:
                    s_hw += 10.0
                elif hw_ret_dir >= q["HW_MIN_BPS"]:
                    s_hw += 5.0

        # 4. Box Breakout Confirmation (0 to 20)
        s_break = 0.0
        fs = self.fnow
        if box15_break:
            # Must break 15-minute coil!
            if side == "CE" and fs >= b15[0] + 0.5:
                s_break = 20.0
            elif side == "PE" and fs <= b15[1] - 0.5:
                s_break = 20.0
        else:
            if side == "CE" and fs >= b5[0] - 1.0:
                s_break = 20.0
            elif side == "PE" and fs <= b5[1] + 1.0:
                s_break = 20.0

        return s_coil + s_bn + s_hw + s_break

    adv_expand.Strategy._compute_aei = patched_compute
    
    trades_all = []
    for day in non_expiry_days:
        D = FL.load_day(day)
        L = FL.live_day(D)
        trades = FL.play(D, L, "adv_expand")
        if trades:
            tdf = pd.DataFrame(trades)
            tdf["pts"] = tdf["x"] - tdf["e"]
            trades_all.append(tdf)
            
    df_res = pd.concat(trades_all, ignore_index=True) if trades_all else pd.DataFrame()
    return df_res

print("\n--- Running Refined Model v2 (15m Box Break, AEI >= 70, Trail 25 pts) ---")
res = run_model(thresh=70.0, trail=25.0, be=0.10, box15_break=True)
if len(res) > 0:
    n = len(res)
    wins = (res['pts'] > 0).sum()
    tot_pts = res['pts'].sum()
    gross_w = res[res['pts'] > 0]['pts'].sum()
    gross_l = abs(res[res['pts'] <= 0]['pts'].sum())
    pf = gross_w / gross_l if gross_l > 0 else np.nan
    print(f"Trades: {n} | Win Rate: {wins/n*100:.1f}% | Total PnL Pts: {tot_pts:+.2f} pts | Profit Factor: {pf:.2f} | Avg Pts: {tot_pts/n:+.2f} pts")
    print(res.groupby('why')['pts'].agg(['count', 'sum', 'mean']))
