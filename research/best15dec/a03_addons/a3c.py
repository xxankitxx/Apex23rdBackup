"""a03_addons: shared helpers. Read-only study, 15 Dec 2026."""
import os, sys
os.environ["APEX_PORT"] = "9003"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import bkit as BK
R, K, fam, loss, tod = BK.R, BK.K, BK.fam, BK.loss, BK.tod
FOUR = BK.CONDUCTORS["four"]
NAME = {"Leader": "Leader", "ts_c20_9y": "Leader", "spot_orb45": "OpenRange", "apex_edge": "Pullback", "noise_brk": "Breakout"}
class _N(dict):
    def __missing__(self, b):
        f = fam(b); return {"Opening range": "OpenRange", "ORB": "OpenRange"}.get(f, f)
NAME = _N(NAME)
_fl = {}
def fut(day, when):
    """future price at `when` (never later) and at the open."""
    if day not in _fl: _fl[day] = R.fl(day)
    f = _fl[day]; i = int(min(max(float(when) - f["t_open"], 0), len(f["fmid"]) - 1))
    j = i
    while j > 0 and not np.isfinite(f["fmid"][j]): j -= 1
    k = 0
    while not np.isfinite(f["fmid"][k]): k += 1
    return float(f["fmid"][j]), float(f["fmid"][k])
def with_open(day, when, side):
    """True when the index is on the trade's side of the open at `when` (call above the open, put below)."""
    p, o = fut(day, when)
    return (p >= o) if side == "CE" else (p <= o)
def bucket(o):
    a = o["all36"]
    return dict(lost=a["lost"], trades=a["trades"], end=a["end_rs"], live=o["live10"]["end_rs"], live_lt="%d/%d" % (o["live10"]["lost"], o["live10"]["trades"]),
                f18=o["first18"]["end_rs"], l18=o["last18"]["end_rs"], nobig=o["no_big_days"]["end_rs"], costs=o["real_costs"]["end_rs"],
                fall=a["deepest_fall_pct"], days=o["days"])
def line(nm, s, extra=""):
    return f"{nm:34s} L{s['lost']:3d}/{s['trades']:3d} {s['end']/1e7:9.2f}cr live {s['live']:>10,d} ({s['live_lt']}) f18 {s['f18']/1e5:7.1f}L l18 {s['l18']/1e7:6.2f}cr nobig {s['nobig']/1e7:6.2f}cr costs {s['costs']/1e7:5.2f}cr fall {s['fall']:.0f} days {s['days']} {extra}"
