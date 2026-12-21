"""coin toss: the same number of refusals, drawn at random among the same book's alpha trades."""
import json, os, random, collections
import crowd as CR
from rk import cond, mk, FAMS
AK = CR.AK
RULES = {
    "B": (None, lambda f: f["fam"] == "Pullback" and f["l15_all_s"] >= 22, ("Pullback",)),
    "C": (None, lambda f: f["fam"] == "noise_brk" and f["n60_fade_s"] >= 2 and f["avg60_fade_s"] >= 0.0, ("noise_brk",)),
    "ABC": (None, lambda f: (f["fam"] in ("Leader", "noise_brk") and f["n60_all_s"] >= 10 and f["wr60_all_s"] >= 0.67) or (f["fam"] == "Pullback" and f["l15_all_s"] >= 22)
            or (f["fam"] == "noise_brk" and f["n60_fade_s"] >= 2 and f["avg60_fade_s"] >= 0.0), ("Leader", "noise_brk", "Pullback")),
    "A": (mk(cond("wr60_all_s", ">=", 0.67, ("n60_all_s", 10)), "LN"), lambda f: f["n60_all_s"] >= 10 and f["wr60_all_s"] >= 0.67, ("Leader", "noise_brk")),
}
def toss(name, seed0, n):
    rule, c, fams = RULES[name]; rows = CR.collect()
    hit = collections.Counter(r["book"] for r in rows if r["fam"] in fams and c(r))
    pool = collections.defaultdict(list)
    for r in rows: pool[r["book"]].append((r["day"], r["book"], round(float(r["t_in"]))))
    out = []
    for s in range(seed0, seed0 + n):
        rnd = random.Random(s); pick = set()
        for b, k in hit.items(): pick |= set(rnd.sample(pool[b], k))
        ex = lambda day, trig, m, t, closed, ctx: "coin" if (day, m["book"], round(float(t["t_in"]))) in pick else None
        by, ref = AK.run(extra=ex); o = AK.score(by, ref)
        out.append({"seed": s, "lost": o["all36"]["lost"], "x": o["x"], "passes": o["passes"], "strict": o["passes_strict"], "ref": o["extra_refused"]})
    p = f"coin_{name}.json"; old = json.load(open(p)) if os.path.exists(p) else {"hits": dict(hit), "draws": []}
    old["draws"] = [d for d in old["draws"] if not seed0 <= d["seed"] < seed0 + n] + out; json.dump(old, open(p, "w"), indent=1)
    d = old["draws"]; print(name, "refusals by book", dict(hit), "draws", len(d), "pass", sum(x["passes"] for x in d), "strict", sum(x["strict"] for x in d),
                            "best x", max(x["x"] for x in d), "fewest lost", min(x["lost"] for x in d), "median x", sorted(x["x"] for x in d)[len(d) // 2])
if __name__ == "__main__":
    toss(os.environ["RULE"], int(os.environ["SEED"]), int(os.environ.get("N", 22)))
