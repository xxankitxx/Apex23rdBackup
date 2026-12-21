"""a03: save the best rules (R.save) and summary.json."""
import json, time, lk
R = lk.R; t0 = time.time()
up1 = lambda f: f["peak"] is not None and f["peak"] >= 1
BEST = [("a03_r3_as_is", "reference: rule 3 as tested today: any loss, same side, family, 60 min", lk.loss_rule(lambda f: True)),
        ("a03_up1_same_60", "rest 60 min, same side, same family, ONLY after a loss that had been at least 1 % in profit (best bid while held >= entry x 1.01) before it lost; a loss that was never up does not start a rest", lk.loss_rule(up1)),
        ("a03_up1_held30_same_60", "as a03_up1_same_60 and the losing trade was held under 30 minutes", lk.loss_rule(lambda f: up1(f) and f["mins"] < 30)),
        ("a03_held30_same_60", "rest 60 min, same side, same family, only after a loss held under 30 minutes", lk.loss_rule(lambda f: f["mins"] < 30)),
        ("a03_notstop_same_60", "rest 60 min, same side, same family, after any loss except one that ended on its stop-loss (exit reason STOP / SL)", lk.loss_rule(lambda f: f["kind"] != "stop")),
        ("a03_trail_either_60", "rest 60 min, EITHER side, same family, only after a loss whose exit reason is FWD_TRAIL (did not hold on the shadow accounts)", lk.loss_rule(lambda f: f["kind"] == "trail", same_side=False)),
        ("a03_size5_same_60", "negative finding: rest 60 min only after a loss worse than -5 %", lk.loss_rule(lambda f: f["ret"] <= -5))]
rows = []; refs = {}
for name, how, rule in BEST:
    row, by, ref, sc = lk.score(name, rule); R.save(lk.HERE, name, by, how, ref); row["how"] = how; rows.append(row); refs[name] = ref; print(lk.show(row))
a = {(r["day"], r["time"], r["book"]) for r in refs["a03_r3_as_is"]}; b = {(r["day"], r["time"], r["book"]) for r in refs["a03_up1_same_60"]}
print("refused by rule 3 as it is but NOT by up1:"); [print("  ", r) for r in refs["a03_r3_as_is"] if (r["day"], r["time"], r["book"]) not in b]
print("refused by up1 but not by rule 3 as it is:"); [print("  ", r) for r in refs["a03_up1_same_60"] if (r["day"], r["time"], r["book"]) not in a]
print("refused by up1_held30:"); [print("  ", r["day"], r["time"], r["book"], r["side"], r["ret_pct"]) for r in refs["a03_up1_held30_same_60"]]
tried = [json.loads(l) for l in open(lk.HERE + "/tried.jsonl")]
summary = {"agent": "a03_loss_kind", "question": "what counts as a loss that starts the rest", "variants_tried": len(tried), "placebo_runs_not_counted": 120, "shadow_account_runs_not_counted": 31 * 8,
           "best": rows, "checks": {"half_split_and_placebo": json.load(open(lk.HERE + "/checks_ab.json")), "shadow_accounts": "checks_shadow.json", "paper_trades_120_books": "describe_books.json"},
           "notes": ["rupee losses: the day simulation restarts each day near Rs 1 lakh, so a rupee threshold is the percent threshold x about 1,000; no separate information",
                     "the refused count can exceed the fall in trades: one signal refused can let a later one in",
                     "60 minutes sits on an edge for rule 3 as it is: 45-50 min gives Rs 74-88 cr, 55-60 gives 134-149, 65-70 gives 97; the in-profit-first version is flat from 55 to 75 min (165-202 cr)"],
           "all_tried": tried}
json.dump(summary, open(lk.HERE + "/summary.json", "w"), indent=1)
print("secs", round(time.time() - t0))
