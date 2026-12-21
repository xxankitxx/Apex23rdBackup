"""15 Dec 2026: docs/133 from research/dynpool15dec/result.json.   py -3.13 research/dynpool15dec/report_pdf.py"""
import datetime as dt, json, os, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cr, pct, cls, CHROME      # the docs/132 style and number formats
PDF = os.path.join(r"D:\ApexOptions", "docs", "133_THE_DAYS_TOP_FIVE_LEADERS_AS_THE_LIVE_POOL_15DEC.pdf")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
NAMES = {"A": "Switch once 5 books have finished a trade (main)", "B": "Switch once 5 books are in profit",
         "C": "Switch at the day's first finished trade"}


def hm(t):
    return dt.datetime.fromtimestamp(t, IST).strftime("%H:%M") if t else "none"


def main():
    R = json.load(open(os.path.join(HERE, "result.json"), encoding="utf-8"))
    V, four, c9 = R["versions"], R["four"], R["c20_9y"]
    A = V["A"]; a, l = A["all36"], A["live10"]; L = A["ledger"]
    t5 = [x["ret_pct"] for x in L if x["phase"] == "top5"]
    peak = max(L, key=lambda x: x["capital_after"])
    days = A["days"]; sw = sorted(hm(v["switch"]) for v in days.values())
    better = sum(v["day_pct"] > v["four_pct"] for v in days.values()); worse = sum(v["day_pct"] < v["four_pct"] for v in days.values())
    H = []; w = H.append
    w("<html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>")
    w("<h1>The day's top five leader books as the live pool</h1>")
    w("<div class='sub'>Doc 133, 15 Dec 2026. Your idea, tested on all 36 taped days (21 Oct to 11 Dec 2026, 120 books). Each day starts "
      "at 9:15 with the original conductor (today's four). As soon as the day has its leader books, the live pool becomes the top 5 "
      "leaders of that day and keeps changing with the ranking. The next day starts again with the original conductor. "
      "<b>Rs 1,00,000</b> to start, all the money in every trade (whole lots of 65), profit or loss carried to the next trade and the "
      "next day. No charges.</div>")
    w("<div class='cards'>"
      f"<div class='card'><div class='k'>Dynamic top-5 pool</div><div class='v neg'>{rs(a['end_rs'])}</div><div class='n'>{a['trades']:,} trades, "
      f"<b>{a['lost']} lost</b>. Deepest fall {pct(a['max_dd_pct'])}</div></div>"
      f"<div class='card'><div class='k'>Same, 10 live days</div><div class='v neg'>{rs(l['end_rs'])}</div><div class='n'>{l['trades']} trades, "
      f"<b>{l['lost']} lost</b></div></div>"
      f"<div class='card'><div class='k'>Today's four, unchanged</div><div class='v'>{cr(four['all36']['end_rs'])}</div><div class='n'>"
      f"{four['all36']['trades']} trades, <b>{four['all36']['lost']} lost</b>. Live: {rs(four['live10']['end_rs'])}</div></div>"
      f"<div class='card'><div class='k'>c20_9y alone</div><div class='v'>{cr(c9['all36']['end_rs'])}</div><div class='n'>"
      f"{c9['all36']['trades']} trades, <b>{c9['all36']['lost']} lost</b>. Live: {rs(c9['live10']['end_rs'])}</div></div></div>")
    w("<div class='warn'><b>The answer.</b> A live pool made of the day's top five leaders would have done far worse than the account "
      f"you have now: {rs(a['end_rs'])} against {cr(four['all36']['end_rs'])} over the 36 days, and a loss of "
      f"{100 - l['end_rs'] / 1000:.0f} % on the 10 live days. Every version of the switch rule loses on the live days. A book that is "
      "ahead so far today is no more likely to win its next trade.</div>")

    w("<h2>1. Every version</h2>")
    w("<p>You did not say at what moment the day \"has\" its leaders, so three switch rules are shown. Each is also shown with the "
      "account's own entry rules kept on after the switch (the same-side rule and the level rejection).</p>")
    w("<table><thead><tr><th class='l'>Version</th><th>Lost</th><th>Trades</th><th>After 36 days</th><th>Up / down days</th>"
      "<th>Deepest fall</th><th>10 live days (lost / trades)</th><th>Without 27 Oct, 17 Nov</th></tr></thead><tbody>")
    for k in ("A", "B", "C"):
        for suf, lab in (("", NAMES[k]), ("_rules", NAMES[k].replace(" (main)", "") + ", account's rules on")):
            v = V[k + suf]; x, y = v["all36"], v["live10"]
            w(f"<tr><td class='l'>{lab}</td><td>{x['lost']}</td><td>{x['trades']:,}</td><td>{rs(x['end_rs'])}</td>"
              f"<td>{x['up_days']} / {x['down_days']}</td><td class='neg'>{pct(x['max_dd_pct'])}</td>"
              f"<td>{rs(y['end_rs'])} ({y['lost']} / {y['trades']})</td><td>{rs(v['no2big']['end_rs'])}</td></tr>")
    x, y = four["all36"], four["live10"]
    w(f"<tr class='me'><td class='l'>Today's four, unchanged</td><td>{x['lost']}</td><td>{x['trades']}</td><td>{rs(x['end_rs'])}</td>"
      f"<td>{x['up_days']} / {x['down_days']}</td><td class='neg'>{pct(x['max_dd_pct'])}</td><td>{rs(y['end_rs'])} ({y['lost']} / {y['trades']})</td>"
      f"<td>{rs(four['no2big']['end_rs'])}</td></tr>")
    x, y = c9["all36"], c9["live10"]
    w(f"<tr class='me'><td class='l'>c20_9y alone</td><td>{x['lost']}</td><td>{x['trades']}</td><td>{rs(x['end_rs'])}</td>"
      f"<td>{x['up_days']} / {x['down_days']}</td><td class='neg'>{pct(x['max_dd_pct'])}</td><td>{rs(y['end_rs'])} ({y['lost']} / {y['trades']})</td>"
      f"<td>{rs(c9['no2big']['end_rs'])}</td></tr></tbody></table>")

    w("<h2>2. What happened inside it (main version)</h2><ul>"
      f"<li><b>The original conductor barely trades.</b> Five books have finished a trade between {sw[0]} and {sw[-1]} (typically "
      f"{sw[len(sw) // 2]}), so the switch comes minutes after the open. Over all 36 days the original conductor took "
      f"{A['phase']['four'][0]} trades before handing over; the top-5 pool took {A['phase']['top5'][0]:,}.</li>"
      f"<li><b>The pool changes constantly:</b> about {st.median(v['pool_changes'] for v in days.values()):.0f} times a day, with about "
      f"{st.median(v['after'] for v in days.values()):.0f} trades a day. {A['n_members']} different books traded for the account.</li>"
      "<li><b>The early leaders are the fast-trading books</b>, because they are the first to finish trades, not because their trades are best.</li>"
      f"<li><b>Leading so far says nothing about the next trade.</b> Trades taken from the top-5 pool averaged {pct(st.mean(t5))} each and "
      f"{100 * sum(v > 0 for v in t5) / len(t5):.1f} % of them won. Real charges on {a['trades']:,} trades would turn that into a certain loss.</li>"
      f"<li><b>It gave back a large gain.</b> The money peaked at {rs(peak['capital_after'])} on {peak['day']} and ended at {rs(a['end_rs'])}.</li>"
      f"<li><b>Against today's four, day by day:</b> better on {better} days, worse on {worse}.</li></ul>")
    w("<p><b>Trades by the book's place in the top five at the moment of the trade:</b></p>")
    w("<table style='width:55%'><thead><tr><th class='l'>Place</th><th>Lost</th><th>Trades</th><th>Average trade</th></tr></thead><tbody>")
    for rk in range(1, 6):
        xs = [x["ret_pct"] for x in L if x["phase"] == "top5" and x["rank"] == rk]
        w(f"<tr><td class='l'>#{rk}</td><td>{sum(v <= 0 for v in xs)}</td><td>{len(xs)}</td><td class='{cls(st.mean(xs))}'>{pct(st.mean(xs))}</td></tr>")
    w("</tbody></table>")
    w("<p><b>The books that traded most for the account</b> (rupees are what their trades added or took in this walk):</p>")
    w("<table style='width:70%'><thead><tr><th class='l'>Book</th><th>Lost</th><th>Trades</th><th>Rupees</th></tr></thead><tbody>")
    for b, (n, lo, p) in list(A["members"].items())[:12]:
        w(f"<tr><td class='l'>{b}</td><td>{lo}</td><td>{n}</td><td class='{cls(p)}'>{rs(p)}</td></tr>")
    w("</tbody></table>")

    w("<h2 class='pb'>3. Day by day (main version)</h2>")
    w("<table><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Switch</th><th>Pool changes</th><th>Trades before / after</th>"
      "<th>Lost</th><th>This pool</th><th>Today's four</th><th class='l'>Leaders at the day's last change</th></tr></thead><tbody>")
    for d in R["days"]:
        v = days[d]; lp = ", ".join(f"{b} {p:+.0f}%" for b, p in (v["last_pool"] or [])[:3])
        w(f"<tr><td class='l'>{d}</td><td class='l'>{R['src'][d]}</td><td>{hm(v['switch'])}</td><td>{v['pool_changes']}</td>"
          f"<td>{v['before']} / {v['after']}</td><td>{v['lost']}</td><td class='{cls(v['day_pct'])}'>{pct(v['day_pct'])}</td>"
          f"<td class='{cls(v['four_pct'])}'>{pct(v['four_pct'])}</td><td class='l'>{lp}</td></tr>")
    w("</tbody></table>")

    w("<h2>4. How it was counted, and its limits</h2><ul>"
      "<li><b>Leaders:</b> at any moment a book's rank is its profit from the trades it had already finished that day, every book "
      "trading alone on paper. Open trades are not counted, because the records hold entry and exit prices only. Nothing from later "
      "in the day is used.</li>"
      "<li><b>Before the switch</b> the account is exactly the original conductor under its live rules; a trade it holds at the switch "
      "is kept to its own exit. <b>After the switch</b>: one trade at a time, the first signal from a pool book takes all the money, "
      "a same-second tie goes to the higher-ranked book, and the trade is held to that book's own exit.</li>"
      "<li>26 of the 36 days are replays of the 28 Nov code; the 10 live days are 30 Nov to 11 Dec. No charges and no limit on lots; "
      "charges would lower every figure, this pool's most.</li>"
      "<li>The 13 Dec study (doc 132) found the same thing a different way: following the day's top one or top three from the open "
      "ended at Rs 14,990 and Rs 26,732.</li></ul>")
    w("<p class='small'>Built by research/dynpool15dec/run.py (50 seconds, no replay) and report_pdf.py; every trade of every version is in result.json.</p>")
    w("</body></html>")
    hp = os.path.join(HERE, "report.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                    "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=180)
    print("written", PDF, os.path.getsize(PDF), "bytes")


if __name__ == "__main__":
    main()
