import json, os
import plab as P, grid as G, grid2 as G2
R = P.R; K = R.K
res = {**json.load(open("grid_results.json")), **json.load(open("grid2_results.json"))}
real = {n: r for n, r in res.items() if not n.startswith("PLACEBO") and n not in ("four", "rule3_side")}
r3 = res["rule3_side"]; four = res["four"]
print("variants scored:", len(res), "of which placebos", sum(n.startswith("PLACEBO") for n in res), "+ 200 random placebo draws")
def rank(key, name):
    v = sorted(real.values(), key=lambda r: -r[key]["end_rs"]); return 1 + [x["name"] for x in v].index(name)
checks = {}
for ch, rd in (("first18", "last18"), ("last18", "first18")):
    top = sorted(real.values(), key=lambda r: -r[ch]["end_rs"])[:5]
    print(f"\nchosen on {ch}, read on {rd}   (rule 3 alone on {rd}: {r3[rd]['end_rs']:,.0f}; four: {four[rd]['end_rs']:,.0f})")
    checks[f"chosen_on_{ch}"] = []
    for r in top:
        print(f"  {r['name']:34s} {ch} {r[ch]['end_rs']:14,.0f} -> {rd} {r[rd]['end_rs']:14,.0f}  rank {rank(rd, r['name'])} of {len(real)}  beats rule 3: {r[rd]['end_rs'] > r3[rd]['end_rs']}")
        checks[f"chosen_on_{ch}"].append({"name": r["name"], ch: r[ch]["end_rs"], rd: r[rd]["end_rs"], "rank_on_" + rd: rank(rd, r["name"]), "beats_rule3_on_" + rd: r[rd]["end_rs"] > r3[rd]["end_rs"]})
for key in ("all36", "first18", "last18", "live10", "no_big_days", "real_costs"):
    print(key, "variants above rule 3:", sum(r[key]["end_rs"] > r3[key]["end_rs"] for r in real.values()), "of", len(real))
both = [n for n, r in real.items() if all(r[k]["end_rs"] > r3[k]["end_rs"] for k in ("first18", "last18", "live10", "no_big_days", "real_costs"))]
print("above rule 3 on first18, last18, live, no-big and costs together:", len(both)); print(sorted(both, key=lambda n: -real[n]["all36"]["end_rs"]))
print("fewer losers than rule 3 and more money:", sum(r["all36"]["lost"] < 101 and r["all36"]["end_rs"] > r3["all36"]["end_rs"] for r in real.values()))

allv = dict(G.V + G2.V)
SAVE = [("paper_family_all_lost_90m", "fam_sh1.0_90m_r3+", "Rule 3 (60 min, side that lost) AND ALSO: no trade from a book when every paper trade of its family (all 18 c20_9 books for the Leader) that closed on that side in the last 90 minutes lost. Only paper trades already closed at the signal are read."),
        ("paper_family_all_lost_60m", "fam_sh1.0_60m_r3+", "Same, window 60 minutes."),
        ("paper_family_75pct_lost_60m", "fam_sh0.75_60m_r3+", "Rule 3 AND ALSO: rest when 75 % or more of the family's paper trades closed on that side in the last 60 minutes lost."),
        ("paper_own_book_lost_60m", "own_k1_60m_r3+", "Rest 60 minutes on a side after the book's OWN paper trade lost on that side, whether or not the account took it (plus rule 3)."),
        ("release_family_2_paper_winners", "rel_fam_k2", "Rule 3, but the rest is lifted once 2 paper trades of the family have closed as winners on that side since the account's loss."),
        ("crowd_60pct_losers_30m_FAILS", "crowd_sh0.6_n5_30m_r3+", "Rule 3 AND ALSO rest when 60 % of all books' paper trades closed on that side in the last 30 minutes lost (5+ closed). Shown because it fails."),
        ("paper_family_all_lost_90m_plus_release", "fam_sh1.0_90m+rel_fam_k2", "paper_family_all_lost_90m with the release (2 family paper winners lift the account's rest). Highest money of all tried; picked after seeing results.")]
summary = {"variants_tried": len(res), "random_placebo_draws": 200, "baselines": {"four": four, "rule3_side": r3}, "unseen_checks": checks,
           "above_rule3_on_all_five_checks": both, "all": res, "saved": []}
for name, key, how in SAVE:
    by, ref = R.run(allv[key]); sc = R.save(P.HERE, name, by, how, ref)
    a = sc["all36"]
    print(f"\n{name}: lost {a['lost']}/{a['trades']} Rs {a['end_rs']:,.0f} live {sc['live10']['end_rs']:,.0f} ({sc['live10']['lost']}/{sc['live10']['trades']}) f18 {sc['first18']['end_rs']:,.0f} l18 {sc['last18']['end_rs']:,.0f} "
          f"nobig {sc['no_big_days']['end_rs']:,.0f} costs {sc['real_costs']['end_rs']:,.0f} fall {a['deepest_fall_pct']} days +{sc['days_better_than_four']} -{sc['days_worse_than_four']} "
          f"refused L{sum(r['ret_pct'] <= 0 for r in ref)} W{sum(r['ret_pct'] > 0 for r in ref)}")
    print("   refused winners of 30 %+:", [(r["day"], r["time"], r["book"], r["side"], r["ret_pct"], r["rule"][:22]) for r in ref if r["ret_pct"] >= 30])
    for pol in ("c9s",):
        b2, rf2 = R.run(allv[key], policy=pol); s2 = K.evaluate(b2)
        print(f"   shadow {pol}: lost {s2['all36']['lost']}/{s2['all36']['trades']} Rs {s2['all36']['end_rs']:,.0f}")
    summary["saved"].append({"file": name + ".json", "grid_name": key, "how": how})
for pol in ("c9s",):
    for nm, rl in (("no rule", None), ("rule 3 side", R.rest_rule())):
        b2, _ = R.run(rl, policy=pol); s2 = K.evaluate(b2); print(f"shadow {pol} {nm}: lost {s2['all36']['lost']}/{s2['all36']['trades']} Rs {s2['all36']['end_rs']:,.0f}")
summary["random_placebo"] = "see placebo_results.json: rule 3 + random refusals (7 % of signals, about 35 refused in all); median Rs 102.6 cr; 17 of 200 draws reach the paper rule's Rs 269.9 cr; 8 of 200 have 91 or fewer losers"
summary["static"] = "see static_results.json"
json.dump(summary, open("summary.json", "w"), indent=1, default=str)
