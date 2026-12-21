from ck import *
import random, time
t0 = time.time(); rng = random.Random(15122026)
b0, b1, r1 = base(); out = {}
six = [d for d in DAYS if DTE[d] == 6]; others = [d for d in DAYS if DTE[d] != 6]
# placebo 1: the Breakout switched off on 6 random other days
res = []
for i in range(45):
    ds = set(rng.sample(others, 6))
    by, ref = BK.run(F, both(BK.bg(), lambda d, tr, m, t, c, x: "P" if m["book"] == "noise_brk" and d in ds else None))
    o, _ = BK.summary(by, ref); res.append((o["all36"]["end_rs"], o["real_costs"]["end_rs"], o["all36"]["lost"], o["all36"]["trades"]))
a = sorted(x[0] for x in res); rc = sorted(x[1] for x in res)
out["placebo_breakout_6_random_days"] = {"draws": len(res), "all36_median": a[len(a) // 2], "all36_max": a[-1], "all36_min": a[0],
    "beat_plain_BG_3869237074": sum(x > 3869237074 for x in a), "beat_C1_7474 cr": sum(x >= 7474000000 for x in a),
    "real_median": rc[len(rc) // 2], "real_beat_C1_2.45cr": sum(x >= 24500000 for x in rc), "real_beat_BG": sum(x > 22294437 for x in rc)}
print(out, round(time.time() - t0)); json.dump(out, open(os.path.join(HERE, "placebo1.json"), "w"), indent=1)
