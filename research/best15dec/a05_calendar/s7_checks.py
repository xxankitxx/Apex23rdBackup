from ck import *
from s2_helpers import theta_rule, dte_rule
from s4_tod import b_tod, hour_rule
import random, time
t0 = time.time(); rng = random.Random(1512); out = {}
K = ("noise_brk",); L = ("ts_c20_9y",)
if sys.argv[1] == "p":
    b0, b1, r1 = base()
    # placebo 2: six random Leader trades of plain B+G (not expiry day) refused, instead of the six that 'B line 15 before 11' adds
    pool = [(d, round(float(x["t_in"]))) for d in DAYS if band(d) != "exp" for x in b1[d] if x["src"] == "ts_c20_9y"]
    print("Leader trades in plain B+G off expiry days:", len(pool))
    res = []
    for i in range(45):
        s = set(rng.sample(pool, 6))
        by, ref = BK.run(F, both(BK.bg(), lambda d, tr, m, t, c, x: "P" if (d, round(float(t["t_in"]))) in s else None))
        o, _ = BK.summary(by, ref); res.append((o["all36"]["end_rs"], o["real_costs"]["end_rs"]))
    a = sorted(x[0] for x in res); rc = sorted(x[1] for x in res)
    out = {"draws": 45, "pool": len(pool), "all36_median": a[22], "all36_max": a[-1], "beat_plain_BG": sum(x > 3869237074 for x in a), "beat_C3_575cr": sum(x >= 5753600000 for x in a),
           "real_median": rc[22], "real_beat_C3_2.33cr": sum(x >= 23300000 for x in rc)}
    print(out); json.dump(out, open(os.path.join(HERE, "placebo2.json"), "w"), indent=1)
else:
    rows = []
    def lead_books(c):
        s = BK.CONDUCTORS[c]; return tuple(BK.leads_of(s, DAYS[0])) if not callable(s["lead"]) else ("ts_c20_9y", "c20_9s", "fx_c20_9y")
    for c in ("c9s", "cxe", "clock"):
        LB = lead_books(c)
        for nm, rule in (("no rule", None), ("plain B+G", BK.bg()),
                         ("C1 BG + Breakout off 6 days out", both(BK.bg(), dte_rule(6, K))),
                         ("C3 G + B line 15 before 11:00", both(G(), b_tod({"morning": 15.0}))),
                         ("C1+C3", both(G(), b_tod({"morning": 15.0}), dte_rule(6, K))),
                         ("C5 BG + lead book no entry after 14:00", both(BK.bg(), hour_rule(14, 16, LB)))):
            rows.append(row(nm, rule, c)); print(c, line(rows[-1]))
    store("res_s7_other_conductors.json", rows)
print(round(time.time() - t0), "s")
