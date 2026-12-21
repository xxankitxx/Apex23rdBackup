"""15 Dec 2026: docs/140 from search.json, apply.json, cards/, verify.json, verify2.json, own/.   py -3.13 research/best15dec/report_pdf.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conductors13dec", "report"))
from report_pdf import CSS, rs, cls, CHROME
from report_text import AGENTS, VN, CN
PDF = os.path.join(r"D:\ApexOptions", "docs", "140_BEST_CONDUCTOR_B_PLUS_G_ON_IT_AND_EIGHT_AGENTS_AROUND_B_PLUS_G_15DEC.pdf")
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout"}
J = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
S, A, V1, V2 = J("search.json"), J("apply.json"), J("verify.json"), J("verify2.json")
V = {k.split("|")[1]: v for k, v in V1.items() if k.startswith("four|")}; V.update(V2); V["four"] = A["four"]
card = lambda n: J("cards", n + ".json"); own = lambda n: J("own", n + ".json")


def m(v):
    v = float(v)
    return ("%s cr" % (f"{v / 1e7:,.0f}" if abs(v) >= 1e10 else "%.2f" % (v / 1e7))) if abs(v) >= 1e7 else (("%.2f L" % (v / 1e5)) if abs(v) >= 1e5 else rs(v))


p1 = lambda v: ("+" if v > 0 else "") + "%.1f" % v
bk = lambda b: NICE.get(b, b)


def hm(t):
    s = int(float(t) + 19800) % 86400
    return "%02d:%02d" % (s // 3600, s % 3600 // 60)


def row(label, o, me=False, tail=""):
    x, l = o["all36"], o["live10"]; rf = o.get("refused") or [0, 0, 0]; dy = o.get("days")
    return (f"<tr class='{'me' if me else ''}'><td class='l'><b>{label}</b></td><td>{x['lost']}</td><td>{x['trades']}</td><td><b>{m(x['end_rs'])}</b></td><td>{rs(l['end_rs'])} ({l['lost']} / {l['trades']})</td><td>{m(o['first18']['end_rs'])}</td><td>{m(o['last18']['end_rs'])}</td>"
            f"<td>{m(o['no_big_days']['end_rs'])}</td><td>{m(o['real_costs']['end_rs'])}</td><td>{rs(o['real_costs_live10']['end_rs'])}</td><td class='neg'>{x['deepest_fall_pct']:.0f} %</td>"
            + (f"<td>{rf[0]} / {rf[1]} / {rf[2]}</td>" if sum(rf) else "<td></td>") + (f"<td>{dy[0]} / {dy[1]}</td>" if dy and dy[2] < 36 else "<td></td>") + tail + "</tr>")


HEAD = ("<th>Lost</th><th>Trades</th><th>All 36 days</th><th>10 live days (lost / trades)</th><th>First 18</th><th>Last 18</th><th>Without 27 Oct, 17 Nov</th><th>Real costs, 36 days</th><th>Real costs, live 10</th><th>Deepest fall</th>"
        "<th>Refused: losers / small winners / wins 20 %+</th><th>Days with different trades than today: better / worse</th>")


def daytable(w, title, cols, fld):
    w(f"<h2 class='pb'>{title}</h2><table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th>" + "".join(f"<th>{l}</th>" for l, _ in cols) + "</tr></thead><tbody>")
    base = cols[0][1]["day_by_day"]
    for i, fd in enumerate(base):
        d = fd["day"]; r_ = f"<tr><td class='l d'>{d}</td><td class='l'>{fd['kind']}{', expiry' if d in EXP else ''}</td>"
        for j, (_, c) in enumerate(cols):
            x = c["day_by_day"][i]
            if fld == "money_end":
                r_ += f"<td>{m(x[fld])}</td>"
            else:
                same = j == 0 or (x["trades"] == fd["trades"] and abs(x["day_pct"] - fd["day_pct"]) < 0.3)
                r_ += f"<td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])} <span class='small'>({x['lost']}/{x['trades']})</span>{'' if same else (' &#9650;' if x['day_pct'] > fd['day_pct'] else ' &#9660;')}</td>"
        w(r_ + "</tr>")
    w("</tbody></table>")
    if fld == "day_pct":
        w("<p class='small'>Each cell: the day's result in %, then (lost / trades). &#9650; better than the first column that day, &#9660; worse, no mark = the same.</p>")


def everyday(w, title, d, base):
    a = d["all36"]
    w(f"<h2 class='pb'>{title}: every day</h2><p>{a['lost']} lost of {a['trades']} trades, {rs(a['end_rs'])} after 36 days.</p>"
      "<table class='t8'><thead><tr><th class='l'>Day</th><th class='l'>Kind</th><th>Lost</th><th>Trades</th><th class='l'>Books that traded</th><th>Day</th><th>Money at day end</th><th>Today's four: lost / trades</th><th>Today's four: day</th><th>Today's four: money at day end</th></tr></thead><tbody>")
    for x, y in zip(d["day_by_day"], base["day_by_day"]):
        bks = ", ".join(f"{bk(b)} {c}" for b, c in sorted(x["books"].items(), key=lambda z: -z[1]))
        w(f"<tr><td class='l d'>{x['day']}</td><td class='l'>{x['kind']}{', expiry' if x['day'] in EXP else ''}</td><td>{x['lost']}</td><td>{x['trades']}</td><td class='l'>{bks}</td>"
          f"<td class='{cls(x['day_pct'])}'>{p1(x['day_pct'])} %</td><td>{rs(x['money_end'])}</td><td>{y['lost']} / {y['trades']}</td><td class='{cls(y['day_pct'])}'>{p1(y['day_pct'])} %</td><td>{rs(y['money_end'])}</td></tr>")
    w("</tbody></table>")


def refused(w, title, rows):
    w(f"<h2 class='pb'>{title} ({len(rows)})</h2><table class='t8' style='width:80%'><thead><tr><th class='l'>Day</th><th>Time</th><th class='l'>Book</th><th>Side</th><th>What it made on its own</th><th class='l'>Turned away by</th></tr></thead><tbody>")
    for r in rows:
        w(f"<tr><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{r['time']}</td><td class='l'>{bk(r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td class='l'>{r['rule']}</td></tr>")
    w("</tbody></table>")


def ledger(w, title, rows):
    w(f"<h2 class='pb'>{title}</h2><table class='t8'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th class='l'>Book</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th><th>Lots</th><th>Profit or loss</th><th>Money after</th></tr></thead><tbody>")
    prev = None
    for r in rows:
        day = r["day"] if r["day"] != prev else ""; prev = r["day"]; sty = " style='border-top:1pt solid #9aa7b8'" if day else ""
        w(f"<tr{sty}><td class='l d'>{day}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td class='l'>{bk(r['book'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td>{float(r['strike']):.0f}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td>"
          f"<td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td><td>{r['lots']}</td><td class='{cls(r['pnl_rs'])}'>{rs(r['pnl_rs'])}</td><td>{rs(r['money_after'])}</td></tr>")
    w("</tbody></table>")


def main():
    H = []; w = H.append; F, BG = A["four"], A["four_BG"]; TF, TFB = A["ts_fade"], A["ts_fade_BG"]; P, PB = A["p02pool"], A["p02pool_BG"]; FILL, L45 = V["pb45_fill"], V["L45"]
    w("<html><head><meta charset='utf-8'><style>" + CSS + "@page { size: A4 landscape; margin: 11mm 10mm; } td.l { white-space: normal; } .t8 { font-size: 7.4pt; } td.d { white-space: nowrap; }</style></head><body>")
    w("<h1>The best conductor on the taped days, filter B + rule G on it, and eight agents around B + G</h1>")
    w("<div class='sub'>Doc 140, 15 Dec 2026. 36 taped days, 21 Oct to 11 Dec 2026 (26 replays, 10 live). Rs 1,00,000 to start, all the money in every trade, carried trade to trade and day to day. Research only: nothing in the system was changed.</div>")
    b4 = 2588253; b5 = 12813991
    allfour = sum(r["first18"]["end_rs"] > b4 and r["last18"]["end_rs"] > b5 and r["live10"]["end_rs"] > 283326 and r["real_costs"]["end_rs"] > 14299346 for r in S)
    w("<div class='ok'><b>The answers.</b><br>"
      f"1. <b>Most profitable conductor on all 36 days, by plain money:</b> c20_9s + Opening range + Pullback + p02_clock: {P['all36']['lost']} lost of {P['all36']['trades']} trades, {m(P['all36']['end_rs'])}, live {rs(P['live10']['end_rs'])}. "
      f"It falls {P['all36']['deepest_fall_pct']:.0f} % at its deepest, and with real costs ends at {m(P['real_costs']['end_rs'])}, below today's four ({m(F['real_costs']['end_rs'])}). "
      f"<b>Most profitable that also holds up with real costs:</b> Leader + Opening range + Pullback + fade3x: {TF['all36']['lost']} of {TF['all36']['trades']}, {m(TF['all36']['end_rs'])}; fade3x adds only 8 trades, and live it made {rs(TF['live10']['end_rs'])} against {rs(F['live10']['end_rs'])} for today's four. "
      f"{len(S)} fixed pools were counted on one footing; {allfour} beat today's four on both halves, the live days and real costs together.<br>"
      f"2. <b>B + G on them.</b> On the p02_clock pool B + G lowers the money: {PB['all36']['lost']} of {PB['all36']['trades']}, {m(PB['all36']['end_rs'])}. On the fade3x pool: <b>{TFB['all36']['lost']} lost of {TFB['all36']['trades']}, {m(TFB['all36']['end_rs'])}</b>, live {rs(TFB['live10']['end_rs'])}, real costs {m(TFB['real_costs']['end_rs'])}. "
      f"On today's four: {BG['all36']['lost']} of {BG['all36']['trades']}, {m(BG['all36']['end_rs'])}, live {rs(BG['live10']['end_rs'])}. Once B + G is on, no other conductor beats today's four on both halves, live and real costs together, except through one to six trades of a fade book.<br>"
      "3. <b>Eight agents, about 5,700 variants and 3,100 coin-toss runs around B + G.</b> Two leads stood out; I rebuilt both and they match to the rupee. "
      f"(a) <b>A filler book:</b> spot_pb45 allowed only for 60 minutes after a losing Leader trade, on the side that lost: {FILL['all36']['lost']} lost of {FILL['all36']['trades']}, {m(FILL['all36']['end_rs'])}, live {rs(FILL['live10']['end_rs'])}, real costs {m(FILL['real_costs']['end_rs'])}. It rests on 8 filler trades on 4 days, none lost, three of 20 %+. "
      f"(b) <b>The Leader rests 45 minutes after any book's loss on that side:</b> {L45['all36']['lost']} of {L45['all36']['trades']}, {m(L45['all36']['end_rs'])}, live {rs(L45['live10']['end_rs'])}; 9 trades on 6 days.<br>"
      "4. <b>The audit of B + G itself.</b> The figure is counted correctly and uses no future data. Fewer losers held on every unseen check. The money held only in part: with settings chosen on other days, B + G made 1.3 to 2.9 times today's four on unseen days, against 3.2 to 3.6 times with the published settings. "
      "Rule G carries it; filter B's volatility line did no better than turning away the same number of far-from-expiry Leader trades by coin toss.<br>"
      "5. <b>Limits.</b> Every rule here was found on these same 36 days. The large crore figures are compounding into two big days; with real costs every version lands between Rs 2.2 and 3.3 crore, against Rs 1.43 crore today.</div>")

    w("<h2>1. The best conductors, all on one footing</h2><p>Every pool trades under the engine's own account rules. A different Leader book sits in the Leader's place; an outside book is admitted as the engine admits an extra book.</p>"
      "<table class='t8'><thead><tr><th class='l'>Conductor</th>" + HEAD + "</tr></thead><tbody>")
    for n in ("four", "p02pool", "clock", "ts_fade", "c9s_fade", "cxe", "c9s_three", "ts_three", "c9s"):
        w(row(CN[n], A[n], me=n == "four"))
    w("</tbody></table><p class='small'>L = lakh, cr = crore. Real costs = 0.5 % each side and at most Rs 25 lakh in a trade. The 10 live days sit inside the last 18. c20_9y alone, for comparison: 98 lost of 192, Rs 4.96 crore, live Rs 2,61,996.</p>")
    top = sorted(S, key=lambda r: -r["all36"]["end_rs"])[:22]; nl = len({r["lead"] for r in S if r["lead"]}); nx = len({x for r in S for x in r["extra"]}); n1 = sum(not r["extra"] for r in S)
    w(f"<h3>The search: {len(S)} fixed pools, the 22 with the most money</h3><p>Stage 1: each of the {nl} Leader-family books (or none) with every subset of Opening range, Pullback and Breakout ({n1} pools). Stage 2: the best five of those, each with one of the {nx} outside books ({len(S) - n1} pools).</p>"
      "<table class='t8'><thead><tr><th class='l'>Leader</th><th class='l'>With</th><th class='l'>Extra book</th><th>Lost</th><th>Trades</th><th>All 36 days</th><th>10 live days (lost / trades)</th><th>First 18</th><th>Last 18</th><th>Without the 2 big days</th><th>Real costs</th><th>Deepest fall</th></tr></thead><tbody>")
    for r in top:
        x = r["all36"]
        w(f"<tr><td class='l'>{r['lead']}</td><td class='l'>{', '.join(bk(b) for b in r['others'])}</td><td class='l'>{', '.join(r['extra'])}</td><td>{x['lost']}</td><td>{x['trades']}</td><td><b>{m(x['end_rs'])}</b></td><td>{rs(r['live10']['end_rs'])} ({r['live10']['lost']} / {r['live10']['trades']})</td>"
          f"<td>{m(r['first18']['end_rs'])}</td><td>{m(r['last18']['end_rs'])}</td><td>{m(r['no_big_days']['end_rs'])}</td><td>{m(r['real_costs']['end_rs'])}</td><td class='neg'>{x['fall']:.0f} %</td></tr>")
    w(f"</tbody></table><p class='small'>{sum(r['all36']['end_rs'] > 339132844 for r in S)} of the {len(S)} pools end above today's four on all 36 days; {sum(r['first18']['end_rs'] > b4 and r['last18']['end_rs'] > b5 for r in S)} do so on both halves. "
      "The eight pools that led on the first 18 days made 0.08 to 0.59 times today's four on the last 18. The switching rules of doc 135 are in the first table as 'by kind of day' and 'by the clock'.</p>")

    w("<h2 class='pb'>2. Filter B + rule G on each conductor</h2><p><b>Filter B:</b> the book in the Leader's place takes no trade when its option's implied volatility one second before the signal is under 14.53. "
      "<b>Rule G:</b> (1) after a losing Leader trade the Leader takes no trade on that side for 60 minutes; (2) when one family loses twice running, every book rests 30 minutes.</p>"
      "<table class='t8'><thead><tr><th class='l'>Conductor</th>" + HEAD + "<th class='l'>Trades by book (lost / trades)</th></tr></thead><tbody>")
    for n in ("four", "ts_fade", "c9s_fade", "cxe", "ts_three", "clock", "c9s_three", "p02pool", "c9s"):
        for tag in ("", "_BG"):
            o = dict(A[n + tag]); bks = ", ".join(f"{bk(b)} {c[1]}/{c[0]}" for b, c in sorted(o["books"].items(), key=lambda z: -z[1][0]))
            w(row(CN[n] + (" + B + G" if tag else ""), o, me=bool(tag), tail=f"<td class='l'>{bks}</td>"))
    w("</tbody></table><p class='small'>On c20_9s and the two switching conductors B + G turns away one or two wins of 20 % or more; on today's four and the Leader's fade3x pool it turns away none. On the p02_clock pool the twice-running rest fires again and again on that one book's 700 trades.</p>")
    C = {n: card(n) for n in ("four", "four_BG", "ts_fade", "ts_fade_BG", "cxe_BG", "clock_BG", "p02pool", "p02pool_BG")}
    cols = [("Today's four", C["four"]), ("Four + B + G", C["four_BG"]), ("Leader + OR + PB + fade3x", C["ts_fade"]), ("the same + B + G", C["ts_fade_BG"]), ("Kind-of-day Leader + B + G", C["cxe_BG"]), ("Clock Leader + B + G", C["clock_BG"]), ("p02_clock pool", C["p02pool"]), ("p02_clock pool + B + G", C["p02pool_BG"])]
    daytable(w, "Every day: the day's result on each conductor", cols, "day_pct"); daytable(w, "Every day: money at the end of the day", cols, "money_end")
    everyday(w, "Leader + Opening range + Pullback + fade3x, with B + G", C["ts_fade_BG"], C["four"])
    everyday(w, "Today's four with B + G", C["four_BG"], C["four"])
    everyday(w, "c20_9s + Opening range + Pullback + p02_clock, with B + G", C["p02pool_BG"], C["four"])
    refused(w, "Leader + Opening range + Pullback + fade3x with B + G: every trade it turned away", C["ts_fade_BG"]["refused"])

    w("<h2 class='pb'>3. Around B + G: the agents' leading rules, rebuilt with my own code</h2><p>All on today's four. Each matched the agent's figure to the rupee. 'Rests on' says how many trades make the difference against plain B + G.</p>"
      "<table class='t8'><thead><tr><th class='l'>Rule</th>" + HEAD + "<th>Days different from plain B + G: better / worse</th><th class='l'>Rests on</th></tr></thead><tbody>")
    for k, lab, note in VN:
        o = V[k]; vb = o.get("vs_bg")
        w(row(lab, o, me=k in ("four", "BG"), tail=(f"<td>{vb[0]} / {vb[1]}</td>" if vb and vb[2] < 36 else "<td></td>") + f"<td class='l'>{note}</td>"))
    w("</tbody></table><p class='small'>Stacks multiply rules that were each found on these same days; the last row stacks four of them and is a ceiling, not an estimate. Real costs move far less than the headline: Rs 2.23 crore for plain B + G, Rs 2.89 crore with the filler, Rs 3.26 crore for the last row.</p>")
    w("<h3>The same rules on two other conductors (36-day money; lost / trades)</h3><table class='t8' style='width:85%'><thead><tr><th class='l'>Rule</th><th>Today's four</th><th>Kind-of-day Leader</th><th>Leader + OR + PB + fade3x</th></tr></thead><tbody>")
    for k, lab, _ in VN:
        if "four|" + k in V1:
            w(f"<tr><td class='l'>{lab}</td>" + "".join(f"<td>{m(V1[c + '|' + k]['all36']['end_rs'])} ({V1[c + '|' + k]['all36']['lost']} / {V1[c + '|' + k]['all36']['trades']})</td>" for c in ("four", "cxe", "ts_fade")) + "</tr>")
    w("</tbody></table><p class='small'>The fade3x pool has no Breakout, so the two Breakout rules change nothing there. These conductors hold largely the same trades, so agreement between columns is not fresh evidence.</p>")

    w("<h2 class='pb'>4. What each agent found</h2><table class='t8'><thead><tr><th class='l'>Agent's angle</th><th>Variants</th><th class='l'>Held on unseen checks</th><th class='l'>Did not hold</th></tr></thead><tbody>")
    for r in AGENTS:
        w(f"<tr><td class='l'><b>{r[0]}</b></td><td>{r[1]}</td><td class='l'>{r[2]}</td><td class='l'>{r[3]}</td></tr>")
    w("</tbody></table><p class='small'>House rules: no agent changed the system. Seven agents had one to five commands run past the two-minute limit (each ended on its own or was stopped by the agent). The conductor agent ran no coin-toss test.</p>")

    O = {k: own(k) for k in ("BG", "L45", "C3", "ORopen", "pb45_fill", "pb45_fill_L45", "pb45_fill_L45_ORopen_line15")}
    cols = [("Today's four", C["four"]), ("B + G", O["BG"]), ("+ Leader rests 45 after any loss", O["L45"]), ("B 15.0 before 11:00", O["C3"]), ("+ Opening range with the open", O["ORopen"]), ("+ spot_pb45 filler", O["pb45_fill"]), ("filler + Leader 45", O["pb45_fill_L45"]), ("stack of four", O["pb45_fill_L45_ORopen_line15"])]
    daytable(w, "5. Every day: the leading rules around B + G", cols, "day_pct"); daytable(w, "Every day: money at the end of the day", cols, "money_end")
    everyday(w, "B + G + the spot_pb45 filler", O["pb45_fill"], C["four"]); everyday(w, "B + G + the Leader rests 45 minutes after any book's loss", O["L45"], C["four"])
    ft = [r for r in O["pb45_fill"]["ledger"] if r["book"] == "spot_pb45"]
    w(f"<h2 class='pb'>The filler's {len(ft)} trades</h2><table class='t8' style='width:70%'><thead><tr><th class='l'>Day</th><th>In</th><th>Out</th><th>Side</th><th>Strike</th><th>Entry</th><th>Exit</th><th>Result</th></tr></thead><tbody>")
    for r in ft:
        w(f"<tr><td class='l d'>{r['day']}{' (expiry)' if r['day'] in EXP else ''}</td><td>{hm(r['t_in'])}</td><td>{hm(r['t_out'])}</td><td>{'call' if r['side'] == 'CE' else 'put'}</td><td>{float(r['strike']):.0f}</td><td>{r['entry']:.2f}</td><td>{r['exit']:.2f}</td><td class='{cls(r['ret_pct'])}'>{p1(r['ret_pct'])} %</td></tr>")
    w(f"</tbody></table><p class='small'>{len({r['day'] for r in ft if r['day'] in EXP})} of the {len({r['day'] for r in ft})} days are expiry days. spot_pb45 is a pullback book on the index.</p>")
    key = lambda r: (r["day"], r["time"], r["book"]); bgk = {key(r) for r in O["BG"]["refused"]}
    refused(w, "Leader rests 45 minutes after any book's loss: the trades turned away that plain B + G took", [r for r in O["L45"]["refused"] if key(r) not in bgk])
    ledger(w, "Leader + Opening range + Pullback + fade3x with B + G: every trade", C["ts_fade_BG"]["ledger"])
    ledger(w, "Today's four with B + G + the spot_pb45 filler: every trade", O["pb45_fill"]["ledger"])
    w("<h2>How it was checked, and the limits</h2><ul>"
      "<li><b>One footing.</b> The toolkit gives today's four exactly (Rs 33,91,32,844, 257 trades, 115 lost), and the earlier figures for c20_9s (Rs 38.25 crore), kind-of-day (Rs 95.37 crore), the clock (Rs 215.85 crore) and four + B + G (Rs 3,86,92,37,074).</li>"
      "<li><b>Rebuilds.</b> The 24 rules in section 3 were written again by me from the agents' descriptions, not their code; each matched. The audit agent re-walked the B + G ledger independently: no row disagreed.</li>"
      "<li><b>Not rebuilt by me</b> (agents' figures only): fade60x as an extra book (Rs 511.4 crore), fade3x as a fifth book (Rs 727.2 crore), the two-filler mixes (Rs 7,820 to 11,010 crore), the 'day's low' and 'hour-drop' forms of filter B.</li>"
      "<li><b>Same days.</b> B, G and every rule here were chosen on these 36 days. Chosen on days it had not seen, B + G as a method earned roughly a third of its headline multiple; the add-ons each rest on 6 to 9 trades.</li>"
      "<li><b>Two big days.</b> 27 Oct and 17 Nov carry most of every total; the 'without' column shows each rule without them.</li>"
      "<li><b>Days.</b> 26 of the 36 days are replays, and replay fills are not live fills. The Breakout's trades before 2 Dec are rebuilt from the tape.</li>"
      "<li>Files: research/best15dec (bkit.py, search.json, apply.json, cards/, bverify.py, verify2.py, own/, and a01 to a08 with each agent's cards and summary.json).</li></ul></body></html>")
    hp = os.path.join(HERE, "report.html"); open(hp, "w", encoding="utf-8").write("".join(H))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=300)
    print("written", PDF, os.path.getsize(PDF))


if __name__ == "__main__":
    main()
