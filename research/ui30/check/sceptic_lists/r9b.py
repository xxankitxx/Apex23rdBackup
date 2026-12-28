import json, collections
q = collections.defaultdict(list); names = None; covs = []; nets = []; g = collections.Counter()
with open("data/evidence/2026-12-23.jsonl", encoding="utf-8") as f:
    for line in f:
        i = line.find('"at":')
        try: at = float(line[i+5:i+22].split(",")[0])
        except ValueError: continue
        if not 1798015610 <= at <= 1798015900: continue
        r = json.loads(line)
        if not r.get("trade"): continue
        covs.append(r["reading"][1]); nets.append(r["reading"][0]); g[str(r["reading"][3])] += 1
        for k, d in enumerate(r["detail"]): q[(k, d[0])].append(d[1] or 0)
covs.sort(); print("coverage min/median/max", covs[0], covs[len(covs)//2], covs[-1], "n", len(covs)); print("grade", dict(g))
for k, v in q.items():
    v2 = sorted(v); print("row", k[0], "budget", k[1], "quality median", round(v2[len(v2)//2], 3), "min", round(v2[0], 3), "full share", round(sum(x >= .99 for x in v)/len(v), 2))
