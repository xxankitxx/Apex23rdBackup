"""unseen checks for the finalists: other accounts, placebo (random refusals), choose-on-one-half / read-the-other, refusal lists."""
import json, os, random, sys, a6
R = a6.R; E = a6.EOD
FIN = {
 "rule3_side_60 (today's rule 3)": {"side": True, "sched": [60]},
 "fam2_30 (2 losses in a row by one family: all rest 30 min)": {"fp": {"k": 2, "mins": 30}},
 "fam2_45": {"fp": {"k": 2, "mins": 45}},
 "leader_side_60 (rule 3 on the Leader only)": {"side": True, "sched": [60], "fams": ["Leader"]},
 "leader_side_60 + fam2_30": {"side": True, "sched": [60], "fams": ["Leader"], "fp": {"k": 2, "mins": 30}},
 "side_60_first_loss_only": {"side": True, "sched": [60, 0]},
 "pause2_30_any (old account pause)": {"x2": [2, 30, "any"]},
}
out = {}
what = sys.argv[1]
if what == "accts":
    print("accounts:", R.ACCTS)
    for an, pol in R.ACCTS:
        by0, _ = R.run(None, policy=pol); s0 = R.K.evaluate(by0)["all36"]; row = {"no rule": [s0["lost"], s0["trades"], round(s0["end_rs"])]}
        print(f"\n{an} ({pol}): no rule {s0['lost']}/{s0['trades']} {a6.cr(s0['end_rs'])}")
        for nm, sp in FIN.items():
            by, ref = R.run(a6.make(sp), policy=pol); sc = R.K.evaluate(by); s = sc["all36"]
            row[nm] = {"lost": s["lost"], "trades": s["trades"], "end": round(s["end_rs"]), "x_base": round(s["end_rs"] / s0["end_rs"], 2), "live": round(sc["live10"]["end_rs"]),
                       "first18": round(sc["first18"]["end_rs"]), "last18": round(sc["last18"]["end_rs"]), "ref_L": sum(r["ret_pct"] <= 0 for r in ref), "ref_W": sum(r["ret_pct"] > 0 for r in ref)}
            print(f"   {nm[:58]:58s} {s['lost']:3d}/{s['trades']:3d} {a6.cr(s['end_rs'])} x{s['end_rs']/s0['end_rs']:5.2f} | f18 {a6.cr(sc['first18']['end_rs'])} l18 {a6.cr(sc['last18']['end_rs'])} | ref L{row[nm]['ref_L']} W{row[nm]['ref_W']}")
        out[an] = row
    json.dump(out, open(os.path.join(a6.HERE, "check_other_accounts.json"), "w"), indent=1)
elif what == "placebo":
    n_ref = int(sys.argv[2]); draws = int(sys.argv[3]); ends = []; rw = []
    # how many candidates reach the rule on the four's own path
    cnt = [0]
    def counter(day, trig, m, t, closed, ctx): cnt[0] += 1; return None
    R.run(counter); p = n_ref / cnt[0]
    for i in range(draws):
        rng = random.Random(1000 + i)
        def rule(day, trig, m, t, closed, ctx): return "random" if rng.random() < p else None
        by, ref = R.run(rule); s = R.K.evaluate(by)["all36"]; ends.append(s["end_rs"]); rw.append((len(ref), sum(r["ret_pct"] > 0 for r in ref), s["lost"], s["trades"]))
    ends_s = sorted(ends); q = lambda f: ends_s[int(f * (len(ends_s) - 1))]
    res = {"refusals_aimed": n_ref, "candidates": cnt[0], "draws": draws, "median_end": round(q(.5)), "p10": round(q(.1)), "p90": round(q(.9)), "max": round(ends_s[-1]),
           "share_above_148.84cr": sum(e >= 1488434108 for e in ends) / draws, "share_above_223.86cr": sum(e >= 2238600000 for e in ends) / draws,
           "share_above_275.9cr": sum(e >= 2759000000 for e in ends) / draws, "share_above_four_33.9cr": sum(e > 339132844 for e in ends) / draws,
           "avg_refused": sum(r[0] for r in rw) / draws, "avg_refused_winners": sum(r[1] for r in rw) / draws, "draws_with_zero_refused_winners": sum(r[1] == 0 for r in rw)}
    print(res); json.dump(res, open(os.path.join(a6.HERE, f"check_placebo_{n_ref}.json"), "w"), indent=1)
