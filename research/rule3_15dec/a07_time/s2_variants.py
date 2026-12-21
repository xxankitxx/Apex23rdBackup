"""stage 2: rule 3 switched on only in certain hours / day kinds, and rest lengths that differ by part of day and by day kind."""
import json, time, itertools, sys
from a07 import *
t0 = time.time(); rows = []
def add(group, name, r):
    by, ref, sc = score(r); x = row(name, sc, ref); x["group"] = group; rows.append(x); return x
which = sys.argv[1]
if which == "a":
    add("base", "four, no rule", None); add("base", "rule3 side 60", rule(60)); add("base", "rule3 either 60", rule(60, same_side=False))
    edges = [9.25, 10, 11, 12, 13, 14, 15.5]
    for i, j in itertools.combinations(range(len(edges)), 2):
        a, b = edges[i], edges[j]
        add("window_signal", f"on only for signals {a}-{b}", rule(60, on=lambda d, x, trig, t, a=a, b=b: a <= hr(trig) < b))
        add("window_loss", f"on only for losses booked {a}-{b}", rule(60, on=lambda d, x, trig, t, a=a, b=b: a <= hr(x["t_out"]) < b))
        add("window_signal_either", f"either side, signals {a}-{b}", rule(60, same_side=False, on=lambda d, x, trig, t, a=a, b=b: a <= hr(trig) < b))
        add("window_off", f"on except signals {a}-{b}", rule(60, on=lambda d, x, trig, t, a=a, b=b: not (a <= hr(trig) < b)))
    for ss in (True, False):
        s = "side" if ss else "either"
        add("expiry", f"{s}: expiry days only", rule(60, same_side=ss, on=lambda d, x, trig, t: d in EXP))
        add("expiry", f"{s}: other days only", rule(60, same_side=ss, on=lambda d, x, trig, t: d not in EXP))
    for key in ("er", "er60"):
        for thr in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
            add("trend", f"on only when {key} >= {thr} (trending)", rule(60, on=lambda d, x, trig, t, key=key, thr=thr: kind(d, trig)[key] >= thr))
            add("trend", f"on only when {key} < {thr} (range)", rule(60, on=lambda d, x, trig, t, key=key, thr=thr: kind(d, trig)[key] < thr))
    sg = lambda t: 1 if t["rr"] == "CE" else -1
    for thr in (0.0, 0.1, 0.2, 0.3, 0.5):
        add("direction", f"on only when signal is against the day's move by > {thr} %", rule(60, on=lambda d, x, trig, t, thr=thr: sg(t) * kind(d, trig)["move_pct"] < -thr))
        add("direction", f"on only when signal is with the day's move by > {thr} %", rule(60, on=lambda d, x, trig, t, thr=thr: sg(t) * kind(d, trig)["move_pct"] > thr))
        add("direction", f"on unless signal is with the day's move by > {thr} %", rule(60, on=lambda d, x, trig, t, thr=thr: not sg(t) * kind(d, trig)["move_pct"] > thr))
    for thr in (10, 20, 30):
        add("direction", f"on only when signal is against the last hour's move by > {thr} pts", rule(60, on=lambda d, x, trig, t, thr=thr: sg(t) * kind(d, trig)["mv60"] < -thr))
        add("direction", f"on unless signal is with the last hour's move by > {thr} pts", rule(60, on=lambda d, x, trig, t, thr=thr: not sg(t) * kind(d, trig)["mv60"] > thr))
    for thr in (0.6, 0.8, 1.0, 1.2):
        add("range_size", f"on only when the day's range so far < {thr} %", rule(60, on=lambda d, x, trig, t, thr=thr: kind(d, trig)["rng_pct"] < thr))
        add("range_size", f"on only when the day's range so far >= {thr} %", rule(60, on=lambda d, x, trig, t, thr=thr: kind(d, trig)["rng_pct"] >= thr))
if which == "b":
    M = (0, 30, 45, 60, 90, 120)
    for a, b, c in itertools.product(M, M, M):
        mm = {"morning": a, "midday": b, "afternoon": c}
        add("minutes_by_part", f"rest by time of loss: morning {a} / midday {b} / afternoon {c}", rule(lambda d, x, trig, mm=mm: mm[part(x["t_out"])]))
if which == "c":
    M = (0, 30, 45, 60, 90, 120)
    for a, b in itertools.product(M, M):
        add("minutes_by_expiry", f"rest: expiry days {a} / other days {b}", rule(lambda d, x, trig, a=a, b=b: a if d in EXP else b))
        add("minutes_by_trend", f"rest: trending (er>=0.5 at the loss) {a} / range {b}", rule(lambda d, x, trig, a=a, b=b: a if kind(d, x["t_out"])["er"] >= 0.5 else b))
    for a, b in itertools.product(M, M):
        add("minutes_by_family", f"rest: Leader {a} / others {b}", rule(lambda d, x, trig, a=a, b=b: a if R.fam(x["src"]) == "Leader" else b))
    for m in (15, 20, 30, 45, 60, 75, 90, 120, 180):
        add("minutes_flat", f"rest {m} everywhere", rule(m))
for x in rows[:3]: print(show(x))
print(len(rows), "variants,", round(time.time() - t0, 1), "s")
json.dump(rows, open(os.path.join(HERE, f"s2_{which}.json"), "w"), indent=1, default=float)
