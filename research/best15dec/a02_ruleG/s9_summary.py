import g2, json, glob, os
BK = g2.BK
by = g2.base("four"); o, sc = BK.summary(by, [], by)
four = {k: o[k] for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs")}
print(json.dumps(four)[:900])
allr = []
for f in sorted(glob.glob(os.path.join(g2.HERE, "results_*.json"))):
    allr += [dict(r, batch=os.path.basename(f)) for r in json.load(open(f))]
grid = {r["name"]: r for r in allr if r["name"].startswith("g_")}
L1 = [0, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80]; L2 = [0, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]
tab = lambda f: {str(a): {str(b): f(grid["g_%d_%d" % (a, b)]) for b in L2} for a in L1}
out = {"study": "a02 rule G, two parts, filter B kept; 15 Dec 2026", "runs": len(allr), "todays_four": four,
       "grid_money_crore (rows: Leader rest minutes, columns: two-losses rest minutes)": tab(lambda r: round(r["money"] / 1e7, 1)),
       "grid_lost_of_trades": tab(lambda r: "%d/%d" % (r["lost"], r["trades"])),
       "grid_refused [losers, small winners, wins 20%+]": tab(lambda r: r["refused"]),
       "findings": [
        "With B in place, part 2 does most of the work: B alone 55.6 cr, B + part 1 (60) 169.5 cr, B + part 2 (30) 349.8 cr, both 386.9 cr.",
        "Part 2 as it fires in B + G is only ever the Breakout (noise_brk) losing twice running; Leader / Pullback / Opening-range doubles change nothing. Its worth comes from the OTHER books resting: only the family resting gives 186 cr.",
        "Part 2 minutes: 20-45 is a shelf (327-387 cr), 15 gives 186, 50 gives 248, 55-60 give 111-120 and start refusing wins of 20 %+. Same shape on c9s, cxe, clock.",
        "Part 1 minutes with part 2 at 30: 0 -> 350, 30-35 -> 398, 40-50 -> 401, 55-60 -> 387, 65-70 -> 304, 75 -> 372, 80 -> 185. A shelf from 30 to 60, not a peak; from 65 it refuses a win of 20 %+.",
        "Early lift (20-40 points), give-back only, before 13:00 / 14:00: no effect at 60 minutes or under once B and part 2 are on (part 1 refuses only 3 trades in B + G). Give-back only rescues the 65-75 minute versions (93/232, 395.2 cr, no 20 %+ win refused).",
        "Two losses on the same side: no effect (they already are). Rest only on that side or only that family: worse (186 cr).",
        "A win in between must reset the count: ignoring wins in between gives 176-261 cr and refuses wins of 20 %+. Allowing another family's LOSS in between adds one refused loser (8 Dec 14:29, -2.1 %): 93/232, 395.2 cr.",
        "Choosing minutes on one half does not carry: best on first 18 is (0, 60) = 1.38 cr there but 1.57 cr on the last 18 against 4.05 for (60, 30); best on last 18 is 75 minutes = 5.06 cr there but 60-72 lakh on the first 18 against 93 lakh.",
        "Placebos: rest after two WINS running 49.6 cr; Leader rests on the OTHER side 172.8 cr; window moved to 60-120 minutes 37.3 cr. All far below B + G.",
        "Every improvement over plain B + G found here rests on 1 to 4 trades."],
       "saved_rule_cards": ["bg_plain", "bg_p1_40_p2_30_lossbetween", "bg_p1_60_p2_30_lossbetween", "bg_p1_60_p2_40_lossbetween", "b_part2_only_30", "b_part1_only_60"],
       "everything_tried": allr}
json.dump(out, open(os.path.join(g2.HERE, "summary.json"), "w"), indent=1)
print(len(allr), len({json.dumps([r["conductor"], r["p1"], r["p2"]], sort_keys=True) for r in allr}))
