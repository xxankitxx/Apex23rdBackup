"""12 Dec: docs/130, every probability the screen states set against what happened, and the chance that replaces them.
Tables are computed here from out/u.pkl and data/learning/win_chance.json; the walk-forward comparison of entry methods
is quoted from model.py's run, the sell test from act.py."""
import json, os, pickle, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); ROOT = r"D:\ApexOptions"
sys.path.insert(0, os.path.join(ROOT, "research", "books12dec"))
import report_pdf as R12
U = pickle.load(open(os.path.join(OUT, "u.pkl"), "rb")); T = json.load(open(os.path.join(ROOT, "data", "learning", "win_chance.json"), encoding="utf-8"))
ACT = pickle.load(open(os.path.join(OUT, "act.pkl"), "rb")); AG = json.load(open(os.path.join(ROOT, "data", "learning", "agree.json"), encoding="utf-8"))
PDF = os.path.join(ROOT, "docs", "130_EVERY_PROBABILITY_ON_THE_SCREEN_CHECKED_AND_THE_ONE_THAT_REPLACES_THEM_12DEC.pdf")
NAME = {"ts_c20_9y": "Leader (ts_c20_9y)", "apex_edge": "Pullback (apex_edge)", "spot_orb45": "Opening range (spot_orb45)", "noise_brk": "Breakout (noise_brk)"}
C = [r for r in U if r["p10"] is not None and r["status"] != "uncalibrated"]
P = T["proof"]; SH = T["shift"]
H = []; a = H.append
def table(head, rows, left=1):
    a("<table><thead><tr>" + "".join(f"<th{' class=l' if i < left else ''}>{h}</th>" for i, h in enumerate(head)) + "</tr></thead><tbody>")
    for r in rows:
        a("<tr>" + "".join(f"<td{' class=l' if i < left else ''}>{c}</td>" for i, c in enumerate(r)) + "</tr>")
    a("</tbody></table>")
def cal(rows, pk, tk, edges):
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        v = [r for r in rows if r[pk] is not None and lo <= r[pk] < hi]
        if len(v) >= 8:
            s = np.mean([r[pk] for r in v]); h = 100 * np.mean([r[tk] for r in v])
            out.append((f"{lo} to {min(hi, 100) - 1}", len(v), f"{s:.0f}", f"{h:.0f}", f"{h - s:+.0f}"))
    v = [r for r in rows if r[pk] is not None]
    s = np.mean([r[pk] for r in v]); h = 100 * np.mean([r[tk] for r in v])
    out.append(("<b>All</b>", len(v), f"<b>{s:.0f}</b>", f"<b>{h:.0f}</b>", f"<b>{h - s:+.0f}</b>"))
    return out
won = sum(r["won"] for r in U)
a("<h1>Every probability on the screen, checked against what happened, and the one that replaces them</h1>")
a(f"<p class=sub>Report 130, 12 December 2026. Every entry taken by the account's four books (Leader, Opening range, Pullback, Breakout) on the 36 counted days: 26 replayed tapes and 10 live days. {len(U)} entries, {won} ended in profit, {len(U) - won} did not. Paper trading.</p>")
a("<h2>1. The answer in short</h2><ul>")
a("<li><b>You were right about the numbers at entry.</b> The score and the HIGHER ODDS / LOWER ODDS badge say nothing about winning: trades with the higher badge won 55 in 100, trades with the lower badge 57 in 100. The forecast number is not steady either.</li>")
a(f"<li><b>The reach card's three chances were partly right.</b> For +20 % it said {SH['p20']['said']:.0f} in 100 and {SH['p20']['happened']:.0f} happened. For +10 % it said {SH['p10']['said']:.0f} and {SH['p10']['happened']:.0f} happened. For the stop coming first it said {SH['p_stop']['said']:.0f} and {SH['p_stop']['happened']:.0f} happened. It did not say which trades would win.</li>")
a("<li><b>Nothing known at the entry tells a winner from a loser.</b> Five ways of making an entry chance were tested on days they had not seen. None beat one flat number (the share of all trades that won).</li>")
a(f"<li><b>What does work is a chance that moves while the trade is held.</b> It is counted from the book, the minutes held and the gain on the bid at that moment. On days it had not seen, across {P['readings']:,} readings of {P['trades']} trades, it was clearly closer to the truth than a flat number (error score {P['brier']} against {P['brier_flat']}; lower is better), and what it said is what happened within about 5 in 100.</li>")
a("<li><b>What changed on the screen.</b> The badge now reads ENDS IN PROFIT NOW: N IN 100 and moves with the trade. Under it one line gives the proof for that reading. The three entry chips show the corrected chances and say how many trades they were corrected on.</li>")
a("<li><b>What it is not.</b> It is a measurement, not a rule. Selling whenever it reads low would have lost money (section 6). It does not reduce the number of losing trades.</li></ul>")
a("<h2>2. How the check was done</h2><ul>"
  f"<li>Every entry of the four books on every counted day was used, whether or not the account took it: {len(U)} entries ({sum(r['kind'] == 'replay' for r in U)} on replayed days, {sum(r['kind'] == 'live' for r in U)} on live days). The Leader and its exit twin share entries and count once.</li>"
  "<li>For each entry the option's bid was read from the recorded session second by second, from the entry to the close. So each stated chance could be set against what the price did, not only against the final result.</li>"
  f"<li>{len(C)} of the entries carried a reach card with stated chances. The Breakout book's entries before 2 December come from a faster stand-in and carry no card.</li>"
  "<li><b>Unseen days.</b> Wherever this report says a method was tested on unseen days, each day's trades were scored by a table built only from earlier days. The first 8 days only teach. That leaves 28 days and about 300 trades of test.</li>"
  "<li><b>Error score.</b> The average squared gap between the stated chance and what happened (the Brier score). A flat number scores about 0.25 on an even bet. Lower is better.</li></ul>")
