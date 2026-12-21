"""15 Dec: the time checks that helped, on every account and on unseen halves. Writes flat2.json (+ flatcards)."""
import json, os, sys
sys.argv = sys.argv[:1]
import flat as FL
K = FL.K; R = json.load(open(os.path.join(FL.HERE, "flat.json"))); G = R["grid"]; b = R["base"]["top"]; OUT = {}
# chosen on one half, read on the other (all 66 settings on the highest performer)
f = lambda k, h: G[k][h]["end_rs"] / b[h]["end_rs"]
t1 = sorted(G, key=lambda k: -f(k, "first18"))[:5]; t2 = sorted(G, key=lambda k: -f(k, "last18"))[:5]
OUT["pick_first18"] = [(k, round(f(k, "first18"), 2), round(f(k, "last18"), 2)) for k in t1]; OUT["pick_last18"] = [(k, round(f(k, "last18"), 2), round(f(k, "first18"), 2)) for k in t2]
OUT["count"] = {"settings": len(G), "above_all36": sum(v["x"] > 1 for v in G.values()), "above_both_halves": sum(f(k, "first18") > 1 and f(k, "last18") > 1 for k in G),
                "above_both_and_live": sum(f(k, "first18") > 1 and f(k, "last18") > 1 and G[k]["live10"]["end_rs"] > b["live10"]["end_rs"] for k in G), "fewer_losers": sum(v["all36"]["lost"] < b["all36"]["lost"] for v in G.values())}
print(OUT)
SET = {"pk20_5": (20, 5, "peak"), "pk15_2": (15, 2, "peak"), "pk15_1": (15, 1, "peak"), "pk10_1": (10, 1, "peak"), "tc20_0": (20, 0, "now"), "tc20_m5": (20, -5, "now")}
OUT["sets"] = {}
for nm, (M, X, kd) in SET.items():
    for a in FL.ACC:
        o = FL.one(a, FL.timecheck(M, X, kd), save=(nm + "_" + a) if a == "top" else None, how="%s: sold at minute %d when %s %+d %%" % (a, M, "it has never been" if kd == "peak" else "under", X))[0]
        OUT["sets"][nm + "|" + a] = o; x = o["all36"]
        print(f"{nm:8s}{a:5s} L{x['lost']:3d}/{x['trades']:3d} x{o['x']:.2f} live {o['live10']['end_rs']:>9,d} f18x {o['first18']['end_rs']/R['base'][a]['first18']['end_rs']:.2f} l18x {o['last18']['end_rs']/R['base'][a]['last18']['end_rs']:.2f} costs {o['real_costs']['end_rs']/1e7:.2f} cut {o['cut']} flat10 {o['flat10']} big {o['big']}", flush=True)
json.dump(OUT, open(os.path.join(FL.HERE, "flat2.json"), "w"), indent=1, default=str)
