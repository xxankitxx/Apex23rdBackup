"""15 Dec 2026: docs/142, every trade of the highest performer (B + G + filler + Leader-45 + Opening range with the open + B line 15.0).
Reads own/pb45_fill_L45_ORopen_line15.json, cards/four.json, own/BG.json.   py -3.13 research/best15dec/report_top.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "142_HIGHEST_PERFORMER_EVERY_TRADE_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout", "spot_pb45": "FILLER spot_pb45"}
J = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
T, F, BG = J("own", "pb45_fill_L45_ORopen_line15.json"), J("cards", "four.json"), J("own", "BG.json"); V = J("verify2.json")["pb45_fill_L45_ORopen_line15"]
WHY = {"all rest": "Rule G: a family lost twice running, all books rest 30 min", "Leader rests": "Rule G: Leader rests 60 min on the side it lost", "B": "Filter B: Leader's option volatility under 15.0",
       "Leader rests after any loss": "Leader rests 45 min after any book's loss on that side", "Opening range against the open": "Opening range only on the open's side"}


def m(v):
    v = float(v)
    return ("%s cr" % (f"{v / 1e7:,.0f}" if abs(v) >= 1e10 else "%.2f" % (v / 1e7))) if abs(v) >= 1e7 else (("%.2f L" % (v / 1e5)) if abs(v) >= 1e5 else rs(v))


p1 = lambda v: ("+" if v > 0 else "") + "%.1f" % v
bk = lambda b: NICE.get(b, b)
sd = lambda s: "call" if s == "CE" else "put"


def hm(t):
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


def main():
    H = []; w = H.append; a, l = T["all36"], T["live10"]; L = T["ledger"]; fa, ba = F["all36"], BG["all36"]
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.6pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>The highest performer: every trade</h1>")
    w("<div class='sub'>Doc 142, 15 Dec 2026. 36 taped days, 21 Oct to 11 Dec 2026 (26 replays, 10 live). Rs 1,00,000 to start, all the money in every trade, carried trade to trade and day to day. Research only: nothing in the system was changed.</div>")
    big = sum(r["ret_pct"] >= 20 for r in L); wins = [r["ret_pct"] for r in L if r["ret_pct"] > 0]; los = [r["ret_pct"] for r in L if r["ret_pct"] <= 0]
    w("<div class='ok'><b>What this is.</b> Today's four books, with five rules added: filter B at a line of 15.0, rule G, the spot_pb45 filler, the Leader resting 45 minutes after any book's loss, and the Opening range trading only on the open's side.<br>"
      f"<b>Result:</b> {a['lost']} lost of {a['trades']} trades, <b>{rs(a['end_rs'])}</b> ({m(a['end_rs'])}). Today's four: {fa['lost']} of {fa['trades']}, {m(fa['end_rs'])}. Plain B + G: {ba['lost']} of {ba['trades']}, {m(ba['end_rs'])}.<br>"
      f"<b>10 live days:</b> {rs(l['end_rs'])} ({l['lost']} lost of {l['trades']}). <b>With real costs:</b> {m(T['real_costs']['end_rs'])} on 36 days, {rs(T['real_costs_live10']['end_rs'])} on the live days. "
      f"First 18 days {m(T['first18']['end_rs'])}, last 18 {m(T['last18']['end_rs'])}, without 27 Oct and 17 Nov {m(T['no_big_days']['end_rs'])}. Deepest fall {a['deepest_fall_pct']:.0f} %, worst day {a['worst_day_pct']:.0f} %; {a['up_days']} days up, {a['down_days']} down.<br>"
      f"<b>The trades:</b> {len(wins)} won, average {p1(sum(wins) / len(wins))} %; {len(los)} lost, average {p1(sum(los) / len(los))} %; {big} gained 20 % or more. "
      f"<b>Turned away:</b> {V['refused'][0]} losers, {V['refused'][1]} winners under 20 % and {V['refused'][2]} of 20 % or more.<br>"
      "<b>Keep in mind:</b> this stacks rules that were each chosen on these same 36 days, so it is the best case on these days, not an estimate.</div>")
    w("<h2>The rules, exactly as counted</h2><ul>"
      "<li><b>Filter B:</b> the Leader takes no trade when its option's implied volatility one second before the signal is under 15.0.</li>"
      "<li><b>Rule G:</b> (1) after a losing Leader trade the Leader takes no trade on that side for 60 minutes; (2) when one family loses twice running, every book rests 30 minutes.</li>"
      "<li><b>Filler:</b> spot_pb45 may trade only in the 60 minutes after a losing Leader trade, on the side that lost.</li>"
      "<li><b>Leader-45:</b> the Leader takes no trade on a side for 45 minutes after any book of the account has lost on that side.</li>"
      "<li><b>Opening range with the open:</b> the Opening range book takes a call only with the index above the day's open, a put only below it.</li></ul>")
    byb = {}
    for r in L:
        c = byb.setdefault(r["book"], [0, 0, 0, 0.0, 0]); c[0] += 1; c[1] += r["ret_pct"] <= 0; c[2] += r["ret_pct"] >= 20; c[3] += r["ret_pct"]; c[4] += r["pnl_rs"]
    w("<h2>By book</h2><table class='t8' style='width:70%'><thead><tr><th class='l'>Book</th><th>Trades</th><th>Lost</th><th>Wins of 20 %+</th><th>Average result</th><th>Profit or loss, rupees</th></tr></thead><tbody>")
    for b, c in sorted(byb.items(), key=lambda z: -z[1][0]):
        w(f"<tr><td class='l'>{bk(b)}</td><td>{c[0]}</td><td>{c[1]}</td><td>{c[2]}</td><td class='{cls(c[3])}'>{p1(c[3] / c[0])} %</td><td class='{cls(c[4])}'>{rs(c[4])}</td></tr>")
    w("</tbody></table>")

    w("<h2 class='pb'>Every day</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Lost</th><th>Trades</th><th class='l'>Books that traded</th><th>Day</th><th>Money at day end</th><th>Today's four: lost / trades</th><th>Today's four: day</th><th>Today's four: money</th><th>B + G: lost / trades</th><th>B + G: day</th><th>B + G: money</th></tr></thead><tbody>")
    for x, y, z in zip(T["day_by_day"], F["day_by_day"], BG["day_by_day"]):
        bks = ", ".join(f"{bk(b)} {c}" for b, c in sorted(x["books"].items(), key=lambda q: -q[1]))
        w(f"<tr><td class='l d'>{x['day']}</td><td class='l'>{x['kind']}{', expiry' if x['day'] in EXP else ''}</td><td>{x['lost']}</td><td>{x['trades']}</td><td class='l'>{bks}</td><td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])} %</td><td>{rs(x['money_end'])}</td>"
          f"<td>{y['lost']} / {y['trades']}</td><td class='{cls(y['day_pct'])}'>{p1(y['day_pct'])} %</td><td>{m(y['money_end'])}</td><td>{z['lost']} / {z['trades']}</td><td class='{cls(z['day_pct'])}'>{p1(z['day_pct'])} %</td><td>{m(z['money_end'])}</td></tr>")
    w("</tbody></table>")

    w(f"<h2 class='pb'>Every trade ({len(L)})</h2><table class='t8'><thead><tr><th>No.</th><th class='l'>Day</th><th>In</th><th>Out</th><th>Minutes held</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th><th>Lots</th><th>Profit or loss</th><th>Money after</th></tr></thead><tbody>")
    prev = None
    for i, r in enumerate(L, 1):
        day = (r["day"] + (" (expiry)" if r["day"] in EXP else "")) if r["day"] != prev else ""; prev = r["day"]; sty = " style='border-top:1pt solid #9aa7b8'" if day else ""
        w(f"<tr{sty} class='{'me' if r['book'] == 'spot_pb45' else ''}'><td>{i}</td><td class='l d'>{day}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td>{(r['t_out'] - r['t_in']) / 60:.0f}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td>{float(r['strike']):.0f}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td>"
          f"<td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{r['lots']}</td><td class='{cls(r['pnl_rs'])}'>{rs(r['pnl_rs'])}</td><td>{rs(r['money_after'])}</td></tr>")
    w("</tbody></table><p class='small'>Shaded rows are the filler's trades. Lots are of 65; the money is carried whole from trade to trade.</p>")

    rf = T["refused"]
    w(f"<h2 class='pb'>Every trade the rules turned away ({len(rf)})</h2><table class='t8' style='width:88%'><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>What it made on its own</th><th class='l'>Turned away by</th></tr></thead><tbody>")
    for r in rf:
        w(f"<tr><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{r['time']}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td class='l'>{WHY.get(r['rule'], r['rule'])}</td></tr>")
    w("</tbody></table><p class='small'>A turned-away trade frees the account, so another signal may be taken in its place. Signals of the filler outside its window are not listed.</p>"
      "<p class='small'>Limits: 26 of the 36 days are replays, and replay fills are not live fills. The Breakout's trades before 2 Dec are rebuilt from the tape. Real costs = 0.5 % each side and at most Rs 25 lakh in a trade. Files: research/best15dec/own/pb45_fill_L45_ORopen_line15.json.</p></body></html>")
    hp = os.path.join(HERE, "report_top.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=300)
    print("written", PDF, os.path.getsize(PDF), len(L), len(rf), sorted({r["rule"] for r in rf}))


if __name__ == "__main__":
    main()
