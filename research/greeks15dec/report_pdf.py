"""15 Dec 2026: docs/138 from study.json, filters.json, placebo.json, own/*.json, feat.pkl.   py -3.13 report_pdf.py"""
import json, os, pickle, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "138_GREEKS_BEFORE_EVERY_TRADE_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout"}
S = json.load(open(os.path.join(HERE, "study.json"))); F = json.load(open(os.path.join(HERE, "filters.json"))); PL = json.load(open(os.path.join(HERE, "placebo.json")))["placebo"]
FE = pickle.load(open(os.path.join(HERE, "feat.pkl"), "rb"))
O = {n: json.load(open(os.path.join(HERE, "own", n + ".json"), encoding="utf-8")) for n in ("four", "slow_decay_p85", "leader_iv_low_p15", "leader_iv_low_p35", "breakeven_low_p15", "dte_high_p75")}
LAB = {"four": "Today, no filter", "slow_decay_p85": "A. Refuse the slowest-decay 15 % (option loses under 0.020 % a minute)", "leader_iv_low_p15": "B. Leader only: refuse when implied volatility is under 14.5",
       "leader_iv_low_p35": "B2. Leader only: refuse when implied volatility is under 16.6", "breakeven_low_p15": "C. Refuse when decay needs under 0.078 index points a minute", "dte_high_p75": "D. Refuse when more than 5.2 days remain to expiry"}
RD = [("delta", "Delta (0 to 1)"), ("gamma_pct", "Gamma: % change in delta for a 0.1 % index move"), ("theta", "Theta: premium points lost a minute"), ("theta_pct_min", "Theta as % of the premium a minute"),
      ("vega", "Vega: points per 1 volatility point"), ("iv", "Implied volatility"), ("skew_iv", "This option's volatility minus the other side's"), ("breakeven_pts_min", "Index points a minute needed to cover decay"),
      ("premium", "Premium"), ("spread_pct", "Bid-ask gap, % of premium"), ("dte", "Days to expiry")]
CH = [("d_delta", "Change in delta"), ("d_gamma_pct", "Change in gamma, %"), ("d_theta_pct", "Change in theta, %"), ("d_iv", "Change in implied volatility, points"),
      ("d_skew", "Change in volatility gap to the other side"), ("d_prem_pct", "Change in premium, %"), ("d_fut", "Index move the trade's way, points"), ("iv_push_pct", "Premium move the index does not explain, %")]
LG = [(10, "10 seconds"), (60, "1 minute"), (300, "5 minutes"), (900, "15 minutes")]
B = {"all": 339132844, "f18": 2588253, "l18": 12813991, "live": 283326, "costs": 14299346}


def m(v):
    v = float(v)
    return ("%.2f cr" % (v / 1e7)) if abs(v) >= 1e7 else (("%.2f L" % (v / 1e5)) if abs(v) >= 1e5 else rs(v))


def p1(v):
    return ("+" if v > 0 else "") + "%.1f" % v


def g(v, n=2):
    return "" if v is None or not np.isfinite(v) else (f"{v:.{n}f}")


def hm(t):
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


def row(label, a, gb):
    if not a:
        return ""
    return (f"<tr><td class='l'>{label}</td><td>{g(a['median_losers'], 3)}</td><td>{g(a['median_winners'], 3)}</td>"
            + "".join(f"<td>{a[k]['lost_pct']:.0f} %</td><td class='{cls(a[k]['avg_ret'])}'>{p1(a[k]['avg_ret'])}</td><td>{a[k]['big_wins']}</td>" for k in ("low", "mid", "high"))
            + f"<td>{a['rank_corr_first18']:+.2f}</td><td>{a['rank_corr_last18']:+.2f}</td><td>{gb['low']['lost_pct']:.0f} % / {gb['high']['lost_pct']:.0f} %</td></tr>")


HEAD = ("<table class='t8'><thead><tr><th class='l'>Reading, just before the signal</th><th>Losers: middle value</th><th>Winners: middle value</th><th>Lowest third: lost</th><th>avg %</th><th>wins 20 %+</th>"
        "<th>Middle third: lost</th><th>avg %</th><th>wins 20 %+</th><th>Highest third: lost</th><th>avg %</th><th>wins 20 %+</th><th>Link with result, first 18 days</th><th>last 18 days</th><th>All 120 books: lost, lowest / highest third</th></tr></thead><tbody>")


