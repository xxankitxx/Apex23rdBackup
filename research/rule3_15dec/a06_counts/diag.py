"""why does rule 3 (side) + the two-loss pause give less than either alone? day-by-day factors and the trades that differ."""
import json, os, time, a6
R = a6.R
def hm(x): return time.strftime("%H:%M", time.gmtime(float(x) + 19800))
V = {"four": None, "rule3": {"side": True, "sched": [60]}, "pause": {"x2": [2, 30, "any"]}, "both": {"side": True, "sched": [60], "x2": [2, 30, "any"]}}
res = {}
for k, s in V.items():
    by, ref = R.run(a6.make(s) if s else None); sc = R.K.evaluate(by)
    res[k] = {"by": by, "ref": ref, "days": {d["day"]: d for d in sc["day_by_day"]}, "end": sc["all36"]["end_rs"]}
    print(k, round(res[k]["end"]), sc["all36"]["trades"], sc["all36"]["lost"])
out = []
print("\nday        four%   rule3%  pause%  both%   | factor both/rule3, both/pause")
for d in R.K.DAYS:
    p = {k: res[k]["days"][d]["day_pct"] for k in V}
    if len({round(v, 2) for v in p.values()}) > 1:
        f1 = (1 + p["both"] / 100) / (1 + p["rule3"] / 100); f2 = (1 + p["both"] / 100) / (1 + p["pause"] / 100)
        print(f"{d} {p['four']:7.1f} {p['rule3']:7.1f} {p['pause']:7.1f} {p['both']:7.1f} | {f1:6.3f} {f2:6.3f}" + ("  EXPIRY" if d in R.EXPIRY else ""))
        out.append({"day": d, **p, "both_over_rule3": round(f1, 4), "both_over_pause": round(f2, 4)})
def key(t): return (t.get("src") or t.get("book"), round(float(t["t_in"])))
print("\ntrades that differ between rule3 and both, on the days where both < rule3 or both > rule3 by 3 %+")
det = {}
for o in out:
    if abs(o["both_over_rule3"] - 1) < 0.03: continue
    d = o["day"]; a = {key(t): t for t in res["rule3"]["by"][d]}; b = {key(t): t for t in res["both"]["by"][d]}
    print(d, "factor", o["both_over_rule3"]); det[d] = []
    for k in sorted(set(a) | set(b), key=lambda k: k[1]):
        if k in a and k in b and abs(float(a[k]["exit"]) - float(b[k]["exit"])) < 1e-6: continue
        t = a.get(k) or b.get(k); tag = "only rule3" if k not in b else "only both" if k not in a else "changed"
        r = 100 * (float(t["exit"]) / float(t["entry"]) - 1)
        print(f"   {tag:10s} {k[0]:12s} {t['rr']} {hm(t['t_in'])}-{hm(t['t_out'])} {r:7.1f} %")
        det[d].append({"which": tag, "book": k[0], "side": t["rr"], "in": hm(t["t_in"]), "out": hm(t["t_out"]), "ret_pct": round(r, 1)})
    for r in res["both"]["ref"]:
        if r["day"] == d: print("      refused in both:", r["time"], r["book"], r["side"], r["ret_pct"], r["rule"])
json.dump({"ends": {k: round(v["end"]) for k, v in res.items()}, "days": out, "trades": det, "refused_both": res["both"]["ref"], "refused_pause": res["pause"]["ref"], "refused_rule3": res["rule3"]["ref"]},
          open(os.path.join(a6.HERE, "why_combination.json"), "w"), indent=1)