elif what == "halves":
    d = a6.done(); b = d["base_no_rule"]; rows = [r for n, r in d.items() if n != "base_no_rule"]
    f = lambda r: r["first18"]["end"] / b["first18"]["end"]; l = lambda r: r["last18"]["end"] / b["last18"]["end"]
    seen = set(); uniq = []
    for r in rows:   # many names give the very same trades: keep one of each
        k = (r["all36"]["end"], r["all36"]["trades"], r["ref_losers"], r["ref_winners"])
        if k not in seen: seen.add(k); uniq.append(r)
    res = {"variants": len(rows), "distinct_outcomes": len(uniq)}
    print("variants", len(rows), "distinct outcomes", len(uniq))
    print("share of distinct variants better than no rule: first18", round(sum(f(r) > 1 for r in uniq) / len(uniq), 2), "last18", round(sum(l(r) > 1 for r in uniq) / len(uniq), 2),
          "both", round(sum(f(r) > 1 and l(r) > 1 for r in uniq) / len(uniq), 2))
    import math
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); rk = [0] * len(v)
        for i, j in enumerate(o): rk[j] = i
        return rk
    a, c = rank([f(r) for r in uniq]), rank([l(r) for r in uniq]); n = len(uniq); ma = (n - 1) / 2
    rho = sum((x - ma) * (y - ma) for x, y in zip(a, c)) / sum((x - ma) ** 2 for x in a)
    print("rank agreement first18 vs last18 (1 = same order, 0 = none):", round(rho, 2)); res["rank_agreement"] = round(rho, 3)
    print("\nbest 8 chosen on FIRST 18 -> what they did on the LAST 18 (x = times the no-rule money)")
    res["chosen_first18"] = []
    for r in sorted(uniq, key=f, reverse=True)[:8]:
        print(f"  {r['name'][:44]:44s} first18 x{f(r):5.2f} -> last18 x{l(r):5.2f} | live {a6.cr(r['live10']['end'])} | ref L{r['ref_losers']} W{r['ref_winners']}"); res["chosen_first18"].append([r["name"], round(f(r), 2), round(l(r), 2)])
    print("best 8 chosen on LAST 18 -> what they did on the FIRST 18")
    res["chosen_last18"] = []
    for r in sorted(uniq, key=l, reverse=True)[:8]:
        print(f"  {r['name'][:44]:44s} last18 x{l(r):5.2f} -> first18 x{f(r):5.2f} | ref L{r['ref_losers']} W{r['ref_winners']}"); res["chosen_last18"].append([r["name"], round(l(r), 2), round(f(r), 2)])
    for nm in ("A_total_side_from1_60", "K_fam2_30_all", "K_fam2_45_all", "H_only_Leader_side_60", "L_Leader_side_60+fam2_30_all", "G_total_side_60-0", "E_pause2_30_any"):
        r = d[nm]; print(f"  finalist {nm:32s} first18 x{f(r):5.2f} (rank {1 + sum(f(x) > f(r) for x in uniq)}/{len(uniq)})  last18 x{l(r):5.2f} (rank {1 + sum(l(x) > l(r) for x in uniq)}/{len(uniq)})")
        res[nm] = {"first18_x": round(f(r), 2), "first18_rank": 1 + sum(f(x) > f(r) for x in uniq), "last18_x": round(l(r), 2), "last18_rank": 1 + sum(l(x) > l(r) for x in uniq)}
    json.dump(res, open(os.path.join(a6.HERE, "check_halves.json"), "w"), indent=1)
elif what == "refused":
    for nm in list(FIN)[:6]:
        by, ref = R.run(a6.make(FIN[nm])); print("\n" + nm, "| days with a refusal:", len({r["day"] for r in ref}))
        for r in ref: print("   ", r["day"], r["time"], f"{r['book']:11s}", r["side"], f"{r['ret_pct']:7.1f}", "EXPIRY" if r["day"] in R.EXPIRY else "")
