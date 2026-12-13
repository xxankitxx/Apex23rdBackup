"""12 Dec: docs/129, why today's account loses trades and what cuts the loss without touching a winner.
Tables are computed here from out/joined.pkl, out/bench.pkl; figures quoted in the text come from more.py and flip.py."""
import collections, os, pickle, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); ROOT = r"D:\ApexOptions"
sys.path.insert(0, os.path.join(ROOT, "research", "books12dec"))
import report_pdf as R12
T = pickle.load(open(os.path.join(OUT, "joined.pkl"), "rb")); B = pickle.load(open(os.path.join(OUT, "bench.pkl"), "rb"))
PDF = os.path.join(ROOT, "docs", "129_WHY_THE_ACCOUNT_LOSES_TRADES_AND_WHAT_CUTS_THE_LOSS_12DEC.pdf")
NAME = {"ts_c20_9y": "Leader (ts_c20_9y)", "apex_edge": "Pullback (apex_edge)", "spot_orb45": "Opening range (spot_orb45)", "noise_brk": "Breakout (noise_brk)"}
L = [t for t in T if t["lost"]]; W = [t for t in T if not t["lost"]]; tot = sum(t["ret"] for t in L)
H = []; a = H.append
f1 = lambda v: f"{v:+.1f}"
def table(head, rows, left=1):
    a("<table><thead><tr>" + "".join(f"<th{' class=l' if i < left else ''}>{h}</th>" for i, h in enumerate(head)) + "</tr></thead><tbody>")
    for r in rows:
        a("<tr>" + "".join(f"<td{' class=l' if i < left else ''}>{c}</td>" for i, c in enumerate(r)) + "</tr>")
    a("</tbody></table>")
a(f"<h1>Why the account loses trades, and what cuts the loss without touching a winner</h1>")
a("<p class=sub>Report 129, 12 December 2026. Today's four-book account (Leader, Opening range, Pullback, Breakout) under today's rules, on the 36 counted days: 26 replayed tapes and 10 live days. Paper trading, all-in, no charges.</p>")
a("<h2>1. The answer in short</h2><ul>")
a(f"<li><b>The count.</b> {len(T)} trades, <b>{len(L)} lost</b>, {len(W)} won. Losing trades took {f1(tot)} points of premium; winning trades made {f1(sum(t['ret'] for t in W))}. The average loss is {st.mean(t['ret'] for t in L):.1f} %, the average win +{st.mean(t['ret'] for t in W):.1f} %.</li>")
a("<li><b>The reason.</b> A losing trade is one where Nifty turned against the entry. Between 61 % and 88 % of each book's lost premium is the index move itself. On 56 of the Leader's 57 matched losing entries, every one of its eight other exits lost too: the loss was set at the entry, not by the exit.</li>")
a("<li><b>Winners and losers look alike while they are open.</b> 61 of 121 winning trades had been 5 % or more under their entry before they won; 35 of 92 losing trades had shown +5 % or more. That is why almost any tighter exit sells winners.</li>")
a("<li><b>What cuts loss and touches no winner.</b> Of 630 exit settings tried on each trade's second-by-second price, one family holds up: on the Breakout book, selling when the option is 7 % under its entry inside the first 3 minutes. It touched none of that book's winners and made 12 of its losers smaller. <b>Corrected later:</b> played as a real book it buys again after the cut, and the count of losing trades goes up by 5 for a gain of about 15 points (section 5).</li>")
a("<li><b>A second lead, from the account's decisions.</b> When the account held a Pullback trade that was under its entry and the Leader signalled the other side, switching would have helped all 4 times. Four cases in 36 days is a lead, not proof.</li>")
a("<li><b>What I could not find.</b> Nothing lowers the number of losing trades without also removing winning trades. This is the sixth search with that result; this one adds the 10 live days and the price path of every trade.</li></ul>")
a("<h2>2. What was measured</h2><ul><li>The account's trades were rebuilt with the engine's own account twin under today's rules on every day. The twin reproduces the real account exactly on 3 to 11 December (43 trades, 23 lost).</li>"
  "<li>Each trade's bid was read second by second from the recorded sessions, from entry to the close. At the sale second it agrees with the recorded sale price within about 1 % of the entry on 9 trades in 10.</li>"
  "<li>The Breakout book did not exist before 2 December. Its 39 trades on replayed days come from a faster stand-in, not the full engine.</li>"
  "<li>Replayed days do not reproduce live fills. All 36 days are days the books were shaped on.</li></ul>")
