"""coin toss: the same number of refusals drawn at random among the same book's (alpha) trades, 40 draws. Resumable."""
from core import *
import random
CAND = json.load(open(os.path.join(HERE, os.environ.get("C_LIST", "coin_list.json"))))   # {label: spec}
OUT = os.path.join(HERE, "coin_runs.json"); done = json.load(open(OUT)) if os.path.exists(OUT) else {}
N = 40; t0 = time.time(); left = 0
def specs(s): return s[1] if s[0] == "any" else [s]
for lab, s in CAND.items():
    d = done.setdefault(lab, {"draws": []})
    if "rule" not in d:
        rule = any_of(*[mk(*x) for x in specs(s)]); rec, *_ = full(rule, lab, two=False); d["rule"] = rec
    pools = []
    for x in specs(s):
        pool = [i for i, r in enumerate(ROWS) if r["book"] in GROUPS[x[0]]]; pools.append((pool, len(sset(*x))))
    d["n"] = [p[1] for p in pools]
    while len(d["draws"]) < N:
        if time.time() - t0 > float(os.environ.get("B_SECS", "60")): left += 1; break
        rnd = random.Random(1000 + len(d["draws"])); pick = set()
        for pool, n in pools:
            avail = [i for i in pool if i not in pick]; pick |= set(rnd.sample(avail, min(n, len(avail))))
        keys = {(ROWS[i]["day"], ROWS[i]["book"], round(float(ROWS[i]["t_in"]))) for i in pick}
        def rr(day, trig, m, t, closed, ctx, keys=keys):
            return "coin" if (day, m["book"], round(float(t["t_in"]))) in keys else None
        by, ref = AK.run(extra=rr); o = AK.score(by, ref)
        d["draws"].append([o["all36"]["lost"], o["x"], bool(o["passes"]), bool(o["passes_strict"]), o["big_wins"]])
    if len(d["draws"]) >= N:
        R = d["rule"]; dr = d["draws"]
        d["sum"] = {"draws": len(dr), "chance_money_as_good": sum(x[1] >= R["x"] for x in dr), "chance_losers_as_few": sum(x[0] <= R["lost"] for x in dr), "chance_both": sum(x[1] >= R["x"] and x[0] <= R["lost"] for x in dr),
                    "chance_passes": sum(x[2] for x in dr), "chance_strict": sum(x[3] for x in dr), "median_x": float(np.median([x[1] for x in dr])), "median_lost": float(np.median([x[0] for x in dr]))}
        print(lab, d["n"], "rule L", R["lost"], "x", R["x"], d["sum"])
json.dump(done, open(OUT, "w"), indent=0); print("left", left)
