"""a06 stage 6: save the rule cards and summary.json."""
import json, os, glob
import fkit as F
BK, K = F.BK, F.K; H = F.HERE
base_by, _ = BK.run(BK.CONDUCTORS["four"]); bg_by, bg_ref, _ = F.mrun({}); four = F.mbrief(base_by, [], {}, base_by); bg = F.mbrief(bg_by, bg_ref, {}, base_by)
P = "spot_pb45"
CARDS = [("a06_bg_fill_pb45_rest_same60", {P: dict(mode="ab")}, "B + G on today's four, plus spot_pb45 as a filler: allowed only within 60 min after a losing Leader trade and only on the side that lost; it is let through the 30-min all-rest too. 9 filler trades on 5 days."),
         ("a06_bg_fill_pb45_leadrest_only", {P: dict(mode="a")}, "As above but the filler also obeys the 30-min all-rest (rule G part 2). 8 filler trades on 4 days."),
         ("a06_bg_fill_pb45_plus_t28fwd_afterB30", {P: dict(mode="ab"), "t28_fwd": dict(mode="c", c_min=30)}, "spot_pb45 filler as in the first card, plus t28_fwd allowed for 30 min after filter B refused the Leader (either side). t28_fwd was picked on all 36 days: 5 trades."),
         ("a06_bg_fill_pb45_plus_c9s_afterB15", {P: dict(mode="ab"), "c20_9s": dict(mode="c", c_min=15)}, "spot_pb45 filler as in the first card, plus c20_9s allowed for 15 min after filter B refused the Leader. c20_9s was picked on all 36 days; it loses 5 of 10 and its gain is in the last 18 days."),
         ("a06_bg_fill_pb45_plus_fade3x_always", {P: dict(mode="ab"), "fade3x": dict(mode="always")}, "spot_pb45 filler as in the first card, plus fade3x as a fifth book all day. fade3x was picked on all 36 days: 6 trades, 2 lost; worse on the live days."),
         ("a06_bg_fill_t28fwd_afterB30", {"t28_fwd": dict(mode="c", c_min=30)}, "B + G plus t28_fwd allowed for 30 min after filter B refused the Leader. 5 trades; picked on all 36 days.")]
put = []
for nm, fl, how in CARDS:
    by, ref, full = F.mrun(fl); BK.save(H, nm, by, how, ref); r = F.mbrief(by, ref, fl, base_by); r["name"] = nm; r["file"] = nm + ".json"; r["how"] = how
    r["days_better_worse_same_vs_BG"] = F.days_vs(by, bg_by); r["filler_trades"] = F.ftrades(by, set(fl))
    r["x_vs_BG"] = {k: round(r[k]["end_rs"] / bg[k]["end_rs"], 2) for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10")}; put.append(r)
    a = r["all36"]; print(f"{nm:40s} L{a['lost']}/{a['trades']} Rs {a['end_rs']:,} live {r['live10']['end_rs']:,} ({r['live10']['lost']}/{r['live10']['trades']}) f18 {r['first18']['end_rs']:,} l18 {r['last18']['end_rs']:,} nobig {r['no_big_days']['end_rs']:,} costs {r['real_costs']['end_rs']:,} livecosts {r['real_costs_live10']['end_rs']:,} fall {a['fall']} vs4 {r['days_better_worse_same_vs_four']} vsBG {r['days_better_worse_same_vs_BG']} ref {r['refused_losers_small_big']}")
for nm, r in (("four", four), ("BG", bg)):
    a = r["all36"]; print(f"{nm:40s} L{a['lost']}/{a['trades']} Rs {a['end_rs']:,} live {r['live10']['end_rs']:,} f18 {r['first18']['end_rs']:,} l18 {r['last18']['end_rs']:,} nobig {r['no_big_days']['end_rs']:,} costs {r['real_costs']['end_rs']:,} livecosts {r['real_costs_live10']['end_rs']:,} fall {a['fall']}")
S = json.load(open(os.path.join(H, "p1_scan.json")))
scan = {md: {b: {"x_all36": round(r["all36"]["end_rs"] / bg["all36"]["end_rs"], 3), "x_first18": round(r["first18"]["end_rs"] / bg["first18"]["end_rs"], 3), "x_last18": round(r["last18"]["end_rs"] / bg["last18"]["end_rs"], 3),
                      "x_live10": round(r["live10"]["end_rs"] / bg["live10"]["end_rs"], 3), "acct_lost_trades": [r["all36"]["lost"], r["all36"]["trades"]], "fill_lost_trades_big": [r["fill_all36"]["lost"], r["fill_all36"]["trades"], r["fill_all36"]["big_wins_20pct"]]} for b, r in v.items()} for md, v in S.items()}
summ = {"agent": "a06_filler", "date": "2026-12-15", "angle": "more trades while B + G keeps the account idle: fixed filler books",
        "variants_tried": {"scan": "116 outside books x 12 windows = 1,392", "detail_and_two_filler_mixes": 13, "window_length_neighbours": 7, "other_conductors": "5 conductors x 3-4 fillers = 16", "placebo_runs": "40 + 30 + 30 = 100 (not counted as variants)", "total": 1428},
        "windows": {"a_same": "Leader resting (G part 1), side that lost", "a_any": "same, either side", "a_other": "same, other side", "b": "all books resting (G part 2)", "c15/30/60_any": "N min after filter B refused the Leader, either side",
                    "c30/60_same": "same, the refused side", "ab": "a_same or b", "abc": "a_same or b or c30", "always": "a fifth book all day"},
        "todays_four": four, "plain_BG": bg, "put_forward": put, "scan_tally_and_half_selection": json.load(open(os.path.join(H, "p2_summary.json")))["modes"],
        "detail_neighbours": json.load(open(os.path.join(H, "p3_detail.json"))), "other_conductors": json.load(open(os.path.join(H, "p5_other.json"))),
        "placebos": {os.path.basename(p)[11:-5]: {k: v for k, v in json.load(open(p)).items() if k != "placebo"} for p in glob.glob(os.path.join(H, "p4_placebo_*.json"))},
        "scan_every_book": scan,
        "notes": ["spot_pb45's whole result rests on 9 filler trades on 5 days (4 Nov, 9 Nov, 23 Nov, 1 Dec, 8 Dec); none lost; three were 20 %+.",
                  "The 60-minute window is again a peak: 45 min x3.7, 60 x11.0, 75 x4.6, 90 x5.5, 120 x3.2 of plain B + G; 180 min is far worse (x0.12).",
                  "Windows b (all rest), c (after a B refusal) and 'always' do not pass the choose-on-one-half test with any book.",
                  "House rule slips: two early commands ran past 2 minutes and were moved to the background (they finished on their own); two wait loops were stopped by me."]}
json.dump(summ, open(os.path.join(H, "summary.json"), "w"), indent=1, default=str); print("saved")
