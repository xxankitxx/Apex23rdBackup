"""saves the finalists (with day_by_day and ledger) and summary.json (everything tried)."""
import json, os, statistics, a6
R = a6.R; E = a6.EOD
FIN = [
 ("fam2_30_all", {"fp": {"k": 2, "mins": 30}}, "When the account's last two trades both lost and both came from the same family, no book takes a trade for 30 minutes (counted from the second loss)."),
 ("leader_side_60_plus_fam2_30", {"side": True, "sched": [60], "fams": ["Leader"], "fp": {"k": 2, "mins": 30}}, "Rule 3 (side that lost, 60 min) kept for the Leader only, plus: two losses in a row by one family -> every book rests 30 minutes."),
 ("leader_side_60", {"side": True, "sched": [60], "fams": ["Leader"]}, "Rule 3 (side that lost, 60 min) for the Leader family only; the other three books never rest."),
 ("side_60_first_loss_only", {"side": True, "sched": [60, 0]}, "Rule 3 (side that lost, 60 min) only after the family's FIRST loss on that side today; later losses bring no rest."),
 ("rule3_side_60_reference", {"side": True, "sched": [60]}, "Today's rule 3, side that lost, 60 minutes after every loss (the reference)."),
 ("escalate_30_60_restofday", {"side": True, "sched": [30, 60, E]}, "Growing rests per family and side: 30 min after the 1st loss today, 60 after the 2nd, rest of the day after the 3rd."),
]
rows = []
for nm, sp, how in FIN:
    by, ref = R.run(a6.make(sp)); sc = R.save(a6.HERE, nm, by, how, ref); r = a6.score(nm, sp, by, ref); r["how"] = how
    r["worst_day_pct"] = sc["all36"].get("worst_day_pct"); r["down_days"] = sc["all36"].get("down_days"); rows.append(r); print(a6.show(r))
d = a6.done(); oa = json.load(open(os.path.join(a6.HERE, "check_other_accounts.json")))
acc = {}
for nm in next(iter(oa.values())):
    if nm == "no rule": continue
    xs = [v[nm]["x_base"] for v in oa.values()]
    acc[nm] = {"accounts": len(xs), "better_than_that_account_without_the_rule": sum(x > 1.0001 for x in xs), "worse": sum(x < 0.9999 for x in xs), "median_multiple": statistics.median(xs), "lowest_multiple": min(xs)}
    print(nm[:50], acc[nm])
S = {"date": "2026-12-15", "agent": "a06 counts and escalation", "variants_tried": len(d) - 1, "distinct_outcomes": len({(r["all36"]["end"], r["all36"]["trades"], r["ref_losers"], r["ref_winners"]) for r in d.values()}) - 1,
     "plus": "200 + 150 random-refusal placebo runs and 7 rules x 33 accounts are not in the count",
     "base": d["base_no_rule"], "finalists": rows, "other_accounts": acc,
     "halves": json.load(open(os.path.join(a6.HERE, "check_halves.json"))), "placebo_11": json.load(open(os.path.join(a6.HERE, "check_placebo_11.json"))), "placebo_19": json.load(open(os.path.join(a6.HERE, "check_placebo_19.json"))),
     "why_pause_plus_rule3_is_worse": "The account pause is two rules in one. Two losses in a row by ONE family: pausing is good (alone Rs 223.9 cr, refused 11 losers, 0 winners). Two losses in a row by DIFFERENT families: pausing is bad (alone Rs 14.2 cr, refused 7 losers and 6 winners, among them +91 % and +19.8 % on 26 Oct and +38.9 % on 30 Oct). Rule 3 already covers most of the good half, so adding the pause to rule 3 adds only the bad half: rule 3 + different-families pause = Rs 42.5 cr, the same figure as rule 3 + the whole pause. See why_combination.json.",
     "all": sorted(d.values(), key=lambda r: -r["all36"]["end"])}
json.dump(S, open(os.path.join(a6.HERE, "summary.json"), "w", encoding="utf-8"), indent=1)
print("variants", S["variants_tried"], "distinct", S["distinct_outcomes"])
