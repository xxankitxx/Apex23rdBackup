import json, numpy as np, itertools
R = json.load(open("alpha_trades_readings.json"))
for r in R:
    s = 1 if r["side"] == "CE" else -1
    for k in ("gap", "m15", "m30", "m45", "m60", "now", "ydir"):
        v = r[k]; r["a_" + k] = (s * v) if v == v and v is not None else float("nan")
    r["a_h1now"] = s * r["h1now"]; r["lg"] = float(np.log1p(r["ret"] / 100))
def show(name, x):
    if len(x) < 3: return None
    L = sum(r["ret"] <= 0 for r in x); B = sum(r["ret"] >= 20 for r in x); sl = sum(r["lg"] for r in x); nd = len({r["day"] for r in x})
    return (sl, "%-52s n%3d L%3d big%2d days%2d sumlog %+.2f" % (name, len(x), L, B, nd, sl))
out = []
books = ["ts_c20_9y", "apex_edge", "noise_brk", "spot_orb45", "ALL"]
conds = {}
for k in ("a_gap", "a_m15", "a_m30", "a_m45", "a_m60", "a_now", "a_ydir"):
    for th in (-0.5, -0.3, -0.15, 0.0):
        conds["%s<%.2f" % (k, th)] = (lambda r, k=k, th=th: r[k] == r[k] and r[k] < th)
    for th in (0.0, 0.15, 0.3, 0.5):
        conds["%s>%.2f" % (k, th)] = (lambda r, k=k, th=th: r[k] == r[k] and r[k] > th)
for k in ("gap", "m15", "m30", "ydir"):
    for th in (0.15, 0.3, 0.5):
        conds["|%s|>%.2f" % (k, th)] = (lambda r, k=k, th=th: r[k] == r[k] and abs(r[k]) > th)
        conds["|%s|<%.2f" % (k, th)] = (lambda r, k=k, th=th: r[k] == r[k] and abs(r[k]) < th)
for th in (0, 1, 2, 4, 6, 9, 12):
    conds["cross<=%d" % th] = (lambda r, th=th: r["cross"] <= th); conds["cross>%d" % th] = (lambda r, th=th: r["cross"] > th)
for th in (0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2):
    conds["rngrel<%.1f" % th] = (lambda r, th=th: r["rngrel"] is not None and r["rngrel"] == r["rngrel"] and r["rngrel"] < th)
    conds["rngrel>%.1f" % th] = (lambda r, th=th: r["rngrel"] is not None and r["rngrel"] == r["rngrel"] and r["rngrel"] > th)
for v in ("early", "none", "up", "dn", "both"): conds["h1=" + v] = (lambda r, v=v: r["h1"] == v)
for v in (-1, 0, 1): conds["a_h1now=%d" % v] = (lambda r, v=v: r["h1"] != "early" and r["a_h1now"] == v)
for v in range(5): conds["dow=%d" % v] = (lambda r, v=v: r["dow"] == v)
for v in range(7): conds["dte=%d" % v] = (lambda r, v=v: r["dte"] == v)
conds["after_exp"] = lambda r: r["after_exp"]
for th in (0.2, 0.35, 0.5, 0.65, 0.8):
    conds["a_pos<%.2f" % th] = (lambda r, th=th: (r["pos"] if r["side"] == "CE" else 1 - r["pos"]) < th)
    conds["a_pos>%.2f" % th] = (lambda r, th=th: (r["pos"] if r["side"] == "CE" else 1 - r["pos"]) > th)
for b in books:
    for sd in ("CE", "PE", "any"):
        base = [r for r in R if (b == "ALL" or r["book"] == b) and (sd == "any" or r["side"] == sd)]
        o = show("%s %s BASE" % (b, sd), base); print(o[1])
        for cn, cf in conds.items():
            o = show("%s %s %s" % (b, sd, cn), [r for r in base if cf(r)])
            if o: out.append(o)
out.sort()
print("--- most negative sumlog cells")
for sl, s in out[:70]: print(s)
json.dump([s for _, s in out], open("tab1_cells.json", "w"), indent=0)
print(len(out), "cells")
