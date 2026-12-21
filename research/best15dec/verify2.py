"""15 Dec: lead's own rebuild of the filler and the B line; and stacks. Writes verify2.json and own/<name>.json."""
import json, os
import numpy as np
import bkit as BK, bverify as V
K, fam, loss = BK.K, BK.fam, BK.loss; HERE = os.path.dirname(os.path.abspath(__file__))
def filler(book="spot_pb45", mins=60, skip_all_rest=False):
    def rule(day, trig, m, t, closed, ctx):
        if m["book"] != book: return None
        ok = any(loss(x) and fam(x["src"]) == "Leader" and x["rr"] == t["rr"] and float(x["t_out"]) <= trig < float(x["t_out"]) + 60 * mins for x in closed)
        return None if ok else "filler outside its window"
    return rule
def only_four(rule, book="spot_pb45"):
    return lambda day, trig, m, t, closed, ctx: None if m["book"] == book else rule(day, trig, m, t, closed, ctx)
SPEC = dict(BK.CONDUCTORS["four"]); SPEC = {**SPEC, "extra": ["spot_pb45"]}
both = BK.both; G, B = V.G, V.B
RUNS = {"line15": (BK.CONDUCTORS["four"], both(G(), B(15.0))), "line15_5": (BK.CONDUCTORS["four"], both(G(), B(15.5))),
        "pb45_fill": (SPEC, both(filler(), V.BG)), "pb45_fill_45": (SPEC, both(filler(mins=45), V.BG)), "pb45_fill_75": (SPEC, both(filler(mins=75), V.BG)),
        "pb45_fill_thru": (SPEC, both(filler(), only_four(G()), B())),
        "pb45_fill_L45": (SPEC, both(filler(), V.BG, V.L45())), "pb45_fill_L45_ORopen_line15": (SPEC, both(filler(), G(), B(15.0), V.L45(), V.ORopen)),
        "pb45_fill_noBG": (SPEC, filler())}
out = {}; base_by, _ = BK.run(BK.CONDUCTORS["four"]); bg_by, _ = BK.run(BK.CONDUCTORS["four"], BK.bg())
for nm, (spec, rule) in RUNS.items():
    by, ref = BK.run(spec, rule); ref = [r for r in ref if "filler outside" not in r["rule"]]
    o, sc = BK.summary(by, ref, base_by); o["vs_bg"] = BK.summary(by, ref, bg_by)[0]["days"]
    ft = [r for r in sc["ledger"] if r["book"] == "spot_pb45"]; o["filler"] = [len(ft), sum(r["ret_pct"] <= 0 for r in ft), sum(r["ret_pct"] >= 20 for r in ft)]
    BK.save(os.path.join(HERE, "own"), nm, by, "lead's own rebuild: " + nm, ref); out[nm] = o; a = o["all36"]
    print(f"{nm:28s} L{a['lost']:3d}/{a['trades']:3d} {a['end_rs']/1e7:9.2f}cr live {o['live10']['end_rs']:>9,d} ({o['live10']['lost']}/{o['live10']['trades']}) f18 {o['first18']['end_rs']/1e5:6.1f}L l18 {o['last18']['end_rs']/1e7:6.2f}cr nobig {o['no_big_days']['end_rs']/1e7:6.2f}cr costs {o['real_costs']['end_rs']/1e7:4.2f}cr livecosts {o['real_costs_live10']['end_rs']:,} fall {a['deepest_fall_pct']:.0f} ref {o['refused']} days {o['days']} vsBG {o['vs_bg']} filler {o['filler']}", flush=True)
    if nm == "pb45_fill":
        for r in ft: print("   ", r["day"], r.get("time_in") or r.get("t_in"), r["side"] if "side" in r else "", r["ret_pct"])
json.dump(out, open(os.path.join(HERE, "verify2.json"), "w"), indent=1)
