"""Coin toss: refuse, at random, as many of alpha's trades of the same books as the rule turns away first-hand. 40 draws a rule."""
import json, os, random, seqkit as kit, rules as RU, facts as F
AK = kit.AK; NM = F.NM
names = os.environ["RULES"].split(","); N = int(os.environ.get("N", 40))
T = F.table(); A = AK.alpha()
# alpha's trades with keys, in the same order as the table
keys = []
for d in AK.K.DAYS:
    for t in sorted(A["by"][d], key=lambda x: x["t_in"]): keys.append((d, t["src"], round(float(t["t_in"]))))
p = os.path.join(kit.HERE, "coin.json"); out = json.load(open(p)) if os.path.exists(p) else {}
for nm in names:
    pred = RU.anyof(*[k for k in RU.R if k[0] in nm]) if nm.startswith("combo_") else RU.R[nm]
    letters = nm[6:] if nm.startswith("combo_") else nm[0]
    hit = [i for i, r in enumerate(T) if pred(r)]
    per = {}
    for i in hit: per[T[i]["book"]] = per.get(T[i]["book"], 0) + 1
    r = kit.mk(pred, nm); by, ref = AK.run(extra=r); real = kit.brief(AK.score(by, ref))
    rnd = random.Random(1512 + sum(map(ord, nm))); draws = []
    for _ in range(N):
        pick = set()
        for b, k in per.items():
            pool = [i for i, x in enumerate(T) if x["book"] == b]; pick |= {keys[i] for i in rnd.sample(pool, k)}
        def rule(day, trig, m, t, closed, ctx, pick=pick):
            return "coin" if (day, m["book"], round(float(t["t_in"]))) in pick else None
        by, ref = AK.run(extra=rule); o = AK.score(by, ref); draws.append([o["all36"]["lost"], o["x"], bool(o["passes"]), bool(o["passes_strict"])])
    res = {"rule_touches_first_hand": {"per_book": per, "L_W_G": [sum(T[i]["cls"] == c for i in hit) for c in "LWG"]}, "rule": real, "draws": N,
           "chance_passes": sum(d[2] for d in draws), "chance_passes_strict": sum(d[3] for d in draws),
           "chance_as_much_money": sum(d[1] >= real["x"] for d in draws), "chance_as_few_losers": sum(d[0] <= real["lost"] for d in draws),
           "chance_both": sum(d[1] >= real["x"] and d[0] <= real["lost"] for d in draws),
           "chance_median_x": sorted(d[1] for d in draws)[N // 2], "chance_best_x": max(d[1] for d in draws), "chance_fewest_lost": min(d[0] for d in draws)}
    out[nm] = res; json.dump(out, open(p, "w"), indent=1)
    print(nm, json.dumps({k: v for k, v in res.items() if k != "rule"}), flush=True)
