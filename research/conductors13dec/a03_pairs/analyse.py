import json, collections, sys
sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec"); import common as C
R = json.load(open("result.json")); P = R["pairs"]; ref = R["reference"]
acct = ref["account_four"]; bs = ref["best_single_book"]; bsr = ref["best_single_plain_walk"]; bsl = ref["best_single_live_rules"]
print("account", C.inr(acct["end_rs"]), acct["trades"], acct["lost"], "live", C.inr(acct["live_end_rs"]), acct["max_drawdown_pct"], acct["worst_day_pct"], acct["up_days"], acct["down_days"])
print("best single", bs, C.inr(bsr), "live-rules", C.inr(bsl["end_rs"]), "live", C.inr(bsl["live_end_rs"]))
best_solo_any = max(R["solo_live_rules"].items(), key=lambda kv: kv[1]["end_rs"]); print("best solo under rules", best_solo_any[0], C.inr(best_solo_any[1]["end_rs"]))
print("runtime", R["runtime_s"], "pairs", len(P))
for r in P[:30]:
    print(r["rank"], r["first"], r["second"], C.inr(r["end_rs"]), r["trades"], r["lost"], r["won"], r["up_days"], r["down_days"], round(r["worst_day_pct"],1), round(r["max_drawdown_pct"],1), C.inr(r["live_end_rs"]), r.get("entry_overlap"), C.inr(r["reversed_end_rs"]))
top30 = P[:30]
print("beat best single (plain)", sum(r["end_rs"] > bsr for r in top30), "beat account", sum(r["end_rs"] > acct["end_rs"] for r in top30),
      "all pairs beating account", sum(r["end_rs"] > acct["end_rs"] for r in P), "beat best single", sum(r["end_rs"] > bsr for r in P))
print("top30 live beat account live", sum(r["live_end_rs"] > acct["live_end_rs"] for r in top30))
ch = [(r["rank"], abs(r["reversed_end_rs"]/r["end_rs"]-1)) for r in P[:50]]
print("order matters (>1%)", sum(x > .01 for _, x in ch), "identical", sum(x < 1e-9 for _, x in ch), "rev better", sum(r["reversed_end_rs"] > r["end_rs"] for r in P[:50]))
print("biggest order effects", sorted(ch, key=lambda t: -t[1])[:5])
c = collections.Counter(); 
for r in P[:100]: c[r["first"]] += 1; c[r["second"]] += 1
print("top100 books", c.most_common(12))
fc = collections.Counter(tuple(sorted((r["fam_first"], r["fam_second"]))) for r in P[:100]); print(fc.most_common())
for r in P[:10]: print(r["rank"], r["fam_first"], r["fam_second"], r.get("entry_overlap"))
d = [r for r in P if r["fam_first"] != r["fam_second"]][:5]
for r in d: print("diff fam", r["rank"], r["first"], r["second"], C.inr(r["end_rs"]), r["trades"], r["lost"], C.inr(r["live_end_rs"]), round(r["max_drawdown_pct"],1))
lv = sorted(P, key=lambda r: -r["live_end_rs"])[:5]
for r in lv: print("live best", r["rank"], r["first"], r["second"], C.inr(r["live_end_rs"]), r["live_trades"], r["live_lost"])
for nm in ["ts_c20_9y", "c20_9y", "apex_edge", "spot_orb45", "noise_brk"]: print(nm, C.inr(R["solo_plain_walk_rs"].get(nm, 0)), C.inr(R["solo_live_rules"][nm]["end_rs"]))
