import json, collections
F = json.load(open("final.json")); V = [json.loads(l) for l in open("variants.jsonl")]
coin = {}
for n, key in (("A", "crowd_A"), ("B", "crowd_B"), ("C", "crowd_C"), ("ABC", "crowd_ABC")):
    c = json.load(open(f"coin_{n}.json")); d = c["draws"]; r = F[key]
    coin[key] = {"alpha_trades_refused_by_book": c["hits"], "draws": len(d), "chance_passed": sum(x["passes"] for x in d), "chance_passed_strict": sum(x["strict"] for x in d),
                 "chance_as_good_money_and_losers": sum(x["x"] >= r["x"] and x["lost"] <= r["lost"] for x in d), "chance_as_much_money": sum(x["x"] >= r["x"] for x in d),
                 "chance_best_x": max(x["x"] for x in d), "chance_median_x": sorted(x["x"] for x in d)[len(d) // 2], "chance_fewest_lost": min(x["lost"] for x in d)}
    print(key, coin[key])
by = collections.Counter(v["round"] for v in V); ps = collections.Counter(v["round"] for v in V if v["passes"]); st = collections.Counter(v["round"] for v in V if v["strict"])
print(by, ps, st, len(V))
best = lambda r: max((v for v in V if v["round"] == r), key=lambda v: (v["passes"], v["x"]))
ideas = {1: ("Other books' same-side trades that finished in the last 30/60 min won too often: alpha is late. All books / Leader / with Pullback / with Breakout.", "60-minute form passed at once; 30-minute form failed, so checked neighbours next"),
         2: ("Neighbours of round 1: look-back 40-120 min and whole day, lines 0.62-0.72, minimum counts, which books.", "Leader + Breakout passes the strict bar at every window 40-120 and every line 0.63-0.72; moved to other readings"),
         3: ("Books standing on the OPPOSITE side right now (sisters, t28, all), and net same-minus-opposite.", "mostly worse than alpha; only weak passes on the Leader (x1.06-1.13); dropped"),
         4: ("Per-book readings: Pullback vs same-side losses in the last 15 min and t28 results; Breakout vs the fade books' same-side results; forecast-book losses.", "three more passing rules (B, C, D)"),
         5: ("The rules together (A+B, A+C, A+D, A+B+C, ...) and each one's neighbouring settings inside the set.", "all 17 pass strict; stopped")}
rounds = [{"round": r, "idea": ideas[r][0], "variants": by[r], "passed": ps[r], "passed_strict": st[r], "best": {k: best(r)[k] for k in ("name", "lost", "trades", "x", "ref", "strict")}, "why_moved_on": ideas[r][1]} for r in sorted(by)]
rounds.insert(0, {"round": 0, "idea": "Table of alpha's 79 losers / 148 winners / 44 wins of 20 %+ on 300+ crowd readings (scan1.py); 48,919 one-reading splits looked at on paper, none counted as a result until run through the toolkit.",
                  "variants": 48919, "why_moved_on": "gave the leads for rounds 1-4"})
json.dump(rounds, open("rounds.json", "w"), indent=1)
S = {"alpha": "79 lost of 227, Rs 17,618 crore; 14-15 Dec Rs 75,719 (9 lost of 18)", "toolkit_variants_run": len(V), "static_splits_scanned": 48919, "coin_draws": sum(c["draws"] for c in coin.values()),
     "warning": "lines were found by looking at these same 36 days (in-sample, hindsight); 14-15 Dec was not used to choose anything and each rule touches at most one trade there",
     "rules": F, "coin_toss": coin,
     "neighbours": {"A": [v for v in V if v["round"] == 2 and v["name"].endswith("LN")], "B": [v for v in V if "l15_all_s" in v["name"]], "C": [v for v in V if "fade_s" in v["name"] or "C fade" in v["name"]],
                    "D": [v for v in V if "avg15_t28_s" in v["name"]], "sets": [v for v in V if v["round"] == 5]}}
json.dump(S, open("summary.json", "w"), indent=1); print("ok")
for k, r in F.items(): print(k, r["end_rs"], r["deepest_fall_pct"])