a("<h2>3. Where the loss sits</h2><h3>By book</h3>")
rows = []
for b in NAME:
    v = [t for t in T if t["src"] == b]; l = [t for t in v if t["lost"]]; w = [t for t in v if not t["lost"]]
    lv = [t for t in v if t["kind"] == "live"]
    rows.append((NAME[b], len(v), len(l), len(w), f1(sum(t["ret"] for t in l)), f"{st.mean(t['ret'] for t in l):.1f} %", f1(sum(t["ret"] for t in w)), f1(sum(t["ret"] for t in v)), f"{sum(t['lost'] for t in lv)} of {len(lv)}"))
table(["Book", "Trades", "Lost", "Won", "Losers, points", "Average loss", "Winners, points", "Net", "Lost on live days"], rows)
a("<p>The Leader lost 22 of its 38 trades on the 10 live days, against 41 of 91 on replayed days. The Breakout book's replayed-day trades barely broke even.</p><h3>By the way the losing trade ended</h3>")
def grp(t):
    r = t["reason"]
    if r.startswith("SL") or r.startswith("STOP"): return "Stop hit (10 to 20 % under the entry)"
    if "FWD_TRAIL" in r: return "Index trail: Nifty gave back its move"
    if "STALL" in r: return "Stall: the trade went nowhere"
    if "BE_LOCK" in r or "LOCK" in r: return "Sold at the entry price after a gain"
    return "Clock ran out"
g = collections.defaultdict(list)
for t in L: g[grp(t)].append(t)
table(["How it ended", "Losing trades", "Points lost", "Share of all loss", "Average"],
      [(k, len(v), f1(sum(t["ret"] for t in v)), f"{100*sum(t['ret'] for t in v)/tot:.0f} %", f"{st.mean(t['ret'] for t in v):.1f} %") for k, v in sorted(g.items(), key=lambda kv: sum(t["ret"] for t in kv[1]))])
a("<h3>By size</h3>")
rows = []
for lo, hi, nm in ((-2, 0, "Under 2 %"), (-5, -2, "2 to 5 %"), (-10, -5, "5 to 10 %"), (-15, -10, "10 to 15 %"), (-100, -15, "Over 15 %")):
    v = [t for t in L if lo < t["ret"] <= hi]
    rows.append((nm, len(v), f1(sum(t["ret"] for t in v)), f"{100*sum(t['ret'] for t in v)/tot:.0f} %"))
table(["Size of the loss", "Trades", "Points", "Share of all loss"], rows)
a("<p>57 trades that lost more than 10 % carry 73 % of the loss. The 29 trades that lost under 5 % carry 7 %.</p>")
a("<h2>4. What a losing trade looks like while it is open</h2>")
P = [t for t in T if t["peak"] is not None]; LP = [t for t in P if t["lost"]]; WP = [t for t in P if not t["lost"]]
table(["Level", f"Losers that had shown this gain (of {len(LP)})", f"Winners that had been this far under (of {len(WP)})"],
      [(f"{th} %", sum(t["peak"] >= th for t in LP), sum(t["worst"] <= -th for t in WP)) for th in (2, 3, 5, 8, 10, 15, 20)])
