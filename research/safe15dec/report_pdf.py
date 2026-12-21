"""15 Dec 2026: docs/136 from result.json and live_<scenario>.json.   py -3.13 research/safe15dec/report_pdf.py  (reads JSON only)"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "136_THREE_SAFETY_RULES_ON_EVERY_BOOK_AND_ACCOUNT_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout"}
R = json.load(open(os.path.join(HERE, "result.json"), encoding="utf-8"))
SC = [a for a, _ in R["scenarios"]]
L = {sn: json.load(open(os.path.join(HERE, f"live_{sn}.json"), encoding="utf-8")) for sn in SC}
LAB = {"base": "Today, no new rule", "R1": "Rule 1 as you wrote it", "R1_exit_only": "Rule 1, the stop alone", "R1b": "Rule 1, other reading",
       "R2": "Rule 2, plain", "R2b": "Rule 2 with 'stronger' exception", "R3": "Rule 3, any side", "R3b": "Rule 3, side that lost",
       "ALL": "All three rules", "ALL_strict": "All three, rule 2 plain", "X1": "Extra 1: stop at entry from +5 %", "X2": "Extra 2: pause after 2 losses",
       "ALL_plus": "All three + extras 1, 2", "X3": "Extra 3: stop at entry after +10 %", "SAFE": "Rule 3 (side) + extra 2", "SAFE_plus": "Rule 3 (side) + extras 2, 3"}
WHAT = {"R1": "At +10 % the stop is +5 %; at +15 % it is +10 %; and so on in steps of 5. After a ladder exit, for 30 minutes, the next trade is not given on the other side until the option has fallen back to its entry price.",
        "R1_exit_only": "The same ladder stop, without the 30-minute hold on the other side.",
        "R1b": "Another way to read 'TSL at 5 %': once +10 % was seen, the stop is 5 % under the highest price so far. Same 30-minute hold.",
        "R2": "After a trade booked with a profit, no new trade on the same side for 15 minutes. No exception.",
        "R2b": "Same, but a new same-side trade is allowed when it is stronger: its strength score is higher than the last one's AND the future has moved further that way than at the last signal.",
        "R3": "After a losing trade, that book and its family give no trade for 60 minutes, on either side.",
        "R3b": "After a losing trade, that book and its family give no trade ON THE SIDE THAT LOST for 60 minutes. The other side stays open.",
        "ALL": "Rule 1 as written + rule 2 with the exception + rule 3 on either side.", "ALL_strict": "Rule 1 + rule 2 with no exception + rule 3 on either side.",
        "X1": "Mine: rule 1 with one earlier step: from +5 % the stop is the entry price.", "X2": "Mine: after two losing trades in a row (any books) the account takes nothing for 30 minutes.",
        "ALL_plus": "All three rules with extras 1 and 2.", "X3": "Mine: once +10 % was seen the stop is the entry price and stays there. No further trailing.",
        "SAFE": "Rule 3 on the side that lost, with extra 2.", "SAFE_plus": "Rule 3 on the side that lost, with extras 2 and 3."}


def m(v):
    v = float(v)
    return ("%.2f cr" % (v / 1e7)) if abs(v) >= 1e7 else (("%.2f L" % (v / 1e5)) if abs(v) >= 1e5 else rs(v))


def p1(v):
    return ("+" if v > 0 else "") + "%.1f" % v


def hm(r, k):
    if r.get(k):
        return str(r[k])[:5]
    t = r.get("t_in" if k == "in" else "t_out")
    if t is None:
        return ""
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


def bk(b):
    return NICE.get(b, b)


def books(d):
    return ", ".join(f"{bk(b)} {n}" for b, n in sorted(d.items(), key=lambda x: -x[1]))


def wl(v):
    return f"{v[1]} losers, {v[0]} winners" if v else "none"


def main():
    A = R["accounts"]; C = A["conductor"]; B = R["books"]; base = C["base"]; H = []; w = H.append
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.6pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>Three safety rules, tested on every book and every account</h1>")
    w("<div class='sub'>Doc 136, 15 Dec 2026. The 36 taped days (21 Oct to 11 Dec 2026), the live conductor, all 32 shadow conductor accounts and all 120 books. Rs 1,00,000 to start, "
      "all the money in every trade, carried trade to trade and day to day. Option prices second by second from the tapes. Nothing in the system was changed.</div>")
    t1, t3, t3b = R["tsl"]["conductor"]["R1"], R["blocked"]["conductor"]["R3"].get("rule 3"), R["blocked"]["conductor"]["R3b"].get("rule 3")
    w("<div class='ok'><b>The answer in five lines (live conductor, 36 days).</b><br>"
      f"1. <b>Rule 1, the trailing stop, loses fewer trades but most of the money.</b> Losing trades fall from {base['all36']['lost']} to {C['R1']['all36']['lost']}; the account ends at {m(C['R1']['all36']['end_rs'])} against {m(base['all36']['end_rs'])}. "
      f"The stop sold {t1['n']} trades early: {t1['better']} at a better price than the book's own exit, {t1['worse']} at a worse one, and the worse ones were the big winners.<br>"
      f"2. <b>Rule 2, no same side for 15 minutes after a profit, costs money.</b> {m(C['R2']['all36']['end_rs'])} plain, {m(C['R2b']['all36']['end_rs'])} with the 'stronger signal' exception. It turns away more winners than losers.<br>"
      f"3. <b>Rule 3, the 60-minute rest after a loss, is the one that helps.</b> As you wrote it (either side): {C['R3']['all36']['lost']} lost of {C['R3']['all36']['trades']}, {m(C['R3']['all36']['end_rs'])}, deepest fall {C['R3']['all36']['deepest_fall_pct']:.0f} % against {base['all36']['deepest_fall_pct']:.0f} %. "
      f"Resting only the side that lost: {C['R3b']['all36']['lost']} lost of {C['R3b']['all36']['trades']}, {m(C['R3b']['all36']['end_rs'])}, and better on the 10 live days too ({rs(C['R3b']['live10']['end_rs'])} against {rs(base['live10']['end_rs'])}).<br>"
      f"4. <b>All three together: {C['ALL']['all36']['lost']} lost of {C['ALL']['all36']['trades']} trades, {m(C['ALL']['all36']['end_rs'])}.</b> The fewest losing trades of any setting, against {m(base['all36']['end_rs'])} today, because rule 1 is in it.<br>"
      "5. These are your numbers (10 / 5, 15 minutes, 60 minutes), not ones searched for, which is in their favour. They are still tested on the same 36 days, 26 of them replays.</div>")

    w("<h2>The live conductor under each rule</h2>")
    w("<table><thead><tr><th class='l'>Setting</th><th>Lost</th><th>Trades</th><th>All 36 days</th><th>10 live days (lost / trades)</th><th>First 18</th><th>Last 18</th><th>Real costs, 36 days</th><th>Real costs, live</th>"
      "<th>Without 27 Oct, 17 Nov</th><th>Deepest fall</th><th>Worst day</th><th>Losing days</th><th>Days better / worse</th></tr></thead><tbody>")
    for sn in SC:
        a = C[sn]; x, l = a["all36"], a["live10"]
        w(f"<tr class='{'me' if sn == 'base' else ''}'><td class='l'><b>{LAB[sn]}</b></td><td>{x['lost']}</td><td>{x['trades']}</td><td><b>{m(x['end_rs'])}</b></td><td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td>"
          f"<td>{m(a['first18']['end_rs'])}</td><td>{m(a['last18']['end_rs'])}</td><td>{m(a['real_costs']['end_rs'])}</td><td>{rs(a['real_costs_live10']['end_rs'])}</td><td>{m(a['no_big_days']['end_rs'])}</td>"
          f"<td class='neg'>{x['deepest_fall_pct']:.0f} %</td><td class='neg'>{x['worst_day_pct']:.0f} %</td><td>{x['down_days']}</td><td>{'' if sn == 'base' else str(a['days_better_than_four']) + ' / ' + str(a['days_worse_than_four'])}</td></tr>")
    c9 = B["c20_9y"]
    for sn in ("base", "ALL", "R3b"):
        x = c9[sn]
        w(f"<tr><td class='l'>c20_9y alone, {LAB[sn].lower()}</td><td>{x['lost']}</td><td>{x['trades']}</td><td>{m(x['end_rs'])}</td><td>{rs(x['live_rs'])} ({x['live_lost']} / {x['live_trades']})</td><td></td><td></td><td>{m(x['costs_rs'])}</td>"
          f"<td></td><td></td><td class='neg'>{x['fall']:.0f} %</td><td></td><td></td><td></td></tr>")
    w("</tbody></table><p class='small'>L = lakh, cr = crore. Each column starts again from Rs 1,00,000. Real costs = 0.5 % on each side and at most Rs 25 lakh in one trade. A trade sold exactly at its entry price counts as lost, "
      "which is why the 'stop at entry' settings show MORE losing trades. The 10 live days sit inside the last 18.</p>")
    w("<h2>The rules, as tested</h2><table><thead><tr><th class='l'>Setting</th><th class='l'>What the account does</th><th class='l'>Trades the rule refused (their own result)</th><th class='l'>Ladder exits</th></tr></thead><tbody>")
    for sn in SC[1:]:
        blk = R["blocked"]["conductor"][sn]; t = R["tsl"]["conductor"][sn]
        bt = "; ".join(f"{k}: {wl(v)}" for k, v in blk.items()) or "none"
        tt = f"{t['n']} trades sold by the stop: {t['better']} better than the book's own exit, {t['worse']} worse; in all {p1(t['sum_pct_points'])} % points" if t["n"] else ""
        w(f"<tr><td class='l'><b>{LAB[sn]}</b></td><td class='l'>{WHAT[sn]}</td><td class='l'>{bt}</td><td class='l'>{tt}</td></tr>")
    w("</tbody></table>")
    w("<p class='small'><b>Where I had to choose a reading.</b> Rule 1: 'TSL at 5 %' is tested both as a ladder (stop at +5 %, then +10 %, ...) and as 5 % under the highest price. "
      "Rule 2: 'a stronger reason and a higher probability' has no proven measure in the system (docs/130: entry numbers do not pick winners), so the exception uses the signal's strength score and the future's move; the plain version is beside it. "
      "Rule 3: you wrote of a CE that lost; it is tested for both sides, once resting the family on either side and once only on the side that lost. Families: Leader (every c20_9 book), Pullback (apex_edge, edge_), Opening range (spot_orb), Fade, Forecast (p02_, p05_), t28, Control; every other book is its own family.</p>")

    # why rule 1 costs: biggest cuts
    led = L["R1"]["ledger"]; cuts = sorted([r for r in led if r.get("ladder")], key=lambda r: (r["exit"] - r["own_exit"]) / r["entry"])
    w("<h2 class='pb'>Rule 1 in the live conductor: the trades the stop changed most</h2><p>The stop does what you want on small trades: it keeps +5 % or +10 % that would otherwise have gone. "
      "The cost is on the few trades that run far. The account's money comes mostly from those.</p>")
    for title, rows in (("The 15 trades where the stop cost most", cuts[:15]), ("The 15 trades where the stop helped most", cuts[::-1][:15])):
        w(f"<p><b>{title}</b></p><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Sold by the stop</th><th class='l'>Book</th><th>Side</th><th>Entry</th><th>Sold at</th><th>With the stop</th><th>Book's own exit price</th><th>Without the stop</th><th>Difference</th></tr></thead><tbody>")
        for r in rows:
            own = 100.0 * (r["own_exit"] / r["entry"] - 1.0)
            w(f"<tr><td class='l d'>{r['day']}</td><td>{hm(r, 'in')}</td><td>{hm(r, 'out')}</td><td class='l'>{bk(r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td>"
              f"<td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{r['own_exit']:.2f}</td><td class='{cls(own)}'>{p1(own)} %</td><td class='{cls(r['ret_pct'] - own)}'>{p1(r['ret_pct'] - own)}</td></tr>")
        w("</tbody></table>")

    show = ["R1", "R2b", "R3", "R3b", "ALL", "X2", "SAFE"]
    for title, fld, fmt in (("Every day in the live conductor: the day's result under each rule (%)", "day_pct", None), ("Every day in the live conductor: money at the end of the day under each rule", "money_end", m)):
        w(f"<h2 class='pb'>{title}</h2><table><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Today, no new rule</th>" + "".join(f"<th>{LAB[k]}</th>" for k in show) + "</tr></thead><tbody>")
        for i, fd in enumerate(L["base"]["day_by_day"]):
            d = fd["day"]; row = f"<tr><td class='l d'>{d}</td><td class='l'>{fd['kind']}{', expiry' if d in EXP else ''}</td>"
            for k in ["base"] + show:
                v = L[k]["day_by_day"][i][fld]
                if fmt:
                    row += f"<td class='{'me' if k == 'base' else ''}'>{fmt(v)}</td>"
                else:
                    fv = fd["day_pct"]; mark = "" if k == "base" or abs(v - fv) < 0.05 else (" &#9650;" if v > fv else " &#9660;")
                    row += f"<td class='{cls(v)}'>{p1(v)}{mark}</td>"
            w(row + "</tr>")
        w("</tbody></table>")
        if not fmt:
            w("<p class='small'>&#9650; better than today's account that day, &#9660; worse, no mark = the same.</p>")

    for sn in ("ALL", "R3", "R3b", "R1"):
        d = L[sn]; a, l = d["all36"], d["live10"]
        w(f"<h2 class='pb'>{LAB[sn]}: every day</h2><p><b>What it does.</b> {WHAT[sn]}</p><p><b>Result.</b> {a['lost']} lost of {a['trades']} trades, {rs(a['end_rs'])} after 36 days against {rs(base['all36']['end_rs'])} "
          f"({base['all36']['lost']} lost of {base['all36']['trades']}). Live days: {rs(l['end_rs'])} ({l['lost']} lost of {l['trades']}) against {rs(base['live10']['end_rs'])} ({base['live10']['lost']} of {base['live10']['trades']}).</p>")
        w("<table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Lost</th><th>Trades</th><th class='l'>Books that traded</th><th>Day</th><th>Money at day end</th><th>Today: lost / trades</th><th>Today: day</th><th>Today: money at day end</th></tr></thead><tbody>")
        for x, y in zip(d["day_by_day"], L["base"]["day_by_day"]):
            w(f"<tr><td class='l d'>{x['day']}</td><td class='l'>{x['kind']}{', expiry' if x['day'] in EXP else ''}</td><td>{x['lost']}</td><td>{x['trades']}</td><td class='l'>{books(x['books'])}</td>"
              f"<td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])} %</td><td>{rs(x['money_end'])}</td><td>{y['lost']} / {y['trades']}</td><td class='{cls(y['day_pct'])}'>{p1(y['day_pct'])} %</td><td>{rs(y['money_end'])}</td></tr>")
        w("</tbody></table>")

    for sn in ("R3", "R3b", "R2", "X2"):
        rows = L[sn].get("refused") or []
        w(f"<h2 class='{'pb' if sn == 'R3' else ''}'>{LAB[sn]}: every trade the rule turned away in the live conductor</h2><table class='t8' style='width:60%'><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>What that trade made on its own</th></tr></thead><tbody>")
        for r in rows:
            w(f"<tr><td class='l d'>{r['day']}</td><td>{r['time']}</td><td class='l'>{bk(r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td></tr>")
        w("</tbody></table><p class='small'>Turning a trade away also frees the account, so other trades can come in; the day tables above show the net effect.</p>")

    w("<h2 class='pb'>All three rules in the live conductor: every trade</h2><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th>"
      "<th class='l'>Sold by the stop?</th><th>Book's own exit would have made</th><th>Lots</th><th>Profit or loss</th><th>Money after</th></tr></thead><tbody>")
    prev = None
    for r in L["ALL"]["ledger"]:
        day = r["day"] if r["day"] != prev else ""; prev = r["day"]; st = " style='border-top:1pt solid #9aa7b8'" if day else ""
        own = (100.0 * (r["own_exit"] / r["entry"] - 1.0)) if r.get("ladder") and r.get("own_exit") else None
        w(f"<tr{st}><td class='l d'>{day}</td><td>{hm(r, 'in')}</td><td>{hm(r, 'out')}</td><td class='l'>{bk(r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td>{float(r['strike']):.0f}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td>"
          f"<td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td class='l'>{'stop' if r.get('ladder') else ''}</td><td class='{cls(own) if own is not None else ''}'>{(p1(own) + ' %') if own is not None else ''}</td>"
          f"<td>{r['lots']}</td><td class='{cls(r['pnl_rs'])}'>{rs(r['pnl_rs'])}</td><td>{rs(r['money_after'])}</td></tr>")
    w("</tbody></table>")

    cols = ["base", "R1", "R2b", "R3", "R3b", "ALL", "X2"]
    w("<h2 class='pb'>Every conductor account under the rules</h2><p>The live conductor and the 32 shadow accounts, each rebuilt with today's pool and its own rules on all 36 days. Each cell: money after 36 days (lost / trades).</p>")
    w("<table class='t8'><thead><tr><th class='l'>Account</th>" + "".join(f"<th>{LAB[k]}</th>" for k in cols) + "</tr></thead><tbody>")
    for n, a in A.items():
        w(f"<tr class='{'me' if n == 'conductor' else ''}'><td class='l'>{'conductor (live)' if n == 'conductor' else n}</td>" + "".join(
            f"<td>{m(a[k]['all36']['end_rs'])} ({a[k]['all36']['lost']} / {a[k]['all36']['trades']})</td>" if "error" not in a[k] else "<td>not rebuilt</td>" for k in cols) + "</tr>")
    w("</tbody></table>")
    nb = len(A); r3 = sum(a["R3"]["all36"]["end_rs"] > a["base"]["all36"]["end_rs"] for a in A.values()); r3b = sum(a["R3b"]["all36"]["end_rs"] > a["base"]["all36"]["end_rs"] for a in A.values())
    r1 = sum(a["R1"]["all36"]["end_rs"] > a["base"]["all36"]["end_rs"] for a in A.values()); r2 = sum(a["R2b"]["all36"]["end_rs"] > a["base"]["all36"]["end_rs"] for a in A.values()); al = sum(a["ALL"]["all36"]["end_rs"] > a["base"]["all36"]["end_rs"] for a in A.values())
    fl = sum(a["ALL"]["all36"]["lost"] < a["base"]["all36"]["lost"] for a in A.values())
    w(f"<p>Of the {nb} accounts, the money is higher than today's with rule 1 in {r1}, with rule 2 in {r2}, with rule 3 (either side) in {r3}, with rule 3 (side that lost) in {r3b}, with all three in {al}. All three together give fewer losing trades in {fl} of {nb}. "
      "Several shadow accounts show the same figures because, with today's pool, their one difference never comes into play offline (for example conductor_fl's switch needs the engine).</p>")

    w("<h2 class='pb'>Every book alone under the rules</h2><p>Each of the 120 books trading alone on paper. Each cell: money after 36 days (lost / trades). Sorted by today's result.</p>")
    w("<table class='t8'><thead><tr><th class='l'>Book</th>" + "".join(f"<th>{LAB[k]}</th>" for k in cols) + "</tr></thead><tbody>")
    for b in sorted(B, key=lambda b: -B[b]["base"]["end_rs"]):
        x = B[b]
        w(f"<tr class='{'me' if b in NICE else ''}'><td class='l'>{b}{' (' + NICE[b] + ')' if b in NICE else ''}</td>" + "".join(f"<td>{m(x[k]['end_rs'])} ({x[k]['lost']} / {x[k]['trades']})</td>" for k in cols) + "</tr>")
    w("</tbody></table>")
    def cnt(k, f="end_rs"):
        return sum(B[b][k][f] > B[b]["base"][f] for b in B), sum(B[b][k][f] < B[b]["base"][f] for b in B)
    w("<table style='width:70%'><thead><tr><th class='l'>Of the 120 books</th><th>Money higher</th><th>Money lower</th><th>Higher with real costs</th><th>Fewer losing trades</th></tr></thead><tbody>")
    for k in cols[1:] + ["SAFE"]:
        u, dn = cnt(k); cu, _ = cnt(k, "costs_rs"); fw = sum(B[b][k]["lost"] < B[b]["base"]["lost"] for b in B)
        w(f"<tr><td class='l'>{LAB[k]}</td><td>{u}</td><td>{dn}</td><td>{cu}</td><td>{fw}</td></tr>")
    w("</tbody></table>")
    lc = R["ladder_counts"]["step"]; tot = sum(lc.values())
    w("<h2>How it was counted, and the limits</h2><ul>"
      f"<li><b>Prices.</b> The stop reads the option's bid every second from the tapes and sells at the bid of the second it is at or under the stop. Of {tot:,} book trades, {lc.get('nopath', 0)} had no usable price path and were left as they were; "
      f"{lc.get('ladder', 0):,} were sold by the rule 1 stop. At the books' own exit seconds the tape's bid is within about 1 % of the recorded exit price (median difference -0.05 % of entry).</li>"
      "<li><b>Checks.</b> With no new rule the rebuild gives today's four exactly (Rs 33,91,32,844, 257 trades, 115 lost), and the c20_9s and Leader-by-day-kind shadows exactly. Rule 3 was counted a second time with separate code and matches to the rupee. "
      "One stop exit was followed by hand: the 8 Dec Opening-range call (+92.6 % on its own) peaked at +40.1 %, so the stop stood at +35 % and it was sold at +34.9 %.</li>"
      "<li><b>A book alone.</b> A book sold early by the stop might have re-entered sooner than it did; the tapes do not say, so its later trades are taken as recorded.</li>"
      "<li><b>Accounts.</b> Shadow accounts are rebuilt offline with today's pool on every day; that is not their real paper history. An account's take-over of a filler's trade is priced from the tape.</li>"
      "<li><b>Days.</b> 26 of the 36 days are replays; replay fills are not live fills. Two days (27 Oct, 17 Nov) carry most totals. The Breakout book before 2 Dec is a stand-in.</li>"
      "<li><b>Earlier work.</b> The 1 Dec study (docs/120) found that 20 exit rules failed on the earlier year for the same reason rule 1 fails here: the profit is in a few long trades.</li>"
      "<li>Every figure is in research/safe15dec/result.json; the live conductor's days and trades under each setting are in live_&lt;setting&gt;.json. Built by lab.py in 30 seconds, no replay.</li></ul>")
    w("</body></html>")
    hp = os.path.join(HERE, "report.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=240)
    print("written", PDF, os.path.getsize(PDF), "bytes")


if __name__ == "__main__":
    main()
