"""a09: save the rules put forward (R.save cards with day_by_day and ledger) and summary.json."""
import json, os, sys, time
os.environ.setdefault("APEX_PORT", "8989"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import p2_fill as P
R, K = P.R, P.K
four = K.four_days()
def mult(ts):
    x = 1.0
    for t in ts: x *= float(t["exit"]) / float(t["entry"])
    return x
def sig(ts): return [(t["src"], t["t_in"], round(float(t["exit"]), 2)) for t in ts]
def true_days(by, ref):
    diff = [d for d in K.DAYS if sig(by[d]) != sig(ref[d])]
    return {"days_with_different_trades": len(diff), "better": sum(mult(by[d]) > mult(ref[d]) for d in diff), "worse": sum(mult(by[d]) < mult(ref[d]) for d in diff),
            "live_better": sum(mult(by[d]) > mult(ref[d]) for d in diff if d in K.LIVE), "live_worse": sum(mult(by[d]) < mult(ref[d]) for d in diff if d in K.LIVE)}
bases = {p: R.run(None, policy=p)[0] for p in (None, "c9s", "cxe")}
rule60 = {p: P.fill_run(None, minutes=60, policy=p)[0] for p in (None, "c9s", "cxe")}
JOBS = [("a09_conductor_side60", None, None, {}, "Reference: rule 3, side that lost, 60 min, live conductor (the 15 Dec rule)."),
        ("a09_c9s_side60", "c9s", None, {}, "Rule 3 (side that lost, 60 min) on the c9s shadow account."),
        ("a09_cxe_side60", "cxe", None, {}, "Rule 3 (side that lost, 60 min) on the cxe shadow account."),
        ("a09_fill_thr_hw_same60", None, "thr_hw", dict(tier=1, fside="same"), "Rule 3 (side that lost, 60 min) + thr_hw allowed ONLY within 60 min of another family's loss, only on the side that lost. Main-family rank (tier 1), held to its own exit."),
        ("a09_fill_thr_hw_any60", None, "thr_hw", dict(tier=1, fside="any"), "Same, thr_hw on either side during a rest."),
        ("a09_fill_spot_pb45_same60", None, "spot_pb45", dict(tier=1, fside="same"), "Rule 3 (side that lost, 60 min) + spot_pb45 allowed ONLY within 60 min of another family's loss, only on the side that lost. Found in a scan of 1,392; see summary.json for neighbours."),
        ("a09_cxe_fill_spot_pb45_same60", "cxe", "spot_pb45", dict(tier=1, fside="same"), "The same spot_pb45 rest filler on the cxe shadow account.")]
table = []
for name, pol, filler, kw, how in JOBS:
    by, ref = P.fill_run(filler, minutes=60, policy=pol, **kw)
    sc = R.save(HERE, name, by, how, ref)
    row = {"name": name, "file": name + ".json", "how": how}
    for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10"):
        row[k] = sc[k]
    row["days_better_than_four_kit"] = sc["days_better_than_four"]; row["days_worse_than_four_kit"] = sc["days_worse_than_four"]
    row["vs_todays_four_true"] = true_days(by, four); row["vs_own_account_no_rule_true"] = true_days(by, bases[pol]); row["vs_rule3_no_filler_true"] = true_days(by, rule60[pol]) if filler else None
    row["refused_losers"] = sum(r["ret_pct"] <= 0 for r in ref); row["refused_winners"] = sum(r["ret_pct"] > 0 for r in ref); row["refused_big_winners_20pct"] = sum(r["ret_pct"] >= 20 for r in ref)
    if filler:
        row["filler"] = {k: v for k, v in P.brief(by, filler).items() if k.startswith("fill_")}
    table.append(row)
    a = row["all36"]; tf = row["vs_todays_four_true"]
    print(f"{name:32s} L{a['lost']}/{a['trades']} Rs {a['end_rs']:,} live {row['live10']['end_rs']:,} ({row['live10']['lost']}/{row['live10']['trades']}) f18 {row['first18']['end_rs']:,} l18 {row['last18']['end_rs']:,} nobig {row['no_big_days']['end_rs']:,} costs {row['real_costs']['end_rs']:,} fall {a['deepest_fall_pct']} kit days +{row['days_better_than_four_kit']} -{row['days_worse_than_four_kit']} | true vs four: differ {tf['days_with_different_trades']} +{tf['better']} -{tf['worse']} | vs own base {row['vs_own_account_no_rule_true']} | refused L{row['refused_losers']} W{row['refused_winners']} bigW {row['refused_big_winners_20pct']}" + (f" | filler {row['filler']['fill_all36']}" if filler else ""))
summary = {"agent": "a09_across", "date": "2026-12-15",
           "variants_tried": {"part1_accounts": "33 accounts x 8 settings = 264 (26 distinct accounts)", "part1_books_alone": "120 books x 8 settings = 960", "part2_filler_scan": "116 books x 12 settings = 1,392",
                              "part2_detail_neighbours_placebos": "2 fillers x 28 settings x 3 accounts = 168, plus 12 no-filler references", "fine_neighbours": "27 rule-alone (40..80 min, 3 accounts) + 33 filler windows = 60", "total": 264 + 960 + 1392 + 168 + 12 + 60},
           "files": {"p1_accounts.json": "every account, base and 8 settings", "p1_books.json": "every book alone, base and 8 settings", "p1_tally.json": "the counts (in how many it helps)",
                     "p2_scan.json": "every filler x 12 settings", "p2_scan_summary.json": "counts and first-half / last-half selection", "p3_detail_live.json / _c9s / _cxe": "neighbours and placebos of thr_hw and spot_pb45",
                     "p4_fine.json": "rule alone at 40..80 min; filler window 15..120 with the rule held at 60; the fillers' trades"},
           "tally": json.load(open(os.path.join(HERE, "p1_tally.json"))), "filler_scan": json.load(open(os.path.join(HERE, "p2_scan_summary.json")))["configs"], "put_forward": table,
           "notes": ["days better/worse from the kit compare day % of a compounded whole-lot walk, so days with identical trades can read as better or worse; the 'true' counts compare only days whose trades differ, with no lot rounding.",
                     "Of 33 accounts 26 are distinct offline (conductor = rg = fl; sl = rt = m = f2 = ts = alt).",
                     "Selection check for fillers: the first-18-day winner of each of the 12 settings beat no-filler on the last 18 days in 3, was level in 3, worse in 6."]}
json.dump(summary, open(os.path.join(HERE, "summary.json"), "w"), indent=1, default=str); print("saved")
