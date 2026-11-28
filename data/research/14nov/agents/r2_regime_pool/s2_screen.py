"""S2: the switch rules on FOUND only, from the candidate cache. Every variant is recorded (arena.record)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import sim, arena

THEME = "r2_regime_pool"
c, dd = sim.load("found")
NOTE = "found screen from the candidate cache (sim.py = run_day's selection); complete account vs champion alone"


def diag():
    x = c[c.ok.astype(bool)].copy()
    x["st"] = pd.cut(x.pb, [-1, 0.3, 0.7, 2], labels=["calm", "mid", "busy"], right=False)
    g = x.groupby(["typ", "fam", "st"], observed=True).ret.agg(["count", "mean", "sum"]).round(2)
    print(g.to_string())


def rule(lo=0.3, hi=0.7, mid="none", calm=None, busy=None, extra=None):
    calm = calm or {"normal": {"f10", "orb", "xf"}, "expiry": {"f10"}}
    busy = busy or {"normal": {"champ"}, "expiry": {"champ", "w10"}}
    pb = c.pb.to_numpy()
    st = np.where(pb < lo, 0, np.where(pb >= hi, 2, 1))
    st = np.where(np.isfinite(pb), st, -1)
    cal = np.array([f in calm[t] for f, t in zip(c.fam, c.typ)])
    bus = np.array([f in busy[t] for f, t in zip(c.fam, c.typ)])
    if mid == "none":
        m = np.zeros(len(c), bool)
    elif mid == "both":
        m = cal | bus
    elif mid == "calm":
        m = cal
    else:
        m = bus
    allow = ((st == 0) & cal) | ((st == 2) & bus) | ((st == 1) & m)
    if extra is not None:
        allow = extra(allow, st, cal, bus)
    return allow


def run(name, allow, rec=True):
    T = sim.account(c, allow)
    R = sim.score(T, "found", name, dd)
    sim.show(R)
    if rec:
        arena.record(THEME, name, R, NOTE)
    return T, R


if __name__ == "__main__":
    diag()
    out = {}
    out["champ_only"] = run("champ_only (check)", (c.fam == "champ").to_numpy(), rec=False)
    out["council_calm"] = run("council_calm_only", rule(busy={"normal": set(), "expiry": set()}))
    out["S_spec"] = run("S_spec lo.3 hi.7 mid none", rule())
    out["S_05"] = run("S_05 pure switch 0.5", rule(lo=0.5, hi=0.5))
    out["S_both"] = run("S_both lo.3 hi.7 mid both", rule(mid="both"))
    out["S_f3"] = run("S_f3 spec + fade3 in council", rule(calm={"normal": {"f10", "orb", "xf", "f3"}, "expiry": {"f10", "f3"}}))
    out["S_w60"] = run("S_w60 spec + follow60 busy", rule(busy={"normal": {"champ", "w60"}, "expiry": {"champ", "w10", "w60"}}))
    pd.to_pickle({k: v[0] for k, v in out.items()}, os.path.join(sim.HERE, "s2_trades.pkl"))
