"""15 Dec 2026: docs/139 from result.json, out/*.json, verify.json.   py -3.13 research/bg15dec/report_pdf.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "139_FILTER_B_PLUS_RULE_G_AND_THE_DAYS_LEADER_STAND_IN_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout"}
R = json.load(open(os.path.join(HERE, "result.json"))); V = json.load(open(os.path.join(HERE, "verify.json")))
NM = ["four", "B", "G", "BG", "BG_s1", "BG_s2", "BG_s3", "BG_s4", "G_s1", "BG_always"]
O = {n: json.load(open(os.path.join(HERE, "out", n + ".json"), encoding="utf-8")) for n in NM}
LAB = {"four": "Today, nothing added", "B": "Filter B alone", "G": "Rule G alone", "BG": "Filter B + rule G", "BG_s1": "B + G + stand-in (reading 1: while the Leader rests, either side)",
       "BG_s2": "B + G + stand-in (reading 2: only the side the Leader is resting)", "BG_s3": "B + G + stand-in (reading 3: also while all books rest)",
       "BG_s4": "B + G + stand-in (reading 4: best of the Leader's sister books)", "G_s1": "Rule G + stand-in (reading 1), no filter B", "BG_always": "Comparison: B + G with the day's leader allowed all day"}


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
    H = []; w = H.append; S = R["scen"]; F, BG, S1 = S["four"], S["BG"], S["BG_s1"]; thr = R["thr"]
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.6pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>Filter B + rule G together, and the day's leader standing in for a silenced Leader</h1>")
    w("<div class='sub'>Doc 139, 15 Dec 2026. Live conductor (today's four books) on the 36 taped days, 21 Oct to 11 Dec 2026. Rs 1,00,000 to start, all the money in every trade, carried trade to trade and day to day. Nothing in the system was changed.</div>")
    w("<div class='ok'><b>The answer in five lines.</b><br>"
      f"1. <b>Filter B + rule G: {BG['all36']['lost']} lost of {BG['all36']['trades']} trades, {m(BG['all36']['end_rs'])}</b>, against {F['all36']['lost']} of {F['all36']['trades']} and {m(F['all36']['end_rs'])} today. "
      f"Live 10 days: {rs(BG['live10']['end_rs'])} ({BG['live10']['lost']} lost of {BG['live10']['trades']}) against {rs(F['live10']['end_rs'])} ({F['live10']['lost']} of {F['live10']['trades']}). With real costs {m(BG['real_costs']['end_rs'])} against {m(F['real_costs']['end_rs'])}.<br>"
      f"2. <b>What it turned away:</b> {BG['refused'][0]} losers and {BG['refused'][1]} winners, none of the winners 20 % or more. The trades differ on {36 - BG['days'][2]} days: better on {BG['days'][0]}, worse on {BG['days'][1]}. The deepest fall is {BG['all36']['deepest_fall_pct']:.0f} % against {F['all36']['deepest_fall_pct']:.0f} %; the worst single day is unchanged at {BG['all36']['worst_day_pct']:.0f} %.<br>"
      f"3. <b>The day's leader as a stand-in makes it worse.</b> Reading 1 added {S1['standins'][0]} stand-in trades, {S1['standins'][1]} of them lost: {S1['all36']['lost']} lost of {S1['all36']['trades']}, {m(S1['all36']['end_rs'])}, live {rs(S1['live10']['end_rs'])}. "
      "Every reading of the stand-in ends below B + G alone, with more losing trades.<br>"
      "4. <b>Why:</b> the book leading the day so far does not win its next trade more often than others (about half its stand-in trades lost), and its trades keep the account busy when one of the four signals.<br>"
      f"5. <b>Limits:</b> both parts were found on these same 36 days, so this is the best case, not a forecast. Five days carry most of the gain: without the best one (2 Nov) the gain over today falls from {V['ratio']:.1f} times to {V['leave_one_min'][0]:.1f} times; without the best five, to 1.6 times.</div>")

    w("<h2>Every version side by side</h2><table><thead><tr><th class='l'>Version</th><th>Lost</th><th>Trades</th><th>All 36 days</th><th>10 live days (lost / trades)</th><th>First 18</th><th>Last 18</th><th>Without 27 Oct, 17 Nov</th><th>Real costs</th><th>Deepest fall</th><th>Worst day</th>"
      "<th>Refused: losers / small winners / wins 20 %+</th><th>Stand-in trades (lost; wins 20 %+)</th><th>Days with different trades: better / worse</th></tr></thead><tbody>")
    for n in NM:
        s = S[n]; x, l = s["all36"], s["live10"]
        w(f"<tr class='{'me' if n in ('four', 'BG') else ''}'><td class='l'><b>{LAB[n]}</b></td><td>{x['lost']}</td><td>{x['trades']}</td><td><b>{m(x['end_rs'])}</b></td><td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td><td>{m(s['first18']['end_rs'])}</td><td>{m(s['last18']['end_rs'])}</td>"
          f"<td>{m(s['no_big_days']['end_rs'])}</td><td>{m(s['real_costs']['end_rs'])}</td><td class='neg'>{x['deepest_fall_pct']:.0f} %</td><td class='neg'>{x['worst_day_pct']:.0f} %</td>"
          + ("<td></td><td></td><td></td>" if n == "four" else f"<td>{s['refused'][0]} / {s['refused'][1]} / {s['refused'][2]}</td><td>{(str(s['standins'][0]) + ' (' + str(s['standins'][1]) + '; ' + str(s['standins'][2]) + ')') if s['standins'][0] else ''}</td><td>{s['days'][0]} / {s['days'][1]}</td>") + "</tr>")
    w("</tbody></table><p class='small'>L = lakh, cr = crore. Each column starts again from Rs 1,00,000. Real costs = 0.5 % each side and at most Rs 25 lakh in a trade. The 10 live days sit inside the last 18.</p>")
    w("<h2>The rules, exactly as tested</h2><ul>"
      f"<li><b>Filter B.</b> The Leader takes no trade when its option's implied volatility, one second before the signal, is under {thr:.2f}. The other three books are not filtered.</li>"
      "<li><b>Rule G.</b> (1) After a losing Leader trade, the Leader takes no trade on that side for 60 minutes. (2) When one family loses twice running, every book rests for 30 minutes.</li>"
      "<li><b>The stand-in.</b> While rule G silences the Leader, the day's leader may trade for the account. Day's leader = the book outside the four with the highest paper profit so far that day from trades it had already finished, and in profit (the same meaning as in doc 134). It changes through the day.</li>"
      "<li><b>Where your wording left a choice, each reading is shown:</b> reading 1, the stand-in trades either side while the Leader's 60-minute rest runs; reading 2, only the side the Leader is resting; reading 3, also during the 30-minute rest of all books; "
      "reading 4, the stand-in is the best of the Leader's own sister books instead of the best of all 116. Filter B does not call a stand-in, because you named rule G.</li></ul>")

    show = ["B", "G", "BG", "BG_s1", "BG_s2", "BG_s4"]
    for title, fld in (("Every day: the day's result (%)", "day_pct"), ("Every day: money at the end of the day", "money_end")):
        w(f"<h2 class='pb'>{title}</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Today</th>" + "".join(f"<th>{LAB[k]}</th>" for k in show) + "</tr></thead><tbody>")
        for i, fd in enumerate(O["four"]["day_by_day"]):
            d = fd["day"]; r_ = f"<tr><td class='l d'>{d}</td><td class='l'>{fd['kind']}{', expiry' if d in EXP else ''}</td>"
            for k in ["four"] + show:
                x = O[k]["day_by_day"][i]
                if fld == "money_end":
                    r_ += f"<td>{m(x[fld])}</td>"
                else:
                    same = k == "four" or (x["trades"] == fd["trades"] and abs(x["day_pct"] - fd["day_pct"]) < 0.3)
                    r_ += f"<td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])}{'' if same else (' &#9650;' if x['day_pct'] > fd['day_pct'] else ' &#9660;')}</td>"
            w(r_ + "</tr>")
        w("</tbody></table>")
        if fld == "day_pct":
            w("<p class='small'>&#9650; better than today that day, &#9660; worse, no mark = the same trades.</p>")

    for n in ("BG", "BG_s1"):
        d = O[n]; a = d["all36"]
        w(f"<h2 class='pb'>{LAB[n]}: every day</h2><p>{a['lost']} lost of {a['trades']} trades, {rs(a['end_rs'])} after 36 days.</p>"
          "<table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Lost</th><th>Trades</th><th class='l'>Books that traded</th><th>Day</th><th>Money at day end</th><th>Today: lost / trades</th><th>Today: day</th><th>Today: money at day end</th></tr></thead><tbody>")
        for x, y in zip(d["day_by_day"], O["four"]["day_by_day"]):
            bks = ", ".join(f"{bk(b)} {c}" for b, c in sorted(x["books"].items(), key=lambda z: -z[1]))
            w(f"<tr><td class='l d'>{x['day']}</td><td class='l'>{x['kind']}{', expiry' if x['day'] in EXP else ''}</td><td>{x['lost']}</td><td>{x['trades']}</td><td class='l'>{bks}</td>"
              f"<td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])} %</td><td>{rs(x['money_end'])}</td><td>{y['lost']} / {y['trades']}</td><td class='{cls(y['day_pct'])}'>{p1(y['day_pct'])} %</td><td>{rs(y['money_end'])}</td></tr>")
        w("</tbody></table>")

    w(f"<h2 class='pb'>Filter B + rule G: every trade it turned away ({len(O['BG']['refused'])})</h2><table class='t8' style='width:78%'><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>What it made on its own</th><th class='l'>Turned away by</th></tr></thead><tbody>")
    for r in O["BG"]["refused"]:
        w(f"<tr><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{r['time']}</td><td class='l'>{bk(r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td class='l'>{r['rule']}</td></tr>")
    w("</tbody></table><p class='small'>A turned-away trade frees the account, so another signal may be taken in its place; the day tables show the net effect.</p>")

    st = O["BG_s1"]["standins"]; byb = {}
    for s in st:
        c = byb.setdefault(s["book"], [0, 0, 0.0]); c[0] += 1; c[1] += s["ret_pct"] <= 0; c[2] += s["ret_pct"]
    w(f"<h2 class='pb'>The stand-in, reading 1: its {len(st)} trades</h2><p>{sum(s['ret_pct'] <= 0 for s in st)} lost; average result {sum(s['ret_pct'] for s in st) / max(len(st), 1):+.2f} % a trade; {sum(s['ret_pct'] >= 20 for s in st)} gained 20 % or more; "
      f"{len(byb)} different books stood in on {len({s['day'] for s in st})} days.</p><table class='t8' style='width:55%'><thead><tr><th class='l'>Book that stood in</th><th>Trades</th><th>Lost</th><th>Sum of results</th></tr></thead><tbody>")
    for b, c in sorted(byb.items(), key=lambda z: -z[1][0])[:25]:
        w(f"<tr><td class='l'>{b}</td><td>{c[0]}</td><td>{c[1]}</td><td class='{cls(c[2])}'>{p1(c[2])} %</td></tr>")
    w("</tbody></table><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th class='l'>Stand-in book</th><th>Side</th><th>Result</th><th>Its paper profit so far that day</th><th class='l'>Why it could trade</th></tr></thead><tbody>")
    prev = None
    for s in st:
        day = s["day"] if s["day"] != prev else ""; prev = s["day"]; sty = " style='border-top:1pt solid #9aa7b8'" if day else ""
        w(f"<tr{sty}><td class='l d'>{day}</td><td>{s['in']}</td><td>{s['out']}</td><td class='l'>{s['book']}</td><td>{'call' if s['side'] == 'CE' else 'put'}</td><td class='{cls(s['ret_pct'])}'>{p1(s['ret_pct'])} %</td><td>{p1(s['paper_so_far_pct'])} %</td><td class='l'>{s['when'].replace('CE', 'calls').replace('PE', 'puts')}</td></tr>")
    w("</tbody></table>")

    w("<h2 class='pb'>Filter B + rule G: every trade</h2><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th><th>Lots</th><th>Profit or loss</th><th>Money after</th></tr></thead><tbody>")
    prev = None
    for r in O["BG"]["ledger"]:
        day = r["day"] if r["day"] != prev else ""; prev = r["day"]; sty = " style='border-top:1pt solid #9aa7b8'" if day else ""
        w(f"<tr{sty}><td class='l d'>{day}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td class='l'>{bk(r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td>{float(r['strike']):.0f}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td>"
          f"<td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{r['lots']}</td><td class='{cls(r['pnl_rs'])}'>{rs(r['pnl_rs'])}</td><td>{rs(r['money_after'])}</td></tr>")
    w("</tbody></table>")
    gd = ", ".join(f"{d} (x{g:.2f})" for g, d in reversed(V["gain_days"])); ld = ", ".join(f"{d} (x{g:.2f})" for g, d in V["loss_days"])
    w("<h2>How it was checked, and the limits</h2><ul>"
      f"<li><b>Recount.</b> B + G was counted a second time with separate code: Rs {V['recount_end']:,}, the same to the rupee. With nothing added the rebuild gives today's four exactly (Rs 33,91,32,844, 257 trades, 115 lost).</li>"
      f"<li><b>Which days carry it.</b> Days where B + G gained most against today: {gd}. Days where it did worse: {ld}.</li>"
      "<li><b>Found on the same days.</b> The 14.5 volatility line is the 15th percentile of the Leader's trades on these 36 days, and rule G was the best of several thousand variants on the same days. Filter B was a lead among 624 tries (doc 138); rule G rests on 14 turned-away trades (doc 137). Together they are a hindsight best case.</li>"
      "<li><b>Real costs.</b> With 0.5 % a side and Rs 25 lakh a trade at most, the gap narrows to Rs 2.23 crore against Rs 1.43 crore.</li>"
      "<li><b>The stand-in.</b> The comparison row shows the day's leader allowed all day: 761 trades, 378 lost, Rs 10.44 crore, the same result doc 133 and doc 134 found. Restricting it to the Leader's rests loses less, but still loses against B + G alone.</li>"
      "<li><b>Days.</b> 26 of the 36 days are replays; replay fills are not live fills. The Breakout book's trades before 2 Dec are rebuilt from the tape, not taken from a live record.</li>"
      "<li>Files: research/bg15dec (run.py, result.json, out/ with every day and every trade of each version).</li></ul></body></html>")
    hp = os.path.join(HERE, "report.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=240)
    print("written", PDF, os.path.getsize(PDF))


if __name__ == "__main__":
    main()
