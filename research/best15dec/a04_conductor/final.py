"""15 Dec, a04: the finalists run again, saved as cards, with the checks. Writes summary.json and the cards in this folder."""
import json, os, sys, time, statistics
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import a04 as A, show as S
BK, K = A.BK, A.K
ts, c9s, fx = "ts_c20_9y", "c20_9s", "fx_c20_9y"
cxe = lambda day, hr: ts if day in BK.EXPIRY else c9s
clk = lambda day, hr: fx if hr < 11.0 else ts
FIN = {
 "four_BG":               ({"lead": ts, "others": BK.REST, "extra": []}, "bg", "Today's four + filter B + rule G (the yardstick)"),
 "four_fade3x_BG":        ({"lead": ts, "others": BK.REST, "extra": ["fade3x"]}, "bg", "Today's four + fade3x as an extra book + B + G"),
 "four_fade60x_BG":       ({"lead": ts, "others": BK.REST, "extra": ["fade60x"]}, "bg", "Today's four + fade60x as an extra book + B + G"),
 "four_fade60x_BGx":      ({"lead": ts, "others": BK.REST, "extra": ["fade60x"]}, "x2", "Today's four + fade60x extra + B + G, part 2 of G not counting / not resting the extra book"),
 "three_fade3x_BG":       ({"lead": ts, "others": A.THREE, "extra": ["fade3x"]}, "bg", "ts_c20_9y + Opening range + Pullback (no Breakout) + fade3x extra + B + G"),
 "cxe_three_BG":          ({"lead": cxe, "others": A.THREE, "extra": []}, "bg", "Leader by kind of day (ts_c20_9y expiry days, c20_9s others) + Opening range + Pullback, no Breakout, + B + G"),
 "cxe_three_fade3x_BG":   ({"lead": cxe, "others": A.THREE, "extra": ["fade3x"]}, "bg", "Leader by kind of day + Opening range + Pullback, no Breakout, + fade3x extra + B + G"),
 "cxe_four_fade3x_BG":    ({"lead": cxe, "others": BK.REST, "extra": ["fade3x"]}, "bg", "Leader by kind of day + the other three + fade3x extra + B + G"),
 "clock_fx_ts_11_BG":     ({"lead": clk, "others": BK.REST, "extra": []}, "bg", "Leader by the clock: fx_c20_9y before 11:00, ts_c20_9y after, + the other three + B + G"),
 "clock_fx_ts_fade3x_BG": ({"lead": clk, "others": BK.REST, "extra": ["fade3x"]}, "bg", "Leader by the clock (fx before 11:00, ts after) + the other three + fade3x extra + B + G"),
}
tk = lambda x: (round(float(x["t_in"])), x["key"])          # a trade is the same trade whichever twin book took it
hm = lambda t: time.strftime("%H:%M", time.gmtime(float(t) + 19800))
R = A.ref(); out = {"finalists": {}}; runs = {}


def fig(by, refd):
    o, sc = BK.summary(by, refd, R["four"]); r = {}
    for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10"):
        r[k] = {"lost": o[k]["lost"], "trades": o[k]["trades"], "end_rs": o[k]["end_rs"], "deepest_fall_pct": o[k]["deepest_fall_pct"]}
    r["refused_losers_smallwin_bigwin"] = o["refused"]; r["days_better_worse_same_vs_four"] = o["days"]
    pct = {x["day"]: x["day_pct"] for x in sc["day_by_day"]}; bp = {x["day"]: x["day_pct"] for x in K.evaluate(R["bg"])["day_by_day"]}
    add = drop = bet = wor = 0
    for d in K.DAYS:
        a = {tk(x) for x in by[d]}; b = {tk(x) for x in R["bg"][d]}; add += len(a - b); drop += len(b - a)
        if a != b:
            bet += pct[d] > bp[d]; wor += pct[d] < bp[d]
    r["vs_four_BG"] = {"trades_added": add, "trades_dropped": drop, "days_better": bet, "days_worse": wor}
    return r, sc