a(f"<p>The middle losing trade peaked at +{st.median(t['peak'] for t in LP):.1f} %, fell to {st.median(t['worst'] for t in LP):.1f} % and was held {st.median(t['hold'] for t in LP):.0f} minutes. The middle winner peaked at +{st.median(t['peak'] for t in WP):.0f} %, had been {st.median(t['worst'] for t in WP):.1f} % under, and was held {st.median(t['hold'] for t in WP):.0f} minutes. (213 trades carry these marks; the stand-in Breakout trades do not.)</p>")
a("<h3>After the losing sale</h3>")
table(["Book", "Losing trades", "Back above the entry price within 30 min", "Reached +10 %", "Fell 5 points further", "30 min later, against the sale"],
      [("Leader", 63, 40, 21, 50, "-2.8"), ("Pullback", 18, 8, 4, 14, "-4.6"), ("Opening range", 9, 2, 2, 5, "+6.8"), ("Breakout", 25, 15, 6, 19, "-2.0"), ("All four", 115, 65, 33, 88, "-2.1")])
a("<p>After a losing sale the option went both ways: 65 of 115 traded back above the entry price at some point in the next half hour, and 88 fell at least 5 points further at some point. Thirty minutes on, it stood 2.1 points below the sale on average. Selling was right slightly more often than not; holding on would not have rescued the losers as a group.</p>")
a("<h3>Is it the entry or the exit?</h3><p>The Leader's entries are also traded by eight sister books with other exits. On the 119 Leader trades that can be matched:</p>")
table(["Leader trade", "Count"], [("Lost, and lost under every other exit too", 56), ("Lost, but won under three or more other exits", 1), ("Won, and won under every other exit", 56), ("Won, but lost under at least one other exit", 6)])
a("<p>No other exit loses on meaningfully fewer of these entries (55 to 62 losing trades each, against the Leader's 57), and none makes more in total.</p>")
a("<h3>Where the lost premium went</h3>")
table(["Book", "Index move", "Time decay", "Volatility, spread and fill"], [("Leader", "61 %", "12 %", "27 %"), ("Pullback", "88 %", "4 %", "8 %"), ("Opening range", "67 %", "5 %", "28 %")])
a("<p>Costs are not the cause: priced at the mid instead of the fill, only 1 losing trade becomes a winner, and the total moves by 6 points in 1,200.</p>")
a("<h3>Things that do not mark a losing trade</h3><ul><li>Hour of entry, call or put, expiry day or not, the trade's number in the day, a win or a loss before it, minutes since the last sale: losing share between 37 % and 58 % in every group, with no group that loses money overall.</li>"
  "<li>How many books agree at entry (the who-agrees record, 278 trades): 43 % won when most books disagreed, 58 % when most agreed. A lean, not a marker.</li>"
  "<li>Entry facts were searched on 16 November, 28 November and 1 December (about 480 facts a trade, Greeks, volatilities, heavyweights, day context). None held on separate data. I did not repeat those searches.</li></ul>")
a("<h2 class=pb>5. Exit rules tried on every trade's price path</h2><p>Each rule may only add an earlier sale, filled at the bid one second after it fires. 630 settings: a tighter stop; a floor once a gain was seen; a cut when the trade never rose; a cut on index points against; a give-back trail; an early cut in the first minutes. Each was run on one book at a time and on all four.</p>")
a("<h3>The tightest stop that touches no winner, book by book</h3>")
rows = []
for b in NAME:
    for r in sorted([r for r in B if r["book"] == b and r["kind"] == "stop"], key=lambda r: r["a"]):
        if r["a"] in (5, 8, 10, 12, 14):
            rows.append((NAME[b], f"-{r['a']} %", r["w_touched"], r["w_to_loss"], f1(r["w_cost"]), r["l_better"], f1(r["l_gain"]), f1(r["net"])))
