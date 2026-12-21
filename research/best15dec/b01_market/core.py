import sys, json, math, itertools, os, time; sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import akit as AK, numpy as np, fx
HERE = os.path.dirname(os.path.abspath(__file__))
GROUPS = {"Leader": {"ts_c20_9y"}, "Edge": {"apex_edge"}, "Breakout": {"noise_brk"}, "ORB": {"spot_orb45"}, "ALL": {"ts_c20_9y", "apex_edge", "noise_brk", "spot_orb45", "spot_pb45"},
          "nonLeader": {"apex_edge", "noise_brk", "spot_orb45", "spot_pb45"}, "Edge+Brk": {"apex_edge", "noise_brk"}, "Leader+Edge": {"ts_c20_9y", "apex_edge"}, "Leader+Brk": {"ts_c20_9y", "noise_brk"}}
def mk(group, side, conds):
    """refuse when book in group, side matches ('CE','PE','*') and EVERY cond (feature, lo, hi) holds: lo <= value < hi (None = open)."""
    books = GROUPS[group]
    def rule(day, trig, m, t, closed, ctx):
        if m["book"] not in books or (side != "*" and t["rr"] != side): return None
        F = fx.feats(day, trig, t["rr"])
        for k, lo, hi in conds:
            v = F[k]
            if (lo is not None and v < lo) or (hi is not None and v >= hi): return None
        return "market: " + ",".join(f"{k}[{lo},{hi})" for k, lo, hi in conds)
    return rule
def any_of(*rules):
    def rule(day, trig, m, t, closed, ctx):
        for r in rules:
            x = r(day, trig, m, t, closed, ctx)
            if x: return x
        return None
    return rule
def name(group, side, conds): return f"{group}/{side}/" + "&".join(f"{k}[{'' if lo is None else lo},{'' if hi is None else hi})" for k, lo, hi in conds)
def full(rule, nm, two=True):
    by, ref = AK.run(extra=rule); o = AK.score(by, ref); t2 = AK.two(extra=rule) if two else None
    a = o["all36"]
    rec = {"name": nm, "lost": a["lost"], "trades": a["trades"], "lost_change": o["lost_change"], "end_rs": a["end_rs"], "x": o["x"], "x_first18": o["x_first18"], "x_last18": o["x_last18"], "x_live": o["x_live"],
           "x_costs": o["x_costs"], "x_nobig": o["x_nobig"], "fall": a["deepest_fall_pct"], "big": o["big_wins"], "refused": o["extra_refused"], "days": o["days"], "passes": o["passes"], "strict": o["passes_strict"]}
    if t2: rec["dec1415"] = [t2["lost"], t2["trades"], t2["end_rs"]]
    return rec, by, ref, o, t2
ROWS = json.load(open(os.path.join(HERE, "rows.json"))) if os.path.exists(os.path.join(HERE, "rows.json")) else []
def static(group, side, conds):
    """quick look on alpha's own 227 trades (ignores the trades that would take the freed place): losers, small wins, big wins refused, log-money change."""
    L = W = B = 0; lg = 0.0
    for r in ROWS:
        if r["book"] not in GROUPS[group] or (side != "*" and r["side"] != side): continue
        ok = True
        for k, lo, hi in conds:
            v = r[k]
            if (lo is not None and v < lo) or (hi is not None and v >= hi): ok = False; break
        if not ok: continue
        if r["ret"] <= 0: L += 1
        elif r["ret"] < 20: W += 1
        else: B += 1
        lg += math.log(1 + r["ret"] / 100.0)
    return L, W, B, lg

def sset(group, side, conds):
    out = []
    for i, r in enumerate(ROWS):
        if r["book"] not in GROUPS[group] or (side != "*" and r["side"] != side): continue
        if all(not ((lo is not None and r[k] < lo) or (hi is not None and r[k] >= hi)) for k, lo, hi in conds): out.append(i)
    return tuple(out)
