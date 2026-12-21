"""a05 calendar kit: helpers shared by the sweep scripts. Read-only on everything outside this folder."""
import sys, os, json
os.environ["APEX_PORT"] = "9005"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import bkit as BK
import numpy as np
F = BK.CONDUCTORS["four"]; DAYS = BK.K.DAYS
DTE = {}
for (d, b, ti), f in BK.FE.items():
    DTE[d] = min(DTE.get(d, 99), int(np.floor(float(f["dte"]))))
band = lambda d: "exp" if DTE[d] == 0 else "d1" if DTE[d] == 1 else "d34" if DTE[d] in (3, 4) else "d57"
BANDS = ["exp", "d1", "d34", "d57"]
NB = {b: sum(band(d) == b for d in DAYS) for b in BANDS}
_cache = {}
def base(cname="four"):
    if cname not in _cache:
        s = BK.CONDUCTORS[cname]; b0, _ = BK.run(s); b1, r1 = BK.run(s, BK.bg()); _cache[cname] = (b0, b1, r1)
    return _cache[cname]
def row(name, rule, cname="four", keep=False):
    b0, b1, _ = base(cname); by, ref = BK.run(BK.CONDUCTORS[cname], rule)
    o, sc = BK.summary(by, ref, b0); o2, _ = BK.summary(by, ref, b1)
    a = o["all36"]
    r = {"name": name, "cond": cname, "lost": a["lost"], "trades": a["trades"], "all36": a["end_rs"], "live10": o["live10"]["end_rs"],
         "live_lost": o["live10"]["lost"], "live_trades": o["live10"]["trades"], "first18": o["first18"]["end_rs"], "last18": o["last18"]["end_rs"],
         "no_big": o["no_big_days"]["end_rs"], "real": o["real_costs"]["end_rs"], "fall": a["deepest_fall_pct"],
         "vs_four": o["days"][:2], "vs_bg": o2["days"][:2], "refused": o["refused"]}
    if keep: r["_by"] = by; r["_ref"] = ref
    return r
cr = lambda x: "%.2f cr" % (x / 1e7) if x >= 1e7 else "%.2f L" % (x / 1e5)
def line(r):
    return "%-44s %3d/%3d %12s live %8s f18 %10s l18 %10s nobig %10s real %10s fall %5.1f 4:%s bg:%s ref %s" % (
        r["name"][:44], r["lost"], r["trades"], cr(r["all36"]), cr(r["live10"]), cr(r["first18"]), cr(r["last18"]), cr(r["no_big"]), cr(r["real"]), r["fall"],
        "%d/%d" % tuple(r["vs_four"]), "%d/%d" % tuple(r["vs_bg"]), r["refused"])
def store(fn, rows):
    p = os.path.join(HERE, fn); old = json.load(open(p)) if os.path.exists(p) else []
    names = {r["name"] + "|" + r["cond"] for r in rows}
    old = [r for r in old if r["name"] + "|" + r["cond"] not in names]
    json.dump(old + [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows], open(p, "w"), indent=1, default=str)
G = BK.g_rule; B = BK.b_rule; both = BK.both
def by_band(rules):
    """rules: {band: rule or None}; missing band -> plain B + G"""
    dflt = BK.bg()
    def rule(day, trig, m, t, closed, ctx):
        r = rules.get(band(day), dflt) if band(day) in rules else dflt
        return r(day, trig, m, t, closed, ctx) if r else None
    return rule
def run_jobs(jobs, fn, size=40):
    import time; t0 = time.time(); k = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    part = jobs[k * size:(k + 1) * size]; rows = [row(*j) for j in part]
    for r in rows: print(line(r))
    store(fn, rows); print(len(rows), "of", len(jobs), "variants, part", k, round(time.time() - t0), "s")
def lead_iv(bd):
    return sorted(float(f["iv"]) for (d, b, ti), f in BK.FE.items() if b == "ts_c20_9y" and band(d) == bd and np.isfinite(f["iv"]))