a("<h2>3. Each number the screen states</h2>")
bl = lambda k: [r for r in U if r["tier"] == k]
hi, lo = bl("HIGHER-ODDS"), bl("LOWER-ODDS")
def sc(lo_, hi_):
    v = [r for r in U if r["score"] is not None and lo_ <= r["score"] < hi_]
    return (f"{lo_} to {hi_ - 1}", len(v), f"{100 * np.mean([r['won'] for r in v]):.0f}", f"{np.mean([r['ret'] for r in v]):+.1f} %")
F = [r for r in U if r["pT"] is not None]
def pt(lo_, hi_):
    v = [r for r in F if lo_ <= r["pT"] < hi_]
    return (f"{100 * lo_:.0f} to {100 * hi_:.0f}" if hi_ <= 1 else f"{100 * lo_:.0f} and over", len(v), f"{100 * np.mean([r['pT'] for r in v]):.0f}", f"{100 * np.mean([r['won'] for r in v]):.0f}", f"{100 * np.mean([r['t10'] for r in v]):.0f}")
base = AG["table"].get("base") if isinstance(AG.get("table"), dict) else None
table(["Number on the screen", "What it claims", "Verdict", "Evidence"], [
    ("Conviction score (0 to 100)", "A higher score is a better trade", "<b>Wrong.</b> No link to winning", f"Score under 50: {sc(0, 50)[2]} in 100 won. Score 80 and over: {sc(80, 101)[2]} in 100 won"),
    ("HIGHER ODDS / LOWER ODDS badge", "Two classes of trade", "<b>Wrong as a guide to winning</b>", f"Higher: {len(hi)} trades, {100 * np.mean([r['won'] for r in hi]):.0f} in 100 won. Lower: {len(lo)} trades, {100 * np.mean([r['won'] for r in lo]):.0f} in 100 won"),
    ("Reach card: touches +10 %", "Chance the premium shows +10 %", "<b>Too low</b> by about 8 in 100", f"Said {SH['p10']['said']:.0f}, happened {SH['p10']['happened']:.0f} ({SH['p10']['n']} trades)"),
    ("Reach card: +20 % first", "Chance of +20 % before the stop", "<b>About right</b>", f"Said {SH['p20']['said']:.0f}, happened {SH['p20']['happened']:.0f}"),
    ("Reach card: +30 %", "Chance of +30 %", "<b>Too high</b>, worst where it says most", f"Said {SH['p30']['said']:.0f}, happened {SH['p30']['happened']:.0f}"),
    ("Reach card: stop first", "Chance the stop comes before +20 %", "<b>Too high</b> by about 11 in 100", f"Said {SH['p_stop']['said']:.0f}, happened {SH['p_stop']['happened']:.0f}"),
    ("Forecast chance (pT)", "Chance the target comes first", "<b>Not steady.</b> A weak lean at best", "The lowest readings won more often than the middle ones (table below)"),
    ("Who-agrees win chance", "Chance from how many books agree", "<b>A lean only</b>", "Most books against: 20 of 47 won. Most with: 21 of 36 won. All trades: 142 of 278"),
    ("Counted record line", "The book's own past record", "<b>True by construction</b>", "It is a count, not a forecast; it does not pick winners")], left=4)
