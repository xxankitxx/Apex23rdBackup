"""re-walk every pool in result.json with plain C.walk_pool (no cache) and record whether the figures agree"""
import sys, json, os
sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "result.json"), encoding="utf-8"))
D = C.days(); H1, H2 = D[:18], D[18:]
bad, n = [], 0
for k, dl in (("forward_from_today_four", None), ("forward_from_empty", None), ("forward_from_c20_9y", None)):
    for st in R[k]:
        if not st["pool"]:
            continue
        s, _ = C.walk_pool(st["pool"], dl); n += 1
        if abs(s["end_rs"] - st["end_rs"]) > 1:
            bad.append({"from": k, "pool": st["pool"], "recorded": st["end_rs"], "walk_pool": round(s["end_rs"])})
for st in R["holdout"]["steps_on_first18"] + R["holdout"]["from_empty_on_first18"]:
    if st["pool"]:
        s, _ = C.walk_pool(st["pool"], H1); n += 1
        if abs(s["end_rs"] - st["end_rs"]) > 1:
            bad.append({"from": "holdout", "pool": st["pool"], "recorded": st["end_rs"], "walk_pool": round(s["end_rs"])})
for o in R["orders"]:
    for r in (o["best"], o["worst"]):
        s, _ = C.walk_pool(r["order"]); n += 1
        if abs(s["end_rs"] - r["end_rs"]) > 1:
            bad.append({"from": "orders", "pool": r["order"], "recorded": r["end_rs"], "walk_pool": round(s["end_rs"])})
R["verify_uncached"] = {"pools_rewalked": n, "disagreements": bad}
json.dump(R, open(os.path.join(HERE, "result.json"), "w", encoding="utf-8"), indent=1)
print(n, "pools re-walked,", len(bad), "disagree", bad)
