import json, os
H = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(H + "/s2_grid.json")); f = json.load(open(H + "/s4_fine.json")); c = json.load(open(H + "/s5_checks.json")); d = json.load(open(H + "/s1_decomp.json"))
out = {"study": "a05 rule 3 by side and market direction, 15 Dec 2026",
       "counts": {"grid_variants": len(g) - 1, "fine_and_two_speed_variants": len(f), "total_rule_variants": len(g) - 1 + len(f), "of_which_placebo_rules": sum(r["group"].startswith("P") for r in g),
                  "random_coin_placebo_runs": 240, "shadow_account_runs": 8},
       "notes": ["direction = index (forward) now vs the day's first reading ('open'), vs previous TAPED day's last reading ('prev', approximate), vs 30 minutes earlier ('t30'); read only at or before the decision time",
                 "refused counts: losers = ret_pct <= 0", "first18/last18/live10 each restart from Rs 1,00,000 (toolkit)"],
       "decomposition_of_rule3": d, "checks": c, "all_variants": g + f}
json.dump(out, open(H + "/summary.json", "w"), indent=1, default=str)
for n in sorted(os.listdir(H)):
    if n.startswith("a05_"):
        j = json.load(open(H + "/" + n)); print(n, "day_by_day" in j, "ledger" in j, len(j["day_by_day"]), len(j["ledger"]), len(j["refused"]))
print(out["counts"])
