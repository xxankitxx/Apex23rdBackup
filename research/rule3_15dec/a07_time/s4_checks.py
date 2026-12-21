"""stage 4: neighbours of the 13:00 cut, shadow accounts, placebo, leave-a-day-out, either-side refusal table, all-books check."""
import json, time, itertools, sys, random, hashlib, collections
from a07 import *
t0 = time.time(); which = sys.argv[1]; out = {}
before = lambda c: (lambda d, x, trig, t: hr(trig) < c)
if which == "a":
    rows = []
    for m, c in itertools.product((30, 45, 60, 90, 120), (11.5, 12, 12.5, 13, 13.5, 14, 15.5)):
        by, ref, sc = score(rule(m, on=before(c))); x = row(f"rest {m} min, signals before {c}", sc, ref); x["group"] = "cut_x_minutes"; rows.append(x); print(show(x))
    for c in (12, 13, 14):
        for e in (True, False):
            nm = f"before {c} on {'expiry' if e else 'other'} days only"
            by, ref, sc = score(rule(60, on=lambda d, x, trig, t, c=c, e=e: hr(trig) < c and ((d in EXP) == e))); x = row(nm, sc, ref); x["group"] = "cut_x_expiry"; rows.append(x); print(show(x))
        nm = f"expiry all day, other days before {c}"
        by, ref, sc = score(rule(60, on=lambda d, x, trig, t, c=c: d in EXP or hr(trig) < c)); x = row(nm, sc, ref); x["group"] = "cut_x_expiry"; rows.append(x); print(show(x))
    # rest ends at a clock time: the rest never reaches past 13:00
    for c in (12.5, 13, 13.5):
        for m in (60, 90):
            by, ref, sc = score(rule(m, on=lambda d, x, trig, t, c=c: hr(x["t_out"]) < c - 1.0 or hr(trig) < c)); x = row(f"rest {m}; losses after {c-1} rest only until {c}", sc, ref); x["group"] = "cut_x_minutes"; rows.append(x); print(show(x))
    out = rows
if which == "b":
    cands = {"four": None, "rule3 side 60": rule(60), "before 13:00": rule(60, on=before(13)), "before 14:00": rule(60, on=before(14)), "rest 90 before 12:00": rule(90, on=before(12)), "expiry days only": rule(60, on=lambda d, x, trig, t: d in EXP),
             "unless with last hour >20": rule(60, on=lambda d, x, trig, t: not (1 if t["rr"] == "CE" else -1) * kind(d, trig)["mv60"] > 20)}
    res = {}
    for an, pol in R.ACCTS:
        for cn, r in cands.items():
            try:
                by, ref, sc = score(r, policy=pol)
            except Exception as e:
                print(an, pol, "failed", repr(e)[:80]); break
            x = row(f"{an} | {cn}", sc, ref); res[f"{an}|{cn}"] = x; print(show(x))
    out = res
if which == "c":
    # placebo: the plain rule with each loss's rest switched on by a coin (p = 15/19, the share the 13:00 cut keeps); 300 coins
    vals = []
    for seed in range(300):
        def on(d, x, trig, t, seed=seed):
            h = hashlib.md5(f"{seed}|{d}|{x['t_out']}|{t['t_in']}".encode()).digest()[0] / 255.0
            return h < 15.0 / 19.0
        by, ref, sc = score(rule(60, on=on)); vals.append([sc["all36"]["end_rs"], sc["first18"]["end_rs"], sc["last18"]["end_rs"], sc["live10"]["end_rs"], sc["all36"]["lost"], sc["all36"]["trades"]])
    v = np.array(vals, float); A = {"all36": 2327200000, "first18": 6454000, "last18": 35100000, "live10": 395000}
    by, ref, sc = score(rule(60, on=before(13))); A = {"all36": sc["all36"]["end_rs"], "first18": sc["first18"]["end_rs"], "last18": sc["last18"]["end_rs"], "live10": sc["live10"]["end_rs"]}
    out = {"n": 300, "p_keep": 15 / 19}
    for i, k in enumerate(("all36", "first18", "last18", "live10")):
        out[k] = {"placebo_median": float(np.median(v[:, i])), "placebo_p10": float(np.percentile(v[:, i], 10)), "placebo_p90": float(np.percentile(v[:, i], 90)), "placebo_max": float(v[:, i].max()),
                  "before_13": A[k], "share_of_placebos_at_or_above_before_13": float((v[:, i] >= A[k]).mean())}
        print(k, {a: (cr(b) if b > 1000 else b) for a, b in out[k].items()})
