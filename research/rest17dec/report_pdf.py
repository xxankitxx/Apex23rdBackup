"""17 Dec 2026: docs/147 from result.json and extras.json.   py -3.13 research/rest17dec/report_pdf.py"""
import glob, json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = r"D:\ApexOptions"
sys.path.insert(0, os.path.join(ROOT, "research", "conductors13dec", "report"))
from report_pdf import CSS, rs, CHROME
PDF = os.path.join(ROOT, "docs", "147_REST_EVERY_BOOK_AFTER_A_LOSS_AND_STAND_INS_40_TAPED_DAYS_17DEC.pdf")
J = json.load(open(os.path.join(HERE, "result.json"))); V = J["v"]; V.update(json.load(open(os.path.join(HERE, "extras.json"))))
DAYS = J["days"]; KIND = J["kind"]
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout", "spot_pb45": "Filler"}


def m(v):
    v = float(v)
    if abs(v) >= 1e12: return "Rs %.2f lakh crore" % (v / 1e12)
    if abs(v) >= 1e7: return "Rs {:,.2f} crore".format(v / 1e7)
    return rs(v)


def p(v, d=1): return ("+" if v > 0 else "") + ("%." + str(d) + "f") % v
def c(v): return "neg" if v < 0 else "pos"
def hm(t): return time.strftime("%H:%M", time.gmtime(float(t) + 19800))
def dm(d): return time.strftime("%d %b", time.strptime(d, "%Y-%m-%d")).lstrip("0")
def bk(b): return NICE.get(b, b)


def live_record():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "conductor_2026-1[12]-*.jsonl"))):
        d = os.path.basename(f)[10:20]
        if d < "2026-11-09": continue
        n = w = 0; first = cap = None
        for l in open(f, encoding="utf-8"):
            if '"exit"' not in l: continue
            try: r = json.loads(l)
            except ValueError: continue
            if r.get("event") != "exit": continue
            n += 1; w += (r.get("pnl_rs") or 0) > 0
            if first is None and r.get("capital") is not None: first = r["capital"] - (r.get("pnl_rs") or 0)
            cap = r.get("capital")
        out.append({"day": d, "trades": n, "lost": n - w, "won": w, "pct": round(100 * (cap / first - 1), 1) if n and first else 0.0})
    return out


def row(name, me=False, base="base"):
    o = V[name]; a = o["all"]; vb = o.get("vs_base") or {}; s = o["standin"]; f = o["filler"]
    q = [r for r in o["rest_refused"]["rows"] if r["book"] in NICE]          # the five books only: a stand-in book's own rests are not the question
    rr = {"n": len(q), "losers": sum(r["ret_pct"] <= 0 for r in q), "small": sum(0 < r["ret_pct"] < 20 for r in q), "big": sum(r["ret_pct"] >= 20 for r in q)}
    ch = lambda k: (p(vb[k], 0) if k in vb else "")
    return (f"<tr{' class=me' if me else ''}><td class='l'>{o['label']}</td><td>{a['lost']}</td><td>{a['won']}</td><td>{a['trades']}</td><td>{ch('lost_change')}</td>"
            f"<td>{a['up']} / {a['down']}</td><td>{p(a['sum_fresh'], 0)}</td><td class='{c(vb.get('sum_fresh_change', 0))}'>{p(vb['sum_fresh_change'], 0) if vb else ''}</td>"
            f"<td>{(str(vb['better']) + ' / ' + str(vb['worse']) + ' of ' + str(vb['days_different'])) if vb else ''}</td>"
            f"<td>{(str(rr['losers']) + ' / ' + str(rr['small']) + ' / ' + str(rr['big'])) if rr['n'] else ''}</td>"
            f"<td>{(str(s['n']) + ' (' + str(s['lost']) + ')') if s['n'] else ''}</td><td>{f['n']} ({f['lost']})</td>"
            f"<td>{p(a['worst']['fresh_pct'])}</td><td>{m(a['end'])}</td><td>{('x%.4f' % vb['x']) if vb else ''}</td></tr>")


HEAD = ("<table class='t8'><thead><tr><th class='l'>Version</th><th>Lost</th><th>Won</th><th>Trades</th><th>Losers vs today</th><th>Days up / down</th>"
        "<th>Sum of the 40 day results, %</th><th>Change vs today</th><th>Days better / worse, of days whose trades differ</th><th>The rest refused, of the five books: losers / winners under 20 % / winners 20 %+</th>"
        "<th>Stand-in trades (lost)</th><th>Filler trades (lost)</th><th>Worst day</th><th>Money carried (see note)</th><th>vs today</th></tr></thead><tbody>")


