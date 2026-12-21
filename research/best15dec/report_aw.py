"""15 Dec 2026: docs/144 from afterwin.json and awcards/.   py -3.13 research/best15dec/report_aw.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "144_CONDUCTOR_ALPHA_NO_SAME_SIDE_TRADE_AFTER_A_PROFIT_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08", "2026-12-15")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout", "spot_pb45": "Filler"}
J = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
R = J("afterwin.json"); C = {n: J("awcards", n + ".json") for n in ("alpha", "all_5", "all_10", "all_15")}; TWO = R["two"]; A = R["alpha"]


def m(v):
    v = float(v)
    return ("%s cr" % (f"{v / 1e7:,.0f}" if abs(v) >= 1e10 else "%.2f" % (v / 1e7))) if abs(v) >= 1e7 else (("%.2f L" % (v / 1e5)) if abs(v) >= 1e5 else rs(v))


p1 = lambda v: ("+" if v > 0 else "") + "%.1f" % v
bk = lambda b: NICE.get(b, b)
sd = lambda s: "call" if s == "CE" else "put"


def hm(t):
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


def row(label, k, me=False):
    o = R[k]; x, l, aw, t2 = o["all36"], o["live10"], o["aw"], TWO[k]; dy = o.get("days") or [0, 0, 36]
    return (f"<tr class='{'me' if me else ''}'><td class='l'><b>{label}</b></td><td>{x['lost']}</td><td>{x['trades']}</td><td><b>{m(x['end_rs'])}</b></td><td>{o['x']:.3f}</td><td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td>"
            f"<td>{m(o['first18']['end_rs'])}</td><td>{m(o['last18']['end_rs'])}</td><td>{m(o['real_costs']['end_rs'])}</td><td class='neg'>{x['deepest_fall_pct']:.0f} %</td><td>{o['big']}</td>"
            + (f"<td>{aw[0]}</td><td>{aw[1]}</td><td>{aw[2]}</td><td>{dy[0]} / {dy[1]}</td>" if sum(aw) else "<td></td><td></td><td></td><td></td>") + f"<td>{rs(t2['end_rs'])} ({t2['lost']} / {t2['trades']})</td></tr>")


HEAD = ("<th>Lost</th><th>Trades</th><th>All 36 days</th><th>Times conductor_alpha</th><th>10 live days (lost / trades)</th><th>First 18</th><th>Last 18</th><th>Real costs</th><th>Deepest fall</th><th>Wins of 20 %+ taken</th>"
        "<th>The pause turned away: losers</th><th>winners under 20 %</th><th>wins of 20 %+</th><th>Days with different trades: better / worse</th><th>14 and 15 Dec: Rs 1,00,000 becomes (lost / trades)</th>")


def main():
    H = []; w = H.append; a5, a10, a15 = R["all_5"], R["all_10"], R["all_15"]
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.4pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>conductor_alpha with no same-side trade for 5, 10 or 15 minutes after booking a profit</h1>")
    w("<div class='sub'>Doc 144, 15 Dec 2026. conductor_alpha = the highest performer of doc 142 (today's four + filter B at 15.0 + rule G + the spot_pb45 filler + Leader rests 45 min after any book's loss + Opening range only with the open). "
      "36 taped days, Rs 1,00,000 to start, all the money in every trade; then 14 and 15 Dec from the live records. Research only: nothing in the system was changed.</div>")
    w("<div class='ok'><b>In short.</b><br>"
      f"1. <b>On the 36 taped days the pause lowers the money sharply at every length.</b> conductor_alpha: {A['all36']['lost']} lost of {A['all36']['trades']}, {m(A['all36']['end_rs'])}. "
      f"With a 5-minute pause: {a5['all36']['lost']} of {a5['all36']['trades']}, {m(a5['all36']['end_rs'])}. 10 minutes: {a10['all36']['lost']} of {a10['all36']['trades']}, {m(a10['all36']['end_rs'])}. 15 minutes: {a15['all36']['lost']} of {a15['all36']['trades']}, {m(a15['all36']['end_rs'])}.<br>"
      f"2. <b>Why:</b> a winning trade is often followed by another winner on the same side. The 5-minute pause turned away {a5['aw'][0]} losers but {a5['aw'][1]} winners and {a5['aw'][2]} wins of 20 % or more; the 10-minute pause {a10['aw'][0]} losers, {a10['aw'][1]} winners and {a10['aw'][2]} big wins; the 15-minute pause {a15['aw'][0]}, {a15['aw'][1]} and {a15['aw'][2]}.<br>"
      f"3. <b>Losing trades fall only slightly</b> ({A['all36']['lost']} to {a5['all36']['lost']}, {a10['all36']['lost']}, {a15['all36']['lost']}), and the 10 live days are lower too: {rs(A['live10']['end_rs'])} against {rs(a5['live10']['end_rs'])}, {rs(a10['live10']['end_rs'])} and {rs(a15['live10']['end_rs'])}.<br>"
      f"4. <b>On 14 and 15 Dec it would have helped:</b> Rs 1,00,000 becomes {rs(TWO['alpha']['end_rs'])} without the pause, {rs(TWO['all_5']['end_rs'])} with 5 minutes, {rs(TWO['all_10']['end_rs'])} with 10, {rs(TWO['all_15']['end_rs'])} with 15. Two days against thirty-six.<br>"
      "5. Your wording left a choice of who is held back, so three readings are shown: every book; only the book that won; only the other books. All three end below conductor_alpha at every length.</div>")
    w("<h2>Every reading and length</h2><table class='t8'><thead><tr><th class='l'>Version</th>" + HEAD + "</tr></thead><tbody>")
    w(row("conductor_alpha, no pause", "alpha", True))
    for who, lab in (("all", "Every book held back on that side"), ("book", "Only the book that won is held back on that side"), ("others", "Only the other books are held back on that side")):
        for mn in (5, 10, 15, 20, 30):
            w(row(f"{lab}: {mn} min", f"{who}_{mn}", who == "all" and mn in (5, 10, 15)))
    for mn in (5, 10, 15, 20, 30):
        w(row(f"Every book, only after a profit of 3 % or more: {mn} min", f"all_{mn}_3pct"))
    w("</tbody></table><p class='small'>'Booking a profit' = the account closed a trade above its entry price. The pause runs from that trade's exit. L = lakh, cr = crore. Real costs = 0.5 % each side and at most Rs 25 lakh in a trade. A turned-away trade frees the account, so a later signal may be taken instead.</p>")

    cols = [("conductor_alpha", C["alpha"]), ("5-minute pause", C["all_5"]), ("10-minute pause", C["all_10"]), ("15-minute pause", C["all_15"])]
    w("<h2 class='pb'>Every day (every book held back)</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th>" + "".join(f"<th>{l}: day (lost / trades)</th><th>{l}: money at day end</th>" for l, _ in cols) + "</tr></thead><tbody>")
    for i, fd in enumerate(C["alpha"]["day_by_day"]):
        r_ = f"<tr><td class='l d'>{fd['day']}</td><td class='l'>{fd['kind']}{', expiry' if fd['day'] in EXP else ''}</td>"
        for j, (_, c) in enumerate(cols):
            x = c["day_by_day"][i]; same = j == 0 or (x["trades"] == fd["trades"] and abs(x["day_pct"] - fd["day_pct"]) < 0.3)
            r_ += f"<td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])} % <span class='small'>({x['lost']}/{x['trades']})</span>{'' if same else (' &#9650;' if x['day_pct'] > fd['day_pct'] else ' &#9660;')}</td><td>{m(x['money_end'])}</td>"
        w(r_ + "</tr>")
    w("</tbody></table><p class='small'>&#9650; better than conductor_alpha that day, &#9660; worse, no mark = the same trades.</p>")

    for k, lab in (("all_5", "5-minute"), ("all_10", "10-minute"), ("all_15", "15-minute")):
        L = R[k]["aw_list"]
        w(f"<h2 class='pb'>The {lab} pause: every trade it turned away ({len(L)})</h2><table class='t8' style='width:75%'><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>What it made on its own</th></tr></thead><tbody>")
        for r in L:
            w(f"<tr class='{'me' if r['ret_pct'] >= 20 else ''}'><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{r['time']}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td></tr>")
        w("</tbody></table><p class='small'>Shaded: wins of 20 % or more.</p>")

    w("<h2 class='pb'>14 and 15 Dec, trade by trade (from the live records)</h2>")
    for k, lab in (("alpha", "conductor_alpha, no pause"), ("all_5", "5-minute pause"), ("all_10", "10-minute pause"), ("all_15", "15-minute pause")):
        t = TWO[k]
        w(f"<h3>{lab}: {t['lost']} lost of {t['trades']} trades, Rs 1,00,000 becomes {rs(t['end_rs'])}</h3><table class='t8' style='width:90%'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th><th>Money after</th></tr></thead><tbody>")
        prev = None
        for r in t["ledger"]:
            day = r["day"] if r["day"] != prev else ""; prev = r["day"]; sty = " style='border-top:1pt solid #9aa7b8'" if day else ""
            w(f"<tr{sty}><td class='l d'>{day}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td>{float(r['strike']):.0f}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{rs(r['money_after'])}</td></tr>")
        w("</tbody></table>")
        if t["refused"]:
            w("<p class='small'>Turned away by the pause: " + "; ".join(f"{r['day'][-5:]} {r['time']} {bk(r['book'])} {sd(r['side'])} ({p1(r['ret_pct'])} %)" for r in t["refused"]) + ".</p>")
    w("<h2>Notes</h2><ul><li>The 36-day figures use the same toolkit as docs 140 to 143; with no pause the run gives conductor_alpha's figure exactly (Rs 17,618 crore, 79 lost of 227).</li>"
      "<li>14 and 15 Dec are not part of the 36 days on which conductor_alpha's rules were chosen. They are two days, one of them an expiry day.</li>"
      "<li>26 of the 36 days are replays; replay fills are not live fills.</li><li>Files: research/best15dec/afterwin.py, afterwin.json, awcards/.</li></ul></body></html>")
    hp = os.path.join(HERE, "report_aw.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=300)
    print("written", PDF, os.path.getsize(PDF))


if __name__ == "__main__":
    main()
