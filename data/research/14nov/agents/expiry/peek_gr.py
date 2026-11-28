import json
for l in open(r"D:\ApexOptions\data\research\14nov\agents\gamma_rent\trials.jsonl", encoding="utf-8"):
    j = json.loads(l)
    for r in j["rows"]:
        if r["days"] == "expiry" and r.get("trades"):
            print(j["variant"][:40].ljust(40), r["split"], r["trades"], r.get("winners"), r.get("per_trade"), r.get("day_sum"), r.get("t"), r.get("pooled_gain"))