a("<h3>The score, in bands</h3>")
table(["Score", "Trades", "Won, in 100", "Average result"], [sc(0, 50), sc(50, 65), sc(65, 80), sc(80, 101)])
a("<h3>The reach card: said against happened</h3><p>Left: the chance of touching +10 % while the book held the trade. Right: the chance of +20 %.</p><div class=two>")
a("<div>"); table(["Card said (in 100)", "Trades", "Said", "Happened", "Gap"], cal(C, "p10", "t10", (0, 30, 40, 50, 60, 101))); a("</div><div>")
table(["Card said (in 100)", "Trades", "Said", "Happened", "Gap"], cal(C, "p20", "t20", (0, 10, 20, 30, 40, 101))); a("</div></div>")
a("<p>The +20 % chance is the best of the old numbers: its bands rise in the right order and sit within about 5 of what happened, except the few trades where it said 50 or more (12 trades, 2 reached +20 %).</p><h3>The stop first</h3>")
table(["Card said (in 100)", "Trades", "Said", "Happened", "Gap"], cal([r for r in C if r["p_stop"] is not None], "p_stop", "cstop", (0, 40, 50, 60, 101)))
a("<h3>The reach card by book</h3>")
rows = []
for b in NAME:
    v = [r for r in C if (r["book"] in ("ts_c20_9y", "c20_9y") and b == "ts_c20_9y") or r["book"] == b]
    if v: rows.append((NAME[b], len(v), f"{np.mean([r['p10'] for r in v]):.0f} / {100 * np.mean([r['t10'] for r in v]):.0f}", f"{np.mean([r['p20'] for r in v]):.0f} / {100 * np.mean([r['t20'] for r in v]):.0f}", f"{np.mean([r['p30'] for r in v]):.0f} / {100 * np.mean([r['t30'] for r in v]):.0f}", f"{100 * np.mean([r['won'] for r in v]):.0f}"))
table(["Book", "Carded trades", "+10 %: said / happened", "+20 %: said / happened", "+30 %: said / happened", "Won, in 100"], rows)
a("<p>The card is nearest for the Leader, the book it was built on. For the Pullback and the Opening range it promises +20 % and +30 % far more often than those books deliver, because they sell at their own levels well before those gains.</p><h3>The forecast chance</h3>")
table(["Forecast said (in 100)", "Trades", "Said", "Won, in 100", "Touched +10 %, in 100"], [pt(0, .3), pt(.3, .4), pt(.4, .5), pt(.5, 1.01)])
a("<p>It does follow the chance of touching +10 %, which is what it was trained on. It does not follow winning.</p>")
a("<h2>4. Can any entry number pick winners? Tested on unseen days</h2><p>Target: the trade ends in profit. 301 trades on 28 unseen days.</p>")
table(["Method", "Error score", "Against the flat number"], [
    ("One flat number (share of earlier trades that won)", "0.2502", ""),
    ("The book's own counted record", "0.2514", "worse"),
    ("Record + the reach card's chance", "0.2577", "worse"),
    ("Record + the forecast chance", "0.2579", "worse"),
    ("Record + reach + forecast + expiry day", "0.2635", "worse"),
    ("Record + option delta + volatility", "0.2623", "worse")])
a("<p>Every method that tries to be cleverer than the flat number does worse on days it has not seen. This agrees with the six earlier searches for an entry fact. The honest statement at an entry is the book's record and nothing more.</p>")
a("<h3>The entry chips after the counted correction (unseen days)</h3>")
CH = P["chips"]; nm = {"p10": "Touches +10 %", "p20": "+20 % first", "p30": "+30 %", "p_stop": "Stop first"}
table(["Chip", "Trades", "Happened", "Card said", "Card error score", "Corrected said", "Corrected error score"],
      [(nm[k], CH[k]["n"], CH[k]["happened"], CH[k]["said_card"], CH[k]["brier_card"], CH[k]["said_fixed"], CH[k]["brier_fixed"]) for k in ("p10", "p20", "p_stop", "p30")])
a("<p>The correction is one counted number for each chip: the gap between what the card said and what happened on all earlier trades. It moves the average to where the truth was. The gain in the error score is small for +10 %, nil for +20 % (the card was already right there) and clear for the stop. The chips on the screen now show the corrected figure.</p>")
a("<h2>5. The win chance while the trade is held</h2><p>Every 30 seconds of every trade is one reading: the book, the minutes held, the gain on the bid. The table was fitted on earlier days only and then asked, on each later day, what the chance of ending in profit was at each reading.</p>")
table(["It said (in 100)", "Readings", "Said", "Ended in profit", "Gap"], [(f"{r['lo']} to {r['hi']}", f"{r['n']:,}", r["said"], r["happened"], f"{r['happened'] - r['said']:+.1f}") for r in P["table"]]
      + [("<b>All</b>", f"<b>{P['readings']:,}</b>", f"<b>{P['said']}</b>", f"<b>{P['happened']}</b>", f"<b>{P['happened'] - P['said']:+.1f}</b>")])
