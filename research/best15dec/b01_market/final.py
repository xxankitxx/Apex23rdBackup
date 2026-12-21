from core import *
E25 = ("Edge", "*", [("mv15", None, -25)]); E20 = ("Edge", "*", [("mv15", None, -20)]); BP = ("Breakout", "*", [("mv1", 9, None), ("pb15", 27, None)]); BR = ("Breakout", "*", [("r15", 60, None)]); L9 = ("Leader", "CE", [("pos", 0.9, None)])
RULES = {
 "m1_edge_against15": ([E25], "Edge book (apex_edge) is refused when the future has moved 25 points or more AGAINST the trade over the last 15 minutes (a call after a 25-point fall, a put after a 25-point rise)."),
 "m2_breakout_pop_in_pullback": ([BP], "Breakout book (noise_brk) is refused when the future jumped 9+ points the trade's way in the last minute while still 27+ points short of its own 15-minute extreme on the trade's side (a one-minute pop inside a pullback, not a breakout)."),
 "m3_leader_call_at_high": ([L9], "Leader calls (ts_c20_9y CE) are refused when the future sits in the top tenth of the day's range so far (buying calls at the day's high)."),
 "m4_edge_plus_breakout": ([E25, BP], "m1 and m2 together."),
 "m5_all_three": ([E25, BP, L9], "m1, m2 and m3 together."),
 "m6_edge_breakoutrange_leader": ([E25, BR, L9], "m1 and m3, with Breakout refused whenever the future's last-15-minute range is 60 points or more (this turns away 30 of Breakout's 50 trades)."),
}
A = AK.alpha(); out = {}; coin = {}
for nm, (parts, how) in RULES.items():
    rule = any_of(*[mk(*p) for p in parts]); rec, by, ref, o, t2 = full(rule, nm)
    AK.save(HERE, nm, by, how, ref)
    new = [r for r in ref if (r["day"], r["time"], r["book"]) not in A["keys"]]
    rec["how"] = how; rec["alpha_trades_refused_directly"] = sum(len(sset(*p)) for p in parts)
    rec["refused_rows"] = [[r["day"], r["time"], r["book"], r["side"], r["ret_pct"]] for r in new]
    rec["refused_by_day"] = len({r["day"] for r in new}); rec["worst_day_pct"] = o["worst_day_pct"]
    rec["dec1415_refused"] = [[r["day"], r["time"], r["book"], r["side"], r["ret_pct"]] for r in t2["refused"] if "market" in str(r.get("rule"))]
    out[nm] = rec; coin[nm] = ["any", [list(p) for p in parts]]
    print(AK.line(nm, o, t2)); print("   direct", rec["alpha_trades_refused_directly"], "refusal days", rec["refused_by_day"], "14-15 Dec refused", rec["dec1415_refused"])
json.dump(out, open(os.path.join(HERE, "final_rules.json"), "w"), indent=1); json.dump(coin, open(os.path.join(HERE, "coin_final.json"), "w"))
