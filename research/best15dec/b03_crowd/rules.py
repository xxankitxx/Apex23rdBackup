"""the rules put forward by b03_crowd, in plain words (all read only what is known at the signal second)."""
from rk import cond, mk, AK
def A(thr=0.67, w=60, fams="LN", mn=10):
    "Leader and Breakout refused when two thirds or more of the other books' same-side paper trades that FINISHED in the last hour won"
    return mk(cond(f"wr{w}_all_s", ">=", thr, (f"n{w}_all_s", mn)), fams, tag="crowd A: same side already paid")
def B(thr=22):
    "Pullback (apex_edge) refused when 22+ same-side paper trades of other books finished at a loss in the last 15 minutes"
    return mk(cond("l15_all_s", ">=", thr), "P", tag="crowd B: same side losing now")
def C(thr=0.0, k="avg60_fade_s"):
    "Breakout refused when the fade books' same-side trades finished in the last hour made money on average (2+ of them)"
    return mk(cond(k, ">=", thr, (k.replace("avg", "n").replace("wr", "n"), 2)), "N", tag="crowd C: fades paying on this side")
def D(thr=4.0):
    "Pullback refused when t28 books' same-side trades finished in the last 15 minutes averaged +4 % or more (3+ of them)"
    return mk(cond("avg15_t28_s", ">=", thr, ("n15_t28_s", 3)), "P", tag="crowd D: t28 already paid")
both = AK.both