if which == "d":
    # leave one day out: money without each day, for plain and the 13:00 cut (day returns multiplied)
    def walk(sc, skip=()):
        m = 1e5
        for x in sc["day_by_day"]:
            if x["day"] not in skip: m *= 1 + x["day_pct"] / 100.0
        return m
    _, _, s0 = score(None); _, r3, s3 = score(rule(60)); _, rA, sA = score(rule(60, on=before(13))); _, rE, sE = score(rule(60, on=lambda d, x, trig, t: d in EXP))
    print("approx walk (no lot rounding):", cr(walk(s0)), cr(walk(s3)), cr(walk(sA)), cr(walk(sE)))
    res = {}
    for skip in ((), ("2026-11-06",), ("2026-12-11",), ("2026-11-06", "2026-12-11"), BIG, BIG + ("2026-11-06", "2026-12-11")):
        res[",".join(skip) or "none"] = {"four": walk(s0, skip), "rule3": walk(s3, skip), "before13": walk(sA, skip), "expiry_only": walk(sE, skip)}
        print("without", skip, {k: cr(v) for k, v in res[",".join(skip) or "none"].items()})
    # day by day where the three differ (tolerance 0.3 points)
    d0 = {x["day"]: x for x in s0["day_by_day"]}; d3 = {x["day"]: x for x in s3["day_by_day"]}; dA = {x["day"]: x for x in sA["day_by_day"]}; dE = {x["day"]: x for x in sE["day_by_day"]}
    tab = []
    for d in K.DAYS:
        tab.append({"day": d, "expiry": d in EXP, "four": d0[d]["day_pct"], "rule3": d3[d]["day_pct"], "before13": dA[d]["day_pct"], "expiry_only": dE[d]["day_pct"]})
        if max(abs(d3[d]["day_pct"] - d0[d]["day_pct"]), abs(dA[d]["day_pct"] - d0[d]["day_pct"])) > 0.3:
            print(d, "exp" if d in EXP else "   ", "four", d0[d]["day_pct"], "rule3", d3[d]["day_pct"], "before13", dA[d]["day_pct"], "expiry_only", dE[d]["day_pct"])
    cnt = lambda dd: (sum(dd[d]["day_pct"] > d0[d]["day_pct"] + 0.3 for d in K.DAYS), sum(dd[d]["day_pct"] < d0[d]["day_pct"] - 0.3 for d in K.DAYS))
    print("days better/worse than four by more than 0.3 points: rule3", cnt(d3), "before13", cnt(dA), "expiry_only", cnt(dE))
    out = {"leave_out": res, "days": tab, "real_days_better_worse": {"rule3": cnt(d3), "before13": cnt(dA), "expiry_only": cnt(dE)}}
if which == "e":
    # every book alone (120 books, 44,177 trades): the trade that follows the book's own same-side loss within 60 minutes, against all its other trades
    data = R.L.C.load(); g = collections.defaultdict(lambda: [0, 0, 0.0]); nb = set()
    def bump(k, t):
        c = g[k]; c[0] += 1; c[1] += float(t["exit"]) <= float(t["entry"]); c[2] += 100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0)
    for d in K.DAYS:
        for b, tr in data[d]["books"].items():
            tr = sorted(tr, key=lambda t: t["t_in"]); nb.add(b)
            for i, t in enumerate(tr):
                trig = float(t.get("trigger_t") or t["t_in"])
                aft = any(float(x["t_out"]) <= trig < float(x["t_out"]) + 3600 and float(x["exit"]) <= float(x["entry"]) and x["rr"] == t["rr"] for x in tr[:i])
                a = "after own loss" if aft else "other trades"
                kd = kind(d, trig); sd = 1 if t["rr"] == "CE" else -1
                for k in (("all", a), ("part " + part(trig), a), ("hour %02d" % int(hr(trig)), a), ("expiry" if d in EXP else "other day", a), ("trending er>=0.5" if kd["er"] >= 0.5 else "range er<0.5", a),
                          ("with day's move" if sd * kd["move_pct"] > 0 else "against day's move", a), ("big two days" if d in BIG else "34 other days", a)):
                    bump(k, t)
    res = {}
    for k in sorted(g):
        c = g[k]; res[f"{k[0]} | {k[1]}"] = {"trades": c[0], "lost": c[1], "lost_pct": round(100.0 * c[1] / c[0], 1), "avg_ret_pct": round(c[2] / c[0], 2)}
        print(f"{k[0]:<22} {k[1]:<15} trades {c[0]:>6} lost {100.0 * c[1] / c[0]:5.1f} %  average return {c[2] / c[0]:6.2f} %")
    print(len(nb), "books")
    out = res
print(round(time.time() - t0, 1), "s")
json.dump(out, open(os.path.join(HERE, f"s4_{which}.json"), "w"), indent=1, default=float)
