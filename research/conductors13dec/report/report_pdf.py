"""13 Dec 2026: docs/132, the ten-agent conductor study, from report/figures.json and the agents' result.json files.

    py -3.13 research/conductors13dec/report/compute.py      (figures, about 1 min)
    py -3.13 research/conductors13dec/report/report_pdf.py   (the PDF)"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
PDF = os.path.join(r"D:\ApexOptions", "docs", "132_WHICH_BOOKS_LED_AND_WHICH_CONDUCTORS_BEAT_THEM_13DEC.pdf")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

CSS = """
@page { size: A4; margin: 14mm 12mm 14mm 12mm; }
* { box-sizing: border-box; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1b1f24; margin: 0; }
h1 { font-size: 20pt; line-height: 1.2; margin: 0 0 4pt 0; }
h2 { font-size: 14pt; margin: 16pt 0 6pt 0; padding-bottom: 3pt; border-bottom: 1.5pt solid #1f5fbf; break-after: avoid; }
p { margin: 0 0 7pt 0; } ul { margin: 0 0 7pt 0; padding-left: 16pt; } li { margin-bottom: 3pt; }
.sub { color: #444; margin-bottom: 10pt; }
.cards { display: flex; gap: 8pt; margin: 10pt 0; }
.card { flex: 1; border: 1pt solid #c9d1dc; border-radius: 5pt; padding: 8pt 9pt; break-inside: avoid; }
.card .k { font-size: 8.5pt; text-transform: uppercase; letter-spacing: .4pt; color: #555; }
.card .v { font-size: 14pt; font-weight: 700; margin: 2pt 0; } .card .n { font-size: 9pt; color: #444; }
.warn { border: 1.5pt solid #c62828; border-radius: 5pt; padding: 8pt 10pt; margin: 10pt 0; background: #fff6f5; break-inside: avoid; }
.ok { border: 1.5pt solid #1b6e2d; border-radius: 5pt; padding: 8pt 10pt; margin: 10pt 0; background: #f3fbf4; break-inside: avoid; }
.pb { break-before: page; }
table { border-collapse: collapse; width: 100%; font-size: 8.6pt; margin: 6pt 0 10pt 0; }
thead { display: table-header-group; } tr { break-inside: avoid; }
th { background: #eef2f8; text-align: right; padding: 3pt; border-bottom: 1pt solid #9aa7b8; font-weight: 600; }
td { text-align: right; padding: 2.5pt 3pt; border-bottom: .5pt solid #dde3ea; font-variant-numeric: tabular-nums; white-space: nowrap; }
th:first-child, td:first-child, th.l, td.l { text-align: left; } td.l { white-space: normal; }
tr.me td { background: #fff8e1; font-weight: 600; } .neg { color: #b3261e; } .pos { color: #1b6e2d; }
.small { font-size: 8.8pt; color: #444; }
"""


def rs(v):
    v = float(v); neg = v < 0; v = abs(round(v)); s = str(int(v))
    if len(s) > 3:
        h, t = s[:-3], s[-3:]
        parts = []
        while len(h) > 2:
            parts.insert(0, h[-2:]); h = h[:-2]
        if h:
            parts.insert(0, h)
        s = ",".join(parts) + "," + t
    return ("-" if neg else "") + "Rs " + s


def cr(v):
    v = float(v)
    return ("Rs {:,.2f} crore".format(v / 1e7)) if abs(v) >= 1e7 else ("Rs %.2f lakh" % (v / 1e5) if abs(v) >= 1e5 else rs(v))


def pct(v):
    return ("+" if v > 0 else "") + "%.1f %%" % v


def cls(v):
    return "neg" if v < 0 else "pos"


def main():
    F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    A1 = json.load(open(os.path.join(ROOT, "a01_leaders", "result.json"), encoding="utf-8"))
    P, B = F["pools"], F["books"]
    four, three, tri = P["today's four"], P["today's three (no Breakout)"], P["c20_9s + Pullback + Opening range"]
    s4, c9y4, pair, step, c9acc = (P["c20_9s in the Leader's place (four)"], P["c20_9y in the Leader's place (four)"],
                                   P["c20_9s + Pullback (best pair)"], P["step-by-step 12 books"], P["c20_9y alone under the account's rules"])
    pb = A1["per_book"]
    H = []; a = H.append
    a("<html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>")
    a("<h1>Which books led, which conductors beat them, and what would improve the Conductor</h1>")
    a("<div class='sub'>Doc 132, 13 Dec 2026. Ten agents, 36 taped days (21 Oct to 11 Dec 2026), 120 books, 44,177 trades. "
      "Every figure starts from <b>Rs 1,00,000</b>, puts all the money into every trade in whole lots of 65, and carries what is left "
      "to the next trade and the next day. No charges and no limit on lots unless a column says so.</div>")

    a("<div class='cards'>"
      f"<div class='card'><div class='k'>Today's account (four books)</div><div class='v'>{cr(four['all']['end_rs'])}</div>"
      f"<div class='n'>{four['all']['trades']} trades, <b>{four['all']['lost']} lost</b>. Live 10 days: {rs(four['live']['end_rs'])}, "
      f"{four['live']['trades']} trades, {four['live']['lost']} lost</div></div>"
      f"<div class='card'><div class='k'>Best single book</div><div class='v'>{cr(pb['pgb_c20_9y']['all36']['end_rs'])}</div>"
      f"<div class='n'>pgb_c20_9y: {pb['pgb_c20_9y']['all36']['trades']} trades, <b>{pb['pgb_c20_9y']['all36']['lost']} lost</b></div></div>"
      f"<div class='card'><div class='k'>c20_9y alone (its own trades)</div><div class='v'>{cr(B['c20_9y']['all'][0])}</div>"
      f"<div class='n'>{B['c20_9y']['all'][1]} trades, <b>{B['c20_9y']['all'][2]} lost</b>. Live: {rs(B['c20_9y']['live'][0])}, "
      f"{B['c20_9y']['live'][1]} trades, {B['c20_9y']['live'][2]} lost</div></div>"
      f"<div class='card'><div class='k'>Best candidate change</div><div class='v'>{cr(s4['all']['end_rs'])}</div>"
      f"<div class='n'>c20_9s in the Leader's place: {s4['all']['trades']} trades, <b>{s4['all']['lost']} lost</b>. Live: "
      f"{rs(s4['live']['end_rs'])}, {s4['live']['trades']} trades, {s4['live']['lost']} lost</div></div></div>")

    a("<h2>The answer in short</h2><ul>"
      "<li><b>No book leads often.</b> 34 different books led at least one of the 36 days; the most days any book led is 2&frac12;. "
      "On the 10 live days, 10 different books led. Following the day's leader loses money (shown below).</li>"
      "<li><b>Overall, the top 13 books are all the Leader (c20_9y) with different exits.</b> They are one entry pattern, and most of "
      "their total comes from two days, 27 Oct and 17 Nov.</li>"
      f"<li><b>The account already beats every single book.</b> Today's four make {cr(four['all']['end_rs'])} against "
      f"{cr(pb['pgb_c20_9y']['all36']['end_rs'])} for the best book. 28 of 4,495 three-book conductors and many larger pools make more "
      "on all 36 days, but almost all of them lose that lead on the live days or on days they were not picked on.</li>"
      "<li><b>Picking the most profitable combination does not carry forward.</b> Every chooser that picked books from the days already "
      "seen did worse on the next days than simply keeping today's four. A 12-book pool built step by step reaches "
      f"{cr(step['all']['end_rs'])} on all 36 days, but the same search run on the first 18 days lost most of the money on the last 18.</li>"
      f"<li><b>One change holds up on every check we have:</b> put <b>c20_9s</b> in the Leader's place, keeping the other three books. "
      f"It makes more on all 36 days, more on the live days ({rs(s4['live']['end_rs'])} against {rs(four['live']['end_rs'])}), more "
      f"with charges and a fill limit, and loses fewer trades. It is a small, in-sample lead, not proof (section 4).</li></ul>")

    a("<div class='warn'><b>Read every crore figure with these limits.</b><ul style='margin:4pt 0 0 0'>"
      "<li>26 of the 36 days are replays of the 28 Nov code. The books and the account's rules were chosen after those replays were "
      "seen, so they are in-sample. Only the 10 live days (30 Nov to 11 Dec) are clean, and 10 days is a short test.</li>"
      "<li>Two days, 27 Oct and 17 Nov, carry most of every total. Without them today's four end at "
      f"{rs(four['no2big']['end_rs'])} instead of {cr(four['all']['end_rs'])}.</li>"
      "<li>Late in the walk a single trade buys up to 2 lakh lots (Rs 63 crore of premium). No market fills that. With 0.5 % charges "
      f"each side and at most Rs 25 lakh in one trade, today's four end at {cr(four['real']['end_rs'])}.</li>"
      "<li>noise_brk (the Breakout book) before 2 Dec is a stand-in, and 3 Dec is a broken day (the index was distrusted).</li></ul></div>")

    # ---- section 1
    a("<h2 class='pb'>1. Which books led</h2>")
    a("<p><b>Overall, all 36 days.</b> Each book trades alone from Rs 1,00,000. 40 of the 120 books end below Rs 1,00,000; on the "
      "10 live days alone, 66 do. The top of the table, then the account's own books:</p>")
    a("<table><thead><tr><th>#</th><th class='l'>Book</th><th>Lost</th><th>Won</th><th>Trades</th><th>All 36 days</th>"
      "<th>Worst day</th><th>Deepest fall</th><th>10 live days</th></tr></thead><tbody>")
    order = A1["overall_order"]
    show = order[:15] + [b for b in ("apex_edge", "spot_orb45", "noise_brk") if b not in order[:15]]
    best_live = sorted(pb, key=lambda b: -pb[b]["live10"]["end_rs"])[:4]
    for b in show:
        r, l = pb[b]["all36"], pb[b]["live10"]
        me = " class='me'" if b in ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk", "c20_9y") else ""
        a(f"<tr{me}><td>{order.index(b) + 1}</td><td class='l'>{b}</td><td>{r['lost']}</td><td>{r['won']}</td><td>{r['trades']}</td>"
          f"<td>{rs(r['end_rs'])}</td><td class='neg'>{pct(r['worst_day_pct'])}</td><td class='neg'>{pct(r['max_drawdown_pct'])}</td>"
          f"<td>{rs(l['end_rs'])}</td></tr>")
    a("</tbody></table>")
    a("<p class='small'>Highlighted: the account's four books and c20_9y. Of the top 15, all but t28_ts are the Leader's entries with a "
      "different exit (86 to 100 % of their trades enter at the same minute, side and strike as c20_9y).</p>")
    a("<p><b>On the 10 live days the order is different.</b> The best books live were " + ", ".join(
        f"{b} {rs(pb[b]['live10']['end_rs'])} (#{order.index(b) + 1} over 36 days)" for b in best_live)
      + ". The replay ranking and the live ranking are unrelated (rank correlation 0.07). The first 18 days against the last 18: weak "
      "link (0.35); the second half's top three were apex_edge, fade_switch_r002 and spot_orb45.</p>")
    a("<p><b>Day by day.</b> Every book starts each day from Rs 1,00,000; the leader is the book with the best return that day. The "
      "last two columns are what the account and c20_9y made that day in the carried walk.</p>")
    a("<table><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th class='l'>Leader</th><th>Leader</th><th class='l'>Second</th>"
      "<th>Books up / down</th><th>Account (four)</th><th>c20_9y</th></tr></thead><tbody>")
    for r in A1["per_day"]:
        d = r["day"]; f4 = four["per_day"].get(d, 0.0); c9 = B["c20_9y"]["per_day"].get(d, 0.0)
        lead = r["leader"] + (" (tied)" if r.get("leader_tied_with") else "")
        a(f"<tr><td class='l'>{d}</td><td class='l'>{r['src']}</td><td class='l'>{lead}</td><td class='pos'>{pct(r['leader_ret_pct'])}</td>"
          f"<td class='l'>{r['second']}</td><td>{r['books_up']} / {r['books_down']}</td><td class='{cls(f4)}'>{pct(f4)}</td>"
          f"<td class='{cls(c9)}'>{pct(c9)}</td></tr>")
    a("</tbody></table>")
    a("<p>Days led: " + ", ".join(f"{b} {v:g}" for b, v in list(A1["lead_count"].items())[:8])
      + ". A shared lead counts half. <b>Following the leaders does not pay:</b> trading whichever book is top so far that day ends "
      "at Rs 14,990 (top one) or Rs 26,732 (top three) over the 36 days; adding the top three so far to the account cuts it to Rs 57 "
      "to 89 lakh. The card's \"three best other books\" should stay a display, not a signal.</p>")

    # ---- section 2
    a("<h2 class='pb'>2. Which conductors beat the leader</h2>")
    a("<p>A conductor is a list of books in priority order run under the account's live rules: one trade at a time, the first book "
      "in the list that signals gets the money, the same-side rule and the level rejection apply. The agents tried every pair "
      "(7,140), every triple (4,495 among the strongest books), the best four-book lists, and a step-by-step search over all 120 books.</p>")
    a("<table><thead><tr><th class='l'>Conductor</th><th>Lost</th><th>Trades</th><th>All 36 days</th><th>Deepest fall</th>"
      "<th>Live 10 days (lost / trades)</th><th>With charges + Rs 25 lakh limit</th><th>Live, with charges</th><th>Without 27 Oct, 17 Nov</th></tr></thead><tbody>")
    rows = [("Today's four: ts_c20_9y, spot_orb45, apex_edge, noise_brk", four, "me"),
            ("c20_9s, spot_orb45, apex_edge, noise_brk", s4, ""),
            ("c20_9s, apex_edge, spot_orb45 (best three)", tri, ""),
            ("Today's three without noise_brk", three, ""),
            ("c20_9y, spot_orb45, apex_edge, noise_brk", c9y4, ""),
            ("c20_9s, apex_edge (best pair)", pair, ""),
            ("Step-by-step 12 books (hindsight)", step, ""),
            ("c20_9y alone, under the account's rules", c9acc, "me")]
    for lab, p, c in rows:
        x, l = p["all"], p["live"]
        a(f"<tr class='{c}'><td class='l'>{lab}</td><td>{x['lost']}</td><td>{x['trades']}</td><td>{rs(x['end_rs'])}</td>"
          f"<td class='neg'>{pct(x['max_drawdown_pct'])}</td><td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td>"
          f"<td>{rs(p['real']['end_rs'])}</td><td>{rs(p['real_live']['end_rs'])}</td><td>{rs(p['no2big']['end_rs'])}</td></tr>")
    a("</tbody></table>")
    a(f"<p class='small'>For comparison, c20_9y trading all its own signals (not under the account's rules) makes {rs(B['c20_9y']['all'][0])} "
      f"({B['c20_9y']['all'][1]} trades, {B['c20_9y']['all'][2]} lost) and {rs(B['c20_9y']['live'][0])} live. Under the account's "
      "rules it loses trades to the account's refusal rules.</p>")
    a("<ul><li><b>Pairs:</b> none of the 7,140 beats today's four. The best, c20_9s + apex_edge, makes about 57 % of it.</li>"
      "<li><b>Triples:</b> 28 of 4,495 beat the four over 36 days; on the live days 88 do. Only c20_9s + apex_edge + spot_orb45 beats it "
      "on both, and live by only Rs 4,651, with 16 fewer trades.</li>"
      "<li><b>Four books:</b> the top four-book lists reach about Rs 100 crore, but none of the best 30 beats the account on the live "
      "days, and their worst day is a 55 % fall. Adding a fourth book to a strong three lost money in 77 % of cases, because the extra "
      "book holds the money when a better trade arrives (21 Oct: apex_edge was holding when a +80.9 % c20_9s trade fired).</li>"
      f"<li><b>Step by step:</b> starting from the four, the search added p02_clock, fade3x and others and dropped noise_brk, ending with "
      f"12 books, {step['all']['trades']:,} trades ({step['all']['lost']} lost) and {cr(step['all']['end_rs'])}. The order of the same "
      "12 books alone changes the result 17 times over. With charges and the fill limit it ends at "
      f"{cr(step['real']['end_rs'])}, about the same as the four.</li></ul>")

    # ---- section 3
    a("<h2>3. Does choosing the most profitable books work on days not yet seen?</h2>")
    a("<table><thead><tr><th class='l'>How the books were chosen</th><th class='l'>Traded on</th><th>End</th><th class='l'>Trades (lost)</th></tr></thead><tbody>"
      "<tr><td class='l'>Each day, the best single book so far</td><td class='l'>days 11 to 36</td><td>Rs 2,68,366</td><td class='l'>150 (81)</td></tr>"
      "<tr><td class='l'>Each week, the best pair so far</td><td class='l'>days 11 to 36</td><td>Rs 1,94,997</td><td class='l'>193 (110)</td></tr>"
      "<tr><td class='l'>Each week, greedy up to 4 books</td><td class='l'>days 11 to 36</td><td>Rs 2,72,195</td><td class='l'>268 (149)</td></tr>"
      "<tr class='me'><td class='l'>Today's four, never changed</td><td class='l'>days 11 to 36</td><td>Rs 90,44,384</td><td class='l'>181 (81)</td></tr>"
      "<tr><td class='l'>Step-by-step search on days 1 to 18</td><td class='l'>days 19 to 36</td><td>Rs 35,283</td><td class='l'>898 (489)</td></tr>"
      "<tr><td class='l'>Greedy on days 1 to 18 (Rs 12.37 crore there)</td><td class='l'>days 19 to 36</td><td>Rs 22,978</td><td class='l'>177 (99)</td></tr>"
      "<tr class='me'><td class='l'>Today's four</td><td class='l'>days 19 to 36</td><td>Rs 1,28,13,991</td><td class='l'>130 (53)</td></tr>"
      "</tbody></table>")
    a("<p>Every way of picking the most profitable books from past days did worse on the following days than keeping today's four. "
      "Fairness note: today's four were themselves chosen after the replays were seen, so this flatters the four. Even so, the choosers "
      "lost on their own unseen days.</p>")

    # ---- section 4
    a("<h2 class='pb'>4. How the Conductor could be improved</h2>")
    a("<div class='ok'><b>The one change worth testing: c20_9s in the Leader's place.</b> c20_9s is the Leader's entry (86 to 88 % the "
      "same trades) with a different exit. It was in the top three on 7 days, more than any book. Measured against today's four:<ul style='margin:4pt 0 0 0'>"
      f"<li>Lost trades: {s4['all']['lost']} of {s4['all']['trades']} against {four['all']['lost']} of {four['all']['trades']}; "
      f"live {s4['live']['lost']} of {s4['live']['trades']} against {four['live']['lost']} of {four['live']['trades']}.</li>"
      f"<li>All 36 days: {cr(s4['all']['end_rs'])} against {cr(four['all']['end_rs'])}. Live: {rs(s4['live']['end_rs'])} against {rs(four['live']['end_rs'])}.</li>"
      f"<li>With charges and the Rs 25 lakh limit: {cr(s4['real']['end_rs'])} against {cr(four['real']['end_rs'])}; live "
      f"{rs(s4['real_live']['end_rs'])} against {rs(four['real_live']['end_rs'])}.</li>"
      f"<li>Weak spots: 7 fewer trades; on the second 18 days it makes {cr(s4['half2']['end_rs'])} against {cr(four['half2']['end_rs'])}; "
      "c20_9s was added on 3 Nov, after the first days were seen; a pick on the first 18 days alone would have kept ts_c20_9y.</li></ul></div>")
    a("<p><b>What the evidence says not to do:</b></p><ul>"
      f"<li><b>Do not drop noise_brk.</b> Without it the account makes more over 36 days ({cr(three['all']['end_rs'])}), but it makes less on "
      f"the live days ({rs(three['live']['end_rs'])} against {rs(four['live']['end_rs'])}) and has fewer trades, and noise_brk's early days are a stand-in.</li>"
      "<li><b>Do not add many books.</b> The big pools fail on days they were not picked on, and their extra trades lose more often than they win.</li>"
      "<li><b>Do not follow the day's leader.</b> It changes almost every day.</li>"
      "<li><b>Do not swap ts_c20_9y for plain c20_9y.</b> As a book c20_9y did better live, but inside the account it makes "
      f"{cr(c9y4['all']['end_rs'])} and {rs(c9y4['live']['end_rs'])} live, both below today's four.</li></ul>")
    a("<p><b>Suggested next step (needs your decision):</b> run \"c20_9s, spot_orb45, apex_edge, noise_brk\" as a shadow account beside the "
      "real account from Monday, and switch only if it passes your 7-test standard (strike rate first) on new live days. Nothing in the "
      "live system has been changed.</p>")

    # ---- section 5
    a("<h2>5. Two counting faults found and fixed during the study</h2><ul>"
      "<li><b>Books outside the live four never traded</b> in the agents' first pool runs: the shared code did not give them the "
      "Leader's place or the extra-book place the engine uses for shadow accounts. Found by the robustness agent, fixed, and every "
      "pool was rerun. The same fault is in docs/128's live-rules check (research/books12dec/analyse.py), so <b>docs/128's live-rules "
      "figures for its top pools are wrong</b>; its plain-walk tables are not affected.</li>"
      "<li><b>Two fields the live rules read were missing</b> from the 12 Dec trade table (the index price at entry and the signal "
      "time), so the level rejection and the falling-knife refusal never fired. Found by the audit agent; the table was rebuilt from "
      "the raw files (all 44,177 trades match) and every pool was rerun. Today's four moved from Rs 31.87 crore to Rs 33.91 crore.</li>"
      "<li>The audit agent rebuilt the money walk independently and matched it to the rupee. On 3 to 11 Dec the offline account "
      "matches the real paper account trade for trade; with the pool that was live each day, all 48 live trades match and the 10 "
      "days chain to Rs 1,18,730 (25 of 48 lost). That, not the figures above, is what the account really made live.</li></ul>")
    a("<p class='small'>Agents and files: research/conductors13dec/a01_leaders to a10_audit (findings.md and result.json each); figures "
      "in report/figures.json from report/compute.py; this PDF from report/report_pdf.py.</p>")
    a("</body></html>")
    hp = os.path.join(HERE, "report.html")
    open(hp, "w", encoding="utf-8").write("".join(H))
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                        "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=180)
    print(r.stderr.strip()[-200:])
    print("written", PDF, os.path.getsize(PDF), "bytes")


if __name__ == "__main__":
    main()
