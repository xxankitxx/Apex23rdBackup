"""15 Dec 2026: docs/145 from rebuild3.json and stackcards/.   py -3.13 research/best15dec/report_five.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "145_CONDUCTOR_ALPHA_FIVE_AGENTS_FEWER_LOSERS_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08", "2026-12-15")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout", "spot_pb45": "Filler"}
J = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
R = J("rebuild3.json"); C = {n: J("stackcards", n + ".json") for n in ("alpha", "one_each", "all nine refusals")}
CK = list(C)
cr = lambda v: "Rs %s cr" % f"{float(v) / 1e7:,.0f}"
p1 = lambda v: ("+" if v > 0 else "") + "%.1f" % v
bk = lambda b: NICE.get(b, b)
sd = lambda s: "call" if s == "CE" else "put"


def hm(t):
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


SINGLE = [("crowdA", "3", "Leader and Breakout are refused when two thirds or more of the other books' trades on that side that finished in the last hour won (10 or more finished)", "0 of 50 matched; 2 passed"),
          ("day1", "5", "Breakout is off from 09:45 when the first 30 minutes' range is under half the average day range of the last five days", "0 of 44 matched; 9 passed"),
          ("m2", "1", "Breakout is refused on a 9+ point one-minute jump while still 27+ points short of its 15-minute extreme", "0 of 40 matched"),
          ("seqC", "2", "No book enters 50 to 90 minutes after the account's last trade closed, if that trade won", "0 of 40 matched; 3 passed"),
          ("seqB_agent", "2", "Breakout does not re-enter the contract the account last sold on that side at a lower price", "1 of 40 matched; 16 passed"),
          ("crowdB", "3", "Pullback is refused when 22 or more other books' trades on that side finished at a loss in the last 15 minutes", "0 of 42 matched; 7 passed"),
          ("late_take", "4", "Trades entered from 14:00: from minute 5, sold the first second the bid is 3 % or more over entry (an exit, refuses nothing)", "0 of 40 passed"),
          ("seqA", "2", "Leader takes no put from 14:00", "0 of 40 matched; 4 passed"),
          ("m1", "1", "Pullback is refused when the future has moved 25+ points against the trade in the last 15 minutes", "0 of 40 matched"),
          ("m3", "1", "Leader takes no call in the top tenth of the day's range so far", "1 of 40 matched; 12 had as few losers")]
STACK = [("stack_one_each", "One rule from each of four agents: crowd (Leader, Breakout) + 50-90 min after a win + quiet start + Breakout jump"),
         ("stack_one_each_lt", "The same + the 14:00 exit"), ("stack_leaderpull", "Five rules that leave Breakout alone"),
         ("stack_all9", "All nine refusal rules together"), ("stack_all9_lt", "All nine + the 14:00 exit")]
HEAD = ("<th>Lost</th><th>Trades</th><th>Change in losers</th><th>All 36 days</th><th>Times alpha</th><th>First 18</th><th>Last 18</th><th>10 live days</th><th>Real costs</th><th>Deepest fall</th>"
        "<th>Turned away: losers</th><th>winners under 20 %</th><th>wins of 20 %+</th><th>Days better / worse</th><th>14-15 Dec (lost / trades)</th>")


def row(label, k, extra="", me=False):
    o = R[k]["score"]; a = o["all36"]; t = R[k]["two"]; x = o["extra_refused"]; d = o["days"]
    f = lambda v: "<td class='%s'>%.2f</td>" % ("neg" if v < 1 else "", v)
    return (f"<tr class='{'me' if me else ''}'><td class='l'>{label}</td>{extra}<td><b>{a['lost']}</b></td><td>{a['trades']}</td><td>{o['lost_change']:+d}</td><td><b>{cr(a['end_rs'])}</b></td><td>{o['x']:.2f}</td>"
            + f(o["x_first18"]) + f(o["x_last18"]) + f(o["x_live"]) + f(o["x_costs"]) + f"<td class='neg'>{a['deepest_fall_pct']:.0f} %</td><td>{x[0]}</td><td>{x[1]}</td><td>{x[2]}</td><td>{d[0]} / {d[1]}</td><td>{rs(t['end_rs'])} ({t['lost']} / {t['trades']})</td></tr>")


def main():
    H = []; w = H.append; one = R["stack_one_each"]; all9 = R["stack_all9"]
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.3pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>conductor_alpha: five agents looking for fewer losing trades and more money</h1>")
    w("<div class='sub'>Doc 145, 15 Dec 2026. conductor_alpha on the 36 taped days: 79 lost of 227 trades, Rs 17,618 crore from Rs 1,00,000, all the money in every trade. On 14 and 15 Dec: Rs 75,719 (9 lost of 18). Research only: nothing in the system was changed.</div>")
    w("<div class='ok'><b>In short.</b><br>"
      "1. <b>All five agents came back with rules that have fewer losers and more money</b> on the 36 days. They ran about 2,600 full variants in 32 rounds, and about 1,400 coin-toss runs. I rebuilt ten of their rules with my own code from their descriptions: all ten match the agents' figures to the rupee.<br>"
      f"2. <b>Single rules cut 2 to 9 losers each</b> and end at 1.3 to 4.4 times conductor_alpha. Nine of the ten are also no worse on the first 18 days, the last 18, the live days and with real costs. None turns away any of alpha's wins of 20 % or more.<br>"
      f"3. <b>One rule from each of four agents together:</b> {one['score']['all36']['lost']} lost of {one['score']['all36']['trades']} (from 79 of 227), {cr(one['score']['all36']['end_rs'])}, {one['score']['x']:.1f} times alpha; live days {one['score']['x_live']:.2f} times; 14-15 Dec {rs(one['two']['end_rs'])}.<br>"
      f"4. <b>All nine refusal rules together:</b> {all9['score']['all36']['lost']} lost of {all9['score']['all36']['trades']}, {cr(all9['score']['all36']['end_rs'])}, but the 10 live days fall to {all9['score']['x_live']:.2f} times alpha. Piling on more rules cut more losers and hurt the recent days. On 14-15 Dec it gives {rs(all9['two']['end_rs'])} ({all9['two']['lost']} lost of {all9['two']['trades']}).<br>"
      "5. <b>How far to trust it.</b> Every rule was picked after looking at where alpha's losers sat on these same 36 days, out of thousands tried. A search that size always finds something that fits. Each rule rests on 5 to 20 trades. The two later days are the only days the rules had not seen, and on them most single rules changed nothing.<br>"
      "6. Most of the gain comes from one book: Breakout loses 23 of its 50 trades in alpha, and coin-toss removal of Breakout trades alone passes the bar 9 to 16 times in 40. The rules on the Leader and the Pullback rest on less luck of that kind.</div>")
    w("<h2>The ten single rules I rebuilt (each added to conductor_alpha on its own)</h2><table class='t8'><thead><tr><th class='l'>Rule</th><th>Agent</th><th class='l'>Coin toss by the agent</th>" + HEAD + "</tr></thead><tbody>")
    for k, ag, lab, coin in SINGLE:
        w(row(lab, k, f"<td>{ag}</td><td class='l'>{coin}</td>"))
    w("</tbody></table><p class='small'>Times alpha: 1.00 = the same as conductor_alpha; red = below it. Coin toss = the same number of refusals at random among the same book's trades: 'matched' = chance did as well on both losers and money, 'passed' = chance had fewer losers and more money at all. "
      "Agents: 1 where the market is, 2 the account's own day, 3 the other books, 4 swaps and exits, 5 the kind of day. Real costs = 0.5 % each side and at most Rs 25 lakh in a trade.</p>")
    w("<h2>Rules together (my runs)</h2><table class='t8'><thead><tr><th class='l'>Set</th>" + HEAD + "</tr></thead><tbody>")
    for k, lab in STACK: w(row(lab, k, me=k == "stack_one_each"))
    w("</tbody></table><h3>All nine with one rule left out</h3><table class='t8'><thead><tr><th class='l'>Left out</th>" + HEAD + "</tr></thead><tbody>")
    nm = {"seqA": "Leader no put from 14:00", "seqB": "Breakout cheaper re-entry (my reading)", "seqC": "50-90 min after a win", "day1": "quiet start", "crowdA": "crowd already won", "crowdB": "crowd losing (Pullback)", "m1": "Pullback against the move", "m2": "Breakout jump", "m3": "Leader call at the high"}
    for k, lab in nm.items(): w(row(lab, "all9_minus_" + k))
    w("</tbody></table><p class='small'>Leaving out '50-90 min after a win' or 'Leader call at the high' makes the set of nine much better. The rules get in each other's way: a trade one rule turns away changes what the next rule sees.</p>")
    w("<h2 class='pb'>Rules the agents put forward that I did not rebuild (their figures)</h2><table class='t8' style='width:92%'><thead><tr><th>Agent</th><th class='l'>Rule</th><th>Lost / trades</th><th>Times alpha</th><th>Live days</th><th>14-15 Dec</th></tr></thead><tbody>")
    for r_ in [("3", "Breakout refused when the fade books' trades on that side in the last hour made money on average", "68 / 212", "1.65", "1.07", "Rs 88,670"),
               ("3", "Pullback refused when the t28 books' trades on that side in the last 15 minutes averaged +4 % or more", "75 / 224", "1.61", "1.00", "Rs 75,719"),
               ("2", "Breakout off 11:45-13:00 and Pullback off 11:00-12:00, with two other rules", "61 / 206", "7.53", "1.75", "Rs 1,05,343"),
               ("5", "Quiet start + Breakout takes no puts", "68 / 206", "3.09", "1.02", "Rs 88,670"),
               ("5", "Breakout takes no puts", "72 / 216", "2.07", "0.86", "Rs 88,670"),
               ("5", "No puts by any book when the first 30 minutes end within 0.15 % of the open (4 days)", "71 / 215", "2.46", "1.00", "Rs 75,719"),
               ("5", "Breakout never against yesterday's direction", "70 / 208", "1.78", "0.98", "Rs 88,670"),
               ("4", "Pullback signals 11:00-13:00 not taken; fade_switch may take the other side for 15 minutes", "78 / 233", "2.12", "1.00", "Rs 75,719"),
               ("1", "Breakout off when the last 15 minutes' range is 60+ points, with two other rules (turns away 30 of Breakout's 50)", "59 / 197", "7.62", "1.42", "Rs 88,670")]:
        w("<tr><td>%s</td><td class='l'>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % r_)
    w("</tbody></table><h3>What the agents tried that failed</h3><ul><li>Other books standing on the opposite side right now; trade-number caps per book; streak rules; side flips; very quick re-entries; gates on the day's money so far.</li>"
      "<li>Gap, first-hour break, yesterday's account result, weekday and days to expiry on the Leader, Pullback and Opening range.</li>"
      "<li>A fade book added after any signal (up to 77 more losers); a named book after alpha's own refusals; plain profit takes (cost the big wins).</li><li>'Against the move' on the Leader or on all books.</li></ul>")

    w("<h2 class='pb'>Every day</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th>" + "".join(f"<th>{l}: day (lost / trades)</th><th>{l}: money at day end</th>" for l in ("conductor_alpha", "One rule from each of four agents", "All nine rules")) + "</tr></thead><tbody>")
    for i, fd in enumerate(C[CK[0]]["day_by_day"]):
        r_ = f"<tr><td class='l d'>{fd['day']}</td><td class='l'>{fd['kind']}{', expiry' if fd['day'] in EXP else ''}</td>"
        for j, k in enumerate(CK):
            x = C[k]["day_by_day"][i]; same = j == 0 or (x["trades"] == fd["trades"] and abs(x["day_pct"] - fd["day_pct"]) < 0.3)
            r_ += f"<td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])} % <span class='small'>({x['lost']}/{x['trades']})</span>{'' if same else (' &#9650;' if x['day_pct'] > fd['day_pct'] else ' &#9660;')}</td><td>{cr(x['money_end']) if x['money_end'] >= 1e7 else rs(x['money_end'])}</td>"
        w(r_ + "</tr>")
    w("</tbody></table><p class='small'>&#9650; better than conductor_alpha that day, &#9660; worse, no mark = the same trades.</p>")
    for k, lab in (("stack_one_each", "One rule from each of four agents"), ("stack_all9", "All nine rules")):
        L = R[k]["new_refused"]
        w(f"<h2 class='pb'>{lab}: every trade turned away ({len(L)})</h2><table class='t8' style='width:88%'><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>What it made on its own</th><th class='l'>Rule</th></tr></thead><tbody>")
        for r in L:
            w(f"<tr class='{'me' if r['ret_pct'] >= 20 else ''}'><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{r['time']}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td class='l'>{r['rule']}</td></tr>")
        w("</tbody></table><p class='small'>Shaded: wins of 20 % or more. Some turned-away trades are ones alpha itself never took: they came up only because an earlier refusal freed the account.</p>")
    w("<h2 class='pb'>14 and 15 Dec, trade by trade (live records; not used to choose any rule)</h2>")
    for k, lab in (("stack_one_each", "One rule from each of four agents"), ("stack_all9", "All nine rules")):
        t = R[k]["two"]
        w(f"<h3>{lab}: {t['lost']} lost of {t['trades']} trades, Rs 1,00,000 becomes {rs(t['end_rs'])} (conductor_alpha: 9 of 18, Rs 75,719)</h3><table class='t8' style='width:90%'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th><th>Money after</th></tr></thead><tbody>")
        prev = None
        for r in t["ledger"]:
            day = r["day"] if r["day"] != prev else ""; prev = r["day"]; sty = " style='border-top:1pt solid #9aa7b8'" if day else ""
            w(f"<tr{sty}><td class='l d'>{day}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td>{float(r['strike']):.0f}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{rs(r['money_after'])}</td></tr>")
        w("</tbody></table>")
        ref = [r for r in t["refused"] if (r["day"], r["time"], r["book"]) not in {(x["day"], x["time"], x["book"]) for x in R["m3"]["two"]["refused"]}]
        if ref: w("<p class='small'>Turned away by the new rules: " + "; ".join(f"{r['day'][-5:]} {r['time']} {bk(r['book'])} {sd(r['side'])} ({p1(r['ret_pct'])} %)" for r in ref) + ".</p>")
    w("<h2>Notes</h2><ul><li>Counts: agent 1 ran 1,011 full variants in 6 rounds, agent 2 469 in 6, agent 3 153 in 5, agent 4 607 in 8, agent 5 384 in 7; plus quick tabulations of alpha's own trades.</li>"
      "<li>One rule has two readings. 'Breakout does not re-enter a contract below its last sale price': the agent compares with the account's last trade on that side (74 lost of 221, 1.79 times); comparing with the last sale of that contract at any time today gives 74 of 220, 1.62 times. Both pass.</li>"
      "<li>House rules: all five agents had one to four commands run past the two-minute limit. None wrote outside its own folder.</li>"
      "<li>26 of the 36 days are replays; replay fills are not live fills. 14 and 15 Dec come from the live paper records.</li>"
      "<li>Files: research/best15dec/akit.py, rebuild2.py, rebuild3.py, rebuild3.json, stackcards/, and the agents' folders b01_market to b05_daykind.</li></ul></body></html>")
    hp = os.path.join(HERE, "report_five.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=300)
    print("written", PDF, os.path.getsize(PDF))


if __name__ == "__main__":
    main()
