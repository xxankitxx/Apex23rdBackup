"""stage 5: save the rules put forward (R.save: day_by_day + ledger + refused) and summary.json with everything tried."""
import json, time
from a07 import *
before = lambda c: (lambda d, x, trig, t: hr(trig) < c)
F = [("r3_side_60_reference", rule(60), "rule 3 as tested on 15 Dec: after a loss the family gives no trade on the side that lost for 60 minutes, all day, every day"),
     ("r3_before_1300", rule(60, on=before(13)), "rule 3 (side that lost, 60 min) applied only to signals before 13:00; from 13:00 no rest"),
     ("r3_before_1400", rule(60, on=before(14)), "rule 3 (side that lost, 60 min) applied only to signals before 14:00; from 14:00 no rest"),
     ("r3_expiry_days_only", rule(60, on=lambda d, x, trig, t: d in EXP), "rule 3 (side that lost, 60 min) on expiry days only"),
     ("r3_rest90_before_1200", rule(90, on=before(12)), "rest 90 minutes on the side that lost, applied only to signals before 12:00 (top money, NOT stable: see summary)"),
     ("r3_unless_with_last_hour", rule(60, on=lambda d, x, trig, t: not (1 if t["rr"] == "CE" else -1) * kind(d, trig)["mv60"] > 20), "rule 3 except when the signal goes with the index's last-hour move by more than 20 points (FAILS on other accounts: see summary)")]
_, _, s0 = score(None); d0 = {x["day"]: x["day_pct"] for x in s0["day_by_day"]}; final = []
for nm, r, how in F:
    by, ref = R.run(r); sc = R.save(HERE, nm, by, how, ref); x = row(nm, sc, ref)
    dd = {v["day"]: v["day_pct"] for v in sc["day_by_day"]}
    x["days_better_by_over_0.3pt"] = sum(dd[d] > d0[d] + 0.3 for d in d0); x["days_worse_by_over_0.3pt"] = sum(dd[d] < d0[d] - 0.3 for d in d0)
    x["real_costs_live10"] = sc["real_costs_live10"]["end_rs"]; x["how"] = how; final.append(x)
    print(show(x), "| real days +%d/-%d" % (x["days_better_by_over_0.3pt"], x["days_worse_by_over_0.3pt"]), "| live L %d/%d" % (x["live_lost"], x["live_trades"]))
rows = sum((json.load(open(os.path.join(HERE, f"s2_{w}.json"))) for w in "abc"), []) + json.load(open(os.path.join(HERE, "s4_a.json")))
acc = json.load(open(os.path.join(HERE, "s4_b.json"))); names = []
for k in acc:
    a = k.split("|")[0]
    if a not in names: names.append(a)
seen = {}; 
for a in names:
    sig = (acc[f"{a}|four"]["all36"], acc[f"{a}|four"]["trades"])
    if sig not in seen and acc[f"{a}|four"]["all36"] > 2e5: seen[sig] = a     # one of each distinct account; two accounts that end near zero are left out
tally = {}
for c in ("rule3 side 60", "before 13:00", "before 14:00", "rest 90 before 12:00", "expiry days only", "unless with last hour >20"):
    tally[c] = {"beats_no_rule": sum(acc[f"{a}|{c}"]["all36"] > acc[f"{a}|four"]["all36"] for a in seen.values()), "beats_plain_rule3": sum(acc[f"{a}|{c}"]["all36"] > acc[f"{a}|rule3 side 60"]["all36"] for a in seen.values()),
                "fewer_losers_than_no_rule": sum(acc[f"{a}|{c}"]["lost"] < acc[f"{a}|four"]["lost"] for a in seen.values()), "of_distinct_accounts": len(seen)}
    print(c, tally[c])
S = {"variants_tried": len(rows), "placebo_runs": 300, "account_check_runs": len(acc), "note_days_better_worse": "the kit's days better/worse counts any difference, even lot rounding; the 0.3-point count is the honest one",
     "put_forward": final, "other_accounts_tally": tally, "placebo_before_1300": json.load(open(os.path.join(HERE, "s4_c.json"))), "leave_days_out": json.load(open(os.path.join(HERE, "s4_d.json")))["leave_out"],
     "refusal_tables_plain_rule3": json.load(open(os.path.join(HERE, "s1_tables.json")))["tables"], "all_books_after_loss_check": json.load(open(os.path.join(HERE, "s4_e.json"))), "everything_tried": rows}
json.dump(S, open(os.path.join(HERE, "summary.json"), "w"), indent=1, default=float)
print(len(rows), "variants in summary.json")