for nm, (spec, mode, how) in FIN.items():
    by, refd = BK.run(spec, A.rule_for(mode, spec["extra"])); r, sc = fig(by, refd); r["how"] = how
    if spec["extra"]:
        r["extra_book_trades"] = [{"day": x["day"], "in": hm(x["t_in"]), "out": hm(x["t_out"]), "side": x["side"], "ret_pct": x["ret_pct"], "pnl_rs": x["pnl_rs"]} for x in sc["ledger"] if x["book"] in spec["extra"]]
    BK.save(HERE, nm, by, how, refd); out["finalists"][nm] = r; runs[nm] = by
    a = r["all36"]; v = r["vs_four_BG"]
    print(f"{nm:22s} L{a['lost']:3d}/{a['trades']:3d} {a['end_rs']/1e7:8.2f}cr live {r['live10']['end_rs']:>9,d} ({r['live10']['lost']}/{r['live10']['trades']}) f18 {r['first18']['end_rs']/1e5:6.1f}L l18 {r['last18']['end_rs']/1e7:5.2f}cr nobig {r['no_big_days']['end_rs']/1e7:5.2f}cr costs {r['real_costs']['end_rs']/1e7:4.2f}cr fall {a['deepest_fall_pct']:.0f} ref {r['refused_losers_smallwin_bigwin']} d4 {r['days_better_worse_same_vs_four']} +{v['trades_added']}/-{v['trades_dropped']} dBG {v['days_better']}/{v['days_worse']}")
    for x in r.get("extra_book_trades", []): print("     ", x)

# leave one extra-book trade out: how much rests on each
loo = {}
for nm in ("four_fade3x_BG", "four_fade60x_BGx"):
    spec, mode, _ = FIN[nm]; base = A.rule_for(mode, spec["extra"]); loo[nm] = []
    for x in out["finalists"][nm]["extra_book_trades"]:
        def cut(day, trig, m, t, closed, ctx, x=x):
            return "left out" if m["book"] in spec["extra"] and day == x["day"] and hm(t["t_in"]) == x["in"] else None
        by, refd = BK.run(spec, BK.both(cut, base)); r, _ = fig(by, refd)
        loo[nm].append({"left_out": x["day"] + " " + x["in"], "its_ret_pct": x["ret_pct"], "all36": r["all36"]["end_rs"], "first18": r["first18"]["end_rs"], "last18": r["last18"]["end_rs"], "live10": r["live10"]["end_rs"], "real_costs": r["real_costs"]["end_rs"]})
        print(nm, "without", x["day"], x["in"], f"{x['ret_pct']:+.1f}%", "->", f"{r['all36']['end_rs']/1e7:.2f}cr f18 {r['first18']['end_rs']/1e5:.1f}L l18 {r['last18']['end_rs']/1e7:.2f}cr live {r['live10']['end_rs']:,} costs {r['real_costs']['end_rs']/1e7:.2f}cr")
out["leave_one_extra_trade_out"] = loo

# chosen on one half, read on the other (from the sweep rows)
half = {}
for s in ("L", "X", "C", "C2", "E", "F"):
    rows = {k: v for k, v in S.load({s}).items() if not k.endswith("plain")}
    for a, b in (("first18", "last18"), ("last18", "first18")):
        top = sorted(rows, key=lambda k: -rows[k][a][2])[:10]
        half[f"{s}: top 10 on {a}, beat four+B+G on {b}"] = [sum(rows[k][b][2] > S.BG[b][2] for k in top), 10, top[0], round(rows[top[0]][b][2] / S.BG[b][2], 2)]
    half[f"{s}: pools"] = len(rows); half[f"{s}: beat four+B+G on all36 money"] = sum(v["all36"][2] > S.BG["all36"][2] for v in rows.values())
    half[f"{s}: fewer losers AND more money"] = sum(v["all36"][2] > S.BG["all36"][2] and v["all36"][0] < S.BG["all36"][0] for v in rows.values())
    half[f"{s}: beat on first18, last18, live, real costs together"] = [k for k, v in rows.items() if all(S.beats(v))]
for k, v in half.items(): print(k, v)
out["half_checks"] = half
allr = S.load(); out["variants_tried"] = len(allr) + len(FIN) + sum(len(v) for v in loo.values()); out["all_rows"] = "rows_L/X/C/C2/E/F/Z.json (one row per pool: [lost, trades, end_rs, deepest fall] per window)"
out["name_key"] = "L|lead|B1 with Breakout / B0 without|rule ; X|expiry-day book|other-day book|B1/B0|rule ; C|morning book|afternoon book|cut hour|B1/B0|rule ; E|lead|extra book|rule (three books, no Breakout) ; F|extra|rule (four + extra) ; XE|expiry book|other book|extra|rule. rule: bg = B + G, x2 = part 2 of G neither counts nor rests the extra book, x1 = does not count it but rests it, plain = no rule"
json.dump(out, open(os.path.join(HERE, "summary.json"), "w"), indent=1, default=str); print("variants", out["variants_tried"])
