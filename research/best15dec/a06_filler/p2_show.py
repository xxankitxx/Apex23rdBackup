"""a06 stage 2: read the scan. Tally per window; choose on one half, read the other. Writes p2_summary.json."""
import json, os
import fkit as F
K = F.K; S = json.load(open(os.path.join(F.HERE, "p1_scan.json")))
by0, ref0, _, has = F.bg_base(); base_by, _ = F.BK.run(F.BK.CONDUCTORS["four"]); B = F.brief(by0, ref0, None, base_by)
x = lambda r, k: r[k]["end_rs"] / B[k]["end_rs"]
out = {"plain_BG": B, "days_with_window": {k: len(v) for k, v in has.items()}, "modes": {}}
def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v)
    for i, j in enumerate(o): r[j] = i
    return r
def corr(a, b):
    import numpy as np
    return round(float(np.corrcoef(rank(a), rank(b))[0, 1]), 2) if len(a) > 2 else None
for md, books in S.items():
    tr = {b: r for b, r in books.items() if r["fill_all36"]["trades"] > 0}
    m = {"fillers_tried": len(books), "fillers_that_traded": len(tr), "more_money": sum(x(r, "all36") > 1 for r in tr.values()), "more_costs": sum(x(r, "real_costs") > 1 for r in tr.values()),
         "more_live": sum(x(r, "live10") > 1 for r in tr.values()), "more_first18": sum(x(r, "first18") > 1 for r in tr.values()), "more_last18": sum(x(r, "last18") > 1 for r in tr.values()),
         "more_both_halves": sum(x(r, "first18") > 1 and x(r, "last18") > 1 for r in tr.values()), "more_no_big": sum(x(r, "no_big_days") > 1 for r in tr.values()),
         "all_checks": sum(all(x(r, k) > 1 for k in ("all36", "real_costs", "live10", "first18", "last18", "no_big_days")) for r in tr.values()),
         "all_checks_no_more_losers": sorted(b for b, r in tr.items() if all(x(r, k) > 1 for k in ("all36", "real_costs", "live10", "first18", "last18", "no_big_days")) and r["all36"]["lost"] <= B["all36"]["lost"] + 1),
         "filler_trades": sum(r["fill_all36"]["trades"] for r in tr.values()), "filler_lost": sum(r["fill_all36"]["lost"] for r in tr.values()),
         "filler_big_wins": sum(r["fill_all36"]["big_wins_20pct"] for r in tr.values()), "filler_big_losses": sum(r["fill_all36"]["big_losses_20pct"] for r in tr.values())}
    both = [b for b, r in tr.items() if r["fill_first18"]["trades"] and r["fill_last18"]["trades"]]
    m["rank_link_first18_to_last18"] = corr([x(tr[b], "first18") for b in both], [x(tr[b], "last18") for b in both])
    def pick(ch, rd, n=5):
        c = sorted((b for b in tr if tr[b]["fill_" + ch]["trades"] >= 3), key=lambda b: -x(tr[b], ch))[:n]
        return [{"book": b, ch + "_x": round(x(tr[b], ch), 2), rd + "_x": round(x(tr[b], rd), 2), "all36_x": round(x(tr[b], "all36"), 2), "costs_x": round(x(tr[b], "real_costs"), 2), "live_x": round(x(tr[b], "live10"), 2),
                 "fill_" + ch: tr[b]["fill_" + ch], "fill_" + rd: tr[b]["fill_" + rd], "acct_lost": tr[b]["all36"]["lost"], "acct_trades": tr[b]["all36"]["trades"]} for b in c]
    m["top5_on_first18"] = pick("first18", "last18"); m["top5_on_last18"] = pick("last18", "first18")
    m["top8_all36"] = [{"book": b, "all36_x": round(x(r, "all36"), 2), "first18_x": round(x(r, "first18"), 2), "last18_x": round(x(r, "last18"), 2), "live_x": round(x(r, "live10"), 2), "nobig_x": round(x(r, "no_big_days"), 2), "costs_x": round(x(r, "real_costs"), 2),
                        "fill": r["fill_all36"], "acct": [r["all36"]["lost"], r["all36"]["trades"]]} for b, r in sorted(tr.items(), key=lambda kv: -x(kv[1], "all36"))[:8]]
    out["modes"][md] = m
    print(f"\n== {md}: traded {m['fillers_that_traded']}/{m['fillers_tried']} more money {m['more_money']} costs {m['more_costs']} live {m['more_live']} f18 {m['more_first18']} l18 {m['more_last18']} both {m['more_both_halves']} nobig {m['more_no_big']} ALL {m['all_checks']} | filler trades {m['filler_trades']} lost {m['filler_lost']} big wins {m['filler_big_wins']} big losses {m['filler_big_losses']} link {m['rank_link_first18_to_last18']}")
    print("  all checks, no more losers:", m["all_checks_no_more_losers"])
    for t in m["top5_on_first18"]:
        print(f"  pick f18 {t['book']:22s} f18 x{t['first18_x']:6.2f} ({t['fill_first18']['lost']}/{t['fill_first18']['trades']}) -> l18 x{t['last18_x']:5.2f} ({t['fill_last18']['lost']}/{t['fill_last18']['trades']} big {t['fill_last18']['big_wins_20pct']}) all x{t['all36_x']} live x{t['live_x']}")
    for t in m["top5_on_last18"]:
        print(f"  pick l18 {t['book']:22s} l18 x{t['last18_x']:6.2f} ({t['fill_last18']['lost']}/{t['fill_last18']['trades']}) -> f18 x{t['first18_x']:5.2f} ({t['fill_first18']['lost']}/{t['fill_first18']['trades']} big {t['fill_first18']['big_wins_20pct']}) all x{t['all36_x']} live x{t['live_x']}")
    for t in m["top8_all36"][:6]:
        print(f"  top all  {t['book']:22s} x{t['all36_x']:7.2f} f18 x{t['first18_x']:5.2f} l18 x{t['last18_x']:5.2f} live x{t['live_x']:4.2f} nobig x{t['nobig_x']:5.2f} costs x{t['costs_x']:4.2f} fill {t['fill']['lost']}/{t['fill']['trades']} big {t['fill']['big_wins_20pct']} days {t['fill']['days']} acct {t['acct']}")
json.dump(out, open(os.path.join(F.HERE, "p2_summary.json"), "w"), indent=1)