table(["Book", "Stop at", "Winners touched", "Winners made losers", "Cost to winners", "Losers made smaller", "Loss saved", "Net"], rows)
a("<p>For the Leader, the Pullback and the Opening range, every stop tight enough to save anything sells winners. Only the Breakout book has room: no winner of its was ever 10 % under its entry.</p>")
a("<h3>Settings that touch no winning trade at all</h3>")
z = sorted([r for r in B if r["w_touched"] == 0 and r["l_touched"] > 0], key=lambda r: -r["net"])[:10]
KN = {"under": lambda r: f"sell if {r['b']} % under the entry in the first {r['a']} min", "stop": lambda r: f"stop at -{r['a']} %", "idx": lambda r: f"sell if Nifty is {r['a']} points against the entry",
      "never": lambda r: f"sell at {r['a']} min if never above +{r['b']} % and under the entry", "lock": lambda r: f"after +{r['a']} %, sell at {r['b']:+} %", "giveback": lambda r: f"after +{r['a']} %, sell when {int(100*r['b'])} % is given back"}
table(["Book", "Rule", "Losers smaller", "Losers larger", "Points saved", "First half", "Second half", "Replayed", "Live"],
      [(NAME.get(r["book"], "All four"), KN[r["kind"]](r), r["l_better"], r["l_worse"], f1(r["net"]), f1(r["h1"]["net"]), f1(r["h2"]["net"]), f1(r["rep"]["net"]), f1(r["liv"]["net"])) for r in z], left=2)
a(f"<p>57 of the 630 settings touch no winner. The best saves 42.7 points of the {abs(tot):,.0f} lost: about 4 %. Almost all of them are on the Breakout book.</p>")
a("<h3>The Breakout early cut on all of that book's trades</h3>")
table(["Breakout trades", "Trades", "Lost", "Winners touched", "Losers made smaller", "Book's total before", "After"],
      [("All its trades", 66, 34, 0, 12, "+35.1", "+90.1"), ("Not taken by the account", 15, 9, 0, 3, "-2.8", "+9.5"), ("Live days", 14, 3, 0, 2, "+43.6", "+60.8"), ("Replayed days (stand-in)", 52, 31, 0, 10, "-8.4", "+29.4")])
a("<div class=note>Rule: sell a Breakout trade if its bid is 7 % or more under the entry inside the first 3 minutes. Limits: it was picked from 630 settings on these same days; 52 of the 66 trades are stand-in trades; only 2 live losers were changed. The losing trades stay losing trades; they are sold nearer -7 % than at the book's own stop or trail.</div>")
a("<div class=warn><h3>Correction after building the book (12 December, later)</h3><p>The table above measures each trade on its own. When the real early-cut book was played second by second on all 36 sessions, the cut fired 13 times, never on a trade the plain book won, and 12 of the 13 losses were smaller. But the freed book bought again, and the 5 extra trades all lost: 67 trades and 36 lost became 72 trades and 41 lost, and the total went from +0.2 to +15.3, not from +35 to +90. The early cut therefore raises the number of losing trades in the real book. It runs as a shadow book (ec_noise_brk), to be judged on live fills.</p></div>")
a("<h3>What the best-looking rules do to winners</h3><p>For comparison, the settings with the largest net gain regardless of winners: a Breakout cut at -3 % in the first minute saves 96.7 points on losers and turns 5 winners into losers (cost 50.0). A floor at +3 % once +5 % was seen turns 12 Breakout losers into small winners and takes 81.8 points from 16 winners, and it is +82 in the first half and -56 in the second. These are the rules that fail on separate data every time.</p>")
a("<h2>6. The account's own decisions</h2><h3>The same-side rule (live since 2 December)</h3>")
table(["Account", "Trades", "Lost", "Day sum", "Worst day", "₹1 becomes"], [("Rule on (today)", 257, 115, "+2,162.2", "-36.2 %", "×3,681"), ("Rule off", 298, 137, "+2,202.3", "-71.2 %", "×2,739")])
a("<p>The rule refused 43 Leader entries: 21 would have lost and 22 would have won (+79.0 points between them). It removes 22 losing trades and halves the worst day, and it also turns away winners of about the same number. On the 10 live days the two accounts are level (+138.9 against +135.9; 31 lost against 35).</p>")
a("<h3>The other refusals</h3><ul><li>Falling-knife refusal on the Pullback book: 18 refused, 10 would have lost, 8 won, -36.8 points. It earns its place narrowly.</li><li>Price level just rejected: 2 refused, 1 and 1.</li></ul>")
a("<h3>Signals that arrived while a trade was held</h3><p>The account holds one position. 84 signals from its own books arrived while it was busy; the source books show what each would have made. While the held trade was a winner, the missed trades made +387 points between them. While it was a loser, they made +68.</p>")
a("<h3>Switching to an opposite signal</h3><p>The test: a trade is held, an account book signals the other side, the held option is sold at the bid and the new trade taken. The account walker used here reproduces the twin exactly (257 trades, 115 lost) before the rule is added.</p>")
table(["Rule", "Switches", "Held trade would have won", "Held would have lost", "New trades won / lost", "Trades", "Lost", "Day sum", "Halves", "Replayed", "Live"],
      [("No switching (today)", "", "", "", "", 257, 115, "+2,162.2", "+1,362.8 / +799.4", "+2,023.4", "+138.9"),
       ("Switch whenever the other side signals", 11, 5, 6, "5 / 6", 268, 121, "+2,217.7", "+1,400.2 / +817.5", "+2,069.1", "+148.5"),
       ("Switch only if the held trade is under its entry", 5, 0, 5, "4 / 1", 261, 115, "+2,263.4", "+1,427.6 / +835.8", "+2,105.4", "+157.9"),
       ("Same, and only on the Leader's signal", 4, 0, 4, "4 / 0", 261, 115, "+2,273.0", "+1,437.2 / +835.8", "+2,115.0", "+157.9"),
       ("Switch only if the held trade is over its entry", 6, 5, 1, "1 / 5", 264, 121, "+2,116.5", "+1,335.4 / +781.1", "+1,987.0", "+129.5")])
