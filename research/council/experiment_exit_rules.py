"""
Experiment with Staged Profit Locks, Stagnation Exits, and Tighter Stops in adv_expand
"""
import copy
import numpy as np
from apex.engine.council import adv_expand as A
from research.council.research_loss_reduction import simulate_strategy

class ConfigurableAdvExpand(A.Strategy):
    def __init__(self, **kw):
        super().__init__()
        # Default overrides
        self.x = dict(A.NORM)
        for k in ["sl", "be", "gb", "keep", "trail", "hold", "dt", "be_floor", "early_cushion", "cushion_arm", "cushion_floor", "stall_s"]:
            if k in kw:
                self.x[k] = kw[k]
        self.q = dict(A.P)
        for k in kw:
            if k in self.q:
                self.q[k] = kw[k]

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
                # 4. Optional Early Cushion (e.g. at +4.5% gain, floor at +0.5%)
                elif x.get("early_cushion") and g >= x.get("cushion_arm", 0.045) and bid <= e * x.get("cushion_floor", 1.005):
                    why = "CUSHION"
                # 5. Optional Stagnation / Stall Exit (held for stall_s with no progress and in loss)
                elif x.get("stall_s") and held_s >= x["stall_s"] and g < 0.05 and curr_ret <= 0.0:
                    why = "STAGNATION"

        if why is None and give >= x["trail"]:
            why = "FWD_TRAIL"
        if why is None and held_s >= x["hold"]:
            why = "TIME"

        if why:
            self.last_exit = i
            self.best = None
            return ("SELL", why)
        return None

if __name__ == "__main__":
    print("Testing baseline ConfigurableAdvExpand...")
    res = simulate_strategy(ConfigurableAdvExpand)
    print(f"Baseline: Trades {res['trades']}, Wins {res['wins']}, Losses {res['losses']}, PnL {res['gross_pnl']}")
