"""Row 9: why was the 23 Dec 14:16:55 winner never graded? Reads the evidence line by line, text filter first."""
import json, collections
c = collections.Counter(); n = 0; why = collections.Counter(); sizes = collections.Counter()
with open("data/evidence/2026-12-23.jsonl", encoding="utf-8") as f:
    for line in f:
        i = line.find('"at":'); 
        try: at = float(line[i+5:i+22].split(",")[0])
        except ValueError: continue
        if not 1798015610 <= at <= 1798015900: continue          # 14:16:50 to 14:21:40
        r = json.loads(line)
        if not r.get("trade"): continue
        net, cov, score, grade, ess, pend = r["reading"][:6]
        n += 1
        allsix = all((d[1] or 0) > 0 for d in r["detail"])
        c["graded" if score is not None else "no number"] += 1
        c["all six"] += allsix
        c[("cover 75", cov >= 75, "size+flow test", ess, "AVWAP wait", pend)] += 1
        sizes[str(r["dials"][2])[:90]] += 1
print(n, dict(c)); print(sizes.most_common(6))
