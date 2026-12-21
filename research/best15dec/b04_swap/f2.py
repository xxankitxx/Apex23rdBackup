"""Finalist 2 in detail: Edge signals 11:00-13:00 are not taken; fade_switch may trade the opposite side within 15 minutes after such an Edge paper entry.
PART=detail prints the changed trades; PART=coinK (K=0,1,2) runs 14 coin-toss draws: 8 of Edge's account trades drawn at random are treated the same way."""
from lib import *
import random
Z = "fade_switch"; part = os.environ.get("PART", "detail"); A = AK.alpha()
if part == "detail":
    rule = based(multi(["edge_1113"], Z, "opp", 15, refuse=["edge_1113"])); sp = AK.spec_with(Z)
    by, ref = AK.run(base=rule, spec=sp); o = AK.score(by, ref); t2 = AK.two(base=rule, spec=sp); print(AK.line("swap edge_1113 > fade_switch opp15", o, t2))
    key = lambda x: (x["src"], round(float(x["t_in"]))); ch = []
    for d in AK.K.DAYS:
        a = {key(x): x for x in A["by"][d]}; n = {key(x): x for x in by[d]}
        for k in sorted(set(a) ^ set(n), key=lambda k: k[1]):
            z = a.get(k) or n.get(k); ch.append(dict(day=d, book=k[0], side=z["rr"], hour=round(hr(z), 2), ret=round(100 * (z["exit"] / z["entry"] - 1), 1), where="alpha only" if k in a else "new only"))
    for c in ch: print(c)
    g = lambda w, b=None: [c for c in ch if c["where"] == w and (b is None or c["book"] == b)]
    print("alpha-only trades", len(g("alpha only")), "lost", sum(c["ret"] <= 0 for c in g("alpha only")), "| new-only", len(g("new only")), "lost", sum(c["ret"] <= 0 for c in g("new only")),
          "| fade trades", len(g("new only", Z)), "lost", sum(c["ret"] <= 0 for c in g("new only", Z)), "sum", round(sum(c["ret"] for c in g("new only", Z)), 1))
    print("new refusals:", [(r["day"], r["time"], r["book"], r["ret_pct"], r["rule"][:20]) for r in ref if (r["day"], r["time"], r["book"]) not in A["keys"]])
    json.dump(dict(changes=ch, score=brief("swap_edge1113_fade15", o, t2)), open(os.path.join(HERE, "f2_detail.json"), "w"), indent=1)
else:
    k = int(part[-1]); pool = [(d, round(float(x["t_in"]))) for d in AK.K.DAYS for x in A["by"][d] if x["src"] == "apex_edge"]; rnd = random.Random(7700 + k); res = []
    for i in range(14):
        S = set(rnd.sample(pool, 8)); cond = lambda d, t, S=S: (d, round(float(t["t_in"]))) in S
        rule = based(multi([("apex_edge", cond)], Z, "opp", 15, refuse=[("apex_edge", cond)]))
        by, ref = AK.run(base=rule, spec=AK.spec_with(Z)); o = AK.score(by, ref); res.append((o["lost_change"], o["x"], o["passes"], o["passes_strict"])); print(res[-1], flush=True)
    json.dump(res, open(os.path.join(HERE, f"f2_coin_{k}.json"), "w"))
