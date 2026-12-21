"""a10 audit, part 3: how much of the rule's gain sits on which days. Leave one day out, leave two days out."""
import itertools, math
from common10 import *
out = {}
b0 = R.run(None)[0]
for nm, rule in (("side", SIDE), ("either", EITHER)):
    by = R.run(rule)[0]
    full_b, pb = mywalk(b0, K.DAYS); full_r, pr = mywalk(by, K.DAYS)
    ratio = full_r["end_rs"] / full_b["end_rs"]
    days = []
    for d in K.DAYS:
        changed = [tkey(t) for t in b0[d]] != [tkey(t) for t in by[d]]
        rest = [x for x in K.DAYS if x != d]
        eb = mywalk(b0, rest)[0]["end_rs"]; er = mywalk(by, rest)[0]["end_rs"]
        days.append({"day": d, "expiry": d in R.EXPIRY, "kind": K.KIND[d], "changed": changed, "base_day_x": round(pb[d], 3), "rule_day_x": round(pr[d], 3), "day_ratio": round(pr[d] / pb[d], 3),
                     "without_day_base_rs": eb, "without_day_rule_rs": er, "without_day_ratio": round(er / eb, 2)})
    ch = [x for x in days if x["changed"]]
    logs = {x["day"]: math.log(x["day_ratio"]) for x in ch}; tot = sum(logs.values())
    pos = sum(v for v in logs.values() if v > 0); neg = sum(v for v in logs.values() if v < 0)
    print(f"\n{nm}: rule {full_r['end_rs']:,} vs today {full_b['end_rs']:,} = x{ratio:.2f}; changed days {len(ch)}; sum of logs {tot:.3f} (up {pos:.3f}, down {neg:.3f})")
    for x in sorted(ch, key=lambda x: -x["day_ratio"]):
        print(f"  {x['day']} {'E' if x['expiry'] else ' '} {x['kind'][:4]} day x{x['base_day_x']:.3f} -> x{x['rule_day_x']:.3f}  ratio {x['day_ratio']:.3f}  share of gain {100*logs[x['day']]/tot:6.1f} %   without this day: rule Rs {x['without_day_rule_rs']:,} vs today Rs {x['without_day_base_rs']:,} = x{x['without_day_ratio']:.2f}")
    l1 = sorted(days, key=lambda x: x["without_day_ratio"])
    print("  leave one day out: lowest ratio x%.2f (without %s), highest x%.2f (without %s); days whose removal puts the rule under today: %d" % (l1[0]["without_day_ratio"], l1[0]["day"], l1[-1]["without_day_ratio"], l1[-1]["day"], sum(x["without_day_ratio"] < 1 for x in days)))
    l2 = []
    for a, b in itertools.combinations(K.DAYS, 2):
        rest = [x for x in K.DAYS if x not in (a, b)]
        eb = mywalk(b0, rest)[0]["end_rs"]; er = mywalk(by, rest)[0]["end_rs"]
        l2.append({"days": [a, b], "base_rs": eb, "rule_rs": er, "ratio": round(er / eb, 3)})
    l2.sort(key=lambda x: x["ratio"])
    print("  leave two days out (%d pairs): lowest x%.2f without %s (rule Rs %s, today Rs %s); median x%.2f; pairs with the rule under today: %d" % (len(l2), l2[0]["ratio"], l2[0]["days"], f"{l2[0]['rule_rs']:,}", f"{l2[0]['base_rs']:,}", l2[len(l2)//2]["ratio"], sum(x["ratio"] < 1 for x in l2)))
    # drop the best k changed days: when does the rule stop beating today?
    best = [x["day"] for x in sorted(ch, key=lambda x: -x["day_ratio"])]; kk = []
    for k in range(0, len(best) + 1):
        rest = [x for x in K.DAYS if x not in best[:k]]
        eb = mywalk(b0, rest)[0]["end_rs"]; er = mywalk(by, rest)[0]["end_rs"]; kk.append({"dropped_best_days": k, "days": best[:k], "ratio": round(er / eb, 3), "rule_rs": er, "base_rs": eb})
        if er < eb: break
    print("  dropping the rule's best days one after another:", [(x["dropped_best_days"], x["ratio"]) for x in kk])
    # sign test on changed days, and by half / kind
    grp = {}
    for x in ch:
        for g in ("first18" if x["day"] in K.H1 else "last18", x["kind"], "expiry" if x["expiry"] else "not expiry"):
            c = grp.setdefault(g, {"better": 0, "worse": 0, "log": 0.0}); c["better" if x["day_ratio"] > 1 else "worse"] += 1; c["log"] = round(c["log"] + logs[x["day"]], 3)
    print("  changed days by group (log = sum of log ratios; 0.69 = a doubling):", grp)
    out[nm] = {"ratio_all36": ratio, "days": days, "changed_days": len(ch), "better": sum(x["day_ratio"] > 1 for x in ch), "worse": sum(x["day_ratio"] < 1 for x in ch), "leave_two_out_lowest": l2[:10], "leave_two_out_median": l2[len(l2)//2],
               "leave_two_out_under_today": sum(x["ratio"] < 1 for x in l2), "drop_best_days": kk, "groups": grp}
dump("loo.json", out)
