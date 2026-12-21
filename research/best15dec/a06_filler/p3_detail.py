"""a06 stage 3: the candidates in full, their filler trades, neighbours.   py -3.13 p3_detail.py"""
import json, os, time
import fkit as F
BK, K = F.BK, F.K; t0 = time.time(); out = {}
base_by, _ = BK.run(BK.CONDUCTORS["four"]); bg_by, bg_ref, _ = F.mrun({})
out["plain_BG"] = F.mbrief(bg_by, bg_ref, {}, base_by)
def show(nm, fl, **kw):
    by, ref, _ = F.mrun(fl, **kw); r = F.mbrief(by, ref, fl, base_by); r["days_better_worse_same_vs_BG"] = F.days_vs(by, bg_by); r["filler_trades"] = F.ftrades(by, set(fl)); out[nm] = r
    a = r["all36"]; f = r["fill_all36"]
    print(f"{nm:34s} L{a['lost']:3d}/{a['trades']:3d} {a['end_rs']/1e7:9.2f}cr live {r['live10']['end_rs']/1e5:5.2f}L f18 {r['first18']['end_rs']/1e5:6.1f}L l18 {r['last18']['end_rs']/1e7:6.2f}cr nobig {r['no_big_days']['end_rs']/1e7:7.2f}cr costs {r['real_costs']['end_rs']/1e7:5.2f}cr fall {a['fall']:.0f} vs4 {r['days_better_worse_same_vs_four']} vsBG {r['days_better_worse_same_vs_BG']} fill " + " ".join(f"{b}:{v['lost']}/{v['trades']} big{v['big_wins_20pct']}" for b, v in f.items()), flush=True)
    return r
show("BG", {})
P = "spot_pb45"
for nm, fl in [("pb45_a_same", {P: dict(mode="a")}), ("pb45_ab", {P: dict(mode="ab")}), ("pb45_a_other", {P: dict(mode="a", a_side="other")}), ("pb45_a_any", {P: dict(mode="a", a_side="any")}),
               ("pb45_a_same_x2", {P: dict(mode="a", exempt2=True)}),
               ("c9s_c15", {"c20_9s": dict(mode="c", c_min=15)}), ("c9s_c30same", {"c20_9s": dict(mode="c", c_min=30, c_side="same")}), ("t28fwd_c30", {"t28_fwd": dict(mode="c", c_min=30)}),
               ("fade3x_always", {"fade3x": dict(mode="always")}),
               ("pb45_ab+c9s_c15", {P: dict(mode="ab"), "c20_9s": dict(mode="c", c_min=15)}), ("pb45_ab+fade3x", {P: dict(mode="ab"), "fade3x": dict(mode="always")}),
               ("pb45_ab+t28fwd_c30", {P: dict(mode="ab"), "t28_fwd": dict(mode="c", c_min=30)}),
               ("pb45_ab+c9s_c15+fade3x", {P: dict(mode="ab"), "c20_9s": dict(mode="c", c_min=15), "fade3x": dict(mode="always")})]:
    show(nm, fl)
print("-- neighbours: pb45 window length (Leader's own rest held at 60)")
for am in (15, 30, 45, 75, 90, 120, 180):
    show(f"pb45_a_same_w{am}", {P: dict(mode="a", a_min=am)})
json.dump(out, open(os.path.join(F.HERE, "p3_detail.json"), "w"), indent=1); print(round(time.time() - t0), "s")
for t in out["pb45_ab"]["filler_trades"]: print(t)
