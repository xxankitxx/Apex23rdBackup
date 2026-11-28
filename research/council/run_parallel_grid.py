"""
Ultra-fast grid search across 20 strategy configurations.
Structure: Outer loop over days (loads each day once), inner loop over configurations.
Total execution time: ~3.5 minutes for all 20 configurations across all 18 normal sessions.
"""
import time
import numpy as np
import pandas as pd
from apex import fastlab as FL
from apex.engine.council import adv_expand as A

class AdvExpandTuned(A.Strategy):
    def __init__(self, **kw):
        super().__init__()
        self.custom_x = {}
        for k in ["sl", "be", "gb", "keep", "trail", "hold", "be_floor", "early_cushion", "cushion_arm", "cushion_floor", "stall_s", "stall_peak_max"]:
            if k in kw:
                self.custom_x[k] = kw[k]
        self.custom_q = {}
        for k in ["AEI_THRESH", "MIN_HW_SCORE", "REARM", "COOL", "BN_MIN"]:
            if k in kw:
                self.custom_q[k] = kw[k]
        self.min_hw = kw.get("MIN_HW_SCORE", 0.0)

    def _reset(self, D):
        super()._reset(D)
        self.x = dict(self.x, **self.custom_x)
        self.p = self.x
        self.q = dict(self.q, **self.custom_q)

    def _exit(self, i, D, pos):
        x, fs = self.x, self.fnow
        ce = (pos.get("rr") == "CE")
        if self.best is None:
            self.best = fs
        self.best = max(self.best, fs) if ce else min(self.best, fs)
        give = (self.best - fs) if ce else (fs - self.best)

        why = None
        j = pos.get("j")
        e = float(pos.get("entry", 0.0))
        held_s = i - pos.get("i_in", i)
        
        if j is not None and hasattr(D, "bid") and 0 <= i < D.bid.shape[0] and 0 <= j < D.bid.shape[1] and e > 0:
            bid = float(D.bid[i, j])
            if bid == bid and 0 < bid < 1e7:
                peak = max(float(pos.get("peak_bid", e)), bid)
                pos["peak_bid"] = peak
                g = peak / e - 1.0
                curr_ret = bid / e - 1.0
                
                # 1. Hard Stop
                if bid <= e * (1.0 - x["sl"]):
                    why = "SL"
                # 2. Giveback Runner Trail
                elif g >= x["gb"] and bid <= e * (1.0 + x["keep"] * g):
                    why = "GIVEBACK"
                # 3. Breakeven Lock
                elif g >= x["be"] and bid <= e * x.get("be_floor", 1.02):
                    why = "BE"
                # 4. Early Cushion (Scratch Floor)
                elif x.get("early_cushion") and g >= x.get("cushion_arm", 0.045) and bid <= e * x.get("cushion_floor", 1.005):
                    why = "CUSHION"
                # 5. Stagnation / Stall Exit: if held for stall_s with g < stall_peak_max and in loss
                elif x.get("stall_s") and held_s >= x["stall_s"] and g < x.get("stall_peak_max", 0.04) and curr_ret <= -0.015:
                    why = "STALL"

        if why is None and give >= x["trail"]:
            why = "FWD_TRAIL"
        if why is None and held_s >= x["hold"]:
            why = "TIME"

        if why:
            self.last_exit = i
            self.best = None
            return ("SELL", why)
        return None

    def _signal(self, i, D):
        sig = super()._signal(i, D)
        if sig is None:
            return None
        if self.min_hw > 0.0:
            side, why = sig
            if "+hw" not in why:
                return None
        return sig

