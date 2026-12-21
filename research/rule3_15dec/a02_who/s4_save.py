"""stage 4: which days carry the gain, choose-on-one-half checks over the 288 structured variants, save the rules, write summary.json."""
import json, os, math, who as W
import s3_checks_lib as L3
R = W.R; K = W.K
base_row, base_by, _, base_sc = W.score("today's four", None)
bd = {d["day"]: d["day_pct"] for d in base_sc["day_by_day"]}
SAVE = {
    "A_leader_own_loss": ("L>L", "After the Leader loses, the Leader gives no trade on that side for 60 minutes. Nothing else rests."),
    "E_leader_own_plus_breakout_after_pullback": ("L>L P>B", "A plus: after the Pullback book loses, the Breakout book gives no trade on that side for 60 minutes."),
    "B_leader_rests_after_any_loss": ("L>L O>L P>L B>L", "After ANY of the four books loses, the Leader gives no trade on that side for 60 minutes."),
    "C_leader_and_breakout_rest_after_any_loss": ("L>L O>L P>L B>L L>B O>B P>B B>B", "After ANY of the four books loses, the Leader and the Breakout book give no trade on that side for 60 minutes. Opening range and Pullback never rest."),
    "D_best_of_2048_cells": ("L>L O>L P>L B>L P>B B>B", "C, except that a Leader loss does not rest the Breakout book. The best of 2,048 combinations: chosen with hindsight."),
    "R3_as_tested_15dec": ("L>L B>B", "Rule 3 as tested on 15 Dec: the family that lost rests on the side that lost, 60 minutes (same as 'only the book that lost')."),
}
summ = {"base": base_row, "saved": {}, "day_carry": {}}
for name, (txt, how) in SAVE.items():
    by, ref = R.run(L3.rule_of(txt)); sc = R.save(W.HERE, name, by, how, ref)
    row, *_ = W.score(name, L3.rule_of(txt)); summ["saved"][name] = dict(row, cells=txt, how=how)
    gains = sorted(((math.log((1 + x["day_pct"] / 100) / (1 + bd[x["day"]] / 100)), x["day"]) for x in sc["day_by_day"]), reverse=True)
    tot = sum(g for g, _ in gains)
    top = [(d, round(math.exp(g), 2)) for g, d in gains[:3]]; worst = [(d, round(math.exp(g), 2)) for g, d in gains[-2:]]
    wo3 = math.exp(tot - sum(g for g, _ in gains[:3]))
    summ["day_carry"][name] = {"money_ratio_vs_four": round(math.exp(tot), 2), "best_3_days": top, "worst_2_days": worst, "ratio_without_its_best_3_days": round(wo3, 2)}
    print(f"{name[:44]:44s} x{math.exp(tot):6.2f} vs four | best days {top} | worst {worst} | without its 3 best days x{wo3:.2f}")
    print("     biggest winners refused:", sorted([(r["day"], r["book"], r["ret_pct"]) for r in ref if r["ret_pct"] > 0], key=lambda z: -z[2])[:4])
# choose on one half, read the other: the 288 structured variants of stage 1
s1 = json.load(open(os.path.join(W.HERE, "s1_who.json")))
sel = {}
for a, b in (("first18", "last18"), ("last18", "first18"), ("no_big_days", "all36"), ("live10", "first18")):
    top = sorted(s1, key=lambda r: -r[a])[0]; rk = sorted(s1, key=lambda r: -r[b]); pos = [r["name"] for r in rk].index(top["name"]) + 1
    bpos = [r["name"] for r in rk].index("today's four, no rule") + 1
    sel[f"chosen_on_{a}_read_on_{b}"] = {"chosen": top["name"], "rank_on_other": pos, "of": len(s1), "no_rule_rank": bpos, "its_other_money": top[b], "no_rule_other_money": base_row[b]}
    print(f"chosen on {a}: {top['name']} -> rank {pos} of {len(s1)} on {b} (no rule ranks {bpos}); {b} money {top[b]:,} vs no rule {base_row[b]:,}")
summ["choose_on_half_288_structured"] = sel
print("of 288 structured variants: more money than no rule in", sum(r["all36"] > base_row["all36"] for r in s1), "; fewer losers and more money:", sum(r["all36"] > base_row["all36"] and r["lost"] < base_row["lost"] for r in s1),
      "; better on all of first18,last18,nobig,live,costs:", sum(all(r[k] > base_row[k] for k in ("first18", "last18", "no_big_days", "live10", "real_costs")) for r in s1))
s2 = json.load(open(os.path.join(W.HERE, "s2_cells.json")))
print("of 2048 cell combos: more money than no rule in", sum(r["all36"] > base_row["all36"] for r in s2), "; better on all five checks:", sum(all(r[k] > base_row[k] for k in ("first18", "last18", "no_big_days", "live10", "real_costs")) for r in s2))
summ["counts"] = {"stage1_structured_variants": len(s1), "stage2_cell_combinations": len(s2), "stage3_minutes_side_placebo_variants": 66, "random_placebo_draws": 900, "runs_on_31_other_accounts": 186,
                  "stage1_beating_no_rule": sum(r["all36"] > base_row["all36"] for r in s1), "stage2_beating_no_rule": sum(r["all36"] > base_row["all36"] for r in s2),
                  "stage2_better_on_all_five_checks": sum(all(r[k] > base_row[k] for k in ("first18", "last18", "no_big_days", "live10", "real_costs")) for r in s2)}
summ["cell_effects"] = json.load(open(os.path.join(W.HERE, "s2_cell_effects.json")))
for f in ("a", "b", "c"):
    summ["stage3_" + f] = json.load(open(os.path.join(W.HERE, f"s3_checks_{f}.json")))
summ["stage1_all_rows"] = s1
summ["stage2_all_rows_file"] = "s2_cells.json"
W.dump("summary.json", summ)
