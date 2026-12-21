"""15 Dec 2026: docs/146 from summit38.json.   py -3.13 research/best15dec/report_summit.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "146_CONDUCTOR_SUMMIT_FULL_REPORT_38_DAYS_ONE_LAKH_A_DAY_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08", "2026-12-15")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout", "spot_pb45": "Filler"}
R = json.load(open(os.path.join(HERE, "summit38.json"), encoding="utf-8")); S = R["conductor_summit"]
LIVE = {d["day"] for d in S["refill"]["days"][-12:]}
p1 = lambda v: ("+" if v > 0 else "") + "%.1f" % v
bk = lambda b: NICE.get(b, b)
sd = lambda s: "call" if s == "CE" else "put"


def big(v):
    v = float(v)
    return ("Rs %s cr" % f"{v / 1e7:,.0f}") if abs(v) >= 1e9 else (("Rs %.2f cr" % (v / 1e7)) if abs(v) >= 1e7 else rs(v))


def sg(v):
    return ("+" if v > 0 else "-" if v < 0 else "") + rs(abs(v))


def hm(t):
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


def main():
    H = []; w = H.append; c, cc, k = S["refill"], S["refill_costs"], S["carry"]
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.3pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>conductor_summit: full report on 38 days, with not more than Rs 1,00,000 at the start of any day</h1>")
    w("<div class='sub'>Doc 146, 15 Dec 2026. 36 taped days (21 Oct to 11 Dec) plus 14 and 15 Dec from the live records. One trade at a time, all the day's money in every trade, whole lots of 65. Research only: conductor_summit is not in the system and nothing was changed.</div>")
    w("<div class='ok'><b>In short.</b><br>"
      f"1. <b>With at most Rs 1,00,000 each morning, Rs 1,00,000 becomes {rs(c['end_total'])} in 38 days</b>: {c['lost']} lost of {c['trades']} trades, {c['up_days']} days up, {c['down_days']} down, {c['flat_days']} with no change. "
      f"Every morning starts with Rs 1,00,000 whenever the total capital is Rs 1,00,000 or more, whatever happened the day before; the rest of the capital stays aside. A day starts with less only when the total capital itself is under Rs 1,00,000.<br>"
      f"2. With real costs of 0.5 % on each side, {rs(cc['end_total'])}.<br>"
      f"3. Two mornings started under Rs 1,00,000, 22 and 23 Oct (the smallest {rs(c['lowest_start'])}), because the first day lost and the total capital itself was still under Rs 1,00,000. The worst day lost {rs(abs(c['worst_day']['day_rs']))} ({c['worst_day']['day']}); the best made {rs(c['best_day']['day_rs'])} ({c['best_day']['day']}).<br>"
      f"4. The same rule on the others: conductor_alpha {rs(R['conductor_alpha']['refill']['end_total'])}, today's four {rs(R[chr(116) + 'oday' + chr(39) + 's four']['refill']['end_total'])}, c20_9y alone {rs(R['c20_9y alone']['refill']['end_total'])}.<br>"
      f"5. With all the money carried from day to day instead, the 38 days give {big(k['end_total'])}. That figure is compounding; the one-lakh-a-day figure shows what the trades themselves earned.<br>"
      "6. The rules were chosen in hindsight on the 36 taped days. 14 and 15 Dec are the only two days they had not seen.</div>")
    w("<h2>What conductor_summit is</h2><p class='small'>Books: Leader (ts_c20_9y), Opening range (spot_orb45), Pullback (apex_edge), Breakout (noise_brk), Filler (spot_pb45).</p><table class='t8' style='width:96%'><thead><tr><th>#</th><th class='l'>Rule</th><th class='l'>From</th></tr></thead><tbody>")
    for i, (a, b) in enumerate([
            ("Leader refused when its option's volatility one second before the signal is under 15.0", "conductor_alpha"),
            ("After a losing Leader trade the Leader takes no trade on that side for 60 minutes; one family losing twice running rests every book for 30 minutes", "conductor_alpha"),
            ("Filler trades only within 60 minutes after a losing Leader trade, on that side", "conductor_alpha"),
            ("Leader takes no trade on a side for 45 minutes after any book's loss on that side", "conductor_alpha"),
            ("Opening range takes a call only above the day's open, a put only below", "conductor_alpha"),
            ("Leader and Breakout refused when two thirds or more of other books' trades on that side that finished in the last hour won (10 or more finished)", "agent 3"),
            ("Pullback refused when 22 or more other books' trades on that side finished at a loss in the last 15 minutes", "agent 3"),
            ("Breakout off from 09:45 when the first 30 minutes' range is under half the average day range of the last five days", "agent 5"),
            ("Breakout refused on a 9+ point one-minute jump while still 27+ points short of its 15-minute extreme", "agent 1"),
            ("Breakout does not re-enter a contract below the price the account last sold it at that day", "agent 2"),
            ("Pullback refused when the future has moved 25+ points against the trade in the last 15 minutes", "agent 1"),
            ("Leader takes no put from 14:00", "agent 2"),
            ("Leader takes no call in the top tenth of the day's range so far", "agent 1"),
            ("Trades entered from 14:00: from minute 5, sold the first second the bid is 3 % or more over entry", "agent 4")], 1):
        w(f"<tr><td>{i}</td><td class='l'>{a}</td><td class='l'>{b}</td></tr>")
    w("</tbody></table>")
    w("<h2>The money, beside the others (38 days)</h2><table class='t8'><thead><tr><th class='l'>Account</th><th>Lost</th><th>Trades</th><th>Rs 1,00,000 each morning</th><th>Days up / down</th><th>Smallest morning money</th><th>With real costs</th><th>All money carried</th></tr></thead><tbody>")
    for nm, o in R.items():
        w(f"<tr class='{'me' if nm == 'conductor_summit' else ''}'><td class='l'><b>{nm}</b></td><td>{o['refill']['lost']}</td><td>{o['refill']['trades']}</td><td><b>{rs(o['refill']['end_total'])}</b></td><td>{o['refill']['up_days']} / {o['refill']['down_days']}</td><td>{rs(o['refill']['lowest_start'])}</td>"
          f"<td>{rs(o['refill_costs']['end_total'])}</td><td>{big(o['carry']['end_total'])}</td></tr>")
    w("</tbody></table><p class='small'>All figures include the Rs 1,00,000 you started with. Real costs = 0.5 % of the trade value on entry and on exit. c20_9y alone = that book's own paper record. "
      "A smallest morning money under Rs 1,00,000 means the account's total capital was below Rs 1,00,000 at that point.</p>")
    w("<h3>conductor_summit by book (38 days)</h3><table class='t8' style='width:55%'><thead><tr><th class='l'>Book</th><th>Lost</th><th>Trades</th><th>Sum of trade results</th></tr></thead><tbody>")
    for b, v in sorted(S["books"].items(), key=lambda x: -x[1][0]):
        w(f"<tr><td class='l'>{bk(b)}</td><td>{v[1]}</td><td>{v[0]}</td><td class='{cls(v[2])}'>{p1(v[2])} %</td></tr>")
    w("</tbody></table>")
    w("<h2 class='pb'>Every day: Rs 1,00,000 each morning</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Morning money</th><th>Lost</th><th>Trades</th><th>Day result</th><th>Day %</th><th>Evening money</th><th>Capital kept aside</th><th>Total capital</th><th>All money carried</th></tr></thead><tbody>")
    for a, d in zip(c["days"], k["days"]):
        kind = ("live" if a["day"] in LIVE else "replay") + (", expiry" if a["day"] in EXP else "") + (", not seen by the rules" if a["day"] >= "2026-12-14" else "")
        w(f"<tr><td class='l d'>{a['day']}</td><td class='l'>{kind}</td><td>{rs(a['start'])}</td><td>{a['lost']}</td><td>{a['trades']}</td><td class='{cls(a['day_rs'])}'>{sg(a['day_rs'])}</td><td class='{cls(a['day_pct'])}'>{p1(a['day_pct'])} %</td>"
          f"<td>{rs(a['end'])}</td><td>{rs(a['aside'])}</td><td><b>{rs(a['total'])}</b></td><td>{big(d['total'])}</td></tr>")
    w("</tbody></table><p class='small'>Capital kept aside = everything above the Rs 1,00,000 in play that day. Total capital = evening money + capital kept aside.</p>")
    w(f"<h2 class='pb'>Every trade ({c['trades']}; {c['lost']} lost), Rs 1,00,000 each morning</h2><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th>Min</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th><th>Lots</th><th>Profit / loss</th><th>Day's money after</th><th>Total after</th></tr></thead><tbody>")
    prev = None
    for r in c["rows"]:
        day = r["day"] if r["day"] != prev else ""; prev = r["day"]; sty = " style='border-top:1pt solid #9aa7b8'" if day else ""
        w(f"<tr{sty}><td class='l d'>{day}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td>{(float(r['t_out']) - float(r['t_in'])) / 60:.0f}</td><td class='l'>{bk(r['book'])}{' *' if r.get('reason') == 'LATE_TAKE' else ''}</td><td>{sd(r['side'])}</td><td>{float(r['strike']):.0f}</td>"
          f"<td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{r['lots']}</td><td class='{cls(r['pnl_rs'])}'>{sg(r['pnl_rs'])}</td><td>{rs(r['pot_after'])}</td><td>{rs(r['total_after'])}</td></tr>")
    w("</tbody></table><p class='small'>* sold by the 14:00 exit rule (rule 14).</p>")
    L = S["refused"]; lo = sum(r["ret_pct"] <= 0 for r in L); bg = sum(r["ret_pct"] >= 20 for r in L)
    w(f"<h2 class='pb'>Every trade the rules turned away ({len(L)}: {lo} losers, {len(L) - lo - bg} winners under 20 %, {bg} of 20 % or more)</h2><table class='t8' style='width:90%'><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>What it made on its own</th><th class='l'>Rule</th></tr></thead><tbody>")
    for r in L:
        w(f"<tr class='{'me' if r['ret_pct'] >= 20 else ''}'><td class='l d'>{r['day']}</td><td>{r['time']}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td class='l'>{r['rule']}</td></tr>")
    w("</tbody></table><p class='small'>Shaded: 20 % or more. Includes the refusals by conductor_alpha's own rules. A turned-away trade frees the account, so a later signal may have been taken in its place.</p>")
    w("<h2>Notes</h2><ul><li>26 of the 38 days are replays; replay fills are not live fills. 12 days are from the live paper records.</li>"
      "<li>The fourteen rules were chosen by looking at the first 36 days, out of several thousand tried. Expect less on new days. 14 and 15 Dec were not used to choose anything.</li>"
      "<li>Whole lots of 65 only: money that does not make a full lot stays idle in that trade.</li>"
      "<li>Files: research/best15dec/summit.py, summit38.json, rebuild3.py (the rules).</li></ul></body></html>")
    hp = os.path.join(HERE, "report_summit.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=300)
    print("written", PDF, os.path.getsize(PDF)); print(len(L), lo, bg, sorted(LIVE)[0])


if __name__ == "__main__":
    main()
