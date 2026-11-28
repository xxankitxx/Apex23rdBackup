"""B4: plateau checks of the two HMM rules on the found split (lab): HMM parameters, the calm threshold, the trigger,
the ladder; plus a plain realised-vol stand-in for the HMM. Every variant recorded (note 'lab plateau')."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena, rlab
from b3_screen import L, make, go

base_hmm = {d: F["hmm"].copy() for d, F in L.F.items()}


def set_hmm(**kw):
    for d in L.F:
        if kw:
            r = np.diff(L.close[d])
            L.F[d]["hmm"] = np.r_[np.nan, rlab.hmm_filter(r, L.em[d], **kw)]
        else:
            L.F[d]["hmm"] = base_hmm[d].copy()


def set_rv(win=15):
    """realised-vol state: 1 - min(1, rv_win / (2 * calm sd)) style score mapped so that < 0.3 = calm: here the score is
    the fraction rv_win / (em / sqrt(375)) scaled to [0, 1] by /2 (1.0 = twice the random-walk minute sd)."""
    for d in L.F:
        r = np.r_[np.nan, np.diff(L.close[d])] / L.em[d]
        s = pd.Series(r * r).rolling(win, min_periods=win).mean().to_numpy() ** 0.5
        L.F[d]["rvs"] = np.clip(s / (2 * 0.052), 0, 1)


NOR, EXP_ = ("normal",), ("expiry",)
S10 = [(10, 0.2)]
if __name__ == "__main__":
    print("idea days sessions trades per_day winners per_trade day_sum t days_up worst champ pooled pooled_gain")
    for kw in (dict(stay=0.95), dict(stay=0.99), dict(ratio=1.8), dict(ratio=2.6), dict(s_lo=0.03), dict(s_lo=0.04)):
        set_hmm(**kw)
        tag = "_".join(f"{k}{v}" for k, v in kw.items())
        go(f"P_fadecalm_{tag}", make(S10, lo=0.3, hi=9), f"hmm {kw}: fade in calm only, both day types")
        go(f"P_switch_{tag}", make(S10, lo=0.3, hi=0.7, types=EXP_), f"hmm {kw}: switch, expiry only")
    set_hmm()
    for lo in (0.2, 0.4, 0.5):
        go(f"P_fadecalm_lo{lo}", make(S10, lo=lo, hi=9), f"calm threshold {lo}")
    for trig in ((5, 0.15), (10, 0.15), (10, 0.25), (15, 0.25), (20, 0.3)):
        go(f"P_fadecalm_S{trig[0]}_{trig[1]}", make([trig], lo=0.3, hi=9), f"trigger {trig}")
    go("P_fadecalm_ladb", make(S10, lo=0.3, hi=9, lad="b"), "ladder b")
    set_rv(15)
    go("P_rvs15_fadecalm", make(S10, lo=0.3, hi=9, feat="rvs"), "15-min realised vol score instead of the HMM")
    go("P_rvs15_switch_exp", make(S10, lo=0.3, hi=0.7, feat="rvs", types=EXP_), "15-min realised vol score, switch, expiry")
    set_rv(30)
    go("P_rvs30_fadecalm", make(S10, lo=0.3, hi=9, feat="rvs"), "30-min realised vol score")
