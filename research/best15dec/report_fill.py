"""15 Dec 2026: docs/141 from fill.json and fillcards/.   py -3.13 research/best15dec/report_fill.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "141_THE_SPOT_PB45_FILLER_AFTER_A_LEADER_LOSS_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout", "spot_pb45": "FILLER spot_pb45"}
J = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
R = J("fill.json"); C = {n: J("fillcards", n + ".json") for n in ("four", "BG", "fill", "fill_noBG")}


def m(v):
    v = float(v)
    return ("%s cr" % (f"{v / 1e7:,.0f}" if abs(v) >= 1e10 else "%.2f" % (v / 1e7))) if abs(v) >= 1e7 else (("%.2f L" % (v / 1e5)) if abs(v) >= 1e5 else rs(v))


p1 = lambda v: ("+" if v > 0 else "") + "%.1f" % v
bk = lambda b: NICE.get(b, b)
sd = lambda s: "call" if s == "CE" else "put"


def hm(t):
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


HEAD = ("<th>Lost</th><th>Trades</th><th>All 36 days</th><th>10 live days (lost / trades)</th><th>First 18</th><th>Last 18</th><th>Without 27 Oct, 17 Nov</th><th>Real costs, 36 days</th><th>Real costs, live 10</th><th>Deepest fall</th>"
        "<th>Filler trades (lost; wins 20 %+; average)</th><th>Times plain B + G</th>")


def row(label, o, me=False):
    x, l = o["all36"], o["live10"]; f = o.get("filler"); xb = o.get("x_bg")
    return (f"<tr class='{'me' if me else ''}'><td class='l'><b>{label}</b></td><td>{x['lost']}</td><td>{x['trades']}</td><td><b>{m(x['end_rs'])}</b></td><td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td><td>{m(o['first18']['end_rs'])}</td><td>{m(o['last18']['end_rs'])}</td>"
            f"<td>{m(o['no_big_days']['end_rs'])}</td><td>{m(o['real_costs']['end_rs'])}</td><td>{rs(o['real_costs_live10']['end_rs'])}</td><td class='neg'>{x['deepest_fall_pct']:.0f} %</td>"
            + (f"<td>{f[0]} ({f[1]}; {f[2]}; {p1(f[3])} %)</td>" if f and f[0] else "<td></td>") + (f"<td>{xb:.2f}</td>" if xb else "<td></td>") + "</tr>")


def table(w, rows, first="Version"):
    w(f"<table class='t8'><thead><tr><th class='l'>{first}</th>" + HEAD + "</tr></thead><tbody>")
    for lab, o, me in rows:
        w(row(lab, o, me))
    w("</tbody></table>")


def main():
    H = []; w = H.append; F, BG, FI, S = R["four"], R["bg"], R["fill"], R["sweep"]; T = R["trades"]; fl = FI["filler"]
    xs = sorted(p[0] for p in R["placebo"]); n = len(xs); beat = sum(x >= FI["x_bg"] for x in xs); above1 = sum(x > 1.0 for x in xs)
    ins, outs = R["paper"]["inside"], R["paper"]["outside"]; wb = R["without_best_n"]
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.4pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>The filler: spot_pb45 for 60 minutes after a losing Leader trade, on the side that lost</h1>")
    w("<div class='sub'>Doc 141, 15 Dec 2026. Today's four books with filter B + rule G, plus the filler. 36 taped days, 21 Oct to 11 Dec 2026 (26 replays, 10 live). Rs 1,00,000 to start, all the money in every trade, carried trade to trade and day to day. Research only: nothing in the system was changed.</div>")
    w("<div class='ok'><b>In short.</b><br>"
      f"1. <b>Result:</b> {FI['all36']['lost']} lost of {FI['all36']['trades']} trades, <b>{m(FI['all36']['end_rs'])}</b>, against {BG['all36']['lost']} of {BG['all36']['trades']} and {m(BG['all36']['end_rs'])} for plain B + G, and {F['all36']['lost']} of {F['all36']['trades']} and {m(F['all36']['end_rs'])} for today's four. "
      f"10 live days: {rs(FI['live10']['end_rs'])} ({FI['live10']['lost']} of {FI['live10']['trades']}) against {rs(BG['live10']['end_rs'])} and {rs(F['live10']['end_rs'])}. With real costs: {m(FI['real_costs']['end_rs'])} against {m(BG['real_costs']['end_rs'])} and {m(F['real_costs']['end_rs'])}.<br>"
      f"2. <b>What it adds:</b> {fl[0]} filler trades on {fl[4]} days, {fl[1]} lost, {fl[2]} of 20 % or more, average {p1(fl[3])} % a trade. The trades differ from plain B + G on {36 - FI['vs_bg'][2]} days: better on {FI['vs_bg'][0]}, worse on {FI['vs_bg'][1]}. Deepest fall {FI['all36']['deepest_fall_pct']:.0f} % against {BG['all36']['deepest_fall_pct']:.0f} %; worst day {FI['worst_day_pct']:.0f} %.<br>"
      f"3. <b>The book's own paper record</b> on all 36 days: inside the window {ins[1]} lost of {ins[0]} trades, average {p1(ins[2])} %; outside it {outs[1]} lost of {outs[0]}, average {p1(outs[2])} %.<br>"
      f"4. <b>Coin toss:</b> the same number of 60-minute windows on the same days and sides, at random times, {n} tries: middle result {xs[n // 2]:.2f} times plain B + G, best {xs[-1]:.2f} times, {beat} of {n} reached the real {FI['x_bg']:.1f} times.<br>"
      f"5. <b>Where it is thin:</b> {fl[0]} trades. Without its best day the gain over plain B + G falls from {wb[0]:.1f} times to {wb[1]:.1f} times; without its best two, {wb[2]:.1f} times. 60 minutes is a peak: 45 minutes gives {S['min_45']['x_bg']:.1f} times, 75 minutes {S['min_75']['x_bg']:.1f} times. It was found on these same 36 days.</div>")

    w("<h2>The rule, exactly as tested</h2><ul>"
      "<li><b>The account</b> is today's four (Leader ts_c20_9y, Opening range, Pullback, Breakout) under the engine's own rules, one trade at a time.</li>"
      "<li><b>Filter B:</b> the Leader takes no trade when its option's implied volatility one second before the signal is under 14.53. <b>Rule G:</b> (1) after a losing Leader trade the Leader takes no trade on that side for 60 minutes; (2) when one family loses twice running, every book rests 30 minutes.</li>"
      "<li><b>The filler:</b> spot_pb45 (a pullback book that reads the index) is a fifth book that may trade for the account <b>only</b> in the 60 minutes after a losing Leader trade of the account has closed, and <b>only</b> on the side that trade lost on (a lost call opens the window for calls). "
      "That is the same 60 minutes in which rule G keeps the Leader off that side. Outside the window it never trades. Inside it, it is admitted as the engine admits any extra book, and the all-books rest of rule G applies to it too.</li>"
      "<li>The account must be free: if one of the four is in a trade, the filler's signal is passed.</li></ul>")
    w("<h2>The headline figures</h2>")
    table(w, [("Today's four", F, False), ("Filter B + rule G", BG, False), ("B + G + the filler", FI, True), ("The filler without B + G (comparison)", S["noBG"], False),
              ("The filler with rule G only", S["G_only"], False), ("The filler with filter B only", S["B_only"], False), ("The filler also allowed during the all-books rest", S["thru"], False)])
    w("<p class='small'>L = lakh, cr = crore. Real costs = 0.5 % each side and at most Rs 25 lakh in a trade. The 10 live days (30 Nov to 11 Dec) sit inside the last 18.</p>")

    w(f"<h2 class='pb'>The filler's {len(T)} trades, and what set each one off</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>The Leader trade that lost</th><th>Minutes after it closed</th><th>Filler in</th><th>Out</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th><th>Profit</th><th>Money after</th><th class='l'>What plain B + G held in those minutes</th></tr></thead><tbody>")
    for t in T:
        g = t["trigger"]; tg = f"{sd(t['side'])} {hm(g['t_in'])} to {hm(g['t_out'])}, {p1(g['ret_pct'])} %" if g else ""
        o = "; ".join(f"{bk(x['book'])} {sd(x['side'])} {hm(x['t_in'])}-{hm(x['t_out'])} {p1(x['ret_pct'])} %" for x in t["bg_same_time"]) or "nothing (account idle)"
        w(f"<tr><td class='l d'>{t['day']}{' (expiry)' if t['day'] in EXP else ''}</td><td class='l'>{tg}</td><td>{g['min_after'] if g else ''}</td><td>{hm(t['t_in'])}</td><td>{hm(t['t_out'])}</td><td>{sd(t['side'])}</td><td>{float(t['strike']):.0f}</td><td>{t['entry']:.2f}</td><td>{t['exit']:.2f}</td>"
          f"<td class='{cls(t['ret_pct'])}'>{p1(t['ret_pct'])} %</td><td class='{cls(t['pnl_rs'])}'>{rs(t['pnl_rs'])}</td><td>{rs(t['money_after'])}</td><td class='l'>{o}</td></tr>")
    w("</tbody></table>")
    df = R["day_factors"]; wd = R["without_day"]
    w("<h3>Which days carry the gain over plain B + G</h3><table class='t8' style='width:60%'><thead><tr><th class='l'>Day</th><th>That day, times plain B + G</th><th>Whole gain over plain B + G if that day is taken out</th></tr></thead><tbody>")
    for d, f in sorted(df.items(), key=lambda z: -z[1]):
        w(f"<tr><td class='l d'>{d}{' (expiry)' if d in EXP else ''}</td><td>{f:.2f}</td><td>{wd[d]:.2f}</td></tr>")
    w(f"</tbody></table><p class='small'>With every day in, the filler ends at {wb[0]:.2f} times plain B + G. Taking out its best days one after another: " + ", ".join(f"{i} out {v:.2f}" for i, v in enumerate(wb) if i) + ".</p>")

    w("<h2 class='pb'>Every day: today's four, plain B + G, and B + G with the filler</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Four: lost / trades</th><th>Four: day</th><th>Four: money</th><th>B + G: lost / trades</th><th>B + G: day</th><th>B + G: money</th>"
      "<th>With filler: lost / trades</th><th class='l'>With filler: books that traded</th><th>With filler: day</th><th>With filler: money at day end</th></tr></thead><tbody>")
    for a, b, c in zip(C["four"]["day_by_day"], C["BG"]["day_by_day"], C["fill"]["day_by_day"]):
        bks = ", ".join(f"{bk(x)} {k}" for x, k in sorted(c["books"].items(), key=lambda z: -z[1])); mark = "" if abs(c["day_pct"] - b["day_pct"]) < 1e-9 else (" &#9650;" if c["day_pct"] > b["day_pct"] else " &#9660;")
        w(f"<tr class='{'me' if 'spot_pb45' in c['books'] else ''}'><td class='l d'>{a['day']}</td><td class='l'>{a['kind']}{', expiry' if a['day'] in EXP else ''}</td><td>{a['lost']} / {a['trades']}</td><td class='{cls(a['day_pct'])}'>{p1(a['day_pct'])} %</td><td>{m(a['money_end'])}</td>"
          f"<td>{b['lost']} / {b['trades']}</td><td class='{cls(b['day_pct'])}'>{p1(b['day_pct'])} %</td><td>{m(b['money_end'])}</td><td>{c['lost']} / {c['trades']}</td><td class='l'>{bks}</td><td class='{cls(c['day_pct'])}'>{p1(c['day_pct'])} %{mark}</td><td>{rs(c['money_end'])}</td></tr>")
    w("</tbody></table><p class='small'>Shaded rows are the days the filler traded. &#9650; better than plain B + G that day, &#9660; worse.</p>")

    w("<h2 class='pb'>Changing the settings</h2><h3>How long the window stays open</h3>")
    table(w, [(f"{k} minutes", S["min_%d" % k], k == 60) for k in (15, 30, 40, 45, 50, 55, 60, 65, 70, 75, 90, 120, 180)], "Window")
    w("<h3>Waiting before the window opens (window still closes at 60 minutes)</h3>")
    table(w, [("opens at once (the rule)", FI, True)] + [(f"opens {k} minutes after the loss", S["start_%d" % k], False) for k in (5, 10, 15, 30)], "Start")
    w("<h3>Which side, and what opens the window</h3>")
    table(w, [("Same side as the Leader's loss (the rule)", FI, True), ("The other side only", S["side_other"], False), ("Either side", S["side_either"], False),
              ("Window opened by ANY book's loss, same side", S["trig_any_loss"], False), ("Window opened by a loss of one of the other three, same side", S["trig_other_loss"], False),
              ("Window opened by a WINNING Leader trade, same side (comparison)", S["trig_leader_win"], False), ("spot_pb45 allowed all day (comparison)", S["always"], False)])

    w("<h2 class='pb'>On other conductors</h2><p>Each conductor's own B + G is the yardstick in the last column.</p><table class='t8'><thead><tr><th class='l'>Conductor</th><th>B + G: lost / trades</th><th>B + G: 36 days</th><th>B + G: live 10</th><th>With filler: lost / trades</th><th>With filler: 36 days</th><th>With filler: live 10</th><th>With filler: real costs</th><th>Filler trades (lost; wins 20 %+)</th><th>Times its own B + G</th></tr></thead><tbody>")
    CNM = {"c9s": "c20_9s as Leader + the other three", "cxe": "Leader by kind of day (shadow A)", "clock": "Leader by the clock (fx before 11:00, c20_9s after)", "ts_three": "Leader + Opening range + Pullback (no Breakout)", "c9s_three": "c20_9s + Opening range + Pullback", "ts_fade": "Leader + Opening range + Pullback + fade3x"}
    for c, v in R["other"].items():
        b, f = v["bg"], v["fill"]
        w(f"<tr><td class='l'><b>{CNM[c]}</b></td><td>{b['all36']['lost']} / {b['all36']['trades']}</td><td>{m(b['all36']['end_rs'])}</td><td>{rs(b['live10']['end_rs'])}</td><td>{f['all36']['lost']} / {f['all36']['trades']}</td><td><b>{m(f['all36']['end_rs'])}</b></td><td>{rs(f['live10']['end_rs'])}</td><td>{m(f['real_costs']['end_rs'])}</td><td>{f['filler'][0]} ({f['filler'][1]}; {f['filler'][2]})</td><td>{v['x']:.2f}</td></tr>")
    w("</tbody></table><p class='small'>These conductors lose their Leader trades at largely the same moments, so they open largely the same windows; agreement here is not fresh evidence.</p>")

    AB = R["all_books"]; be = BG["all36"]["end_rs"]; used = {b: v for b, v in AB.items() if v[3][0] > 0}; better = [b for b, v in used.items() if v[0] > be]
    rk = sorted(used.items(), key=lambda z: -z[1][0]); pos = [b for b, _ in rk].index("spot_pb45") + 1
    w(f"<h2 class='pb'>Any other book in the same window</h2><p>Each of the {len(AB)} books outside the four was put in spot_pb45's place, one at a time, same window and side. {len(used)} of them took at least one trade there; {len(better)} ended above plain B + G; spot_pb45 ranks {pos} of {len(used)}. The 20 with the most money:</p>"
      "<table class='t8' style='width:90%'><thead><tr><th class='l'>Book as filler</th><th>Lost</th><th>Trades</th><th>All 36 days</th><th>Times plain B + G</th><th>Filler trades</th><th>Filler lost</th><th>Filler wins 20 %+</th><th>Filler average</th><th>10 live days</th><th>First 18</th><th>Last 18</th></tr></thead><tbody>")
    for b, v in rk[:20]:
        w(f"<tr class='{'me' if b == 'spot_pb45' else ''}'><td class='l'>{b}</td><td>{v[1]}</td><td>{v[2]}</td><td><b>{m(v[0])}</b></td><td>{v[0] / be:.2f}</td><td>{v[3][0]}</td><td>{v[3][1]}</td><td>{v[3][2]}</td><td>{p1(v[3][3])} %</td><td>{rs(v[4])}</td><td>{m(v[5])}</td><td>{m(v[6])}</td></tr>")
    f18 = sorted(used.items(), key=lambda z: -z[1][5])[:5]; l18 = sorted(used.items(), key=lambda z: -z[1][6])[:5]
    w("</tbody></table><p class='small'>Chosen on the first 18 days only, the top five fillers are: " + ", ".join(b for b, _ in f18) + ". Chosen on the last 18 only: " + ", ".join(b for b, _ in l18) + ". spot_pb45 was picked out of this list after seeing all 36 days.</p>")

    w("<h2>The coin-toss test</h2>"
      f"<p>The real rule opened {R['windows']} windows. For the test, each window kept its day, its side and its 60 minutes, but was moved to a random time of that day; spot_pb45 could trade only inside those. {n} tries.</p>"
      "<table class='t8' style='width:70%'><thead><tr><th class='l'></th><th>Lowest</th><th>One in four below</th><th>Middle</th><th>One in four above</th><th>Highest</th><th>Tries above plain B + G</th><th>Tries reaching the real rule</th><th>The real rule</th></tr></thead><tbody>"
      f"<tr><td class='l'>Money, times plain B + G</td><td>{xs[0]:.2f}</td><td>{xs[n // 4]:.2f}</td><td>{xs[n // 2]:.2f}</td><td>{xs[3 * n // 4]:.2f}</td><td>{xs[-1]:.2f}</td><td>{above1} of {n}</td><td>{beat} of {n}</td><td><b>{FI['x_bg']:.2f}</b></td></tr></tbody></table>")
    ft = [p[3] for p in R["placebo"]]; flo = [p[4] for p in R["placebo"]]
    w(f"<p class='small'>In the random windows the filler took {sum(ft) / n:.1f} trades a try on average and lost {100.0 * sum(flo) / max(sum(ft), 1):.0f} % of them.</p>")
    w("<h3>spot_pb45's own paper trades on all 36 days</h3><table class='t8' style='width:60%'><thead><tr><th class='l'></th><th>Trades</th><th>Lost</th><th>Average result</th><th>Wins of 20 %+</th></tr></thead><tbody>"
      f"<tr><td class='l'>Within 60 minutes after a losing Leader trade of the account, same side</td><td>{ins[0]}</td><td>{ins[1]}</td><td>{p1(ins[2])} %</td><td>{ins[3]}</td></tr>"
      f"<tr><td class='l'>All its other trades</td><td>{outs[0]}</td><td>{outs[1]}</td><td>{p1(outs[2])} %</td><td>{outs[3]}</td></tr></tbody></table>"
      "<p class='small'>Paper trades count every signal of the book, whether or not the account was free to take it.</p>")

    w("<h2 class='pb'>B + G with the filler: every trade</h2><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th><th>Lots</th><th>Profit or loss</th><th>Money after</th></tr></thead><tbody>")
    prev = None
    for r in C["fill"]["ledger"]:
        day = r["day"] if r["day"] != prev else ""; prev = r["day"]; sty = " style='border-top:1pt solid #9aa7b8'" if day else ""
        w(f"<tr{sty} class='{'me' if r['book'] == 'spot_pb45' else ''}'><td class='l d'>{day}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td>{float(r['strike']):.0f}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td>"
          f"<td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{r['lots']}</td><td class='{cls(r['pnl_rs'])}'>{rs(r['pnl_rs'])}</td><td>{rs(r['money_after'])}</td></tr>")
    w("</tbody></table>")
    rf = C["fill"]["refused"]
    w(f"<h2 class='pb'>B + G with the filler: every trade turned away by B or G ({len(rf)})</h2><table class='t8' style='width:80%'><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>What it made on its own</th><th class='l'>Turned away by</th></tr></thead><tbody>")
    for r in rf:
        w(f"<tr><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{r['time']}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td class='l'>{r['rule']}</td></tr>")
    w("</tbody></table>")
    w("<h2>How it was checked, and the limits</h2><ul>"
      "<li><b>Two counts.</b> An agent found the rule; I wrote it again from its description with my own code and got the same figure to the rupee (Rs 42,42,66,38,885). This report's run is that rebuild.</li>"
      f"<li><b>Few trades.</b> The whole difference from plain B + G is {fl[0]} trades on {fl[4]} days.</li>"
      "<li><b>Found on the same days.</b> The book, the 60 minutes and the side were all chosen after seeing these 36 days, out of about 1,400 filler variants. The tables above show what the neighbouring choices give.</li>"
      "<li><b>Compounding.</b> The crore figures come from all the money going into every trade through two very large days (27 Oct, 17 Nov). The real-costs column, with a Rs 25 lakh ceiling a trade and 0.5 % a side, is the closer guide.</li>"
      "<li><b>Days.</b> 26 of the 36 days are replays; replay fills are not live fills. The Breakout's trades before 2 Dec are rebuilt from the tape.</li>"
      "<li>Files: research/best15dec/fill.py, fill.json, fillcards/ (every day and every trade), report_fill.py.</li></ul></body></html>")
    hp = os.path.join(HERE, "report_fill.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=300)
    print("written", PDF, os.path.getsize(PDF))


if __name__ == "__main__":
    main()
