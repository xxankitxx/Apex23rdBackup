import json, os
import rules as RU
from rk import AK, HERE
SET = {
    "crowd_A": (RU.A(), RU.A.__doc__),
    "crowd_B": (RU.B(), RU.B.__doc__),
    "crowd_C": (RU.C(), RU.C.__doc__),
    "crowd_D": (RU.D(), RU.D.__doc__),
    "crowd_AB": (RU.both(RU.A(), RU.B()), "A and B together"),
    "crowd_ABC": (RU.both(RU.A(), RU.B(), RU.C()), "A, B and C together"),
}
out = {}
for n, (r, how) in SET.items():
    by, ref = AK.run(extra=r); o = AK.score(by, ref); t2 = AK.two(extra=r); print(AK.line(n, o, t2)); AK.save(HERE, n, by, how, ref)
    a = o["all36"]
    out[n] = {"how": how, "lost": a["lost"], "trades": a["trades"], "lost_change": o["lost_change"], "end_rs": a["end_rs"], "x": o["x"], "x_first18": o["x_first18"], "x_last18": o["x_last18"],
              "x_live": o["x_live"], "x_nobig": o["x_nobig"], "x_costs": o["x_costs"], "deepest_fall_pct": a["deepest_fall_pct"], "refused_losers_small_big": o["extra_refused"],
              "days_better_worse_same": o["days"], "rests_on_trades": sum(o["extra_refused"]), "big_wins": [o["big_wins"], o["alpha_big_wins"]], "passes": o["passes"], "strict": o["passes_strict"],
              "dec14_15": {"lost": t2["lost"], "trades": t2["trades"], "end_rs": t2["end_rs"], "refused": [(x["day"], x["time"], x["book"], x["side"], x["ret_pct"], x["rule"]) for x in t2["refused"] if "crowd" in x["rule"]]}}
    print("   14-15 Dec refused:", out[n]["dec14_15"]["refused"])
json.dump(out, open(os.path.join(HERE, "final.json"), "w"), indent=1)