a("<p>The four Leader switches: 21 Oct (Pullback sold at -3.0 instead of -10.0, Leader trade +80.9), 22 Oct (-1.1 instead of -9.9, +3.6), 26 Nov (-2.5 instead of -9.7, +4.5), 10 Dec live (-1.2 instead of -10.1, +11.0). No held trade that would have won was sold. One trade carries most of the gain. Three of the four were already in the 3 December look at this idea; 10 December is the one new case and it went the same way.</p>")
a("<h2>7. What I would do, and what was not achieved</h2><ol>"
  "<li><b>Breakout early cut.</b> Built as the shadow book ec_noise_brk. Played as a real book it added 5 losing trades for about +15 points, so it is not a recommendation for the account; watch it on live fills.</li>"
  "<li><b>Switch to the Leader's opposite signal when the held trade is under its entry.</b> Run it as a shadow account. It adds trades and sold no winner in four cases; four cases cannot carry a live change.</li>"
  "<li><b>Leave the stops of the Leader, the Pullback and the Opening range alone.</b> Every tighter setting sells winners.</li>"
  "<li><b>Keep the same-side rule</b> if the worst day matters more than the total; it is the only thing here that lowers the count of losing trades (137 to 115), and it pays for that in winners.</li></ol>"
  "<div class=warn><h3>Not achieved</h3><p>You asked for fewer losing trades with the winners untouched. Nothing in this study, or the five before it, lowers the number of losing trades without removing winners. What exists is a small cut in the size of some losses (about 4 % of the lost premium) and a small additive lead. Both are chosen on the same 36 days they are measured on.</p></div>")
html = f"<!doctype html><html><head><meta charset='utf-8'><style>{R12.CSS}</style></head><body>{''.join(H)}</body></html>"
hp = os.path.join(OUT, "report.html"); open(hp, "w", encoding="utf-8").write(html)
r = subprocess.run([R12.CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=180)
print("written", PDF, os.path.getsize(PDF))
