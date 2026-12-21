"""15 Dec 2026: docs/135 from the ten agents' saved rules and the lead's own check.   py -3.13 research/choose15dec/report_pdf.py
Reads JSON only (no trade table, no replay)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, pct, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "135_TEN_WAYS_OF_CHOOSING_THE_LIVE_CONDUCTOR_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout"}
# key, file, short name, what it does, agent, variants, how it was chosen
R = [
 ("four", "own_four.json", "Today's four", "Leader, Opening range, Pullback, Breakout under the live rules.", "", "", ""),
 ("c9y", "own_c20_9y_alone.json", "c20_9y alone", "The one book, every trade taken, no account rules.", "", "", ""),
 ("A", "a05_slot_twins/hybrid_expiry_ts_else_c20_9s.json", "A. Leader by kind of day",
  "The four slots stay. On an expiry day the Leader slot is today's Leader; on every other day it is its twin c20_9s. Known at 9:15 from the calendar.", "5", "791", "first 18 days"),
 ("Awf", "a05_slot_twins/walkforward_leader_by_day_kind.json", "A2. Same, no hindsight",
  "Each morning the Leader slot goes to the Leader twin that did best on EARLIER days of the same kind (expiry or not).", "5", "791", "earlier days only"),
 ("B", "a05_slot_twins/clock_fx_before_11_then_c20_9s.json", "B. Leader by the clock",
  "The four slots stay. Leader entries before 11:00 are taken with the early-exit twin fx_c20_9y, from 11:00 with c20_9s.", "5", "791", "first 18 days"),
 ("rest", "a04_rest_and_replace/rule_rest_ts_c20_9y_none_streak2_60.json", "C. Leader rests 60 min",
  "After the Leader loses two account trades in a row, its signals are ignored for 60 minutes. The other three carry on.", "4", "902", "second on first 18"),
 ("clock", "a07_time_of_day/best1_four_in_out_4windows_built_first18.json", "D. Clock list of the four",
  "Breakout is off the list until 12:00; the Leader is off the list from 10:00 to 12:00. All four from 12:00.", "7", "135", "first 18 days"),
 ("morn", "a06_day_type/rule4_morning30_orb_pullback.json", "E. Big-move morning",
  "At 09:45, if the index is more than 76 points from the open, only Opening range and Pullback trade for the rest of the day.", "6", "385", "fourth on first 18"),
 ("menu", "a10_learning_and_audit/best1.json", "F. Today's leading pool",
  "15 hand-picked pools run on paper. Whenever the account is free it moves to the pool that is ahead today by more than 25 %.", "10", "329", "hindsight"),
 ("noon", "a03_fifth_filtered/B_hindsight_only_after_noon.json", "G. Fifth book after 12:00",
  "The four trade as now. From 12:00 the shadow book with the highest profit so far today may take the money when the account is free.", "3", "314", "hindsight"),
 ("join", "a09_agreement/J_any.json", "H. Join the four's side",
  "When one of the four is in a paper trade the account did not take, the account takes the next same-side signal from any book.", "9", "128", "first 18 days"),
 ("yest", "a02_prior_days/b_L1_wintr_N1.json", "I. Yesterday's best strike rate",
  "The four plus, for the whole day, the outside book with the highest share of winning trades yesterday.", "2", "680", "hindsight"),
 ("pause", "a08_who_gets_the_money/pause300s_after_exit.json", "J. Five-minute pause",
  "After every exit the account takes nothing for five minutes.", "8", "75", "hindsight"),
 ("skip2", "a01_signals/best_skip_two_losses_running.json", "K. Skip after two paper losses",
  "A member's trade is refused when its own last two finished paper trades today both lost.", "1", "223", "first 18 days"),
]
D = {k: json.load(open(os.path.join(HERE, f), encoding="utf-8")) for k, f, *_ in R}
OWN = json.load(open(os.path.join(HERE, "verify_own.json"), encoding="utf-8"))
NAME = {k: n for k, _, n, *_ in R}


def m(v):
    v = float(v)
    return ("%.2f cr" % (v / 1e7)) if abs(v) >= 1e7 else ("%.2f L" % (v / 1e5))


def p2(v):
    return ("+" if v > 0 else "") + "%.1f" % v


def hm(r, k):
    if r.get(k):
        return str(r[k])[:5] if k in ("in", "out") else ""
    t = r.get("t_in" if k == "in" else "t_out")
    if t is None:
        return ""
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


def bk(b):
    return NICE.get(b, b)


def books(d):
    return ", ".join(f"{bk(b)} {n}" for b, n in sorted(d.items(), key=lambda x: -x[1]))


def main():
    F = D["four"]; H = []; w = H.append
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.8pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>Ten ways of choosing the live conductor</h1>")
    w("<div class='sub'>Doc 135, 15 Dec 2026. Ten agents, 3,962 variants, all 36 taped days (21 Oct to 11 Dec 2026). Rs 1,00,000 to start, all the money "
      "in every trade in whole lots of 65, profit or loss carried to the next trade and the next day. Nothing in the live account was changed.</div>")
    w("<div class='ok'><b>The answer in four lines.</b><br>"
      "1. Changing the pool during the day by who is ahead (today, yesterday, last week, by agreement, by kind of day) does not hold on the days the "
      "rule was not chosen on. Seven of the ten agents found nothing that beats today's four there.<br>"
      "2. What did hold is smaller: keep the four slots and choose the Leader's exit twin by the calendar (rule A), or rest the Leader for an hour after two "
      "losses in a row (rule C). Both beat today's four on all 36 days, the last 18 days and with real costs; A also on the 10 live days.<br>"
      "3. The largest totals (rules B, D, E, F) each rest on two or three days or on one exact setting. They are shown in full below so you can see the days.<br>"
      "4. Every rule here is fitted on the same 36 days, 26 of them replays. None has a single day of new evidence. They are candidates for shadow accounts.</div>")
    w("<h2>The rules side by side</h2>")
    w("<table><thead><tr><th class='l'>Rule</th><th>Lost</th><th>Trades</th><th>All 36 days</th><th>10 live days (lost / trades)</th><th>First 18</th><th>Last 18</th>"
      "<th>Real costs, 36 days</th><th>Real costs, live</th><th>Without 27 Oct, 17 Nov</th><th>Deepest fall</th><th>Days better / worse</th><th class='l'>Chosen on</th></tr></thead><tbody>")
    for k, _, n, how, ag, nv, ch in R:
        d = D[k]; a, l = d["all36"], d["live10"]
        w(f"<tr class='{'me' if k == 'four' else ''}'><td class='l'><b>{n}</b></td><td>{a['lost']}</td><td>{a['trades']}</td><td><b>{m(a['end_rs'])}</b></td>"
          f"<td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td><td>{m(d['first18']['end_rs'])}</td><td>{m(d['last18']['end_rs'])}</td>"
          f"<td>{m(d['real_costs']['end_rs'])}</td><td>{rs(d['real_costs_live10']['end_rs'])}</td><td>{m(d['no_big_days']['end_rs'])}</td>"
          f"<td class='neg'>{a['deepest_fall_pct']:.0f} %</td><td>{'' if k == 'four' else str(d['days_better_than_four']) + ' / ' + str(d['days_worse_than_four'])}</td><td class='l'>{ch}</td></tr>")
    w("</tbody></table>")
    w("<p class='small'>L = lakh, cr = crore. Each column starts again from Rs 1,00,000. Real costs = 0.5 % on each side and at most Rs 25 lakh in one trade, so that column "
      "stops compounding once the money passes Rs 25 lakh. \"Chosen on: first 18 days\" means the setting is the one the first 18 days alone would have picked; "
      "\"hindsight\" means it was picked after seeing all 36 days. The 10 live days sit inside the last 18.</p>")
    w("<h2>What each rule does</h2><table><thead><tr><th class='l'>Rule</th><th class='l'>What the account does</th><th>Agent</th><th>Variants that agent tried</th></tr></thead><tbody>")
    for k, _, n, how, ag, nv, ch in R[2:]:
        w(f"<tr><td class='l'><b>{n}</b></td><td class='l'>{how}</td><td>{ag}</td><td>{nv}</td></tr>")
    w("</tbody></table>")

    w("<h2 class='pb'>What each of the ten agents found</h2><table><thead><tr><th class='l'>Agent and question</th><th>Variants</th><th class='l'>Result</th></tr></thead><tbody>")
    for q, nv, res in [
        ("1. What, known at the moment, predicts a book's next trade", 223, "Nothing that holds. A book's profit today, its rank today and its winning streak looked useful on the first 18 days and pointed the WRONG way on the live days. Adding books by their record lost money on unseen days in about 180 versions. Best: rule K (a refusal), level with the four on unseen days."),
        ("2. Pool chosen each morning from earlier days", 680, "None of 680 beats the four on every check. Replacing the four with recent winners typically ends at Rs 3.6 lakh. Rule I looks good only because of one trade on 11 Dec; with a 2-day look-back instead of 1 it ends at Rs 4.5 crore."),
        ("3. Your fifth-book idea with a stricter test", 314, "No test chosen on the first 18 days makes the added book pay later. Its average trade was +0.79 % on the first 18 days, -0.51 % on the last 18, -0.39 % live. Lead found with hindsight: let it in only after 12:00 (rule G); with real costs it ends below the four."),
        ("4. Resting a losing member, and who replaces it", 902, "Rule C is the lead. Whole-day rests remove as many winners as losers. Replacing a rested member with the day's best outside book loses on the live days. Moving a winning member to the top changes nothing."),
        ("5. Which exit twin fills each of the four slots", 791, "Rules A and B. c20_9s as Leader is better on ordinary days in both halves and live, and worse on 6 of 7 expiry days. Choosing twins by recent record, or by who is ahead today, fails."),
        ("6. Pool by the kind of day", 385, "Rules that won the first 18 days were a coin toss on the last 18 (56 % against 49 %). The Leader changed between the halves. Rule E depends on reading the index at exactly 09:45."),
        ("7. Pool by the time of day", 135, "A book's best half-hour does not repeat (10 of 80 books). Rule D rests on a coin flip (the Leader's 10:00-12:00 trades averaged -0.04 %) and on one live day. Lead: 10:00-12:00 the Leader is flat and the Opening range averages about +10 % in all three samples."),
        ("8. Which signal gets the money", 75, "The order of the four never matters: they never signalled in the same second. 85 of the four's signals were lost because the account was busy (38 losers, 47 winners). Pausing, waiting and switching all fail the held-back days."),
        ("9. Agreement among the books", 128, "Agreement does not mark better trades (40-50 % win whatever the count). Rule H looks large but a deliberately wrong version did better on unseen days, and real costs reverse it. One reading for the screen: 40 or more books net on one side won 55-61 %."),
        ("10. A chooser that learns, and an audit of the toolkit", 329, "Toolkit: no fault; it matches the real paper account on all 43 trades of 3-11 Dec. Yesterday's best pool was today's best on 2 of 35 days. Rule F depends on two rapid-fire books; without them it equals the four."),
    ]:
        w(f"<tr><td class='l'><b>{q}</b></td><td>{nv}</td><td class='l'>{res}</td></tr>")
    w("</tbody></table>")
    w("<h2>My own check</h2><ul>"
      "<li><b>Every trade is real.</b> All 22,175 trades in the 67 saved rule files were matched against the trade table: right book, right entry and exit price, no two trades overlapping, and the money recomputes to the rupee. The only exceptions are four files from agent 8 that deliberately re-price a late entry.</li>"
      "<li><b>Rebuilt from scratch.</b> I wrote rules A, C and D again myself. All three match the agents to the rupee "
      f"(A {m(OWN['A_expiry_ts_else_c20_9s']['all36']['end_rs'])}, C {m(OWN['leader_rests_60m_after_2_losses']['all36']['end_rs'])}, D {m(OWN['clock_a07_best']['all36']['end_rs'])}).</li>"
      f"<li><b>Rule B differs.</b> My version gives {m(OWN['B_fx_before_11_then_c20_9s']['all36']['end_rs'])} over 36 days and {rs(OWN['B_fx_before_11_then_c20_9s']['live10']['end_rs'])} on the live days, against the agent's "
      f"{m(D['B']['all36']['end_rs'])} and {rs(D['B']['live10']['end_rs'])}. The agent carried the same-side-after-a-loss rule from one Leader twin to the other; the engine has no such code and mine does not. Same direction, smaller size.</li>"
      f"<li><b>Rule C is jagged.</b> Resting 30 minutes: {m(OWN['leader_rests_30m_after_2_losses']['last18']['end_rs'])} on the last 18 days; 60 minutes: {m(OWN['leader_rests_60m_after_2_losses']['last18']['end_rs'])}; "
      f"120 minutes: {m(OWN['leader_rests_120m_after_2_losses']['last18']['end_rs'])}, below the four's {m(F['last18']['end_rs'])}.</li></ul>")

    # every day, all rules
    show = ["A", "B", "rest", "clock", "morn", "menu", "noon"]
    for title, fld, fmt in (("Every day: the day's result, rule by rule (%)", "day_pct", None), ("Every day: money at the end of the day, rule by rule", "money_end", m)):
        w(f"<h2 class='pb'>{title}</h2><table><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Today's four</th><th>c20_9y alone</th>" + "".join(f"<th>{NAME[k]}</th>" for k in show) + "</tr></thead><tbody>")
        for i, fd in enumerate(F["day_by_day"]):
            d = fd["day"]; kind = fd["kind"] + (", expiry" if d in EXP else "")
            row = f"<tr><td class='l d'>{d}</td><td class='l'>{kind}</td>"
            for k in ["four", "c9y"] + show:
                v = D[k]["day_by_day"][i][fld]
                if fmt:
                    row += f"<td class='{'me' if k == 'four' else ''}'>{fmt(v)}</td>"
                else:
                    fv = fd["day_pct"]; mark = "" if k in ("four", "c9y") or abs(v - fv) < 0.05 else (" &#9650;" if v > fv else " &#9660;")
                    row += f"<td class='{cls(v)}'>{p2(v)}{mark}</td>"
            w(row + "</tr>")
        w("</tbody></table>")
        if not fmt:
            w("<p class='small'>&#9650; better than today's four that day, &#9660; worse, no mark = the same trades. Days marked \"live\" are the 10 live days; the rest are replays.</p>")

    # one page per lead rule
    notes = {
     "A": "Why it works: with c20_9s the account did better on 12 ordinary days, worse on 10, the same on 7, in both halves. On expiry days c20_9s was worse on 6 of 7, so today's Leader keeps those. How thin it is: its lead over the four is 2.7 times; without its best day (2 Nov) 1.6 times; without its best three days 1.07 times. The c20_9s shadow account you already run is the every-day version of this rule.",
     "B": "It rests on three days (9 Nov, 11 Dec, 2 Nov): without them it is below the four. It gives money back on the two big days. The early-exit twin reads the forecast model, and nobody has checked that the model had not already seen the replayed days. My own rebuild gives Rs 215.8 crore, not Rs 271 crore.",
     "rest": "It removes 12 trades (10 losers, 2 winners) and adds 4. Most of the gain comes from 9 Nov, 23 Nov and 1 Dec, and part of it comes through the same-side rule, not the rest itself. It is a refusal, which you have said you do not favour. On the live days it is level with the four.",
     "clock": "190 trades against 257: it skips 39 winners and 44 losers. The Leader came off 10:00-12:00 because its trades there averaged -0.04 % on the first 18 days; at a threshold of -1 % it stays on and the rule falls below the four on the live days. Rebuilt every morning from earlier days only, there is no gain. The live gain is 1 Dec.",
     "morn": "Read at 09:30 or 10:00 instead of 09:45 the same idea loses. Each half has only 8 or 9 such mornings. It was fourth on the first 18 days, not first.",
     "menu": "It rests on two rapid-fire books, p02_clock and fade_switch_r002; without them it ends at Rs 33.96 crore, the same as the four. On 1 Dec it takes 58 trades, many 15 to 20 seconds long, which live fills may not match. A margin of 10 % instead of 25 % gives Rs 47.5 crore; 50 % gives Rs 29.6 crore.",
     "noon": "The added book lost 135 of its 276 trades and averaged +0.97 % a trade, about what a real round trip costs; with real costs the rule ends below the four. The live gain is 1 Dec and 4 Dec. Found with hindsight.",
    }
    for k in show:
        d = D[k]; a, l = d["all36"], d["live10"]; how = [x for x in R if x[0] == k][0][3]
        w(f"<h2 class='pb'>{NAME[k]}: every day</h2><p><b>What it does.</b> {how}</p>"
          f"<p><b>Result.</b> {a['lost']} lost of {a['trades']} trades, {rs(a['end_rs'])} after 36 days against {rs(F['all36']['end_rs'])} for today's four "
          f"({F['all36']['lost']} lost of {F['all36']['trades']}). Live days: {rs(l['end_rs'])} ({l['lost']} lost of {l['trades']}) against {rs(F['live10']['end_rs'])}. "
          f"With real costs: {m(d['real_costs']['end_rs'])} against {m(F['real_costs']['end_rs'])}. Better than the four on {d['days_better_than_four']} days, worse on {d['days_worse_than_four']}.</p>"
          f"<p><b>What to know.</b> {notes[k]}</p>")
        w("<table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Lost</th><th>Trades</th><th class='l'>Books that traded (number of trades)</th><th>Day</th><th>Money at day end</th>"
          "<th>Four: trades</th><th>Four: day</th><th>Four: money at day end</th></tr></thead><tbody>")
        for x in d["day_by_day"]:
            kind = x["kind"] + (", expiry" if x["day"] in EXP else "")
            w(f"<tr><td class='l d'>{x['day']}</td><td class='l'>{kind}</td><td>{x['lost']}</td><td>{x['trades']}</td><td class='l'>{books(x['books'])}</td>"
              f"<td class='{cls(x['day_pct'])}'>{p2(x['day_pct'])} %</td><td>{rs(x['money_end'])}</td><td>{x['four_trades']}</td>"
              f"<td class='{cls(x['four_day_pct'])}'>{p2(x['four_day_pct'])} %</td><td>{rs(x['four_money_end'])}</td></tr>")
        w("</tbody></table>")

    # ledgers
    for k, title in (("four", "Today's four: every trade"), ("A", "Rule A (Leader by kind of day): every trade")):
        w(f"<h2 class='pb'>{title}</h2><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th>"
          "<th>Result</th><th>Lots</th><th>Profit or loss</th><th>Money after</th></tr></thead><tbody>")
        prev = None
        for r in D[k]["ledger"]:
            day = r["day"] if r["day"] != prev else ""; prev = r["day"]
            st = " style='border-top:1pt solid #9aa7b8'" if day else ""
            w(f"<tr{st}><td class='l d'>{day}</td><td>{hm(r, 'in')}</td><td>{hm(r, 'out')}</td><td class='l'>{bk(r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td>{r['strike']:.0f}</td>"
              f"<td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td><td class='{cls(r['ret_pct'])}'>{p2(r['ret_pct'])} %</td><td>{r['lots']}</td>"
              f"<td class='{cls(r['pnl_rs'])}'>{rs(r['pnl_rs'])}</td><td>{rs(r['money_after'])}</td></tr>")
        w("</tbody></table>")
    w("<h2>Limits</h2><ul>"
      "<li>26 of the 36 days are replays of the 28 Nov code and are in-sample for every book. Replay does not reproduce live fills.</li>"
      "<li>On 30 Nov, 1 Dec and 2 Dec the real account ran older rules; the live-day figures are today's rules applied to those days' live prices. On 3-11 Dec the simulator matches the real paper account trade for trade.</li>"
      "<li>The Breakout book before 2 Dec is a modelled stand-in. No charges except in the real-costs columns. No limit on lots except there.</li>"
      "<li>3,962 variants were tried on 36 days. Some will look good by luck alone; the rules above were not corrected for that.</li>"
      "<li>The c20_9s, fx_c20_9y and ts_c20_9y books were all created inside or just after the first 18 days, so \"chosen on the first 18 days\" is not a clean test for rules A and B.</li>"
      "<li>Every trade of every rule in the tables is in research/choose15dec/ (one JSON file per rule, with its day-by-day table and ledger). The check is verify.py.</li></ul>")
    w("</body></html>")
    hp = os.path.join(HERE, "report.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=240)
    print("written", PDF, os.path.getsize(PDF), "bytes")


if __name__ == "__main__":
    main()
