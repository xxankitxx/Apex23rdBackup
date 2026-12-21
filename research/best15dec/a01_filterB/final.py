"""a01: saves the rule cards and summary.json."""
import akit as A, numpy as np, json, os
P = lambda who, reading, thr, low=True: {"who": who, "reading": reading, "thr": float(thr), "low": low}
HERE = A.HERE
BEST = [
 ("ref_today_four", None, "today's four, no extra rule"),
 ("ref_B_plus_G_1453", {"parts": [P("lead", "iv", A.BK.THR)]}, "plain B + G: Leader refused when its option's implied volatility is under 14.53; rule G as it is"),
 ("a01_line_15_0", {"parts": [P("lead", "iv", 15.0)]}, "filter B with the line at 15.0 (same result for any line from 14.95 to 15.15); rule G as it is"),
 ("a01_line_15_5", {"parts": [P("lead", "iv", 15.5)]}, "filter B with the line at 15.5: the most losers refused with no win of 20 %+ refused; rule G as it is"),
 ("a01_line_15_0_unless_vol_at_day_low", {"parts": [P("lead", "iv", 15.0), P("lead", "atm_day_pos", 0.02, False)], "mode": "and"}, "line 15.0, but the trade is let through when at-the-money volatility sits at the day's low so far (bottom 2 % of the day's range). RESTS ON 2 TRADES"),
 ("a01_line_15_0_or_hour_drop_1pt", {"parts": [P("lead", "iv", 15.0), P("lead", "d_iv_3600", -1.0)]}, "line 15.0, and the Leader is also refused when its option's implied volatility is a full point or more lower than 60 minutes earlier. REFUSES 2 WINS OF 20 %+; its gain over line 15.0 comes from two expiry days (9 Nov, 8 Dec)"),
 ("a01_far_from_expiry_dte_4_5", {"parts": [P("lead", "dte", 4.5, False)]}, "comparison only: no volatility line, the Leader is refused when expiry is more than 4.5 days away; rule G as it is. REFUSES 2 WINS OF 20 %+"),
]
tab = []; bys = {}
for name, v, how in BEST:
    if v is None:
        by, ref = A.BK.run(A.BK.CONDUCTORS["four"]); o, sc = A.BK.summary(by, ref, A.base()); o["f_refused"] = [0, 0, 0]
    else:
        v["name"] = name; o, sc, by, ref = A.go(v)
    A.BK.save(HERE, name, by, how, ref); bys[name] = sc
    a = o["all36"]; l = o["live10"]
    tab.append({"name": name, "how": how, "lost": a["lost"], "trades": a["trades"], "money_36_days": a["end_rs"], "deepest_fall_pct": a["deepest_fall_pct"], "live10": l["end_rs"], "live10_lost_trades": [l["lost"], l["trades"]],
                "first18": o["first18"]["end_rs"], "last18": o["last18"]["end_rs"], "without_two_big_days": o["no_big_days"]["end_rs"], "real_costs": o["real_costs"]["end_rs"],
                "days_better_worse_same_vs_four": o.get("days"), "refused_all_rules_losers_small_big": o["refused"], "refused_by_filter_losers_small_big": o["f_refused"]})
    print("%-38s L%3d/%3d Rs %15s fall %5.1f live %9s (%d/%d) f18 %11s l18 %11s nobig %12s costs %11s days %s ref %s f %s" % (name, a["lost"], a["trades"], format(a["end_rs"], ","), a["deepest_fall_pct"], format(l["end_rs"], ","), l["lost"], l["trades"],
          format(o["first18"]["end_rs"], ","), format(o["last18"]["end_rs"], ","), format(o["no_big_days"]["end_rs"], ","), format(o["real_costs"]["end_rs"], ","), o.get("days"), o["refused"], o["f_refused"]))
# days better / worse than plain B + G, and which days carry line 15.0's gain over B + G
pct = lambda sc: {r["day"]: r["day_pct"] for r in sc["day_by_day"]}
pb = pct(bys["ref_B_plus_G_1453"]); vsbg = {}
for name, _, _ in BEST[2:]:
    p = pct(bys[name]); d = [(float(np.log((1 + p[x] / 100) / (1 + pb[x] / 100))), x, pb[x], p[x]) for x in A.DAYS if abs(p[x] - pb[x]) > 1e-9]; d.sort(reverse=True)
    tot = sum(x[0] for x in d); vsbg[name] = {"days_better": sum(x[0] > 0 for x in d), "days_worse": sum(x[0] < 0 for x in d), "multiple": float(np.exp(tot)), "multiple_without_its_best_two_days": float(np.exp(tot - sum(x[0] for x in d[:2]))), "days": [[x[1], x[2], x[3]] for x in d]}
    print(name, "vs B+G: better", vsbg[name]["days_better"], "worse", vsbg[name]["days_worse"], "x%.2f" % vsbg[name]["multiple"], "without best two x%.2f" % vsbg[name]["multiple_without_its_best_two_days"], [(x[1][5:], x[2], x[3]) for x in d[:3]])
rows = [json.loads(l) for f in ("r1.jsonl", "r2.jsonl", "r3.jsonl") for l in open(os.path.join(HERE, f), encoding="utf-8")]
json.dump({"variants_tried_on_todays_four": len(rows), "other_conductor_runs": 36, "placebo_runs": 120, "best": tab, "vs_plain_B_plus_G": vsbg, "checks": json.load(open(os.path.join(HERE, "checks.json"))), "overlap_with_expiry_and_decay": json.load(open(os.path.join(HERE, "overlap.json"))),
           "everything_tried": rows}, open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
print(len(rows))
