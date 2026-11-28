"""S5: second found screen: thresholds plateau, the mid band, the council's members, the four-year day gauge."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import sim, arena
from s2_screen import rule, run, c, dd

BW = {"normal": {"champ", "w60"}, "expiry": {"champ", "w10", "w60"}}
out = {}
out["S_05_w60"] = run("S_05_w60 pure switch 0.5 + follow60", rule(lo=0.5, hi=0.5, busy=BW))
out["S_w60_28"] = run("S_w60 lo.2 hi.8", rule(lo=0.2, hi=0.8, busy=BW))
out["S_w60_46"] = run("S_w60 lo.4 hi.6", rule(lo=0.4, hi=0.6, busy=BW))
out["S_w60_both"] = run("S_w60 mid both", rule(mid="both", busy=BW))
out["S_w60_noxf"] = run("S_w60 council without xfade", rule(busy=BW, calm={"normal": {"f10", "orb"}, "expiry": {"f10"}}))
out["S_w60_f3x"] = run("S_w60 + fade3 calm on expiry", rule(busy=BW, calm={"normal": {"f10", "orb", "xf"}, "expiry": {"f10", "f3"}}))
cuts = json.load(open(os.path.join(sim.HERE, "gauge_cuts.json")))
hiday = c.day.map(dict(zip(dd.day, dd.rv1h >= cuts["rv1h"][1]))).to_numpy().astype(bool)
late = (c.i >= 3600).to_numpy()


def gauge(allow, st, cal, bus):          # a busy first hour (four-year top tercile): from 10:15 the busy family only
    g = hiday & late
    return np.where(g, bus, allow)


out["S_w60_gauge"] = run("S_w60 + four-year rv1h day gauge (busy day -> busy family after 10:15)", rule(busy=BW, extra=gauge))
pd.to_pickle({k: v[0] for k, v in out.items()}, os.path.join(sim.HERE, "s5_trades.pkl"))
