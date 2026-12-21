import json, os, sys
os.environ.setdefault("APEX_PORT", "8989"); sys.path.insert(0, "..")
import p2_fill as P
K = P.K
S = json.load(open("p2_scan.json"))
cr = lambda v: f"{v/1e7:8.2f}cr" if abs(v) >= 1e7 else f"{v/1e5:7.2f}L "
base = {}
for s in (True, False):
    by, _ = P.fill_run(None, same_side=s); base["side" if s else "either"] = P.brief(by)
def rank(xs):
    o = sorted(range(len(xs)), key=lambda i: xs[i]); r = [0] * len(xs)
    for k, i in enumerate(o): r[i] = k
    return r
def spearman(a, b):
    ra, rb = rank(a), rank(b); n = len(a); ma = (n - 1) / 2
    num = sum((x - ma) * (y - ma) for x, y in zip(ra, rb)); den = sum((x - ma) ** 2 for x in ra)
    return num / den if den else 0.0
OUT = {"baseline": base, "configs": {}}
for ck, D in S.items():
    b = base["side" if ck.startswith("side") else "either"]
    act = {k: v for k, v in D.items() if v["fill_all36"]["trades"] > 0}
    g = lambda v, key: v[key]["end_rs"] / b[key]["end_rs"]
    o = {"fillers_tried": len(D), "fillers_that_traded": len(act),
         "more_money": sum(g(v, "all36") > 1 for v in act.values()), "more_costs": sum(g(v, "real_costs") > 1 for v in act.values()), "more_live": sum(g(v, "live10") > 1 for v in act.values()),
         "more_first18": sum(g(v, "first18") > 1 for v in act.values()), "more_last18": sum(g(v, "last18") > 1 for v in act.values()), "more_both_halves": sum(g(v, "first18") > 1 and g(v, "last18") > 1 for v in act.values()),
         "more_no_big": sum(g(v, "no_big_days") > 1 for v in act.values()),
         "no_more_losers_and_more_money": sum(v["all36"]["lost"] <= b["all36"]["lost"] and g(v, "all36") > 1 for v in act.values()),
         "all_checks": sum(all(g(v, k) > 1 for k in ("all36", "real_costs", "live10", "first18", "last18", "no_big_days")) for v in act.values()),
         "filler_trades": sum(v["fill_all36"]["trades"] for v in act.values()), "filler_lost": sum(v["fill_all36"]["lost"] for v in act.values()),
         "filler_big_wins": sum(v["fill_all36"]["big_wins_20pct"] for v in act.values()), "filler_big_losses": sum(v["fill_all36"]["big_losses_20pct"] for v in act.values())}
    names = list(act)
    o["rank_link_first18_to_last18"] = round(spearman([g(act[n], "first18") for n in names], [g(act[n], "last18") for n in names]), 2)
    for src, dst in (("first18", "last18"), ("last18", "first18")):
        top = sorted(names, key=lambda n: -g(act[n], src))[:5]
        o[f"top5_on_{src}"] = [{"book": n, f"{src}_x": round(g(act[n], src), 2), f"{dst}_x": round(g(act[n], dst), 2), "all36_x": round(g(act[n], "all36"), 2), "costs_x": round(g(act[n], "real_costs"), 2), "live_x": round(g(act[n], "live10"), 2),
                                 "fill_" + dst: act[n]["fill_" + dst], "acct_lost": act[n]["all36"]["lost"], "acct_trades": act[n]["all36"]["trades"]} for n in top]
    OUT["configs"][ck] = o
    print(f"\n{ck}: traded {o['fillers_that_traded']}/{o['fillers_tried']} | money {o['more_money']} costs {o['more_costs']} live {o['more_live']} f18 {o['more_first18']} l18 {o['more_last18']} both {o['more_both_halves']} nobig {o['more_no_big']} | no more losers+more money {o['no_more_losers_and_more_money']} | all checks {o['all_checks']} | filler trades {o['filler_trades']} lost {o['filler_lost']} bigW {o['filler_big_wins']} bigL {o['filler_big_losses']} | rank link {o['rank_link_first18_to_last18']}")
    for src in ("first18", "last18"):
        dst = "last18" if src == "first18" else "first18"
        print(f"   chosen on {src}:", " ; ".join(f"{r['book']} {src} x{r[src+'_x']} -> {dst} x{r[dst+'_x']} (all x{r['all36_x']} costs x{r['costs_x']} live x{r['live_x']}, fill {r['fill_'+dst]['lost']}L/{r['fill_'+dst]['trades']})" for r in o[f"top5_on_{src}"]))
json.dump(OUT, open("p2_scan_summary.json", "w"), indent=1)
print("\nbaseline side:", {k: (v["end_rs"], v["trades"], v["lost"]) for k, v in base["side"].items()})
print("baseline either:", {k: (v["end_rs"], v["trades"], v["lost"]) for k, v in base["either"].items()})
