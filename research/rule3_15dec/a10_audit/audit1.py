"""a10 audit, part 1: is the rule coded honestly, and is the money walk right?"""
from common10 import *
raw = R.L.C.load()
out = {}
runs = {"base": R.run(None), "side": R.run(SIDE), "either": R.run(EITHER)}
# 1. my own money walk against the kit's
for nm, (by, ref) in runs.items():
    sc = K.evaluate(by); mine, _ = mywalk(by, K.DAYS); mc, _ = mywalk(by, K.DAYS, 0.005, 25e5)
    out[nm] = {"kit_end": sc["all36"]["end_rs"], "my_end": mine["end_rs"], "kit_trades": sc["all36"]["trades"], "my_trades": mine["trades"], "kit_lost": sc["all36"]["lost"], "my_lost": mine["lost"],
               "kit_costs": sc["real_costs"]["end_rs"], "my_costs": mc["end_rs"], "refused": len(ref), "refused_winners": sum(r["ret_pct"] > 0 for r in ref)}
    print(nm, out[nm])
# 2. every account trade is a real paper trade of its book (same entry/exit/times), except take-overs; one trade at a time
for nm, (by, ref) in runs.items():
    bad = []; over = []; tko = 0; plain_product = 1.0
    for d in K.DAYS:
        prev_out = None
        for t in by[d]:
            src = [p for p in raw[d]["books"].get(t["src"], []) if abs(float(p["t_in"]) - float(t["t_in"])) < 0.01]
            if t.get("takeover"):
                tko += 1
            elif not src or abs(float(src[0]["entry"]) - t["entry"]) > 1e-6 or abs(float(src[0]["exit"]) - t["exit"]) > 1e-6 or abs(float(src[0]["t_out"]) - float(t["t_out"])) > 0.01:
                bad.append((d, t["src"], t["time_in"]))
            if prev_out is not None and float(t["trigger_t"]) < prev_out - 1e-6:
                over.append((d, t["src"], t["time_in"], hm(prev_out)))
            prev_out = float(t["t_out"]); plain_product *= t["exit"] / t["entry"]
    out[nm].update(not_matching_paper=bad, overlapping=over, takeovers=tko, plain_product_x=round(plain_product, 1))
    print(nm, "trades not matching the paper table:", len(bad), "| overlapping:", len(over), over[:5], "| take-overs:", tko, "| plain product x", round(plain_product, 1))
# 3. the rule checked from the outside: every refusal had a same-family (same-side) account loss closed in the last 60 min; no taken trade breaks it
for nm, same in (("side", True), ("either", False)):
    by, ref = runs[nm]; wrong_taken = []; n_chk = 0
    for d in K.DAYS:
        ts = by[d]
        for i, t in enumerate(ts):
            for x in ts[:i]:
                if float(x["t_out"]) <= float(t["trigger_t"]) < float(x["t_out"]) + 3600 and x["pnl_rs"] <= 0 and R.fam(x["src"]) == R.fam(t["src"]) and (not same or x["rr"] == t["rr"]):
                    wrong_taken.append((d, t["src"], t["time_in"]))
            n_chk += 1
    fams = {}
    for r in ref:
        f = R.fam(r["book"]); c = fams.setdefault(f, [0, 0]); c[0 if r["ret_pct"] <= 0 else 1] += 1
    out[nm]["taken_trades_breaking_rule"] = wrong_taken; out[nm]["refused_by_family_losers_winners"] = fams
    print(nm, "taken trades that break the rule:", wrong_taken, "| refused by family [losers, winners]:", fams)
# 4. what changed: trades in base not in rule (dropped), in rule not in base (new), per day
for nm in ("side", "either"):
    by, ref = runs[nm]; b0 = runs["base"][0]; rows = []; tot = {"dropped": [0, 0], "new": [0, 0]}
    refkeys = {(r["day"], r["book"], r["time"]) for r in ref}
    for d in K.DAYS:
        a = {tkey(t): t for t in b0[d]}; b = {tkey(t): t for t in by[d]}
        dr = [a[k] for k in a if k not in b]; nw = [b[k] for k in b if k not in a]
        ch = [(a[k], b[k]) for k in a if k in b and abs(a[k]["exit"] - b[k]["exit"]) > 1e-9]
        for t in dr: tot["dropped"][0 if t["exit"] <= t["entry"] else 1] += 1
        for t in nw: tot["new"][0 if t["exit"] <= t["entry"] else 1] += 1
        if dr or nw or ch:
            f0 = 1.0
            for t in b0[d]: f0 *= t["exit"] / t["entry"]
            f1 = 1.0
            for t in by[d]: f1 *= t["exit"] / t["entry"]
            rows.append({"day": d, "expiry": d in R.EXPIRY, "kind": K.KIND[d], "base_day_x": round(f0, 3), "rule_day_x": round(f1, 3), "ratio": round(f1 / f0, 3),
                         "dropped": [(t["src"], t["rr"], t["time_in"], round(100 * (t["exit"] / t["entry"] - 1), 1)) for t in dr],
                         "new": [(t["src"], t["rr"], t["time_in"], round(100 * (t["exit"] / t["entry"] - 1), 1)) for t in nw],
                         "changed_exit": [(x["src"], x["time_in"], round(100 * (x["exit"] / x["entry"] - 1), 1), round(100 * (y["exit"] / y["entry"] - 1), 1)) for x, y in ch]})
    out[nm]["days_changed"] = rows; out[nm]["dropped_new_losers_winners"] = tot
    print("\n", nm, "days where the trade list changed:", len(rows), "| dropped [losers, winners]", tot["dropped"], "| new [losers, winners]", tot["new"])
    for r in rows:
        print(" ", r["day"], "E" if r["expiry"] else " ", r["kind"][:4], f"day x{r['base_day_x']:.3f} -> x{r['rule_day_x']:.3f} ratio {r['ratio']:.3f}", "| out", r["dropped"], "| in", r["new"], "| chg", r["changed_exit"])
    sc = K.evaluate(by); same_list_but_counted = sum(1 for x in sc["day_by_day"] if abs(x["day_pct"] - x["four_day_pct"]) > 1e-9) - len(rows)
    out[nm]["days_counted_better_or_worse_with_identical_trades"] = same_list_but_counted
    print("  days counted 'better/worse' by the scorecard though the trades are identical (whole-lot rounding only):", same_list_but_counted,
          "| honest count: better", sum(r["ratio"] > 1 for r in rows), "worse", sum(r["ratio"] < 1 for r in rows), "same", sum(r["ratio"] == 1 for r in rows))
    out[nm]["honest_days_better"] = sum(r["ratio"] > 1 for r in rows); out[nm]["honest_days_worse"] = sum(r["ratio"] < 1 for r in rows)
    out[nm]["refused_list"] = ref
# 5. scorecard pieces
for nm, (by, ref) in runs.items():
    sc = K.evaluate(by); out[nm]["score"] = {k: sc[k] for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10", "days_better_than_four", "days_worse_than_four")}
    print(nm, {k: (sc[k]["end_rs"], sc[k]["trades"], sc[k]["lost"]) for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10")})
dump("audit1.json", out)
