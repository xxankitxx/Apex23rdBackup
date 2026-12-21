import akit as A, numpy as np, json, hashlib, os
P = lambda who, reading, thr, low=True: {"who": who, "reading": reading, "thr": float(thr), "low": low}
vA = {"name": "A", "parts": [P("lead", "iv", 15.0)]}; vC = {"name": "C", "parts": [P("lead", "iv", 15.0), P("lead", "d_iv_3600", -1.0)]}
oA, scA, byA, refA = A.go(vA); oC, scC, byC, refC = A.go(vC)
out = {}
# C's extra refusals
ex = [r for r in refC if r["rule"].startswith("F: d_iv")]
bd = {}
for r in ex: bd.setdefault(r["day"], []).append(r["ret_pct"])
out["C_extra_refused_by_day"] = bd; print({d[5:] + ("E" if d in A.BK.EXPIRY else ""): v for d, v in bd.items()})
print("on expiry days:", sum(len(v) for d, v in bd.items() if d in A.BK.EXPIRY), "of", len(ex))
# which days carry C's gain over A
pa = {r["day"]: r["day_pct"] for r in scA["day_by_day"]}; pc = {r["day"]: r["day_pct"] for r in scC["day_by_day"]}
diff = sorted(((np.log((1 + pc[d] / 100) / (1 + pa[d] / 100)), d, pa[d], pc[d]) for d in A.DAYS if abs(pc[d] - pa[d]) > 1e-9), reverse=True)
tot = sum(x[0] for x in diff); out["C_vs_A_days"] = [[d, a, c, round(float(g), 3)] for g, d, a, c in diff]
print("total log gain %.2f (x%.2f); days:" % (tot, np.exp(tot))); [print("   %s A %+6.1f%% C %+6.1f%%  x%.2f" % (d, a, c, np.exp(g))) for g, d, a, c in diff]
top2 = sum(x[0] for x in diff[:2]); print("without the best two days the multiple is x%.2f" % np.exp(tot - top2)); out["C_vs_A_multiple"] = float(np.exp(tot)); out["C_vs_A_multiple_without_best2"] = float(np.exp(tot - top2))
# placebo: line 15.0 kept, and other Leader trades (an hour or more after the open) refused at random at the same rate
g = A.build(vA); res = []
for s in range(40):
    def rule(day, trig, m, t, closed, ctx, s=s):
        msg = g(day, trig, m, t, closed, ctx)
        if msg or m["book"] != ctx["lead"] or not np.isfinite(A.val(day, m["book"], t, "d_iv_3600")): return msg
        h = int(hashlib.md5(("%d %s %d" % (s, day, round(float(t["t_in"])))).encode()).hexdigest()[:8], 16) / 0xffffffff
        return "F: placebo" if h < 0.27 else None
    by, ref = A.BK.run(A.BK.CONDUCTORS["four"], rule); o, sc = A.BK.summary(by, ref, A.base()); fr = [r for r in ref if r["rule"] == "F: placebo"]
    res.append([o["all36"]["end_rs"], len(fr), sum(r["ret_pct"] <= 0 for r in fr), sum(r["ret_pct"] >= 20 for r in fr), o["live10"]["end_rs"]])
a = np.array(res, float); e = np.sort(a[:, 0])
out["C_placebo"] = {"runs": 40, "avg_refused": float(a[:, 1].mean()), "avg_losers": float(a[:, 2].mean()), "avg_big_wins": float(a[:, 3].mean()), "median_end": float(np.median(e)), "p90_end": float(e[35]), "max_end": float(e[-1]),
                    "beat_C_8933": int((e > oC["all36"]["end_rs"]).sum()), "beat_A": int((e > oA["all36"]["end_rs"]).sum()), "median_live": float(np.median(a[:, 4])), "beat_C_live": int((a[:, 4] > oC["live10"]["end_rs"]).sum())}
print(json.dumps(out["C_placebo"]))
old = json.load(open("checks.json")); old["C"] = out; json.dump(old, open("checks.json", "w"), indent=1)