def main():
    H = []; w = H.append; B = V["base"]; R = V["r60"]; K = V["r60_brk"]; S = V["s_base"]; ba, ra, ka = B["all"], R["all"], K["all"]
    LR = live_record(); lu = sum(r["pct"] > 0 for r in LR); ld = sum(r["pct"] < 0 for r in LR); lt = sum(r["trades"] for r in LR); ll = sum(r["lost"] for r in LR)
    dec = [r for r in LR if r["day"] >= "2026-12-01"]; carry = 1.0
    for r in dec: carry *= 1 + r["pct"] / 100
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.7pt; } .t8 th { font-size: 7.4pt; }"
      " h3 { font-size: 11pt; margin: 10pt 0 3pt 0; } .two { display: flex; gap: 14pt; } .two > div { flex: 1; }</style></head><body>")
    w("<h1>Resting every book for an hour after a loss, with the Filler or the day's best book standing in</h1>")
    w("<div class='sub'>Doc 147, 17 December 2026. A test on all 40 recorded trading days, 21 October to 17 December 2026. Paper trading only: no order is ever sent to the market. "
      "Prepared for review by stakeholders; it explains the system, every rule in force and every book, before the test and its result.</div>")

    w("<div class='warn'><b>The answer in six lines.</b><br>"
      f"1. <b>The rule as asked (every book rests 60 minutes after its own loss, either side) does cut losing trades: {ba['lost']} to {ra['lost']}.</b> But it also cuts trades from {ba['trades']} to {ra['trades']}, "
      f"and of the {R['rest_refused']['n']} trades it turned away, {R['rest_refused']['losers']} were losers and {R['rest_refused']['small'] + R['rest_refused']['big']} were winners, {R['rest_refused']['big']} of them wins of 20 % or more. "
      f"The trades differ on {R['vs_base']['days_different']} days: {R['vs_base']['better']} days end better and {R['vs_base']['worse']} worse. The sum of the 40 day results falls from {p(ba['sum_fresh'], 0)} % to {p(ra['sum_fresh'], 0)} %.<br>"
      f"2. <b>Almost all the damage is the Leader.</b> Its rest turned away {R['rest_refused']['by_book']['ts_c20_9y'][0]} of its losers and {R['rest_refused']['by_book']['ts_c20_9y'][1]} of its winners, three of them big. The Leader already rests on the side it lost; "
      "resting it on the other side too removes the trades that made the biggest days.<br>"
      f"3. <b>The Breakout book is where the rest has support.</b> Resting only the Breakout book for 60 minutes turned away {K['rest_refused']['losers']} losers and {K['rest_refused']['small'] + K['rest_refused']['big']} winner (a +48 % trade on 6 November). "
      f"{K['vs_base']['better']} days better, {K['vs_base']['worse']} worse. On 17 December it would have refused the second Breakout loss. This rests on seven refusals only: a small count.<br>"
      f"4. <b>The Filler standing in does not help.</b> With it the Filler takes {V['r60_fany']['filler']['n']} trades and loses {V['r60_fany']['filler']['lost']}; the days go from {ra['up']} up / {ra['down']} down to {V['r60_fany']['all']['up']} up / {V['r60_fany']['all']['down']} down.<br>"
      f"5. <b>The day's best book standing in makes it clearly worse.</b> It took {V['r60_best']['standin']['n']} trades and lost {V['r60_best']['standin']['lost']} of them: the book that is ahead so far today is right about half the time on its next trade. "
      "This agrees with doc 139 (15 December), which found the same on 36 days.<br>"
      "6. <b>Every figure here is a best case, not a forecast.</b> The account's rules were written with these same days in view. The live record since 9 November is "
      f"{lu} days up and {ld} down, {ll} losing trades of {lt}. Section 9 sets the two side by side.</div>")

    w("<h2>1. What was asked, and what was tested</h2>")
    w("<p>The owner, 17 December: <i>\"It should have been applied to all the books. If they make a loss, rest them for one hour and let the filler or the best book of that day take its place. "
      "Test this first thoroughly on all taped days.\"</i> The cause: on 17 December the Breakout book lost at 09:22 and bought again at 09:33, and lost again. The account's one-hour rest covered only the Leader.</p>")
    w("<ul><li><b>The rest.</b> A book whose trade for the account ended in a loss gives the account no trade for 60 minutes. Tested for every book, for each book alone, on either side or only the side that lost, "
      "for 30, 45, 60, 90 and 120 minutes, and counting the book's own recorded losses whether or not the account had taken them.</li>"
      "<li><b>The Filler standing in.</b> Today the Filler may trade only within 60 minutes after a losing Leader trade, on that side. Tested: it may also trade while any of the four main books is resting.</li>"
      "<li><b>The day's best book standing in.</b> Among the 115 books outside the account, the one with the highest result so far today from trades it had already finished, and in profit, may trade while one of the four is resting. "
      "It is judged only on what was known at that moment.</li>"
      "<li><b>Nothing in the live system was changed.</b> This is a study on recorded days.</li></ul>")

    w("<h2 class='pb'>2. The system in plain words</h2>")
    w("<p><b>What it is.</b> A paper-trading system for NIFTY weekly options. It only ever buys one option at a time (a call when it expects the index to rise, a put when it expects a fall) and sells it later the same day. "
      "About 120 rule sets, called <b>books</b>, each watch the market and keep their own paper record. One <b>account</b> (named conductor_summit, live since 16 December) listens to five of those books and takes at most one trade at a time.</p>"
      "<p><b>Money.</b> The account starts every day with Rs 1,00,000 on paper. It puts all of it into every trade: lots = the whole number of lots the money buys (one lot = 65 options). There is no position sizing. "
      "Within the day the money carries from trade to trade. Paper fills are at the next traded price after the signal, with no brokerage or slippage counted.</p>")
    w("<h3>The five books the account listens to</h3>")
    w("<table><thead><tr><th class='l'>Book</th><th class='l'>What makes it buy</th><th class='l'>Which option</th><th class='l'>How it sells</th><th class='l'>Limits of its own</th></tr></thead><tbody>"
      "<tr><td class='l'><b>Leader</b><br>ts_c20_9y</td><td class='l'>Normal days: the index future breaks the high or low of its last 20 minutes after moving 40 points or more, then pulls back at least half of that move and turns again by 5 points. "
      "It buys on the turn. Expiry day: a break of the last 10 minutes' range with 20 points in 150 seconds; it buys at once.</td>"
      "<td class='l'>Call on a rise, put on a fall. The strike near the money whose delta is closest to 0.52 (0.65 on expiry day).</td>"
      "<td class='l'>Stop at 15 % under the buy price. Sold when the future gives back 40 points from its best (25 on expiry day). Once 8 % up, a floor is kept under the price that rises as the gain rises. "
      "Sold after 15 minutes if it never got 8 % up and sits within 4 % of the buy price (\"stall\"). 90 minutes at most (15 on expiry day). Expiry day: sold at +60 %. Out by 15:20.</td>"
      "<td class='l'>No cap on trades. 60 seconds between trades. Entries 09:16 to 15:00.</td></tr>"
      "<tr><td class='l'><b>Opening range</b><br>spot_orb45</td><td class='l'>It notes the index's high and low from 09:15 to 10:00. After 10:00, the first move above that range buys a call; the first move below buys a put.</td>"
      "<td class='l'>The strike nearest the money with delta 0.52 to 0.70 (higher close to expiry).</td>"
      "<td class='l'>Stop at 10 % under the buy price, or when the index comes back through the other edge of the range. Profit is booked when the index reaches the next known level 15 points or more away "
      "(yesterday's high, low or close, the day's high or low, a round hundred). Once 18 % up, sold if it falls 10 % from its best. Out by 15:00.</td>"
      "<td class='l'>One trade per direction a day, so two at most. Entries to 14:45.</td></tr>"
      "<tr><td class='l'><b>Pullback</b><br>apex_edge</td><td class='l'>Over the last 45 minutes the index has moved 60 points or more one way and has now come back 50 % to 78 % of that move. It buys in the direction of the first move. "
      "It also needs the option's expected gain from movement to be at least half its loss from time decay. On expiry day it trades a break-and-retest instead.</td>"
      "<td class='l'>Same picker as the Opening range.</td>"
      "<td class='l'>Target +20 %, stop 10 %, 30 minutes at most. Out by 15:00.</td><td class='l'>Once per move. Entries to 14:45.</td></tr>"
      "<tr><td class='l'><b>Breakout</b><br>noise_brk</td><td class='l'>For every minute of the day it holds a band: how far the index usually is from its open at that minute. "
      "When the index future closes a minute outside the band, it buys in that direction. Not on expiry day. It needs the band file made each night.</td>"
      "<td class='l'>As the Leader on normal days (delta nearest 0.52).</td>"
      "<td class='l'>The Leader's normal-day exits, without the 15-minute stall exit: stop 15 %, 40-point give-back on the future, rising floors once 8 % up, 90 minutes at most.</td>"
      "<td class='l'>One trade per crossing of the band. 60 seconds between trades. 09:20 to 15:00. <b>No rest of its own after a loss.</b></td></tr>"
      "<tr><td class='l'><b>Filler</b><br>spot_pb45</td><td class='l'>The same pullback as the Pullback book, but without its two extra checks, on every day including expiry day.</td>"
      "<td class='l'>Same picker as the Opening range.</td>"
      "<td class='l'>Stop when the index returns to where the first move began. Target when the index travels the size of the first move again. Once 18 % up, sold if it falls 10 % from its best. No time limit. Out by 15:00.</td>"
      "<td class='l'>In the account it may trade only inside its window (rule 1 below).</td></tr></tbody></table>")
    w("<p class='small'><b>Also named in this report.</b> c20_9y: the Leader's pattern without the stall exit and the +60 % expiry take; the comparison book shown beside the account in every report. "
      "\"The day's best book\": whichever of the other 115 books is furthest ahead today so far. mem_brk: a new book on trial outside the account (first live day 17 December, no trade).</p>")

    w("<h2 class='pb'>3. Every rule the account uses today</h2>")
    w("<p>A signal from one of the five books must pass, in this order: the delta line, the account's admission checks, then the account's entry rules. If two books signal together the order is Leader, Opening range, Pullback, Breakout, Filler. "
      "If the account already holds a trade, a new signal is lost (\"occupied\").</p>")
    w("<div class='two'><div><h3>A. Admission checks (before the rules)</h3><ul>"
      "<li><b>Delta line:</b> the option's delta at the signal must be 0.52 or more.</li>"
      "<li><b>Falling knife:</b> the Pullback book is refused when the heavyweight shares are falling hard against the trade.</li>"
      "<li><b>Same side after a Leader loss</b> (from 2 December): after the Leader loses, its next trade on that side is refused until it trades the other side or wins.</li>"
      "<li><b>Level rejection:</b> no trade on a side within 5 index points of a losing trade's level for 45 minutes. <b>Found in this study:</b> live, this check can only work for the Opening-range book (section 4).</li>"
      "<li>Switched off earlier and still off: the VWAP-distance and blow-off refusals (1 December), the chop check (2 December). Daily loss stops and loss-streak stops are not used.</li></ul>"
      "<h3>C. Exit rule of the account</h3><ul><li><b>14:00 take:</b> a trade entered from 14:00 is sold the first time it is 3 % or more up, from its fifth minute.</li></ul>"
      "<h3>D. Fill rule</h3><ul><li>A signal is filled at the option's next trade print, within 3 seconds (up to 10 seconds if the engine itself ran late); otherwise the signal lapses.</li></ul></div>"
      "<div><h3>B. The account's entry rules (13 in force, 1 switched off)</h3><table><thead><tr><th class='l'>#</th><th class='l'>Rule</th><th class='l'>Applies to</th></tr></thead><tbody>"
      "<tr><td>1</td><td class='l'>The Filler trades only within 60 min after a losing Leader trade, on that side</td><td class='l'>Filler</td></tr>"
      "<tr><td>2</td><td class='l'>One book loses twice running: every book rests 30 min</td><td class='l'>All</td></tr>"
      "<tr><td>3</td><td class='l'>The Leader rests 60 min on the side it lost</td><td class='l'>Leader</td></tr>"
      "<tr><td>4</td><td class='l'><b>OFF since 16 Dec (owner):</b> Leader refused when its option's volatility is under 15 %</td><td class='l'>Leader</td></tr>"
      "<tr><td>5</td><td class='l'>The Leader rests 45 min on a side any book of the account lost on</td><td class='l'>Leader</td></tr>"
      "<tr><td>6</td><td class='l'>Opening range only on the side of the day's open (call above it, put below)</td><td class='l'>Opening range</td></tr>"
      "<tr><td>7</td><td class='l'>Refused when 10+ trades of other books on that side closed in the last hour and two thirds or more won</td><td class='l'>Leader, Breakout</td></tr>"
      "<tr><td>8</td><td class='l'>Refused when 22+ trades of other books on that side lost in the last 15 min</td><td class='l'>Pullback</td></tr>"
      "<tr><td>9</td><td class='l'>Quiet start: from 09:45, refused when the first 30 min moved under half the average day range of the last 5 days</td><td class='l'>Breakout</td></tr>"
      "<tr><td>10</td><td class='l'>Refused on a 9-point one-minute jump that is still 27+ points short of the 15-minute extreme</td><td class='l'>Breakout</td></tr>"
      "<tr><td>11</td><td class='l'>Refused when buying back a contract cheaper than the account last sold it today</td><td class='l'>Breakout</td></tr>"
      "<tr><td>12</td><td class='l'>Refused after a move of more than 25 points against the trade in 15 min</td><td class='l'>Pullback</td></tr>"
      "<tr><td>13</td><td class='l'>No Leader put from 14:00</td><td class='l'>Leader</td></tr>"
      "<tr><td>14</td><td class='l'>No Leader call in the top tenth of the day's range so far</td><td class='l'>Leader</td></tr></tbody></table>"
      "<p class='small'>Rests that existed before this test: rules 2, 3 and 5. None of them rests the Breakout, Opening-range, Pullback or Filler book after a single loss. "
      "Rules 1 to 6 were found on 15 December and rules 7 to 14 the same night, all by looking back at the recorded days.</p></div></div>")

    w("<h2 class='pb'>4. How the test was run, and two checks on it</h2>")
    nl = sum(1 for d in DAYS if KIND[d] == "live")
    w(f"<ul><li><b>Days.</b> 40 recorded days. {nl} of them carry the books' own live paper trades (the 14 trading days from 30 November to 17 December); the other {40 - nl} are replays of the recorded tape through the engine. Replay fills are not live fills.</li>"
      "<li><b>Method.</b> Every book's recorded trades for a day are fed to the engine's own account simulator, with the engine's own rule code (the same function the live account calls). "
      "The account then takes, refuses or misses each signal as it would live. A refused trade frees the account for a later signal, so each day is walked again in full for every version.</li>"
      "<li><b>\"Today\"</b> in every table is the live account as it traded on 17 December: 13 entry rules, the volatility rule off, the 14:00 take.</li>"
      "<li><b>Check 1, against the live days.</b> With the rules as they stood live on each day (the volatility rule was still on when 16 December's signals came), the study gives 16 December as one trade ending at Rs 1,01,843 "
      "and 17 December as five losing trades ending at Rs 62,983. The live account's record for those days: Rs 1,01,843 and Rs 62,983. Same trades, same money. "
      "(In the tables, \"today\" has the volatility rule off on every day, so its 16 December shows the Leader put the rule refused live: +16.8 %.)</li>"
      "<li><b>Check 2, against the earlier study.</b> With the volatility rule on, the first 38 days give 48 lost of 197 trades, the figure in doc 146.</li></ul>")
    w("<div class='warn'><b>A fault found on the way: the studies were slightly kinder than the live engine.</b> The \"level rejection\" check needs the index level of the new signal. "
      "The recorded trades carry that level, so every study applied the check to every book. The live engine's waiting signal does not carry it; it can only read it from the Opening-range book's text. "
      "So live, the check never works for the Pullback, Breakout and Filler books. On 17 December that is the fifth trade: the studies would have refused the Filler's 13:42 put (lost 11.5 %), the live account took it. "
      "This report counts the way the live engine really behaves. Across the 40 days the difference is one more losing trade (63 of 218 against 64 of 219). The engine has not been changed; that is the owner's decision.</div>")

    w("<h2 class='pb'>5. Result: every version side by side, 40 days</h2>")
    w("<p class='small'><b>How to read the money.</b> \"Sum of the 40 day results\" adds each day's result from a fresh Rs 1,00,000; it is the fair measure. \"Money carried\" is Rs 1,00,000 on 21 October with everything reinvested in every trade for 40 days. "
      "It reaches sums no one could trade (an option buyer of that size would move the price), and one refused trade on a big day changes it many times over. It is shown because the owner's reports use it; do not read it as money that could have been made.</p>")
    w(HEAD + row("base", True))
    for n in ("r60", "r60_side", "r60_paper"): w(row(n))
    w("<tr><td class='l' colspan='15'><b>One book resting at a time (60 minutes, either side)</b></td></tr>")
    for n in ("r60_brk", "r60_lead", "r60_pb", "r60_orb", "r60_fill", "nolead60"): w(row(n))
    w("<tr><td class='l' colspan='15'><b>Other lengths of rest, every book</b></td></tr>")
    for n in ("r30", "r45", "r90", "r120"): w(row(n))
    w("<tr><td class='l' colspan='15'><b>Stand-ins</b></td></tr>")
    for n in ("r60_fany", "r60_fside", "r60_best", "r60_bestside", "r60_both", "fany", "best"): w(row(n))
    w("</tbody></table>")
    w("<p class='small'>\"Only on the side it lost\" and \"only the Breakout book\" give the same result: on these days the only same-side re-entries within the hour that the rules did not already stop were the Breakout book's. "
      "The Opening-range book and the Filler never re-entered within an hour of their own loss, so their rows equal today.</p>")
    w("<h3>The same test with the volatility rule switched back on</h3>" + HEAD + row("s_base", True))
    for n in ("s_r60", "s_brk60", "s_r60_fany", "s_r60_best"): w(row(n))
    w("</tbody></table><h3>For comparison</h3><table class='t8'><thead><tr><th class='l'>Account or book</th><th>Lost</th><th>Won</th><th>Trades</th><th>Days up / down</th><th>Sum of the 40 day results, %</th><th>Worst day</th><th>Money carried</th></tr></thead><tbody>")
    for n in ("base", "s_base", "alpha", "norules", "book_c20_9y", "book_ts_c20_9y"):
        a = V[n]["all"]; w(f"<tr><td class='l'>{V[n]['label']}</td><td>{a['lost']}</td><td>{a['won']}</td><td>{a['trades']}</td><td>{a['up']} / {a['down']}</td><td>{p(a['sum_fresh'], 0)}</td><td>{p(a['worst']['fresh_pct'])}</td><td>{m(a['end'])}</td></tr>")
    w("</tbody></table>")

    w("<h2 class='pb'>6. Where the rest helps and where it hurts</h2><div class='two'><div>")
    w("<h3>What the 60-minute rest turned away, by book</h3><table><thead><tr><th class='l'>Book</th><th>Losers refused</th><th>Winners refused</th><th>Its trades today (lost)</th></tr></thead><tbody>")
    for b in ("ts_c20_9y", "noise_brk", "apex_edge", "spot_orb45", "spot_pb45"):
        x = R["rest_refused"]["by_book"][b]; y = B["by_book"].get(b, [0, 0]); w(f"<tr><td class='l'>{bk(b)}</td><td>{x[0]}</td><td>{x[1]}</td><td>{y[0]} ({y[1]})</td></tr>")
    w("</tbody></table><p class='small'>A refused trade's result is the book's own recorded result for it. Refusing a trade also frees the account for other signals, which is why the day results below are the real measure.</p>")
    w("<h3>The five wins of 20 % or more that the rest refused</h3><table><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>That trade's result</th></tr></thead><tbody>")
    for r in R["rest_refused"]["rows"]:
        if r["ret_pct"] >= 20: w(f"<tr><td class='l'>{dm(r['day'])}</td><td>{r['time']}</td><td class='l'>{bk(r['book'])}</td><td>{r['side']}</td><td class='pos'>{p(r['ret_pct'])} %</td></tr>")
    w("</tbody></table><h3>Every trade the Breakout-only rest refused</h3><table><thead><tr><th class='l'>Day</th><th>Time</th><th>Side</th><th>That trade's result</th></tr></thead><tbody>")
    for r in K["rest_refused"]["rows"]: w(f"<tr><td class='l'>{dm(r['day'])}</td><td>{r['time']}</td><td>{r['side']}</td><td class='{c(r['ret_pct'])}'>{p(r['ret_pct'])} %</td></tr>")
    w("</tbody></table></div><div><h3>Every day whose trades change under the 60-minute rest for every book</h3>"
      "<table><thead><tr><th class='l'>Day</th><th>Today: trades (lost)</th><th>Today: day %</th><th>With the rest: trades (lost)</th><th>With the rest: day %</th><th>Change</th></tr></thead><tbody>")
    for r in R["vs_base"]["rows"]:
        d = r["new_pct"] - r["base_pct"]
        w(f"<tr><td class='l'>{dm(r['day'])}</td><td>{r['base_trades']} ({r['base_lost']})</td><td class='{c(r['base_pct'])}'>{p(r['base_pct'])}</td><td>{r['new_trades']} ({r['new_lost']})</td><td class='{c(r['new_pct'])}'>{p(r['new_pct'])}</td><td class='{c(d)}'>{p(d)}</td></tr>")
    w("</tbody></table><p class='small'>Day % is the day from a fresh Rs 1,00,000. The large falls (27 Oct, 9 Nov, 17 Nov, 1 Dec, 8 Dec) are the days the Leader made a run of trades; a loss in the middle of the run rests it through the winners that followed.</p>"
      "<h3>Days that change under the Breakout-only rest</h3><table><thead><tr><th class='l'>Day</th><th>Today: day %</th><th>Breakout rested: day %</th><th>Change</th></tr></thead><tbody>")
    for r in K["vs_base"]["rows"]:
        d = r["new_pct"] - r["base_pct"]; w(f"<tr><td class='l'>{dm(r['day'])}</td><td class='{c(r['base_pct'])}'>{p(r['base_pct'])}</td><td class='{c(r['new_pct'])}'>{p(r['new_pct'])}</td><td class='{c(d)}'>{p(d)}</td></tr>")
    w("</tbody></table></div></div>")

    w("<h2 class='pb'>7. 17 December under each version</h2><table><thead><tr><th class='l'>Version</th><th class='l'>Trades the account would have taken (book, side, result)</th><th>Day</th></tr></thead><tbody>")
    for n in ("base", "r60_brk", "r60", "r60_fany", "r60_best"):
        led = [r for r in V[n]["ledger"] if r["day"] == "2026-12-17"]; dp = [d for d in V[n]["days"] if d["day"] == "2026-12-17"][0]["fresh_pct"]
        w(f"<tr><td class='l'>{V[n]['label']}</td><td class='l'>" + "; ".join(f"{hm(r['t_in'])} {bk(r['book'])} {r['rr']} <span class='{c(r['ret_pct'])}'>{p(r['ret_pct'])} %</span>" for r in led) + f"</td><td class='{c(dp)}'>{p(dp)} %</td></tr>")
    w("</tbody></table><p class='small'>With the second Breakout trade refused, the account was free at 09:38 for a Pullback put that made +19.8 %. That one day is also the day that prompted the rule, so it cannot count as evidence for it.</p>")

    w("<h2>8. The length of the rest, Breakout book only</h2><table><thead><tr><th class='l'>Rest</th><th>Lost of trades</th><th>Refused: losers / winners</th><th>Days better / worse</th><th>Sum of day results vs today</th></tr></thead><tbody>")
    for n, lab in (("brk30", "30 min"), ("brk45", "45 min"), ("r60_brk", "60 min"), ("brk90", "90 min"), ("brk120", "120 min")):
        o = V[n]; rr = o["rest_refused"]; vb = o["vs_base"]
        w(f"<tr><td class='l'>{lab}</td><td>{o['all']['lost']} of {o['all']['trades']}</td><td>{rr['losers']} / {rr['small'] + rr['big']}</td><td>{vb['better']} / {vb['worse']}</td><td class='{c(vb['sum_fresh_change'])}'>{p(vb['sum_fresh_change'], 0)}</td></tr>")
    w("</tbody></table><p class='small'>The result barely moves between 30 and 120 minutes: the same handful of trades is refused. The length is not a finely tuned number here, which is a point in the rule's favour; the small count is the point against.</p>")

    w("<h2 class='pb'>9. The study beside the live record</h2><div class='two'><div>")
    w(f"<p>The table on the right is what the account that was live each day actually did on paper, each day from Rs 1,00,000. The account changed several times in this period, so it is a record of the system as run, not of one rule set.</p>"
      f"<ul><li><b>{len(LR)} live days: {lu} up, {ld} down.</b> {lt} trades, {ll} lost, {lt - ll} won.</li>"
      f"<li><b>December, money carried all-in:</b> Rs 1,00,000 on 1 December is about {rs(round(1e5 * carry, -2))} after 17 December ({sum(r['pct'] > 0 for r in dec)} days up, {sum(r['pct'] < 0 for r in dec)} down).</li>"
      f"<li><b>The study's \"today\" account on the same 40 days: {ba['up']} up, {ba['down']} down</b>, {ba['lost']} lost of {ba['trades']}.</li></ul>"
      "<p><b>Why the two differ.</b> The study is accurate about what the account does with a given day's signals: it reproduces 16 and 17 December to the rupee. The difference is in how the rules were made. "
      "Each of the 14 rules was written after looking at the recorded days, to remove losing trades that had already happened. On those days the rules look excellent by construction. "
      "On a new day they have no such advantage. The books underneath are close to even: the comparison book c20_9y alone lost "
      f"{V['book_c20_9y']['all']['lost']} of its {V['book_c20_9y']['all']['trades']} trades on these 40 days. A test made on 17 December (research/walkforward17dec) switched each rule on only when earlier days supported it; "
      "the result barely changed, which shows the hindsight sits in the wording and numbers of the rules, not in the choice of which to use.</p>"
      "<p><b>What this means for the rest rule.</b> It is different in one respect: the owner stated it before it was tested, with a round number (one hour), so it was not fitted. That makes its result more believable than a rule found by search. "
      "The result is still measured on the same 40 days, and for the Breakout book it rests on seven refused trades.</p></div><div>"
      "<table><thead><tr><th class='l'>Live day</th><th>Trades</th><th>Lost</th><th>Won</th><th>Day %</th></tr></thead><tbody>")
    for r in LR: w(f"<tr><td class='l'>{dm(r['day'])}</td><td>{r['trades']}</td><td>{r['lost']}</td><td>{r['won']}</td><td class='{c(r['pct'])}'>{p(r['pct'])}</td></tr>")
    w("</tbody></table></div></div>")

    w("<h2 class='pb'>10. Every day: today's account, the rest for every book, the rest for the Breakout book only</h2>"
      "<table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Record</th><th>Today: trades (lost)</th><th>Today: day %</th><th>Rest, every book: trades (lost)</th><th>day %</th><th>Rest, Breakout only: trades (lost)</th><th>day %</th>"
      "<th>Rest + Filler stand-in: day %</th><th>Rest + day's best book: day %</th><th>c20_9y alone: trades (lost)</th><th>day %</th></tr></thead><tbody>")
    by = {n: {d["day"]: d for d in V[n]["days"]} for n in ("base", "r60", "r60_brk", "r60_fany", "r60_best", "book_c20_9y")}
    for d in DAYS:
        g = lambda n: by[n][d]
        cell = lambda n: f"<td>{g(n)['trades']} ({g(n)['lost']})</td><td class='{c(g(n)['fresh_pct'])}'>{p(g(n)['fresh_pct'])}</td>"
        w(f"<tr><td class='l'>{dm(d)}</td><td class='l'>{'live' if KIND[d] == 'live' else 'replay'}</td>" + cell("base") + cell("r60") + cell("r60_brk")
          + f"<td class='{c(g('r60_fany')['fresh_pct'])}'>{p(g('r60_fany')['fresh_pct'])}</td><td class='{c(g('r60_best')['fresh_pct'])}'>{p(g('r60_best')['fresh_pct'])}</td>" + cell("book_c20_9y") + "</tr>")
    w("</tbody></table>")

    w("<h2 class='pb'>11. Limits of this test</h2><ul>"
      "<li><b>Same days.</b> All 40 days were already used to write the account's 14 rules. Every figure is a best case.</li>"
      "<li><b>Small counts.</b> The Breakout rest is judged on 7 refused trades over 5 days. It cuts losers (64 to 63) but did not add money on these days: the sum of the day results is 91 points lower, because of 2 and 6 November (a refused +48 % win, and a day where the freed account took worse trades).</li>"
      f"<li><b>Replays.</b> {40 - nl} of the 40 days are replays, whose fills are not live fills. On the {nl} live-recorded days alone, money carried, the Breakout rest ends {round(100 * (K['vs_base']['x_live14'] - 1))} % above today; the rest for every book ends {round(100 * (1 - R['vs_base']['x_live14']))} % below it.</li>"
      "<li><b>No costs.</b> Brokerage, taxes and slippage are not counted. With 0.5 % a side the order of the three main versions (today, Breakout rested, every book rested) does not change.</li>"
      "<li><b>Money carried.</b> The carried figures assume any size can be bought at the recorded price. They cannot be earned.</li>"
      "<li><b>Not tested.</b> A full replay of the engine with the rule in it, and the rule on a live day. The rule is not in the engine.</li></ul>")
    w("<h2>12. What the test supports</h2><ul>"
      "<li><b>Not supported:</b> resting every book for an hour after any loss. It removes more of the Leader's good trades than bad ones on its best days.</li>"
      "<li><b>Not supported:</b> the Filler or the day's best book standing in during a rest. Both add losing trades.</li>"
      "<li><b>Supported, on a small count:</b> resting the Breakout book for an hour after its own loss. One fewer loser, 17 December less bad, slightly less money on the 40 days. The fair next step is to run it as a shadow account beside the live one and count live days.</li>"
      "<li><b>To decide separately:</b> whether to make the level-rejection check work live for every book, as the studies assumed it did (section 4).</li></ul>"
      "<p class='small'>Files: research/rest17dec (rkit.py the test kit, rest_run.py every version, result.json and extras.json every day and every trade of each version, report_pdf.py this report). "
      "Book and rule descriptions were read from the code on 17 December (apex/engine/summit.py, apex/engine/conductor.py, apex/engine/paper.py, apex/engine/council/, apex/config.py).</p></body></html>")
    hp = os.path.join(HERE, "report.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=240)
    print("written", PDF, os.path.getsize(PDF))


if __name__ == "__main__":
    main()
