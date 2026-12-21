"""Stage 2: the lines that passed both ways in the scan, run through the real account (one trade at a time, all the money), with neighbours and other conductors."""
import a7, json, os
BK = a7.BK
four_by, _ = BK.run(BK.CONDUCTORS["four"]); bg_by, bg_ref = BK.run(BK.CONDUCTORS["four"], BK.bg())


def card(name, by, ref, base4, basebg):
    o, sc = BK.summary(by, ref, base4); o2, _ = BK.summary(by, ref, basebg); r2 = [r for r in ref if r["rule"].startswith("2nd")]
    g = lambda k: "%d/%d Rs %s" % (o[k]["lost"], o[k]["trades"], format(o[k]["end_rs"], ","))
    row = {"name": name, "lost": o["all36"]["lost"], "trades": o["all36"]["trades"], "all36_rs": o["all36"]["end_rs"], "live10": g("live10"), "first18": g("first18"), "last18": g("last18"),
           "no_big_days": g("no_big_days"), "real_costs_rs": o["real_costs"]["end_rs"], "deepest_fall_pct": o["all36"]["deepest_fall_pct"],
           "days_vs_four_better_worse_same": o["days"], "days_vs_bg_better_worse_same": o2["days"], "all_refused_losers_small_big": o["refused"],
           "second_filter_refused_losers_small_big": [sum(r["ret_pct"] <= 0 for r in r2), sum(0 < r["ret_pct"] < 20 for r in r2), sum(r["ret_pct"] >= 20 for r in r2)],
           "second_filter_refused": [(r["day"], r["time"], r["book"], r["ret_pct"]) for r in r2]}
    print(json.dumps({k: v for k, v in row.items() if k != "second_filter_refused"})); return row


out = [card("today's four", four_by, [], four_by, bg_by), card("B + G", bg_by, bg_ref, four_by, bg_by)]
TRY = [("spot_orb45", "iv_push_pct_10", True, t, tag) for t, tag in ((-0.3715, "cut chosen on first 18"), (-0.2837, "cut chosen on last 18"), (-0.6, "neighbour"), (-0.15, "neighbour"), (0.0, "neighbour"))] + \
      [("all", "fut_way_300", False, t, tag) for t, tag in ((54.86, "cut chosen on first 18"), (42.67, "cut chosen on last 18"), (35.0, "neighbour"), (48.0, "neighbour"), (65.0, "neighbour"), (80.0, "neighbour"))]
for book, reading, low, thr, tag in TRY:
    rule = a7.with_bg(a7.second(book, reading, low, thr)); by, ref = BK.run(BK.CONDUCTORS["four"], rule)
    name = "BG_plus_%s_%s_%s_%g" % (a7.NAME[book].replace(" ", "_"), reading, "under" if low else "over", thr)
    row = card(name, by, ref, four_by, bg_by); row["how"] = tag; out.append(row)
    if "chosen" in tag:
        BK.save(a7.HERE, name.replace(".", "p").replace("-", "m"), by, "B + G, and %s refused when %s is %s %g (%s). Scan result: within what shuffled results give; NOT put forward." % (a7.NAME[book], reading, "under" if low else "over", thr, tag), ref)
BK.save(a7.HERE, "BG_plain", bg_by, "today's four with filter B and rule G, the comparison", bg_ref)
other = []
for cn in ("c9s", "cxe", "ts_three"):
    spec = BK.CONDUCTORS[cn]; b0, _ = BK.run(spec); b1, r1 = BK.run(spec, BK.bg()); o1, _ = BK.summary(b1, r1, b0)
    other.append({"conductor": cn, "rule": "B + G", "lost": o1["all36"]["lost"], "trades": o1["all36"]["trades"], "all36_rs": o1["all36"]["end_rs"]})
    for book, reading, low, thr, tag in TRY:
        if "chosen" not in tag: continue
        b2, r2 = BK.run(spec, a7.with_bg(a7.second(book, reading, low, thr))); o2, _ = BK.summary(b2, r2, b1)
        other.append({"conductor": cn, "rule": "%s %s %g" % (a7.NAME[book], reading, thr), "lost": o2["all36"]["lost"], "trades": o2["all36"]["trades"], "all36_rs": o2["all36"]["end_rs"],
                      "days_vs_its_bg": o2["days"], "first18_rs": o2["first18"]["end_rs"], "last18_rs": o2["last18"]["end_rs"]})
    for x in other[-5:]: print(json.dumps(x))
json.dump({"account": out, "other_conductors": other}, open(os.path.join(a7.HERE, "full.json"), "w"), indent=1)
