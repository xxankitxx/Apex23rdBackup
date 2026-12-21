"""15 Dec 2026: docs/137 from own/*.json, verify_own.json and the agents' saved files.   py -3.13 research/rule3_15dec/report_pdf.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "137_RULE_3_TEN_AGENTS_REST_AFTER_A_LOSS_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout"}
V = json.load(open(os.path.join(HERE, "verify_own.json")))
O = {n: json.load(open(os.path.join(HERE, "own", n + ".json"), encoding="utf-8")) for n in V}
FILL = json.load(open(os.path.join(HERE, "a09_across", "a09_fill_spot_pb45_same60.json"), encoding="utf-8"))
LAB = {"four": "Today, no rule", "r3": "Rule 3 as tested (60 min, side that lost)", "leader60": "A. Only the Leader rests, 60 min", "leader60_brk15": "B. Leader 60 min, Breakout 15 min",
       "r3_fav30": "C. Rule 3, lifted when the market moves 30 pts the trade's way", "r3_fav20": "C2. Same at 20 pts", "r3_giveback": "D. Rule 3 only after a loss that was in profit first",
       "r3_before13": "E. Rule 3 only before 13:00", "fam2_30": "F. A family loses twice running: all rest 30 min", "leader60_fam2_30": "G. A + F together",
       "lead_brk_after_any": "H. Leader and Breakout rest after ANY book's loss on that side", "r3_45": "Rule 3 at 45 min", "r3_75": "Rule 3 at 75 min", "r3_90": "Rule 3 at 90 min"}
ORDER = ["four", "r3", "leader60", "leader60_brk15", "r3_fav30", "r3_fav20", "r3_giveback", "r3_before13", "fam2_30", "leader60_fam2_30", "lead_brk_after_any", "r3_45", "r3_75", "r3_90"]
AG = [
 ("1. How long the rest lasts", 683, ["55 to 79 minutes all give Rs 97 to 155 crore; under 55 it is Rs 43 to 88 crore; from 80 minutes it falls away (Rs 35 crore at 90, Rs 12 crore for the rest of the day).",
   "Why: inside 60 minutes of a same-side loss 25 trades came and 17 lost, one big winner. From 60 to 120 minutes 26 came, only 9 lost, and 7 gained 30 % or more. Long rests turn those away.",
   "The Leader's 12 repeat trades inside the hour lost 10 times; the best gain was 6.6 %. The Breakout's 60-minute rest is what refuses the +48 % winner of 6 Nov; a 15-minute rest keeps it.",
   "Rests counted in index points or signals skipped, instead of minutes, were worse."]),
 ("2. Who rests", 2400, ["Rule 3 only ever fires on two books. Leader: 7 refused, all losers. Breakout: 6 losers and 6 winners, a coin toss. Opening range and Pullback never repeat a side within the hour.",
   "The whole account resting is worse (Rs 83.8 crore, 25 winners refused). Resting every family except the loser is worse than no rule.",
   "Leader and Breakout resting after ANY book's loss on that side (rule H) gave the fewest losers of the leading rules, 93, but refused 12 winners.",
   "5 of the Leader's 7 refused losers fell on expiry days (9 Nov, 23 Nov, 1 Dec), so 'the Leader rests' may be partly an expiry-day effect."]),
 ("3. What counts as a loss", 460, ["The loss that is followed by more losing is the give-back: a trade that was in profit and then lost. After losses that were never in profit, the next same-side trades were winners.",
   "The size of the loss does not help: every size threshold did worse than 'any loss'. After losses of -15 % or worse the next same-side trades won.",
   "Rests scaled to the size of the loss hurt (Rs 13 to 77 crore). Counting small wins as losses hurt.",
   "The give-back version differs from rule 3 by five trades on four days."]),
 ("4. Ending the rest early", 551, ["Lifting the rest once the future has moved 30 points the trade's way kept the same 101 losers and added 4 trades, all winners (rule C). 15 to 50 points all match or beat plain rule 3.",
   "It lifts only 5 signals in 36 days, all Breakout. A random lift of 5 matched it in 6 of 120 tries: suggestive, not proven.",
   "Making the rest longer when the market keeps going against cuts losers to 94 but loses money: it turned away the +63 % put of 8 Dec.",
   "'Stronger signal' releases mostly hurt."]),
 ("5. Calls, puts and the day's direction", 601, ["Losses AGAINST the day (a call lost with the index under the open, or a put lost above it): resting after these refused 6 losers and no winner, all Leader calls.",
   "Losses WITH the day: 12 losers but 8 winners refused, including the +48 % call.", "Both calls and puts help, calls more.",
   "A placebo that rests the OTHER side for 30 minutes ended at Rs 216 crore: the end money swings a lot on small changes, the refused counts are steadier."]),
 ("6. Counts and growing rests", 601, ["Growing rests (30, then 60, then the rest of the day) are worse than a flat 60 minutes. Daily caps on losers gave Rs 12 to 37 crore. Waiting for the 2nd or 3rd loss gave Rs 29 to 84 crore.",
   "When ONE family loses twice running, resting every book for 30 minutes refused 11 losers and no winner (rule F).",
   "Why 'pause after two losses' plus rule 3 gave only Rs 42.5 crore: when two DIFFERENT families lost, pausing turned away +91 %, +39 % and +20 % winners.",
   "Rule F fails on one large-pool shadow account (conductor_f4)."]),
 ("7. Time of day and kind of day", 527, ["On all 120 books, a trade after the book's own same-side loss earns far less than other trades in the morning (-0.20 % against +1.73 %) and midday (+0.72 % against +2.16 %). After 14:00 there is no difference.",
   "Rule 3 only before 13:00 (rule E) beat plain rule 3 in both halves and on live days, but the exact 13:00 cut rests on two trades.",
   "No case for switching the rule off by kind of day. Longer rests on expiry days wreck the money.", "None of the 19 refusals falls on the two big days."]),
 ("8. Paper losses", 371, ["Starting the rest when every paper trade of the family on that side lost in the last 90 minutes: 91 lost of 223, Rs 269.9 crore, fall -53 %. But 15 winners refused, and it was worse on the c20_9s shadow account.",
   "Many of the 120 books losing on a side is NO warning: trades taken then averaged +9.1 % and included 9 of the big winners.",
   "A placebo that rests when the family was WINNING reached Rs 172 crore, above rule 3. The money figure is that noisy."]),
 ("9. Every account, every book, and a filler", 2856, ["Rule 3 (60 min, side that lost) gives fewer losers and more money in 33 of 33 accounts, 31 on live days; in 76 of 120 books alone (92 with real costs). It helps all 18 Leader books.",
   "On the two shadow leaders: c20_9s account Rs 191.64 crore (96 lost of 230); Leader-by-day-kind account Rs 422.74 crore (94 lost of 227).",
   "A filler book allowed only during a rest, on the side that lost: spot_pb45 took 17 trades, 3 lost, 4 wins of +20 % or more; Rs 2,057 crore, live Rs 10.25 lakh. Found among 1,392 tests; a thin sample.",
   "Choosing a filler on the first 18 days did not carry to the last 18 in general (3 of 12 settings)."]),
 ("10. Audit", 34, ["The code is clean: the money walk recomputes to the rupee, every trade is a real paper trade, none overlap, no future data.",
   "'Better on 22 days, worse on 7' in docs/136 overstated: only 13 days have different trades, 8 better and 5 worse. The rest was whole-lot rounding. Corrected in this report.",
   "Five days make rule 3's gain (1 Dec, 9 Nov, 2 Nov, 23 Nov, 25 Nov). Without any one day it is still 2.6 times today's; without all five it is below today's.",
   "A 60-minute rest started by a coin toss, not by a loss, has a median of Rs 54.6 crore and beats today in 71 % of tries. Rule 3 beats 93 % of those. So part of the gain is simply fewer quick repeat trades.",
   "On the 10 live days alone the raw trades do not show 'a loss is followed by a loss'."])]


def m(v):
    v = float(v)
    return ("%.2f cr" % (v / 1e7)) if abs(v) >= 1e7 else (("%.2f L" % (v / 1e5)) if abs(v) >= 1e5 else rs(v))


def p1(v):
    return ("+" if v > 0 else "") + "%.1f" % v


def hm(t):
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


def bk(b):
    return NICE.get(b, b)


def main():
    H = []; w = H.append; F = V["four"]
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.6pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>Rule 3, the rest after a loss: ten agents, ten ways of varying it</h1>")
    w("<div class='sub'>Doc 137, 15 Dec 2026. Live conductor on the 36 taped days (21 Oct to 11 Dec 2026). Rs 1,00,000 to start, all the money in every trade. "
      f"The ten agents tried about {sum(a[1] for a in AG):,} variants. The rules shown below were rebuilt by me with separate code and match the agents to the rupee. Nothing in the system was changed.</div>")
    a, c, g = V["leader60"], V["r3_fav30"], V["leader60_fam2_30"]
    w("<div class='ok'><b>The answer in six lines.</b><br>"
      f"1. <b>The rest works on the Leader and is a coin toss on the Breakout.</b> In 36 days rule 3 turned away 19 trades: 7 from the Leader, all 7 losers; 12 from the Breakout, 6 losers and 6 winners (one of them +48 %). Opening range and Pullback never trigger it.<br>"
      f"2. <b>Fewer losers without losing a winner:</b> only the Leader rests (rule A): {a['all36']['lost']} lost of {a['all36']['trades']}, {m(a['all36']['end_rs'])}, live {rs(a['live10']['end_rs'])}; refused 7 losers, 0 winners.<br>"
      f"3. <b>Keeping the big wins:</b> end the rest when the market has moved 30 points the trade's way (rule C): {c['all36']['lost']} lost of {c['all36']['trades']}, {m(c['all36']['end_rs'])}; "
      f"or add 'one family loses twice running, everyone rests 30 minutes' to rule A (rule G): {g['all36']['lost']} of {g['all36']['trades']}, {m(g['all36']['end_rs'])}, refused 14 losers and no winner.<br>"
      "4. <b>What does not help:</b> longer rests (90 minutes and over), growing rests, daily caps on losers, resting the whole account, resting either side, rests scaled to the size of the loss.<br>"
      "5. <b>How much is real:</b> the direction held everywhere it was checked (every rest from 15 to 75 minutes beats today; 33 of 33 accounts; both halves). The size did not: 45 minutes gives Rs 74 crore, 60 gives Rs 149 crore, 90 gives Rs 35 crore, "
      "five days carry the gain, and a 60-minute rest started by a coin toss already beats today in 71 % of tries.<br>"
      "6. Every rule here rests on 7 to 35 refused trades in 36 days. The counts of losers and winners refused are the firmer evidence; the crore figures swing on one or two trades.</div>")

    w("<h2>The leading rules, rebuilt and checked</h2><table><thead><tr><th class='l'>Rule</th><th>Lost</th><th>Trades</th><th>All 36 days</th><th>10 live days (lost / trades)</th><th>First 18</th><th>Last 18</th><th>Without 27 Oct, 17 Nov</th>"
      "<th>Real costs</th><th>Deepest fall</th><th>Refused: losers</th><th>Refused: winners</th><th>of them +20 % or more</th><th>Days with different trades: better / worse</th></tr></thead><tbody>")
    for n in ORDER:
        v = V[n]; x, l = v["all36"], v["live10"]
        w(f"<tr class='{'me' if n == 'four' else ''}'><td class='l'><b>{LAB[n]}</b></td><td>{x['lost']}</td><td>{x['trades']}</td><td><b>{m(x['end_rs'])}</b></td><td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td>"
          f"<td>{m(v['first18']['end_rs'])}</td><td>{m(v['last18']['end_rs'])}</td><td>{m(v['no_big_days']['end_rs'])}</td><td>{m(v['real_costs']['end_rs'])}</td><td class='neg'>{x['deepest_fall_pct']:.0f} %</td>"
          + ("<td></td><td></td><td></td><td></td>" if n == "four" else f"<td>{v['refused_losers']}</td><td>{v['refused_winners']}</td><td>{v['refused_big_winners']}</td><td>{v['days_changed_better']} / {v['days_changed_worse']}</td>") + "</tr>")
    x, l = FILL["all36"], FILL["live10"]
    w(f"<tr><td class='l'><b>I. Rule 3 + spot_pb45 allowed only during a rest, side that lost</b> (agent 9; trades audited, not rebuilt by me)</td><td>{x['lost']}</td><td>{x['trades']}</td><td><b>{m(x['end_rs'])}</b></td><td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td>"
      f"<td>{m(FILL['first18']['end_rs'])}</td><td>{m(FILL['last18']['end_rs'])}</td><td>{m(FILL['no_big_days']['end_rs'])}</td><td>{m(FILL['real_costs']['end_rs'])}</td><td class='neg'>{x['deepest_fall_pct']:.0f} %</td><td>11</td><td>5</td><td></td><td></td></tr>")
    w("</tbody></table><p class='small'>L = lakh, cr = crore. Real costs = 0.5 % each side and at most Rs 25 lakh in a trade; under them every rule sits between Rs 1.3 and 2.7 crore, so the gaps between rules shrink to a few lakh. "
      "'Refused' counts what the turned-away trades made on their own. Last column: only days where the trades differ are counted (docs/136's '22 better, 7 worse' also counted lot rounding; the true figure for rule 3 is 8 better, 5 worse, 23 the same).</p>")

    w("<h2 class='pb'>What each agent found</h2>")
    for title, n, pts in AG:
        w(f"<p><b>{title}</b> <span class='small'>({n:,} variants)</span></p><ul>" + "".join(f"<li>{p}</li>" for p in pts) + "</ul>")

    show = ["r3", "leader60", "leader60_brk15", "r3_fav30", "fam2_30", "leader60_fam2_30", "lead_brk_after_any"]
    for title, fld in (("Every day: the day's result under each rule (%)", "day_pct"), ("Every day: money at the end of the day under each rule", "money_end")):
        w(f"<h2 class='pb'>{title}</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Today, no rule</th>" + "".join(f"<th>{LAB[k]}</th>" for k in show) + "</tr></thead><tbody>")
        for i, fd in enumerate(O["four"]["day_by_day"]):
            d = fd["day"]; row = f"<tr><td class='l d'>{d}</td><td class='l'>{fd['kind']}{', expiry' if d in EXP else ''}</td>"
            for k in ["four"] + show:
                v = O[k]["day_by_day"][i][fld]
                if fld == "money_end":
                    row += f"<td>{m(v)}</td>"
                else:
                    same = O[k]["day_by_day"][i]["trades"] == fd["trades"] and abs(v - fd["day_pct"]) < 0.3
                    mark = "" if k == "four" or same else (" &#9650;" if v > fd["day_pct"] else " &#9660;")
                    row += f"<td class='{cls(v)}'>{p1(v)}{mark}</td>"
            w(row + "</tr>")
        w("</tbody></table>")
        if fld == "day_pct":
            w("<p class='small'>&#9650; better than today's account that day, &#9660; worse, no mark = the same trades.</p>")

    for n in ("r3", "leader60", "r3_fav30", "leader60_fam2_30", "lead_brk_after_any"):
        d = O[n]; rows = d["refused"]
        w(f"<h2 class='{'pb' if n == 'r3' else ''}'>{LAB[n]}: every trade it turned away</h2><table class='t8' style='width:62%'><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>What that trade made on its own</th></tr></thead><tbody>")
        for r in rows:
            w(f"<tr><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{r['time']}</td><td class='l'>{bk(r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td></tr>")
        w("</tbody></table>")

    for n in ("leader60_fam2_30", "r3_fav30"):
        d = O[n]; a = d["all36"]
        w(f"<h2 class='pb'>{LAB[n]}: every day</h2><p>{d['how']}. {a['lost']} lost of {a['trades']} trades, {rs(a['end_rs'])} against {rs(F['all36']['end_rs'])} today ({F['all36']['lost']} of {F['all36']['trades']}).</p>")
        w("<table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Lost</th><th>Trades</th><th class='l'>Books that traded</th><th>Day</th><th>Money at day end</th><th>Today: lost / trades</th><th>Today: day</th><th>Today: money at day end</th></tr></thead><tbody>")
        for x, y in zip(d["day_by_day"], O["four"]["day_by_day"]):
            bks = ", ".join(f"{bk(b)} {c}" for b, c in sorted(x["books"].items(), key=lambda z: -z[1]))
            w(f"<tr><td class='l d'>{x['day']}</td><td class='l'>{x['kind']}{', expiry' if x['day'] in EXP else ''}</td><td>{x['lost']}</td><td>{x['trades']}</td><td class='l'>{bks}</td>"
              f"<td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])} %</td><td>{rs(x['money_end'])}</td><td>{y['lost']} / {y['trades']}</td><td class='{cls(y['day_pct'])}'>{p1(y['day_pct'])} %</td><td>{rs(y['money_end'])}</td></tr>")
        w("</tbody></table>")

    d = O["leader60_fam2_30"]
    w(f"<h2 class='pb'>{LAB['leader60_fam2_30']}: every trade</h2><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th><th>Lots</th><th>Profit or loss</th><th>Money after</th></tr></thead><tbody>")
    prev = None
    for r in d["ledger"]:
        day = r["day"] if r["day"] != prev else ""; prev = r["day"]; st = " style='border-top:1pt solid #9aa7b8'" if day else ""
        w(f"<tr{st}><td class='l d'>{day}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td class='l'>{bk(r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td>{float(r['strike']):.0f}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td>"
          f"<td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{r['lots']}</td><td class='{cls(r['pnl_rs'])}'>{rs(r['pnl_rs'])}</td><td>{rs(r['money_after'])}</td></tr>")
    w("</tbody></table>")
    w("<h2>How it was checked, and the limits</h2><ul>"
      "<li><b>Trades audit.</b> All 62 rule files the agents saved (14,783 trades) were checked: every trade is a real paper trade at its recorded price and none overlap.</li>"
      "<li><b>Own rebuilds.</b> The 13 rules in the first table were rebuilt with my own code; each matches the agent's figure to the rupee. Rule I (the filler) was audited trade by trade but not rebuilt.</li>"
      "<li><b>Small numbers.</b> Rule A rests on 7 refused trades on 5 days; rule C's gain over plain rule 3 on 5 lifted signals; rule I on 17 filler trades. With some 11,000 variants tried, some will look good by luck.</li>"
      "<li><b>Chosen in hindsight.</b> In every agent's work, the best setting picked on the first 18 days was ordinary on the last 18. The exact minutes and points are not proven; the general shape (short same-side rest for the Leader) is what repeated.</li>"
      "<li><b>Days.</b> 26 of the 36 days are replays; replay fills are not live fills. The Breakout book before 2 Dec is a stand-in, and all 6 of its refused losers fall before 5 Nov.</li>"
      "<li><b>House rules.</b> Five agents each had one run pass the 2-minute limit (the machine was loaded); all ended by themselves. One ran a read-only git command. Nothing outside research/rule3_15dec was written.</li>"
      "<li>Everything is in research/rule3_15dec: one folder per agent with summary.json and its saved rules; my rebuilds in own/ and verify_own.json.</li></ul></body></html>")
    hp = os.path.join(HERE, "report.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=240)
    print("written", PDF, os.path.getsize(PDF))


if __name__ == "__main__":
    main()