def main():
    H = []; w = H.append
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.4pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>The Greeks in the seconds and minutes before every trade</h1>")
    w("<div class='sub'>Doc 138, 15 Dec 2026. Today's system (the four books) on the 36 taped days: 257 trades, 115 lost. For each trade the option's delta, gamma, theta, vega and implied volatility were worked out from the tape "
      "at the last second before the signal, and 10 seconds, 30 seconds, 1, 5 and 15 minutes earlier. The same was done for all 44,177 paper trades of the 120 books. Nothing in the system was changed.</div>")
    nb = sum(o["all36"]["end_rs"] > B["all"] for o in F); both = sum(o["first18"]["end_rs"] > B["f18"] and o["last18"]["end_rs"] > B["l18"] for o in F); more = sum(o["ref_all"][0] > o["ref_all"][1] + o["ref_all"][2] for o in F)
    e = np.array([r[0] for r in PL]); A_, Bq = O["slow_decay_p85"], O["leader_iv_low_p15"]
    w("<div class='ok'><b>The answer in five lines.</b><br>"
      "1. <b>No Greek reading tells a losing trade from a winning one.</b> Just before entry the losers and the winners have almost the same delta (0.56 and 0.56), theta, vega and volatility, and the same changes in them over the last 10 seconds to 15 minutes. "
      "The strongest link of any of the 52 readings with the result is 0.13 on a scale of 0 to 1, and it does not repeat between the first and the second half of the days.<br>"
      f"2. <b>Filters:</b> {len(F)} one-reading filters were tried inside the account. All of them cut losing trades (any refusal does), but only {more} turned away more losers than winners, {nb} ended with more money than today, and {both} did so in both halves of the days. The middle filter ended at Rs 6.6 crore against Rs 33.9 crore today.<br>"
      f"3. <b>One group does improve the capital: slow time decay.</b> Refusing the 15 % of trades whose option was losing the least to time (rule A): {A_['all36']['lost']} lost of {A_['all36']['trades']}, {m(A_['all36']['end_rs'])}; ahead in both halves; live days level ({rs(A_['live10']['end_rs'])}). "
      "It is not a loser pattern: it refused 25 losers and 23 winners, 3 of them wins of 20 % or more. Those trades were simply flat on average, and skipping them left the account free.<br>"
      "4. <b>Slow decay is the calendar, not the Greek.</b> All of rule A's refusals fall on 6 days, the first day or two of the weekly cycle. Trades with 5 to 8 days to expiry: 88 trades, 51 % lost, +0.7 % on average, 4 big wins. Trades on expiry day: 79 trades, 44 % lost, +8.6 %, 19 big wins. Inside one band of days-to-expiry, slow and fast decay do not differ.<br>"
      f"5. <b>The one that fits your question</b> (give away only small winners): Leader only, refuse when implied volatility is under 14.5 (rule B). It turned away 14 losers and 8 winners, none of them 20 % or more: {Bq['all36']['lost']} lost of {Bq['all36']['trades']}, {m(Bq['all36']['end_rs'])}, live {rs(Bq['live10']['end_rs'])}, ahead in both halves. It was found among 624 tries, so treat it as a lead.</div>")

    w("<h2>The leading filters against today</h2><table><thead><tr><th class='l'>Filter</th><th>Lost</th><th>Trades</th><th>All 36 days</th><th>10 live days (lost / trades)</th><th>First 18</th><th>Last 18</th><th>Without 27 Oct, 17 Nov</th><th>Real costs</th><th>Deepest fall</th>"
      "<th>Refused: losers</th><th>Refused: small winners</th><th>Refused: wins of 20 %+</th><th>Days it acted on</th></tr></thead><tbody>")
    for n in ("four", "slow_decay_p85", "leader_iv_low_p15", "leader_iv_low_p35", "breakeven_low_p15", "dte_high_p75"):
        d = O[n]; x, l = d["all36"], d["live10"]; r = d["refused"]
        w(f"<tr class='{'me' if n == 'four' else ''}'><td class='l'><b>{LAB[n]}</b></td><td>{x['lost']}</td><td>{x['trades']}</td><td><b>{m(x['end_rs'])}</b></td><td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td><td>{m(d['first18']['end_rs'])}</td><td>{m(d['last18']['end_rs'])}</td>"
          f"<td>{m(d['no_big_days']['end_rs'])}</td><td>{m(d['real_costs']['end_rs'])}</td><td class='neg'>{x['deepest_fall_pct']:.0f} %</td>"
          + ("<td></td><td></td><td></td><td></td>" if n == "four" else f"<td>{sum(q['ret_pct'] <= 0 for q in r)}</td><td>{sum(0 < q['ret_pct'] < 20 for q in r)}</td><td>{sum(q['ret_pct'] >= 20 for q in r)}</td><td>{len({q['day'] for q in r})}</td>") + "</tr>")
    w("</tbody></table><p class='small'>L = lakh, cr = crore; Rs 1,00,000 start, all the money in every trade. Real costs = 0.5 % each side and at most Rs 25 lakh a trade. A refused trade frees the account, so another signal may be taken in its place; the money figures include that. "
      f"Coin-toss comparison: refusing about the same number of signals at random (120 tries) ended at a middle value of {m(np.median(e))}; {100 * np.mean(e > B['all']):.0f} % of tries beat today, {100 * np.mean(e > 153.17e7):.1f} % beat rule A, and 4 % were ahead in both halves.</p>")

    w("<h2>By days left to expiry</h2><table style='width:75%'><thead><tr><th class='l'>Days to expiry at entry</th><th>Account trades</th><th>On how many days</th><th>Lost</th><th>Average result</th><th>Wins of 20 %+</th><th>All 120 books: trades</th><th>Lost</th><th>Average</th></tr></thead><tbody>")
    acc = [FE[(r["day"], r["book"], round(float(r["t_in"])))] for r in O["four"]["ledger"]]; allf = list(FE.values())
    for lo, hi, nm in ((0, 1, "Expiry day"), (1, 2, "1 day"), (3, 4, "3 days"), (4, 5, "4 days"), (5, 6, "5 days"), (6, 8, "6 to 7 days")):
        a = [f for f in acc if lo <= f["dte"] < hi]; gg = [f for f in allf if lo <= f["dte"] < hi]
        if a:
            av = float(np.mean([f["ret"] for f in a])); ga = float(np.mean([f["ret"] for f in gg]))
            w(f"<tr><td class='l'>{nm}</td><td>{len(a)}</td><td>{len({f['day'] for f in a})}</td><td>{100 * np.mean([f['ret'] <= 0 for f in a]):.0f} %</td><td class='{cls(av)}'>{p1(av)} %</td><td>{sum(f['ret'] >= 20 for f in a)}</td>"
              f"<td>{len(gg):,}</td><td>{100 * np.mean([f['ret'] <= 0 for f in gg]):.0f} %</td><td class='{cls(ga)}'>{ga:+.2f} %</td></tr>")
    w("</tbody></table><p class='small'>Days are calendar days to the weekly expiry (weekends count), so 2 days does not occur. This repeats the 14 Nov lead that the account's edge sits near expiry; across all 120 books the difference is much smaller than in the account.</p>")

    w("<h2 class='pb'>Losers against winners: the Greeks at the last second before the signal (257 account trades)</h2>" + HEAD)
    for k, lab in RD:
        w(row(lab, S["account"][k], S["all_books"][k]))
    w("</tbody></table><p class='small'>How to read: the trades are sorted by the reading and cut into three equal groups. If a reading marked losers, one group would lose far more often than another, in both halves of the days. "
      "'Link with result' runs from -1 to +1; 0 means none. Last column: the same split on all 44,177 paper trades, where every reading sits between 52 % and 57 % lost.</p>")
    for L, nm in LG:
        w(f"<h2 class='{'pb' if L in (10, 300) else ''}'>Losers against winners: how the Greeks changed over the last {nm} before the signal</h2>" + HEAD)
        for k, lab in CH:
            w(row(lab, S["account"][f"{k}_{L}"], S["all_books"][f"{k}_{L}"]))
        w("</tbody></table>")

    w("<h2 class='pb'>Book by book: lost in the lowest third / highest third of each reading</h2><table class='t8'><thead><tr><th class='l'>Reading</th>" + "".join(f"<th>{NICE[b]} ({(S['by_book'][b]['delta'] or {}).get('n', 0)} trades)</th>" for b in NICE) + "</tr></thead><tbody>")
    for k, lab in RD + [(f"{c}_{L}", f"{cl}, last {ln}") for L, ln in ((60, "1 minute"), (300, "5 minutes")) for c, cl in CH]:
        w(f"<tr><td class='l'>{lab}</td>" + "".join((f"<td>{a['low']['lost_pct']:.0f} % / {a['high']['lost_pct']:.0f} %</td>" if (a := S['by_book'][b].get(k)) else "<td>too few</td>") for b in NICE) + "</tr>")
    w("</tbody></table>")

    show = ["slow_decay_p85", "leader_iv_low_p15", "leader_iv_low_p35", "breakeven_low_p15"]
    w("<h2 class='pb'>Every day: the day's result under each filter (%)</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Today: lost / trades</th><th>Today</th>" + "".join(f"<th>{LAB[k]}</th><th>lost / trades</th>" for k in show) + "</tr></thead><tbody>")
    for i, fd in enumerate(O["four"]["day_by_day"]):
        d = fd["day"]; r_ = f"<tr><td class='l d'>{d}</td><td class='l'>{fd['kind']}{', expiry' if d in EXP else ''}</td><td>{fd['lost']} / {fd['trades']}</td><td class='{cls(fd['day_pct'])}'>{p1(fd['day_pct'])}</td>"
        for k in show:
            x = O[k]["day_by_day"][i]; same = x["trades"] == fd["trades"] and abs(x["day_pct"] - fd["day_pct"]) < 0.3
            r_ += f"<td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])}{'' if same else (' &#9650;' if x['day_pct'] > fd['day_pct'] else ' &#9660;')}</td><td>{x['lost']} / {x['trades']}</td>"
        w(r_ + "</tr>")
    w("</tbody></table><p class='small'>&#9650; better than today that day, &#9660; worse, no mark = the same trades.</p>")

    for n in ("slow_decay_p85", "leader_iv_low_p15"):
        w(f"<h2 class='pb'>{LAB[n]}: every trade it turned away</h2><table class='t8' style='width:80%'><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>What it made on its own</th><th>Delta</th><th>Theta, % a minute</th><th>Implied volatility</th><th>Days to expiry</th></tr></thead><tbody>")
        for r in O[n]["refused"]:
            f = next((v for k, v in FE.items() if k[0] == r["day"] and k[1] == r["book"] and hm(v["t_in"])[:2] == r["time"][:2] and abs(v["ret"] - r["ret_pct"]) < 0.06), {})
            w(f"<tr><td class='l d'>{r['day']}</td><td>{r['time']}</td><td class='l'>{NICE.get(r['book'], r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td>"
              f"<td>{g(f.get('delta'))}</td><td>{g(f.get('theta_pct_min'), 3)}</td><td>{g(f.get('iv'), 1)}</td><td>{g(f.get('dte'), 1)}</td></tr>")
        w("</tbody></table>")

    w("<h2 class='pb'>Every trade of today's system with its Greeks just before the signal</h2><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th class='l'>Book</th><th>Side</th><th>Result</th><th>Delta</th><th>Gamma %</th><th>Theta, pts a min</th><th>Theta, % a min</th><th>Vega</th><th>Implied vol</th>"
      "<th>Days to expiry</th><th>Delta change, 1 min</th><th>Vol change, 1 min</th><th>Vol change, 5 min</th><th>Premium change, 1 min %</th><th>Index move, 1 min</th><th>Unexplained premium, 5 min %</th></tr></thead><tbody>")
    prev = None
    for r in O["four"]["ledger"]:
        f = FE[(r["day"], r["book"], round(float(r["t_in"])))]; day = r["day"] if r["day"] != prev else ""; prev = r["day"]; st = " style='border-top:1pt solid #9aa7b8'" if day else ""
        w(f"<tr{st}><td class='l d'>{day}</td><td>{hm(r['t_in'])}</td><td class='l'>{NICE[r['book']]}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{g(f['delta'])}</td><td>{g(f['gamma_pct'], 1)}</td>"
          f"<td>{g(f['theta'], 3)}</td><td>{g(f['theta_pct_min'], 3)}</td><td>{g(f['vega'], 1)}</td><td>{g(f['iv'], 1)}</td><td>{g(f['dte'], 1)}</td><td>{g(f['d_delta_60'], 3)}</td><td>{g(f['d_iv_60'])}</td><td>{g(f['d_iv_300'])}</td>"
          f"<td>{g(f['d_prem_pct_60'], 1)}</td><td>{g(f['d_fut_60'], 1)}</td><td>{g(f['iv_push_pct_300'], 1)}</td></tr>")
    w("</tbody></table>")
    w("<h2>How it was counted, and the limits</h2><ul>"
      "<li><b>Greeks.</b> Black-76 on the tape's forward and the option's mid price, second by second; theta in premium points per trading minute. All 44,177 paper trades had a usable reading. Everything is read at the last second BEFORE the signal, so nothing from after it is used.</li>"
      "<li><b>Filters.</b> 52 readings, refused below the 15th, 25th or 35th percentile or above the 65th, 75th or 85th, for all four books and for the Leader alone: 624 filters, each run inside the account. No combinations of two readings were tried; with this many tries on 257 trades they would only fit the past.</li>"
      "<li><b>Held-back check.</b> The ten best filters chosen on the first 18 days gave 0.03 to 1.32 times today's money on the last 18 (only rule A above 1). Agreement between the halves' rankings is 0.23.</li>"
      "<li><b>Earlier work.</b> This agrees with docs/120 and docs/130 (no entry fact picks winners) and with the 14 Nov expiry lead.</li>"
      "<li><b>Days.</b> 26 of the 36 days are replays; the Breakout book before 2 Dec is a stand-in. Two days (27 Oct, 17 Nov) carry most totals.</li>"
      "<li>Files: research/greeks15dec (feat.py, study.py, filters.py, check.py; study.json, filters.json, own/).</li></ul></body></html>")
    hp = os.path.join(HERE, "report.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=240)
    print("written", PDF, os.path.getsize(PDF))


if __name__ == "__main__":
    main()
