"""15 Dec 2026: docs/134 from fifth_result.json.   py -3.13 research/dynpool15dec/fifth_pdf.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cr, pct, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "134_TODAYS_FOUR_PLUS_THE_DAYS_LEADER_AS_A_FIFTH_BOOK_15DEC.pdf")
LAB = {"exit_shadow": "Fifth book chosen at each exit (as you described)", "exit_overall": "Same, and it must also be ahead of each of the four",
       "flat_shadow": "Fifth book = the leader of the moment whenever no trade is held", "flat_overall": "Same, and it must also be ahead of each of the four"}


def main():
    R = json.load(open(os.path.join(HERE, "fifth_result.json"), encoding="utf-8"))
    V, four, c9 = R["versions"], R["four"], R["c20_9y"]; M = V["exit_shadow"]; a, l = M["all36"], M["live10"]; f5 = M["fifth_total"]
    fa, fl = four["all36"], four["live10"]
    H = []; w = H.append
    w("<html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>")
    w("<h1>Today's four plus the day's leader as a fifth book</h1>")
    w("<div class='sub'>Doc 134, 15 Dec 2026. All 36 taped days (21 Oct to 11 Dec 2026). Rs 1,00,000 to start, all the money in every "
      "trade, profit or loss carried to the next trade and the next day. No charges.</div>")
    w("<p><b>What was tested.</b> Your four books stay in the live conductor all day. One shadow book can join as the fifth: the shadow "
      "book that has completed a trade and has the highest profit so far that day. The pool is never changed while a trade is held. "
      "After each exit the fifth place is looked at again and goes to whichever shadow book leads at that moment.</p>")
    w("<table><thead><tr><th class='l'></th><th>Lost</th><th>Trades</th><th>After 36 days</th><th>10 live days (lost / trades)</th>"
      "<th>Deepest fall</th><th>Without 27 Oct, 17 Nov</th></tr></thead><tbody>")
    w(f"<tr><td class='l'><b>Four + the day's leader</b></td><td>{a['lost']}</td><td>{a['trades']}</td><td><b>{rs(a['end_rs'])}</b></td>"
      f"<td><b>{rs(l['end_rs'])}</b> ({l['lost']} / {l['trades']})</td><td class='neg'>{pct(a['max_dd_pct'])}</td><td>{rs(M['no2big']['end_rs'])}</td></tr>")
    w(f"<tr class='me'><td class='l'>Today's four alone</td><td>{fa['lost']}</td><td>{fa['trades']}</td><td>{rs(fa['end_rs'])}</td>"
      f"<td>{rs(fl['end_rs'])} ({fl['lost']} / {fl['trades']})</td><td class='neg'>{pct(fa['max_dd_pct'])}</td><td>{rs(four['no2big']['end_rs'])}</td></tr>")
    x, y = c9["all36"], c9["live10"]
    w(f"<tr><td class='l'>c20_9y alone</td><td>{x['lost']}</td><td>{x['trades']}</td><td>{rs(x['end_rs'])}</td>"
      f"<td>{rs(y['end_rs'])} ({y['lost']} / {y['trades']})</td><td class='neg'>{pct(x['max_dd_pct'])}</td><td>{rs(c9['no2big']['end_rs'])}</td></tr></tbody></table>")
    w("<h2>What the fifth book did</h2><ul>"
      f"<li><b>It added {f5[0]} trades, and {f5[1]} of them lost.</b> Its average trade was {M['fifth_mean_ret']:+.2f} %, before charges.</li>"
      f"<li><b>It took the money away from {M['four_trades_missed']} of the four's own trades</b>, because the account was busy in the fifth "
      "book's trade when one of the four signalled.</li>"
      f"<li><b>Day by day:</b> better than the four alone on {M['days_better']} days, worse on {M['days_worse']}. The fifth book traded on "
      f"{M['days_with_fifth']} of the 36 days; {len(M['fifth_books'])} different books held the place.</li>"
      f"<li><b>On the 10 live days</b> the account ends at {rs(l['end_rs'])} with the fifth book against {rs(fl['end_rs'])} without it.</li></ul>")
    w("<p><b>The books that held the fifth place most often</b> (rupees are what their trades added or took in this walk; late trades are large "
      "because the money is carried):</p>")
    w("<table style='width:70%'><thead><tr><th class='l'>Book</th><th>Lost</th><th>Trades</th><th>Rupees</th></tr></thead><tbody>")
    for b, (n, lo, p) in list(M["fifth_books"].items())[:10]:
        w(f"<tr><td class='l'>{b}</td><td>{lo}</td><td>{n}</td><td class='{cls(p)}'>{rs(p)}</td></tr>")
    w("</tbody></table>")
    w("<h2>Other ways to read the rule</h2>")
    w("<table><thead><tr><th class='l'>Version</th><th>Lost</th><th>Trades</th><th>After 36 days</th><th>10 live days (lost / trades)</th>"
      "<th>Fifth book's trades (lost)</th></tr></thead><tbody>")
    for k in ("exit_shadow", "exit_overall", "flat_shadow", "flat_overall"):
        v = V[k]; x, y = v["all36"], v["live10"]
        w(f"<tr><td class='l'>{LAB[k]}</td><td>{x['lost']}</td><td>{x['trades']}</td><td>{rs(x['end_rs'])}</td>"
          f"<td>{rs(y['end_rs'])} ({y['lost']} / {y['trades']})</td><td>{v['fifth_total'][0]} ({v['fifth_total'][1]})</td></tr>")
    w(f"<tr class='me'><td class='l'>Today's four alone</td><td>{fa['lost']}</td><td>{fa['trades']}</td><td>{rs(fa['end_rs'])}</td>"
      f"<td>{rs(fl['end_rs'])} ({fl['lost']} / {fl['trades']})</td><td>0</td></tr></tbody></table>")
    w("<h2 class='pb'>Day by day</h2>")
    w("<table><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Four alone</th><th>Four + leader</th><th>Fifth book's trades (lost)</th>"
      "<th>Four's trades missed</th><th class='l'>Books in the fifth place</th></tr></thead><tbody>")
    for d in R["days"]:
        v = M["days"][d]; bk = ", ".join(v["fifth_books"][:3]) + (" ..." if len(v["fifth_books"]) > 3 else "")
        w(f"<tr><td class='l'>{d}</td><td class='l'>{R['src'][d]}</td><td class='{cls(v['four_pct'])}'>{pct(v['four_pct'])}</td>"
          f"<td class='{cls(v['day_pct'])}'>{pct(v['day_pct'])}</td><td>{v['fifth_trades']} ({v['fifth_lost']})</td><td>{v['four_trades_missed']}</td>"
          f"<td class='l'>{bk}</td></tr>")
    w("</tbody></table>")
    w("<p class='small'><b>How it was counted.</b> A book's profit so far is from the trades it had already finished that day, trading alone on "
      "paper; nothing from later in the day is used. The four trade under the account's live rules, through the engine's own account "
      "simulator. The fifth book is admitted the way the engine admits an extra book to a shadow account, and comes after the four when "
      "two books signal in the same second. 26 of the 36 days are replays of the 28 Nov code; 10 are live days. No charges, no limit on "
      "lots. Built by research/dynpool15dec/fifth.py (45 seconds, no replay); every trade is in fifth_result.json.</p>")
    w("</body></html>")
    hp = os.path.join(HERE, "fifth_report.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                    "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=180)
    print("written", PDF, os.path.getsize(PDF), "bytes")


if __name__ == "__main__":
    main()
