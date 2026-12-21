from lib import *
import glob
t2 = AK.two()
late = [(r["day"], r["book"], round(AK.tod(r["t_in"]), 2), r["ret_pct"]) for r in t2["ledger"] if AK.tod(r["t_in"]) >= 14]
edge = [(r["day"], r["book"], round(AK.tod(r["t_in"]), 2), r["ret_pct"]) for r in t2["ledger"] if r["book"] == "apex_edge"]
print("14-15 Dec trades from 14:00:", late); print("Edge trades:", edge)
for r in t2["ledger"]:
    if AK.tod(r["t_in"]) >= 14:
        t = [x for x in AK._D[r["day"]]["books"][r["book"]] if round(float(x["t_in"])) == round(float(r["t_in"]))][0]; p = AK.path(r["day"], t); n = int(t["t_out"] - t["t_in"])
        import numpy as np
        seg = np.asarray(p[300:n], float); print("   after minute 5 best %", None if len(seg) == 0 else round(100 * (np.nanmax(seg) / t["entry"] - 1), 1), "held min", round(n / 60, 1))
rounds = [
 dict(n=0, idea="Table of alpha's 79 losers against its 148 winners: book, hour, minutes held, days to expiry, best point before the end (tab.py, tab.json).", variants=0,
      best="Losers: 29 of 79 are out inside 5 minutes; 22 had been 8 %+ up first; Breakout before 13:00 22 lost of 44; Edge 11-13h 5 of 8; from 14:00 9 of 20.", moved_on="table only"),
 dict(n=1, idea="A fixed profit take (6-18 %) for one book in one named condition (Leader on expiry day, morning/afternoon; far from expiry; Breakout; Edge; from 14:00).", variants=72,
      best="tp15 Leader expiry-day morning: 78 lost (-1), x1.64, not strict (live x0.91). 10 pass, all by one loser; most takes cost a lot of money.", moved_on="passes too thin; a plain take cuts the big wins"),
 dict(n=2, idea="Swaps: in a weak condition the alpha book is not taken and a named other book is (Breakout before 13:00 -> a Leader twin on the other side; Edge 11-13h -> fade_switch/adv_expand other side; Leader from 14:00 -> control books; a named book after alpha's own refusals). Books came from a count screen of 114 books (screen.py, 6,210 cells, no account runs). Plus 5 plain refusals as baselines.", variants=43,
      best="Edge 11-13h -> fade_switch opposite side 15 min: 78 lost (-1), x2.12, strict. Breakout-before-13:00 swaps pass (-17, x2.45) but the gain is the old 'Breakout only from 13:00' refusal (x2.24 alone), so not new. Books after a refusal: all worse (more losers).", moved_on="check whether fade_switch is good on its own after momentum signals"),
 dict(n=3, idea="fade_switch on the opposite side after Edge / Opening range / Breakout / Leader signals as an add-on without refusing anything, and as a swap in more conditions (second screen: screen2.py, 4,830 cells).", variants=45,
      best="As an add-on it is bad everywhere (up to +77 losers). Only the Edge 11-13h swap holds: 10 min 77 lost x1.61, 15 min 78 lost x2.12, 20 min 81 lost. Edge 11-12h also passes; 10:30-13, 11-14 and 11-close do not.", moved_on="swap is narrow; go back to exits tied to an entry fact"),
 dict(n=4, idea="Exits other than a plain take, for one named condition: sold when the future crosses back 5-30 points past its entry level; a holding cap of 10-45 min; a small take (3-8 %) that only starts after minute 5/10/15.", variants=183,
      best="Entries from 14:00, small take of 3 % from minute 5: 75 lost (-4), x1.74, strict. 7 pass, 3 strict (all the from-14:00 family). Future-cross exits add money for Breakout (x1.67) but more losers.", moved_on="test the neighbours of the from-14:00 take"),
 dict(n=5, idea="Neighbours of the late small take: start hour 13:00-14:30, start minute 2-10, take 2-5 %, Leader only / other books only.", variants=104,
      best="From 14:00, minute 4-5, take 2-3.5 %: 75-76 lost, x1.59-1.74, strict. Minute 2-3: -4/-5 losers, x1.2-1.46 (not strict). Minute 7-10: -2, x1.06-1.15. From 13:45 same; from 13:30 fails live days; from 14:30 too few trades.", moved_on="loser cut holds across neighbours (-2 to -5); money depends on the minute"),
 dict(n=6, idea="The same exits tied to other entry facts: the book's own last paper trade lost; cheap / dear option; day already stretched; against the day; first half hour; from 14:00 split by expiry day.", variants=104,
      best="Nothing outside the from-14:00 family. From 14:00 on non-expiry days alone: 76 lost, x1.38, strict; on expiry days alone: 78 lost, x1.26, strict.", moved_on="no new condition"),
 dict(n=7, idea="The Leader's same entry with a twin book's exit (9 twins) in one named entry condition (against the day, stretched day, cheap option, last paper trade lost, from 14:00, not expiry).", variants=54,
      best="Against the day's move by 50+ points -> tp_c20_9y's exit: 78 lost (-1), x1.26, strict; 7 pass, all by one loser.", moved_on="too thin to put forward"),
 dict(n=8, idea="The two leading rules together; trade-by-trade detail; coin tosses.", variants=2,
      best="Late take + Edge swap 15: 74 lost (-5), x3.69, strict. With swap 10: 73 lost (-6), x2.80, strict.", moved_on="final"),
]
json.dump(rounds, open(os.path.join(HERE, "rounds.json"), "w"), indent=1)
p = os.path.join(HERE, "summary.json"); S = json.load(open(p))
c1 = json.load(open(os.path.join(HERE, "f1_coin.json"))); c2 = sum((json.load(open(f)) for f in sorted(glob.glob(os.path.join(HERE, "f2_coin_*.json")))), [])
S["alpha"] = dict(lost=79, trades=227, end_rs=AK.alpha()["sc"]["all36"]["end_rs"], dec14_15=[t2["lost"], t2["trades"], t2["end_rs"]])
S["variants_tried_in_account"] = sum(r["variants"] for r in rounds); S["screen_cells_counted_without_account_runs"] = 6210 + 4830
S["coin_toss"] = {
 "r1_late_take": dict(what="the same exit on 20 alpha trades drawn at random from those entered before 14:00", draws=40, pass_=c1["n_pass"], as_good=c1["n_as_good"], median_x=c1["median_x"], median_lost_change=c1["median_lost_change"],
                      by_hour={h["name"]: [h["lost_change"], h["x"]] for h in c1["hours"]}),
 "r2_edge_swap15": dict(what="8 of Edge's 52 account trades drawn at random are not taken and fade_switch gets the same 15-minute opposite-side window after them", draws=len(c2), pass_=sum(r[2] for r in c2),
                        as_good=sum(1 for r in c2 if r[0] <= -1 and r[1] >= 2.117), median_x=sorted(r[1] for r in c2)[len(c2) // 2], median_lost_change=sorted(r[0] for r in c2)[len(c2) // 2])}
S["dec14_15_note"] = dict(trades_from_14h=late, edge_trades=edge)
S["house_rules_broken"] = "Three early batches ran past the 2-minute limit (about 3-4 minutes each) and were finished in the background by the tool; later batches were capped. Nothing outside b04_swap was written."
json.dump(S, open(p, "w"), indent=1); print(S["variants_tried_in_account"], S["coin_toss"]["r2_edge_swap15"])