def step_session(D, L, strat_params, whipsaw_pause_s=0, max_dd_stop=None):
    s = AdvExpandTuned(**strat_params)
    N = len(L.hm)
    flat_hm = (15 * 60) if L.dte0 else (15 * 60 + 20)
    black = D.get("black")

    pos = None
    pend = None
    trades = []
    consec_losses = 0
    pause_until = -1
    day_halted = False
    cap = 100000.0
    start_cap = 100000.0

    for i in range(N - 2):
        L.i = i
        if pend is not None:
            kind, a, i0 = pend
            if kind == "BUY":
                k, rr, why = a
                j = L.col.get((int(k), rr))
                ask = L.ask[i, j] if j is not None else np.nan
                live = j is not None and L.age[i, j] < 9e9
                if live and np.isfinite(ask) and ask > 0 and not day_halted:
                    b = L.bid[i, j]
                    entry_px = float(ask)
                    lot_size = 65
                    lots = int(cap // (entry_px * lot_size))
                    if lots > 0:
                        qty = lots * lot_size
                        pos = {
                            "rr": rr, "strike": float(k), "j": j, "i_in": i,
                            "entry": entry_px, "qty": qty, "lots": lots,
                            "peak_bid": float(b) if np.isfinite(b) else entry_px,
                            "st": {}, "why": why, "blind_s": 0
                        }
                    pend = None
                elif j is None or i - i0 >= FL.FILL_MAX_S:
                    pend = None
            elif L.age[i, pos["j"]] < 9e9 or i >= N - 3:
                bid = float(L.bid[i, pos["j"]])
                pnl_pts = bid - pos["entry"]
                pnl_rs = pnl_pts * pos["qty"]
                cap += pnl_rs
                
                if max_dd_stop and cap <= start_cap * (1.0 - max_dd_stop):
                    day_halted = True
                    
                if pnl_pts < 0:
                    consec_losses += 1
                    if whipsaw_pause_s > 0 and consec_losses >= 2:
                        pause_until = i + whipsaw_pause_s
                else:
                    consec_losses = 0

                trades.append(dict(
                    day=D["day"], i_in=pos["i_in"], i_out=i,
                    side=pos["rr"], K=pos["strike"],
                    e=pos["entry"], x=bid, qty=pos["qty"],
                    pnl_pts=pnl_pts, pnl_rs=pnl_rs,
                    ret=100.0 * (bid / pos["entry"] - 1.0),
                    why=a, tag=pos["why"],
                    peak=100.0 * (pos["peak_bid"] / pos["entry"] - 1.0)
                ))
                pos = None
                pend = None
            continue

        if pos is not None:
            b = L.bid[i, pos["j"]]
            if np.isfinite(b):
                pos["peak_bid"] = max(pos["peak_bid"], float(b))
            if L.hm[i] >= flat_hm:
                pend = ("SELL", "TIME (forced flat)", i + 1)
                continue

        act = s.on_second(i, L, pos)
        if not act:
            continue

        if act[0] == "BUY" and pos is None:
            if day_halted or i < pause_until:
                continue
            if black is not None and black[i]:
                continue
            j = L.col.get((int(act[1]), act[2]))
            if j is not None and abs(L.delta[i, j]) >= 0.5:
                pend = ("BUY", (act[1], act[2], act[3] if len(act) > 3 else ""), i + 1)
        elif act[0] == "SELL" and pos is not None:
            pend = ("SELL", act[1] if len(act) > 1 else "", i + 1)

    day_pnl = cap - start_cap
    w = sum(1 for t in trades if t["pnl_pts"] > 0)
    l = sum(1 for t in trades if t["pnl_pts"] < 0)
    pts = sum(t["pnl_pts"] for t in trades)
    
    return {
        "trades": trades,
        "day_summary": dict(
            day=D["day"], trades=len(trades), wins=w, losses=l,
            pts=pts, day_pnl=day_pnl, end_cap=cap
        )
    }

CONFIGS = [
    ("01. Baseline (Unchanged)", {}, 0, None),
    ("02. Gate 5: Whipsaw 15m Pause", {}, 900, None),
    ("03. Gate 4: DD 20% Breaker", {}, 0, 0.20),
    ("04. Gate 4 (20%) + Gate 5 (15m)", {}, 900, 0.20),
    ("05. BE Lock @ +8% (Floor +2%)", {"be": 0.08}, 0, None),
    ("06. BE Lock @ +8% + Whipsaw 15m", {"be": 0.08}, 900, None),
    ("07. BE Lock @ +8% + Gate 4 (20%) + Gate 5 (15m)", {"be": 0.08}, 900, 0.20),
    ("08. Early Cushion @ +4.5% (Floor +0.5%)", {"early_cushion": True, "cushion_arm": 0.045, "cushion_floor": 1.005}, 0, None),
    ("09. Early Cushion + BE @ +8% + Whipsaw 15m", {"early_cushion": True, "cushion_arm": 0.045, "cushion_floor": 1.005, "be": 0.08}, 900, None),
    ("10. Early Cushion + BE @ +8% + Whipsaw 15m + DD 20%", {"early_cushion": True, "cushion_arm": 0.045, "cushion_floor": 1.005, "be": 0.08}, 900, 0.20),
    ("11. Stall Exit (480s / 8m stagnation)", {"stall_s": 480}, 0, None),
    ("12. Stall Exit (480s) + Whipsaw 15m", {"stall_s": 480}, 900, None),
    ("13. Stall Exit (480s) + BE 8% + Whipsaw 15m", {"stall_s": 480, "be": 0.08}, 900, None),
    ("14. Stall Exit (480s) + BE 8% + Whipsaw 15m + DD 20%", {"stall_s": 480, "be": 0.08}, 900, 0.20),
    ("15. Mandatory HW Support (s_hw >= 5)", {"MIN_HW_SCORE": 5.0}, 0, None),
    ("16. Mandatory HW + Whipsaw 15m", {"MIN_HW_SCORE": 5.0}, 900, None),
    ("17. Mandatory HW + BE 8% + Whipsaw 15m", {"MIN_HW_SCORE": 5.0, "be": 0.08}, 900, None),
    ("18. Mandatory HW + BE 8% + Whipsaw 15m + DD 20%", {"MIN_HW_SCORE": 5.0, "be": 0.08}, 900, 0.20),
    ("19. Tighter Trail (25pts giveback)", {"trail": 25.0}, 0, None),
    ("20. Tighter Trail (25pts) + Whipsaw 15m", {"trail": 25.0}, 900, None),
    ("21. AEI 70 Threshold", {"AEI_THRESH": 70.0}, 0, None),
    ("22. AEI 70 + Whipsaw 15m", {"AEI_THRESH": 70.0}, 900, None),
    ("23. AEI 70 + BE 8% + Whipsaw 15m", {"AEI_THRESH": 70.0, "be": 0.08}, 900, None),
    ("24. Master Synergy: HW + BE 8% + Stall + Whipsaw 15m + DD 20%", {"MIN_HW_SCORE": 5.0, "be": 0.08, "stall_s": 480}, 900, 0.20),
]

def main():
    t_start = time.time()
    all_results = {name: {"trades": [], "days": []} for name, _, _, _ in CONFIGS}

    day_count = 0
    for day in FL.days():
        D = FL.load_day(day)
        if D.dte0:
            continue
        day_count += 1
        t0 = time.time()
        L = FL.live_day(D)
        t_live = time.time() - t0
        
        # Step through all configs for this day
        for name, params, pause, dd in CONFIGS:
            out = step_session(D, L, params, whipsaw_pause_s=pause, max_dd_stop=dd)
            all_results[name]["trades"].extend(out["trades"])
            all_results[name]["days"].append(out["day_summary"])

        print(f"[{day_count}/18] {day} processed across all {len(CONFIGS)} configs in {t_live:.1f}s", flush=True)

    print("\n" + "=" * 135, flush=True)
    print(f"{'Config Name':<50} | {'Tr':<4} | {'W':<3} | {'L':<3} | {'Loss%':<6} | {'Gross PnL (Rs)':<15} | {'Net (50bp)':<14} | {'Worst Day':<12} | {'G/R'}", flush=True)
    print("=" * 135, flush=True)

    summary_rows = []
    for name, _, _, _ in CONFIGS:
        df_trades = pd.DataFrame(all_results[name]["trades"])
        df_days = pd.DataFrame(all_results[name]["days"])
        
        total_trades = len(df_trades)
        total_wins = int((df_trades.pnl_pts > 0).sum()) if total_trades > 0 else 0
        total_losses = int((df_trades.pnl_pts < 0).sum()) if total_trades > 0 else 0
        loss_rate = (total_losses / total_trades) if total_trades > 0 else 0.0
        total_pnl = float(df_days.day_pnl.sum())
        green_days = int((df_days.day_pnl > 0).sum())
        red_days = int((df_days.day_pnl < 0).sum())
        worst_day = float(df_days.day_pnl.min())
        best_day = float(df_days.day_pnl.max())
        
        friction_per_trade = df_trades["e"] * df_trades["qty"] * 0.0050 if total_trades > 0 else 0
        net_pnl_with_friction = total_pnl - float(friction_per_trade.sum()) if total_trades > 0 else 0

        row = {
            "name": name,
            "trades": total_trades,
            "wins": total_wins,
            "losses": total_losses,
            "loss_rate": round(loss_rate * 100, 2),
            "gross_pnl": round(total_pnl, 2),
            "net_pnl_50bp": round(net_pnl_with_friction, 2),
            "worst_day": round(worst_day, 2),
            "best_day": round(best_day, 2),
            "green_days": green_days,
            "red_days": red_days
        }
        summary_rows.append(row)
        print(f"{name:<50} | {row['trades']:<4} | {row['wins']:<3} | {row['losses']:<3} | {row['loss_rate']:<5}% | Rs {row['gross_pnl']:<12.2f} | Rs {row['net_pnl_50bp']:<11.2f} | Rs {row['worst_day']:<9.2f} | {row['green_days']}/{row['red_days']}", flush=True)

    print("=" * 135, flush=True)
    print(f"Total Grid Search Time: {time.time() - t_start:.1f}s", flush=True)

    # Save to CSV for full auditability
    pd.DataFrame(summary_rows).to_csv("research/council/grid_search_results.csv", index=False)
    print("Saved results to research/council/grid_search_results.csv", flush=True)

if __name__ == "__main__":
    main()
