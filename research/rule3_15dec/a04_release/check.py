"""unseen checks for the best rules + saves them.  py -3.13 check.py"""
import json, os, random, lib, sweep
from lib import R, K
ge, le, OR = sweep.ge, sweep.le, sweep.OR
S = json.load(open(sweep.OUT, encoding="utf-8")); VV = S["variants"]
out = {}
BEST = [("a04_fav30", "Rule 3 (family rests 60 min on the side that lost), lifted early once the future is 30+ points in the trade's favour compared with the second the loss was booked", dict(minutes=60, rel=ge("mv_out", 30))),
        ("a04_fav20", "Same, lifted at 20+ points in favour since the loss", dict(minutes=60, rel=ge("mv_out", 20))),
        ("a04_dayext10", "Rule 3, lifted early when the future is within 10 points of the day's high (call) or low (put) so far", dict(minutes=60, rel=le("from_ext", 10))),
        ("a04_past30", "Rule 3, lifted early once the future is 30+ points past the level where the losing trade was entered", dict(minutes=60, rel=ge("mv_in", 30))),
        ("a04_rest45_fav30", "Family rests 45 min on the side that lost, lifted at 30+ points in favour since the loss", dict(minutes=45, rel=ge("mv_out", 30))),
        ("a04_extend180_60against", "Rule 3, and the rest goes on (up to 180 min) while the future is 60+ points against that side since the loss. Fewer losers, less money: shown as the honest negative", dict(minutes=60, ext=le("mv_out", -60), ext_max=180))]
base_by, base_ref = R.run(R.rest_rule()); base = K.evaluate(base_by); bd = {x["day"]: x for x in base["day_by_day"]}
print(lib.show("plain rule 3", lib.figures(base_by, base_ref)))
for name, how, kw in BEST:
    log = []; by, ref = R.run(lib.make_rule(log=log, **kw)); sc = R.save(lib.HERE, name, by, how, ref); r = lib.figures(by, ref)
    diff = [(x["day"], x["day_pct"], bd[x["day"]]["day_pct"]) for x in sc["day_by_day"] if abs(x["day_pct"] - bd[x["day"]]["day_pct"]) > 1e-9]
    r["days_better_than_plain_rule3"] = sum(a > b for _, a, b in diff); r["days_worse_than_plain_rule3"] = sum(a < b for _, a, b in diff); r["days_changed"] = diff
    r["released"] = [{k: (round(v, 1) if isinstance(v, float) else v) for k, v in o.items()} for o in log if o["what"] != "rest"]
    # drop the single best changed day: is the gain one day?
    out[name] = r; print(lib.show(name, r), "| vs plain rule 3: days +%d -%d" % (r["days_better_than_plain_rule3"], r["days_worse_than_plain_rule3"]))
    for d, a, b in diff: print(f"      {d} day {a:+.1f}% (plain rule 3 {b:+.1f}%)")
    for o in r["released"]: print(f"      {o['what']} {o['day']} {o['book']} {o['side']} trade {o['ret']:+.1f}%  mins {o['mins']} fav {o['mv_out']} past {o['mv_in']} ext {o['from_ext']}")

# 1. choose on one half, read the other (all variants, then the 60-min early-release family)
def pick(pool, on, read):
    top = max(pool, key=lambda n: VV[n][on]); rk = sorted(pool, key=lambda n: -VV[n][read]).index(top) + 1
    return {"chosen": top, on: VV[top][on], read: VV[top][read], "plain_rule3_" + read: VV["plain rest 60 side"][read], "rank_on_" + read: rk, "of": len(pool)}
allv = list(VV); fam60 = [n for n in VV if n.startswith("rest 60, lifted")]; favs = [n for n in VV if "in favour since the loss" in n and "AND" not in n and " OR " not in n and "after" not in n]
out["choose_on_half"] = {"all_first_to_last": pick(allv, "first18", "last18"), "all_last_to_first": pick(allv, "last18", "first18"),
                         "rel60_first_to_last": pick(fam60, "first18", "last18"), "rel60_last_to_first": pick(fam60, "last18", "first18")}
for k, v in out["choose_on_half"].items(): print(k, v)
# how many of the 60-min early-release variants beat plain rule 3 on each window
p = VV["plain rest 60 side"]; ch = [n for n in fam60 if VV[n]["released"] > 0]
out["rel60_vs_plain"] = {w: {"better": sum(VV[n][w] > p[w] for n in ch), "same": sum(VV[n][w] == p[w] for n in ch), "worse": sum(VV[n][w] < p[w] for n in ch), "of": len(ch)} for w in ("all36", "first18", "last18", "live10", "no_big", "costs")}
print("60-min release variants that changed anything, vs plain rule 3:", out["rel60_vs_plain"])
# the same release at other rest lengths (more cases)
out["fav_release_by_rest_length"] = {m: {"plain": VV[f"plain rest {m} side"]["all36"], **{x: VV[f"rest {m}, lifted if index {x}+ pts in favour since the loss"]["all36"] for x in (20, 30)}} for m in (30, 60, 90, 120, 400)}
print(out["fav_release_by_rest_length"])
# 2. placebo: lift the rest for a random 5 in 19 of the rested signals
vals = []
for seed in range(120):
    rnd = random.Random(seed); by, ref = R.run(lib.make_rule(60, rel=lambda o: rnd.random() < 5 / 19.0)); a = K.evaluate(by)["all36"]; vals.append((a["end_rs"], a["lost"], a["trades"]))
vals.sort(); n = len(vals)
out["placebo_random_release"] = {"runs": n, "median_rs": vals[n // 2][0], "best_rs": vals[-1][0], "worst_rs": vals[0][0], "runs_at_or_above_fav30": sum(v[0] >= out["a04_fav30"]["all36"] for v in vals),
                                 "runs_above_plain_rule3": sum(v[0] > p["all36"] for v in vals), "median_lost": sorted(v[1] for v in vals)[n // 2]}
print("placebo", out["placebo_random_release"])
# 3. other accounts (shadow policies): plain rule 3 against fav30 / fav20
acc = {}
for nm, pol in R.ACCTS:
    try:
        row = {}
        for tag, rl in (("no_rule", None), ("plain", R.rest_rule()), ("fav30", lib.make_rule(60, rel=ge("mv_out", 30))), ("dayext10", lib.make_rule(60, rel=le("from_ext", 10)))):
            by, ref = R.run(rl, policy=pol); a = K.evaluate(by)["all36"]; row[tag] = [a["end_rs"], a["lost"], a["trades"]]
        acc[nm] = row
    except Exception as ex:
        acc[nm] = {"error": repr(ex)[:120]}
out["other_accounts"] = acc
ok = [v for v in acc.values() if "error" not in v]
out["other_accounts_count"] = {"accounts": len(ok), "fav30_better_than_plain": sum(v["fav30"][0] > v["plain"][0] for v in ok), "fav30_worse": sum(v["fav30"][0] < v["plain"][0] for v in ok),
                               "dayext10_better_than_plain": sum(v["dayext10"][0] > v["plain"][0] for v in ok), "dayext10_worse": sum(v["dayext10"][0] < v["plain"][0] for v in ok)}
print(out["other_accounts_count"])
for k, v in acc.items(): print("  ", k, v if "error" in v else {t: f"{x[0]/1e7:.2f}cr L{x[1]}/{x[2]}" for t, x in v.items()})
S["checks"] = out; S["saved_rules"] = [b[0] + ".json" for b in BEST]; S["count"] = len(VV)
json.dump(S, open(sweep.OUT, "w", encoding="utf-8"), indent=1, default=str)