a(f"<p>Each band ended in profit more often than the band under it, with no exception. The chance runs a little low in every band: by 5 to 10 in 100 below 50 and between 60 and 70, by under 5 elsewhere. Error score {P['brier']} against {P['brier_flat']} for a flat number.</p><div class=two><div><h3>Replayed and live days</h3>")
table(["Days", "Readings", "Said", "Happened", "Error score", "Flat number"], [(k.capitalize(), f"{v['n']:,}", v["said"], v["happened"], v["brier"], v["brier_flat"]) for k, v in P["by_kind"].items()])
a("</div><div><h3>By book</h3>")
table(["Book", "Readings", "Said", "Happened", "Error score", "Flat number"], [(NAME[k].split(" (")[0], f"{v['n']:,}", v["said"], v["happened"], f"{v['brier']:.4f}", f"{v['brier_flat']:.4f}") for k, v in P["by_book"].items()])
a("</div></div>")
a(f"<p>It beats the flat number on replayed days, on live days and for each of the four books. It is weakest for the Opening range and it understates the Pullback book by about 12 in 100.</p>"
  f"<h3>What a reading meant for the trade</h3><ul><li>Trades that were ever read at 25 in 100 or lower: {P['ever_low']['n']}, of which {P['ever_low']['won']} ended in profit ({100 * P['ever_low']['won'] / P['ever_low']['n']:.0f} in 100).</li>"
  f"<li>Trades that were ever read at 75 in 100 or higher: {P['ever_high']['n']}, of which {P['ever_high']['won']} ended in profit ({100 * P['ever_high']['won'] / P['ever_high']['n']:.0f} in 100).</li>"
  "<li>30 seconds in, a reading of 60 or more: 86 trades, 58 ended in profit. A reading of 40 or less: 44 trades, 16 ended in profit.</li></ul>")
a("<h2>6. Would selling on a low reading have helped?</h2><p>This is the first question the new number invites, so it was tested once, on the unseen days: sell at the bid at the first reading at or under the level.</p>")
table(["Sell when it first reads", "Trades sold", "Of those, would have won", "Change in premium points"], [(f"{100 * k:.0f} in 100 or lower", v[0], v[1], f"{v[2]:+.1f}") for k, v in sorted(ACT.items())])
a("<p><b>No.</b> At every level the sale costs money. A trade read at 20 in 100 does lose about 4 times in 5, as stated, but the one that recovers makes more than the four save. The chance is accurate and it is still not a reason to sell. This is the same result as the loss study (report 129): winners and losers look alike while they are open.</p>")
a("<h2>7. What was built</h2><ul>"
  "<li><b>The badge on the held trade</b> now reads ENDS IN PROFIT NOW: N IN 100, from the engine, and moves as the trade moves. The old HIGHER ODDS / LOWER ODDS wording is no longer shown on a held trade of the account's books.</li>"
  "<li><b>The proof line under it:</b> the band the reading sits in, how often readings in that band ended in profit on unseen days, the number of readings, and the book's own record.</li>"
  f"<li><b>The three entry chips</b> show the corrected chances, headed AT ENTRY, CORRECTED ON {SH['p10']['n']} TAPED TRADES, and the card's text says what it said and what happened.</li>"
  "<li><b>Each evening</b> the day's trades and their price paths are added and the table and its proof are counted again (nightly step win_chance). The proof on the screen is therefore always the current one.</li>"
  "<li>Nothing reads these numbers for a decision. 9 new tests; the full test run is reported with this document.</li></ul>")
a("<div class=warn><h3>Limits, stated plainly</h3><ul>"
  "<li>36 days and 406 entries. The unseen-day test covers 28 days and about 300 trades. That is enough to say the moving chance is far better than a flat number; it is not enough to trust the last digit.</li>"
  "<li>26 of the days are replays, which do not reproduce live fills, and the Breakout entries before 2 December come from a stand-in. On the 10 live days alone the result holds (error score 0.177 against 0.214).</li>"
  "<li>The chance says most when the trade has already moved. A trade up 8 % after 12 minutes usually ends in profit; the number measures how usually. It does not see the future.</li>"
  "<li>The score is still stored with each trade, since older studies read it. It is no longer shown beside a reach card.</li>"
  "<li>Not done: the forecast chance and the who-agrees chance were checked, not rebuilt. Both are leans and are shown as such.</li>"
  "<li>You asked for this because no way was found to reduce losing trades. This does not reduce them either. It makes the probabilities on the screen true.</li></ul></div>")
html = f"<!doctype html><html><head><meta charset='utf-8'><style>{R12.CSS} .two{{display:flex;gap:18px}} th.l,td.l{{text-align:left}} td.l:first-child{{min-width:150px}} td.l:nth-child(2){{min-width:130px}} .two>div{{flex:1}}</style></head><body>{''.join(H)}</body></html>"
hp = os.path.join(OUT, "report.html"); open(hp, "w", encoding="utf-8").write(html)
r = subprocess.run([R12.CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=180)
print("written", PDF, os.path.getsize(PDF))
