"""15 Dec 2026: docs/143 from flat.json, flat2.json, flatcards/.   py -3.13 research/best15dec/report_flat.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
PDF = os.path.join(r"D:\ApexOptions", "docs", "143_LONG_HELD_TRADES_THAT_END_FLAT_AND_A_TIME_CHECK_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout", "spot_pb45": "Filler"}
J = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
R, R2 = J("flat.json"), J("flat2.json"); card = lambda n: J("flatcards", n + ".json")
AN = {"top": "Highest performer (doc 142)", "fill": "B + G + filler", "BG": "B + G", "four": "Today's four"}


def m(v):
    v = float(v)
    return ("%s cr" % (f"{v / 1e7:,.0f}" if abs(v) >= 1e10 else "%.2f" % (v / 1e7))) if abs(v) >= 1e7 else (("%.2f L" % (v / 1e5)) if abs(v) >= 1e5 else rs(v))


p1 = lambda v: ("+" if v > 0 else "") + "%.1f" % v
bk = lambda b: NICE.get(b, b)
sd = lambda s: "call" if s == "CE" else "put"


def hm(t):
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


HEAD = ("<th>Lost</th><th>Trades</th><th>All 36 days</th><th>Times the same account without the check</th><th>10 live days (lost / trades)</th><th>First 18</th><th>Last 18</th><th>Real costs</th><th>Deepest fall</th><th>Worst day</th>"
        "<th>Sold at the check</th><th>of those, would have ended under +3 %</th><th>+3 to +20 %</th><th>+20 % or more</th><th>Average: sold at / would have ended</th><th>Trades held 10+ min ending under +3 %</th><th>Wins of 20 %+</th>")


def row(label, o, me=False):
    x, l, c = o["all36"], o["live10"], o["cut"]
    return (f"<tr class='{'me' if me else ''}'><td class='l'><b>{label}</b></td><td>{x['lost']}</td><td>{x['trades']}</td><td><b>{m(x['end_rs'])}</b></td><td>{o['x']:.2f}</td><td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td><td>{m(o['first18']['end_rs'])}</td><td>{m(o['last18']['end_rs'])}</td>"
            f"<td>{m(o['real_costs']['end_rs'])}</td><td class='neg'>{x['deepest_fall_pct']:.0f} %</td><td class='neg'>{o['worst_day_pct']:.0f} %</td>"
            + (f"<td>{c[0]}</td><td>{c[1]}</td><td>{c[2]}</td><td>{c[3]}</td><td>{p1(c[4])} % / {p1(c[5])} %</td>" if c[0] else "<td></td><td></td><td></td><td></td><td></td>") + f"<td>{o['flat10']}</td><td>{o['big']}</td></tr>")


def table(w, rows, first="Version"):
    w(f"<table class='t8'><thead><tr><th class='l'>{first}</th>" + HEAD + "</tr></thead><tbody>")
    for r in rows:
        w(row(*r))
    w("</tbody></table>")


def cutlist(w, title, name):
    L = J("flatcards", name + "_cut.json")
    w(f"<h2 class='pb'>{title} ({len(L)})</h2><table class='t8' style='width:85%'><thead><tr><th class='l'>Day</th><th>In</th><th class='l'>Book</th><th>Side</th><th>Sold at the check for</th><th>Left alone it ended</th><th>after minutes</th><th class='l'>Kind</th></tr></thead><tbody>")
    for r in L:
        kind = "WIN OF 20 %+ LOST" if r["own_pct"] >= 20 else ("winner cut short" if r["own_pct"] >= 3 else ("loss made smaller" if r["sold_pct"] > r["own_pct"] else "flat trade, sold lower"))
        w(f"<tr class='{'me' if r['own_pct'] >= 20 else ''}'><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{hm(r['t_in'])}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td class='{cls(r['sold_pct'])}'>{p1(r['sold_pct'])} %</td><td class='{cls(r['own_pct'])}'>{p1(r['own_pct'])} %</td><td>{r['own_hold_min']}</td><td class='l'>{kind}</td></tr>")
    w("</tbody></table>")


def main():
    H = []; w = H.append; B = R["base"]; T = B["top"]; tab = T["tab"]; G = R["grid"]; MN = R["main"]; S2 = R2["sets"]; LT = R["long_trades"]; cn = R2["count"]
    a10, a15 = MN["tc10_3|top"], MN["tc15_3|top"]; hs = R["hindsight"]; pk = S2["pk20_5|top"]; m5 = S2["tc20_m5|top"]
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.3pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>Trades held 10 to 15 minutes or more that end flat, and what a time check does to them</h1>")
    w("<div class='sub'>Doc 143, 15 Dec 2026. The highest performer of doc 142 (today's four + B at 15.0 + rule G + filler + Leader-45 + Opening range with the open). 36 taped days, Rs 1,00,000 to start, all the money in every trade. Exits are re-priced from the second-by-second tape at the option's bid. Research only: nothing in the system was changed.</div>")
    f10, s10, b10 = tab["10_flat"], tab["10_small"], tab["10_big"]; f15, b15 = tab["15_flat"], tab["15_big"]
    w("<div class='ok'><b>In short.</b><br>"
      f"1. <b>You are right about the count.</b> Of the {T['all36']['trades']} trades, {f10[0] + s10[0] + b10[0]} were held 10 minutes or more. <b>{f10[0]} of them ended under +3 %</b> ({f10[1]} of those were losses; average result {p1(f10[2])} %, held {f10[3]:.0f} minutes on average). {s10[0]} ended between +3 and +20 %, and {b10[0]} gained 20 % or more. Held 15 minutes or more: {f15[0]} ended under +3 %, {b15[0]} gained 20 % or more.<br>"
      f"2. <b>Your rule as stated</b> (sell at minute 10 when the trade is under +3 %): {a10['all36']['lost']} lost of {a10['all36']['trades']}, <b>{m(a10['all36']['end_rs'])}</b> against {m(T['all36']['end_rs'])} without it. It sold {a10['cut'][0]} trades: {a10['cut'][1]} would have ended under +3 %, but {a10['cut'][2]} would have ended +3 to +20 % and <b>{a10['cut'][3]} would have gained 20 % or more</b>. "
      f"At minute 15: {a15['all36']['lost']} of {a15['all36']['trades']}, {m(a15['all36']['end_rs'])}; {a15['cut'][3]} wins of 20 %+ sold early.<br>"
      f"3. <b>Why it does not do what you want.</b> At minute 10 the trades that end flat and the trades that become big winners look alike (table below). And selling early is not free: the {a10['cut'][0]} trades sold at minute 10 went out at {p1(a10['cut'][4])} % on average; left alone, the same trades ended at {p1(a10['cut'][5])} % on average. None of the {cn['settings']} settings lowered the number of losing trades.<br>"
      f"4. <b>What did help a little:</b> a later and stricter look. Sold at minute 20 when the trade has never been +5 % up: {pk['all36']['lost']} of {pk['all36']['trades']}, {m(pk['all36']['end_rs'])} ({pk['x']:.2f} times), {pk['cut'][0]} trades sold, {pk['cut'][3]} win of 20 %+ lost. "
      f"Sold at minute 20 when 5 % or more down: {m5['all36']['lost']} of {m5['all36']['trades']}, {m(m5['all36']['end_rs'])} ({m5['x']:.2f} times), {m5['cut'][0]} trades sold, all losers, on both halves and on all four accounts. These cut deep losers, not flat trades.<br>"
      f"5. <b>If the flat ones could be known in advance</b> (they cannot): selling exactly those at minute 10 gives {hs['10|3']['x']:.1f} times the money; at minute 15, {hs['15|3']['x']:.1f} times. That is the size of the prize, and the gap between it and the real rules is the cost of not knowing.</div>")

    w("<h2>The long-held trades of the highest performer, as recorded</h2><table class='t8' style='width:80%'><thead><tr><th class='l'>Group</th><th>Trades</th><th>of them lost</th><th>Average result</th><th>Average minutes held</th></tr></thead><tbody>")
    for lab, k in (("Held 10+ minutes, ended under +3 %", "10_flat"), ("Held 10+ minutes, ended +3 to +20 %", "10_small"), ("Held 10+ minutes, ended +20 % or more", "10_big"), ("Held 15+ minutes, ended under +3 %", "15_flat"), ("Held 15+ minutes, ended +3 to +20 %", "15_small"), ("Held 15+ minutes, ended +20 % or more", "15_big")):
        v = tab[k]; w(f"<tr><td class='l'>{lab}</td><td>{v[0]}</td><td>{v[1]}</td><td class='{cls(v[2])}'>{p1(v[2])} %</td><td>{v[3]:.0f}</td></tr>")
    v = tab["short"]; w(f"<tr><td class='l'>Held under 10 minutes (all results; {v[3]} of them gained 20 %+)</td><td>{v[0]}</td><td>{v[1]}</td><td class='{cls(v[2])}'>{p1(v[2])} %</td><td></td></tr></tbody></table>")
    w("<h3>By book, trades held 10+ minutes</h3><table class='t8' style='width:55%'><thead><tr><th class='l'>Book</th><th>Held 10+ min</th><th>Ended under +3 %</th><th>Gained 20 %+</th></tr></thead><tbody>")
    for b_, c in sorted(T["by_book"].items(), key=lambda z: -z[1][0]):
        w(f"<tr><td class='l'>{bk(b_)}</td><td>{c[0]}</td><td>{c[1]}</td><td>{c[2]}</td></tr>")
    w("</tbody></table>")
    w("<h3>Where the long-held trades stood at minute 10, and how they ended</h3><table class='t8' style='width:80%'><thead><tr><th class='l'>At minute 10 the trade was</th><th>Trades</th><th>Ended under +3 %</th><th>Ended +3 to +20 %</th><th>Ended +20 % or more</th><th>Average final result</th></tr></thead><tbody>")
    for lab, lo, hi in (("more than 5 % down", -1e9, -5), ("5 % down to level", -5, 0), ("level to +3 %", 0, 3), ("+3 to +10 %", 3, 10), ("+10 % or more", 10, 1e9)):
        rr = [r for r in LT if r["at"]["10"] is not None and lo <= r["at"]["10"] < hi]
        if rr:
            av = sum(r["ret_pct"] for r in rr) / len(rr)
            w(f"<tr><td class='l'>{lab}</td><td>{len(rr)}</td><td>{sum(r['ret_pct'] < 3 for r in rr)}</td><td>{sum(3 <= r['ret_pct'] < 20 for r in rr)}</td><td>{sum(r['ret_pct'] >= 20 for r in rr)}</td><td class='{cls(av)}'>{p1(av)} %</td></tr>")
    und = [r for r in LT if r["at"]["10"] is not None and r["at"]["10"] < 3]
    w(f"</tbody></table><p class='small'>{len(und)} long-held trades were under +3 % at minute 10. {sum(r['ret_pct'] >= 20 for r in und)} of them went on to gain 20 % or more and {sum(3 <= r['ret_pct'] < 20 for r in und)} ended +3 to +20 %. {sum(1 for r in LT if r['at']['10'] is None)} trades had no tape reading at minute 10 and are left out of this table.</p>")

    w("<h2 class='pb'>Your rule, and the nearby versions, on the highest performer</h2>")
    table(w, [("No time check (doc 142)", T, True), ("Sold at minute 10 when under +3 %", MN["tc10_3|top"]), ("Sold at minute 15 when under +3 %", MN["tc15_3|top"]), ("Sold at minute 10 when under 0 %", MN["tc10_0|top"]), ("Sold at minute 15 when under 0 %", MN["tc15_0|top"]),
              ("Sold at minute 20 when under 0 %", MN["tc20_0|top"]), ("Sold at minute 30 when under 0 %", MN["tc30_0|top"]), ("Sold at minute 15 when 5 % or more down", MN["tc15_m5|top"]), ("Sold at minute 20 when 5 % or more down", S2["tc20_m5|top"]), ("Sold at minute 30 when 5 % or more down", MN["tc30_m5|top"]),
              ("Sold at minute 10 when it has never been +1 % up", S2["pk10_1|top"]), ("Sold at minute 15 when it has never been +1 % up", S2["pk15_1|top"]), ("Sold at minute 15 when it has never been +2 % up", S2["pk15_2|top"]), ("Sold at minute 20 when it has never been +5 % up", S2["pk20_5|top"]),
              ("HINDSIGHT: only the trades that will end under +3 %, sold at minute 10", hs["10|3"]), ("HINDSIGHT: the same at minute 15", hs["15|3"])])
    w("<p class='small'>A trade sold at the check frees the account, so a later signal may be taken in its place; that is why the trade count changes. The two HINDSIGHT rows know each trade's ending in advance and cannot be traded.</p>")
    w("<h3>Every setting: money as times the no-check figure, and (lost / trades)</h3><table class='t8'><thead><tr><th class='l'>Sold when the trade is under</th>" + "".join(f"<th>at minute {M}</th>" for M in (5, 10, 15, 20, 30)) + "</tr></thead><tbody>")
    for X in (-10, -5, -3, 0, 1, 2, 3, 5):
        w(f"<tr><td class='l'>{p1(X) if X else '0'} % at that minute</td>" + "".join(f"<td class='{'pos' if G['now|%d|%d' % (M, X)]['x'] > 1 else 'neg'}'>{G['now|%d|%d' % (M, X)]['x']:.2f} ({G['now|%d|%d' % (M, X)]['all36']['lost']} / {G['now|%d|%d' % (M, X)]['all36']['trades']})</td>" for M in (5, 10, 15, 20, 30)) + "</tr>")
    for X in (1, 2, 3, 5):
        w(f"<tr><td class='l'>never been +{X} % up by that minute</td>" + "".join(f"<td class='{'pos' if G['peak|%d|%d' % (M, X)]['x'] > 1 else 'neg'}'>{G['peak|%d|%d' % (M, X)]['x']:.2f} ({G['peak|%d|%d' % (M, X)]['all36']['lost']} / {G['peak|%d|%d' % (M, X)]['all36']['trades']})</td>" for M in (5, 10, 15, 20, 30)) + "</tr>")
    w(f"</tbody></table><p class='small'>Without a check: 1.00 ({T['all36']['lost']} / {T['all36']['trades']}). Of the {cn['settings']} settings, {cn['above_all36']} end above the no-check money on all 36 days, {cn['above_both_halves']} on both halves, {cn['above_both_and_live']} on both halves and the live days; {cn['fewer_losers']} have fewer losing trades.</p>")
    w("<h3>Chosen on one half of the days, read on the other</h3><table class='t8' style='width:70%'><thead><tr><th class='l'>Chosen as best on</th><th class='l'>Setting</th><th>Times no-check on the half it was chosen on</th><th>Times no-check on the other half</th></tr></thead><tbody>")
    nm = lambda k: (lambda kd, M, X: f"minute {M}, " + (f"under {p1(int(X)) if int(X) else '0'} %" if kd == "now" else f"never been +{X} % up"))(*k.split("|"))
    for lab, key in (("first 18 days", "pick_first18"), ("last 18 days", "pick_last18")):
        for k, a, b_ in R2[key]:
            w(f"<tr><td class='l'>{lab}</td><td class='l'>{nm(k)}</td><td>{a:.2f}</td><td class='{'pos' if b_ > 1 else 'neg'}'>{b_:.2f}</td></tr>")
    w("</tbody></table>")

    w("<h2 class='pb'>The same checks on the other accounts</h2>")
    for a in ("fill", "BG", "four"):
        w(f"<h3>{AN[a]}</h3>")
        table(w, [("No time check", B[a], True), ("Sold at minute 10 when under +3 %", MN["tc10_3|" + a]), ("Sold at minute 15 when under +3 %", MN["tc15_3|" + a]), ("Sold at minute 15 when under 0 %", MN["tc15_0|" + a]), ("Sold at minute 20 when under 0 %", S2["tc20_0|" + a]),
                  ("Sold at minute 20 when 5 % or more down", S2["tc20_m5|" + a]), ("Sold at minute 15 when it has never been +1 % up", S2["pk15_1|" + a]), ("Sold at minute 20 when it has never been +5 % up", S2["pk20_5|" + a])])
    PB = R["per_book"]
    w("<h2 class='pb'>One book at a time (highest performer)</h2><table class='t8' style='width:85%'><thead><tr><th class='l'>Check applied only to</th><th>Minute 10, under +3 %</th><th>Minute 15, under +3 %</th><th>Minute 10, under 0 %</th><th>Minute 15, under 0 %</th></tr></thead><tbody>")
    for b_ in ("Leader", "Opening range", "Pullback", "Breakout", "Filler", "all but Leader"):
        cell = lambda M, X: (lambda o: f"<td class='{'pos' if o['x'] > 1 else 'neg'}'>{o['x']:.2f} ({o['all36']['lost']} / {o['all36']['trades']}); sold {o['cut'][0]}, big wins lost {o['cut'][3]}</td>")(PB["%s|%d|%d" % (b_, M, X)])
        w(f"<tr><td class='l'>{b_}</td>{cell(10, 3)}{cell(15, 3)}{cell(10, 0)}{cell(15, 0)}</tr>")
    w("</tbody></table><p class='small'>Each cell: money as times the no-check figure, (lost / trades), trades sold at the check, and how many of those would have gained 20 % or more.</p>")

    C = {n: card(n) for n in ("base_top", "tc10_3_top", "tc15_3_top", "tc20_m5_top", "pk20_5_top", "hind_10_3")}
    cols = [("No check (doc 142)", C["base_top"]), ("Minute 10, under +3 %", C["tc10_3_top"]), ("Minute 15, under +3 %", C["tc15_3_top"]), ("Minute 20, 5 %+ down", C["tc20_m5_top"]), ("Minute 20, never +5 % up", C["pk20_5_top"]), ("HINDSIGHT, minute 10", C["hind_10_3"])]
    for title, fld in (("Every day: the day's result", "day_pct"), ("Every day: money at the end of the day", "money_end")):
        w(f"<h2 class='pb'>{title}</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th>" + "".join(f"<th>{l}</th>" for l, _ in cols) + "</tr></thead><tbody>")
        for i, fd in enumerate(C["base_top"]["day_by_day"]):
            r_ = f"<tr><td class='l d'>{fd['day']}</td><td class='l'>{fd['kind']}{', expiry' if fd['day'] in EXP else ''}</td>"
            for j, (_, c) in enumerate(cols):
                x = c["day_by_day"][i]
                if fld == "money_end":
                    r_ += f"<td>{m(x[fld])}</td>"
                else:
                    same = j == 0 or abs(x["day_pct"] - fd["day_pct"]) < 0.05
                    r_ += f"<td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])} <span class='small'>({x['lost']}/{x['trades']})</span>{'' if same else (' &#9650;' if x['day_pct'] > fd['day_pct'] else ' &#9660;')}</td>"
            w(r_ + "</tr>")
        w("</tbody></table>")
        if fld == "day_pct":
            w("<p class='small'>Each cell: the day's result in %, then (lost / trades). &#9650; better than no check that day, &#9660; worse.</p>")

    fl = sorted([r for r in LT if r["ret_pct"] < 3], key=lambda r: (r["day"], r["t_in"])); g = lambda v: "" if v is None else p1(v)
    w(f"<h2 class='pb'>The {len(fl)} trades held 10+ minutes that ended under +3 %, minute by minute</h2><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th>Minutes held</th><th class='l'>Book</th><th>Side</th><th>At minute 5</th><th>Minute 10</th><th>Minute 15</th><th>Minute 20</th><th>Minute 30</th><th>Best in first 10 min</th><th>Final result</th></tr></thead><tbody>")
    for r in fl:
        w(f"<tr><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td>{r['hold']}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td>" + "".join(f"<td class='{cls(r['at'][k] or 0)}'>{g(r['at'][k])}</td>" for k in ("5", "10", "15", "20", "30")) + f"<td>{g(r['peak10'])}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td></tr>")
    w("</tbody></table>")
    bg = sorted([r for r in LT if r["ret_pct"] >= 20], key=lambda r: (r["day"], r["t_in"]))
    w(f"<h2 class='pb'>For comparison: the {len(bg)} trades held 10+ minutes that gained 20 % or more, minute by minute</h2><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th>Minutes held</th><th class='l'>Book</th><th>Side</th><th>At minute 5</th><th>Minute 10</th><th>Minute 15</th><th>Minute 20</th><th>Minute 30</th><th>Best in first 10 min</th><th>Final result</th></tr></thead><tbody>")
    for r in bg:
        w(f"<tr class='{'me' if (r['at']['10'] is not None and r['at']['10'] < 3) else ''}'><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td>{r['hold']}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td>" + "".join(f"<td class='{cls(r['at'][k] or 0)}'>{g(r['at'][k])}</td>" for k in ("5", "10", "15", "20", "30")) + f"<td>{g(r['peak10'])}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td></tr>")
    w("</tbody></table><p class='small'>Shaded: big winners that were under +3 % at minute 10, the ones your rule would have sold.</p>")
    cutlist(w, "Sold at minute 10 when under +3 %: every trade the check sold", "tc10_3_top")
    cutlist(w, "Sold at minute 20 when it has never been +5 % up: every trade the check sold", "pk20_5_top")
    cutlist(w, "Sold at minute 20 when 5 % or more down: every trade the check sold", "tc20_m5_top")
    L = C["tc10_3_top"]["ledger"]
    w(f"<h2 class='pb'>Your rule (minute 10, under +3 %): every trade ({len(L)})</h2><table class='t8'><thead><tr><th>No.</th><th class='l'>Day</th><th>In</th><th>Out</th><th>Minutes held</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th><th>Lots</th><th>Profit or loss</th><th>Money after</th></tr></thead><tbody>")
    prev = None
    for i, r in enumerate(L, 1):
        day = (r["day"] + (" (expiry)" if r["day"] in EXP else "")) if r["day"] != prev else ""; prev = r["day"]; sty = " style='border-top:1pt solid #9aa7b8'" if day else ""; hold = (r["t_out"] - r["t_in"]) / 60
        w(f"<tr{sty} class='{'me' if abs(hold - 10) < 0.05 else ''}'><td>{i}</td><td class='l d'>{day}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td>{hold:.0f}</td><td class='l'>{bk(r['book'])}</td><td>{sd(r['side'])}</td><td>{float(r['strike']):.0f}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td>"
          f"<td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{r['lots']}</td><td class='{cls(r['pnl_rs'])}'>{rs(r['pnl_rs'])}</td><td>{rs(r['money_after'])}</td></tr>")
    w("</tbody></table><p class='small'>Shaded rows were sold by the check at minute 10.</p>")
    w("<h2>How it was counted, and the limits</h2><ul>"
      "<li><b>The check.</b> At the stated minute after entry, if the trade is still open and meets the condition, it is sold at the option's bid on the tape at that second. Otherwise the book's own exit stands. With no check the run gives doc 142's figure exactly.</li>"
      "<li><b>Trades with no usable tape</b> (the option's recorded entry price and the tape disagree by more than 8 %, or a different expiry) are left with their own exit.</li>"
      "<li><b>Same days.</b> The settings that helped were found on these 36 days among 66; the half-and-half table shows how the best pick of one half did on the other.</li>"
      "<li><b>Earlier studies</b> (docs 120, 129, 136) found the same about stops and early exits: the profit sits in a few long winners that look ordinary early on.</li>"
      "<li>26 of the 36 days are replays; replay fills are not live fills. Real costs = 0.5 % each side and at most Rs 25 lakh in a trade.</li>"
      "<li>Files: research/best15dec/flat.py, flat2.py, flat.json, flat2.json, flatcards/.</li></ul></body></html>")
    hp = os.path.join(HERE, "report_flat.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=300)
    print("written", PDF, os.path.getsize(PDF))


if __name__ == "__main__":
    main()
