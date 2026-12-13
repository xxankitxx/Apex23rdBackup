"""12 Dec 2026: the PDF for research/books12dec/out/analysis.json -> docs/128_...pdf

    py -3.13 research/books12dec/report_pdf.py"""
import json
import os
import subprocess

ROOT = r"D:\ApexOptions"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
PDF = os.path.join(ROOT, "docs", "128_WHICH_BOOKS_AND_WHICH_POOL_MADE_THE_MOST_ON_ALL_TAPED_DAYS_12DEC.pdf")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
NOW4 = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk")

CSS = """
@page { size: A4; margin: 14mm 12mm 14mm 12mm; }
* { box-sizing: border-box; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1b1f24; margin: 0; }
h1 { font-size: 21pt; line-height: 1.2; margin: 0 0 4pt 0; }
h2 { font-size: 14.5pt; margin: 18pt 0 6pt 0; padding-bottom: 3pt; border-bottom: 1.5pt solid #1f5fbf; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 11pt 0 4pt 0; break-after: avoid; }
p { margin: 0 0 7pt 0; } ul, ol { margin: 0 0 7pt 0; padding-left: 16pt; } li { margin-bottom: 3pt; }
.sub { color: #444; margin-bottom: 10pt; }
.cards { display: flex; gap: 8pt; margin: 10pt 0; }
.card { flex: 1; border: 1pt solid #c9d1dc; border-radius: 5pt; padding: 8pt 9pt; break-inside: avoid; }
.card .k { font-size: 8.5pt; text-transform: uppercase; letter-spacing: .4pt; color: #555; }
.card .v { font-size: 14pt; font-weight: 700; margin: 2pt 0; } .card .n { font-size: 9pt; color: #444; }
.warn { border: 1.5pt solid #c62828; border-radius: 5pt; padding: 8pt 10pt; margin: 10pt 0; background: #fff6f5; break-inside: avoid; }
.warn h3 { margin-top: 0; color: #a31515; }
.note { border-left: 3pt solid #1f5fbf; padding: 5pt 9pt; margin: 8pt 0; background: #f3f7fd; break-inside: avoid; }
.fig { margin: 6pt 0 10pt 0; break-inside: avoid; border: .6pt solid #d3d9e2; border-radius: 4pt; padding: 6pt; }
.pb { break-before: page; }
table { border-collapse: collapse; width: 100%; font-size: 8.4pt; margin: 6pt 0 10pt 0; }
thead { display: table-header-group; } tr { break-inside: avoid; }
th { background: #eef2f8; text-align: right; padding: 3pt 3pt; border-bottom: 1pt solid #9aa7b8; font-weight: 600; }
td { white-space: nowrap; } td.l { white-space: normal; }
td { text-align: right; padding: 2.5pt 3pt; border-bottom: .5pt solid #dde3ea; font-variant-numeric: tabular-nums; }
th:first-child, td:first-child, th.l, td.l { text-align: left; }
tr.me td { background: #fff8e1; font-weight: 600; } .neg { color: #b3261e; } .pos { color: #1b6e2d; }
.small { font-size: 8.8pt; color: #444; }
"""


def fam(b):
    if "c20_9" in b:
        return "Leader family"
    if b.startswith(("apex_edge", "edge_")):
        return "Pullback family"
    if b.startswith("spot_orb"):
        return "Opening-range family"
    if b == "noise_brk":
        return "Breakout book"
    if b.startswith("fade") or b == "orbfade":
        return "Fade family"
    if b.startswith(("p02_", "p05_")):
        return "Forecast family"
    if b.startswith("t28_"):
        return "t28 family"
    return "other shadow book"


def x(m):
    return f"{m:,.0f}" if m >= 100 else f"{m:,.1f}" if m >= 10 else f"{m:,.2f}"


def rs(m):
    v = 100000.0 * m
    if v >= 1e7:
        return f"₹{v / 1e7:,.2f} crore"
    if v >= 1e5:
        return f"₹{v / 1e5:,.2f} lakh"
    return f"₹{v:,.0f}"


def pct(v):
    return f"{v:+,.1f} %"


def pool(p):
    return " + ".join(p)


BOOK_HEAD = ("<table><thead><tr><th>#</th><th class='l'>Book</th><th class='l'>Family</th><th>Trades</th><th>Lost</th><th>Won</th>"
             "<th>₹1 becomes</th><th>Sum of day %</th><th>Days down</th><th>Days up</th><th>Worst day</th><th>Without best 2 days</th>"
             "<th>26 replay days</th><th>10 live days</th></tr></thead><tbody>")
POOL_HEAD = ("<table><thead><tr><th class='l'>Pool (in priority order)</th><th>Trades</th><th>Lost</th><th>Won</th><th>₹1 becomes</th>"
             "<th>Sum of day %</th><th>Days down</th><th>Worst day</th><th>Without best 2</th><th>First 18 days</th><th>Last 18 days</th>"
             "<th>10 live days</th></tr></thead><tbody>")


def book_rows(rows, start=1):
    o = []
    for i, r in enumerate(rows, start):
        s = r["all"]
        o.append(f"<tr class='{'me' if r['book'] in NOW4 else ''}'><td>{i}</td><td class='l'>{r['book']}</td><td class='l'>{fam(r['book'])}</td>"
                 f"<td>{s['n']}</td><td>{s['lose']}</td><td>{s['n'] - s['lose']}</td><td>×{x(s['mult'])}</td><td>{pct(s['sum'])}</td>"
                 f"<td>{s['down']}</td><td>{s['up']}</td><td class='neg'>{pct(s['worst'])}</td><td>×{x(s['mult_x2'])}</td>"
                 f"<td>{'×' + x(r['replay']['mult']) if r['replay'] else '–'}</td><td>{'×' + x(r['live']['mult']) if r['live'] else '–'}</td></tr>")
    return "".join(o)


def prow(lab, p, cls=""):
    s = p["all"]
    return (f"<tr class='{cls}'><td class='l'>{lab}</td><td>{s['n']:,}</td><td>{s['lose']:,}</td><td>{s['n'] - s['lose']:,}</td>"
            f"<td>×{x(s['mult'])}</td><td>{pct(s['sum'])}</td><td>{s['down']}</td><td class='neg'>{pct(s['worst'])}</td><td>×{x(s['mult_x2'])}</td>"
            f"<td>×{x(p['h1']['mult'])}</td><td>×{x(p['h2']['mult'])}</td><td>×{x(p['live']['mult'])}</td></tr>")


def day_chart(A, per):
    days = A["days"]
    W, Hh, L, T = 720, 230, 40, 14
    clip = 200.0
    bw = (W - L - 8) / len(days)
    zero = T + (Hh - T - 34) * (clip / (clip + 100.0))
    sc = (zero - T) / clip
    g = [f"<svg viewBox='0 0 {W} {Hh}' width='100%' xmlns='http://www.w3.org/2000/svg' font-family='Segoe UI, Arial' font-size='8.5'>"]
    for v in (200, 100, 0, -50, -100):
        y = zero - v * sc
        g.append(f"<line x1='{L}' x2='{W - 6}' y1='{y:.1f}' y2='{y:.1f}' stroke='{'#555' if v == 0 else '#dde3ea'}' stroke-width='{1 if v == 0 else .6}'/>"
                 f"<text x='{L - 4}' y='{y + 3:.1f}' text-anchor='end' fill='#444'>{v:+d} %</text>")
    for i, d in enumerate(days):
        v = per[d][0]
        vv = max(min(v, clip), -100.0)
        x0 = L + i * bw + 1.5
        y0, h = (zero - vv * sc, vv * sc) if vv >= 0 else (zero, -vv * sc)
        col = ("#1b6e2d" if v >= 0 else "#b3261e") if A["daysrc"][d] == "replay" else ("#58a868" if v >= 0 else "#e0736c")
        g.append(f"<rect x='{x0:.1f}' y='{y0:.1f}' width='{bw - 3:.1f}' height='{max(h, .6):.1f}' fill='{col}'/>")
        if v > clip:
            g.append(f"<text x='{x0 + (bw - 3) / 2:.1f}' y='{T - 3}' text-anchor='middle' fill='#1b6e2d' font-weight='700'>{v:+.0f} %</text>")
        if i % 3 == 0:
            g.append(f"<text x='{x0 + (bw - 3) / 2:.1f}' y='{Hh - 18}' text-anchor='middle' fill='#444'>{d[8:]}/{d[5:7]}</text>")
    g.append(f"<text x='{L}' y='{Hh - 4}' fill='#444'>Today's four books, day by day, plain walk. Dark bars: replayed days. Light bars: live days. "
             f"Bars above +200 % are cut and labelled.</text></svg>")
    return "<div class='fig'>" + "".join(g) + "</div>"


def main():
    A = json.load(open(os.path.join(OUT, "analysis.json"), encoding="utf-8"))
    days, rank, B = A["days"], A["rank"], A["bench"]
    now, c9 = B["now4"], B["c20_9y"]
    top = A["top"][0]
    R = {r["book"]: r for r in rank}
    grew = sum(1 for r in rank if r["all"]["mult"] > 1)
    lost = sum(1 for r in rank if r["all"]["mult"] < 1)
    lead_n = sum(1 for r in rank[:12] if fam(r["book"]) == "Leader family")
    hb = A["held"]
    per = now["per"]
    H = []
    a = H.append
    a(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>")
    a("<h1>Which books, and which pool of books, made the most on every taped day</h1>")
    a(f"<p class='sub'>Report 128 · 12 December 2026 · {len(days)} trading days, {days[0]} to {days[-1]} · {A['nbooks']} books · "
      f"{A['ntrades']:,} book trades · paper trading only, in-sample · nothing here is advice to trade</p>")

    # ---------- 1
    a("<h2>1. The answer in short</h2><ul>")
    a(f"<li><b>Most profitable single books:</b> the Leader and its exit twins. {lead_n} of the top 12 books are the same Leader entries with "
      f"different exits. Best of them on these days is <b>{rank[0]['book']}</b>: {rank[0]['all']['n']} trades, {rank[0]['all']['lose']} lost, "
      f"₹1 lakh becomes {rs(rank[0]['all']['mult'])} on paper. The account's Leader (ts_c20_9y) is close behind at "
      f"{rs(R['ts_c20_9y']['all']['mult'])}; plain c20_9y is {rs(c9['all']['mult'])}.</li>")
    a(f"<li><b>Outside the Leader family</b> the best are the Pullback book (apex_edge, {rs(R['apex_edge']['all']['mult'])}) and the Opening-range "
      f"book (spot_orb45, {rs(R['spot_orb45']['all']['mult'])}). The Breakout book (noise_brk) lost money over the 36 days "
      f"({rs(R['noise_brk']['all']['mult'])}), but all of that loss is on the replayed days, where its trades are a stand-in; on the 10 live "
      f"days it made ×{x(R['noise_brk']['live']['mult'])}.</li>")
    a(f"<li><b>Most profitable pool found:</b> {pool(top['pool'])}: {top['all']['n']:,} trades, {top['all']['lose']:,} lost, ₹1 lakh becomes "
      f"{rs(top['all']['mult'])} on paper, against {rs(now['all']['mult'])} for today's four books on the same plain walk. "
      f"{A['beat_now']:,} of the {A['npools']:,} pools tried beat today's four.</li>")
    a(f"<li><b>That winner does not hold up when checked.</b> A pool chosen on the first 18 days came {hb[0]['test_rank']:,}th of {hb[0]['n']:,} on "
      f"the last 18 days (×{x(hb[0]['test']['mult'])}, when today's four made ×{x(hb[0]['bench_test']['now4']['mult'])}). A pool chosen on the 26 "
      f"replayed days made ×{x(hb[2]['test']['mult'])} on the 10 live days, less than plain c20_9y alone "
      f"(×{x(hb[2]['bench_test']['c20_9y']['mult'])}).</li>")
    a(f"<li><b>Two days carry most of every figure.</b> Without its best two days, today's four fall from ×{x(now['all']['mult'])} to "
      f"×{x(now['all']['mult_x2'])}, and the top pool from ×{x(top['all']['mult'])} to ×{x(top['all']['mult_x2'])}.</li></ul>")
    a("<div class='cards'>")
    for k, v, n in (("Best single book", rs(rank[0]["all"]["mult"]), f"{rank[0]['book']} · {rank[0]['all']['n']} trades, {rank[0]['all']['lose']} lost"),
                    ("Today's four books", rs(now["all"]["mult"]), f"{now['all']['n']} trades, {now['all']['lose']} lost · worst day {pct(now['all']['worst'])}"),
                    ("Best pool found", rs(top["all"]["mult"]), f"{top['all']['n']:,} trades, {top['all']['lose']:,} lost · hindsight pick of {A['npools']:,}"),
                    ("c20_9y alone", rs(c9["all"]["mult"]), f"{c9['all']['n']} trades, {c9['all']['lose']} lost · worst day {pct(c9['all']['worst'])}")):
        a(f"<div class='card'><div class='k'>{k}</div><div class='v'>{v}</div><div class='n'>{n}</div></div>")
    a("</div>")
    a("<p class='small'>Every rupee figure is ₹1 lakh put all-in into each trade, carried from trade to trade and day to day, on paper.</p>")
    a("<div class='warn'><h3>Read this before using any figure</h3><ul>"
      "<li>These are the days the books were built and tuned on. A book or pool that tops this list has been picked with hindsight.</li>"
      "<li>26 of the 36 days are replays of tapes, and a replay does not reproduce live fills. Only the last 10 days are live paper fills.</li>"
      "<li>No brokerage, taxes or slippage beyond the engine's own fill rule. No whole-lot rounding.</li>"
      "<li>All-in compounding makes one or two very large days decide the total. Section 4 shows each figure without them.</li>"
      "</ul></div>")

    # ---------- 2
    a("<h2>2. What was counted, and how</h2>")
    a(f"<ul><li><b>Days:</b> {len(A['replay'])} replayed days ({A['replay'][0]} to {A['replay'][-1]}) and {len(A['live'])} live days "
      f"({A['live'][0]} to {A['live'][-1]}). 19 October is left out, as in report 119 (it was set aside there and never counted).</li>"
      "<li><b>Replayed days:</b> the full-engine replay of report 119 (the 28 November code run over every tape; every book ran every day). "
      "No new replay was run for this report.</li>"
      "<li><b>Live days:</b> each book's own trades from the live paper engine, with live fills.</li>"
      f"<li><b>Books:</b> all {A['nbooks']} books that trade options, shadow books included. The control books (random entry, futures only and "
      "the like) and the account itself are left out.</li>"
      "<li><b>Breakout book:</b> it did not exist before 2 December. On earlier days its trades come from stepping the real book over the taped "
      "second-by-second rows, which is close to, but not the same as, the full engine.</li>"
      "<li><b>A book's result:</b> its own trades, one after another, all-in. The day's figure is the day's trades compounded.</li>"
      "<li><b>A pool's result (the account):</b> when the account is flat it takes the next trade any pool book triggers, holds it until that book "
      "sells, and earns that book's return. A trade that fires while the account is busy is skipped. This is the plain walk. Section 7 walks the "
      "finalists again with the account's live rules.</li></ul>")

    # ---------- 3
    a("<h2 class='pb'>3. The books, ranked</h2>")
    a(f"<p>Of the {len(rank)} books, <b>{lost} lost money</b> over the 36 days and {grew} grew it. The table shows the top 30 by the all-in "
      "total. The account's own four books are highlighted. The full list is in Appendix A.</p>")
    a(BOOK_HEAD + book_rows(rank[:30]) + "</tbody></table>")
    a("<p class='small'>₹1 becomes: all-in, compounded over the days the book existed. Sum of day %: the day figures simply added, which is not "
      "bent by compounding. Without best 2 days: the same compounding with the book's two best days removed.</p>")
    nb = R["noise_brk"]
    a("<h3>What the ranking says</h3><ul>")
    a(f"<li><b>The Leader's entries are the engine.</b> {lead_n} of the top 12 books are the Leader with a different way of selling. They take "
      "nearly the same trades, so they are one idea, not twelve.</li>")
    a("<li><b>Among the Leader's exits there is no clear winner.</b> On the replayed days the account's ts_c20_9y is the best of them "
      f"(×{x(R['ts_c20_9y']['replay']['mult'])}); on the 10 live days it is the weakest of the group (×{x(R['ts_c20_9y']['live']['mult'])} against "
      f"×{x(R['c20_9y']['live']['mult'])} for plain c20_9y). The order flips between the two sets of days.</li>")
    a(f"<li><b>Pullback and Opening-range books are real second sources.</b> apex_edge: {R['apex_edge']['all']['n']} trades, "
      f"{R['apex_edge']['all']['lose']} lost, ×{x(R['apex_edge']['all']['mult'])} (live days ×{x(R['apex_edge']['live']['mult'])}). spot_orb45: "
      f"{R['spot_orb45']['all']['n']} trades, {R['spot_orb45']['all']['lose']} lost, ×{x(R['spot_orb45']['all']['mult'])} "
      f"(live days ×{x(R['spot_orb45']['live']['mult'])}).</li>")
    a(f"<li><b>The Breakout book is unsettled.</b> noise_brk: {nb['all']['n']} trades, {nb['all']['lose']} lost, ×{x(nb['all']['mult'])} "
      f"(replayed days ×{x(nb['replay']['mult'])}, live days ×{x(nb['live']['mult'])}).</li></ul>")
    a("<h3>The worst books</h3>")
    a(BOOK_HEAD + book_rows(rank[-8:], len(rank) - 7) + "</tbody></table>")

    # ---------- 4
    bd = sorted(days, key=lambda d: -per[d][0])
    a("<h2 class='pb'>4. How much rests on two days</h2>")
    a(f"<p>All-in compounding multiplies days together, so one very large day lifts everything after it. For today's four books the two best days "
      f"were <b>{bd[0]}</b> ({pct(per[bd[0]][0])}, {per[bd[0]][1]} trades, {per[bd[0]][2]} lost) and <b>{bd[1]}</b> ({pct(per[bd[1]][0])}). "
      f"Both are {'replayed' if A['daysrc'][bd[0]] == 'replay' and A['daysrc'][bd[1]] == 'replay' else 'among the counted'} days. "
      f"The worst day was {pct(now['all']['worst'])} on the plain walk.</p>")
    a(day_chart(A, per))
    a("<table><thead><tr><th class='l'>Book or pool</th><th>All 36 days</th><th>Without its best 2 days</th><th>Sum of day %</th>"
      "<th>Sum without best 2</th><th>Middle day</th><th>Worst day</th></tr></thead><tbody>")
    for lab, s in ([("Today's four books", now["all"]), ("c20_9y alone", c9["all"]), ("Best pool found: " + pool(top["pool"]), top["all"])]
                   + [(r["book"], r["all"]) for r in rank[:4]] + [(b, R[b]["all"]) for b in ("apex_edge", "spot_orb45")]):
        a(f"<tr><td class='l'>{lab}</td><td>×{x(s['mult'])}</td><td>×{x(s['mult_x2'])}</td><td>{pct(s['sum'])}</td><td>{pct(s['sum_x2'])}</td>"
          f"<td>{pct(s['median'])}</td><td class='neg'>{pct(s['worst'])}</td></tr>")
    a("</tbody></table>")
    a("<p>The middle day (half the days were better, half worse) is a steadier guide to an ordinary session than any compounded total.</p>")

    # ---------- 5
    ncp = sum(len(v) for v in A["copies"].values())
    by = top["by"]
    a("<h2 class='pb'>5. Which pool of books made the most</h2>")
    a(f"<p><b>How the search was done.</b> Books that existed on all 36 days were ranked. Near-copies were set aside ({ncp} books that share at "
      f"least 80 % of their entries with a better-ranked book), and the best {len(A['cand'])} of what was left became the candidates, the account's "
      f"four included. Every pool of one, two, three or four of them was walked over all 36 days: <b>{A['npools']:,} pools</b>.</p>")
    a("<p class='small'>Candidates: " + ", ".join(A["cand"]) + ".</p>")
    a("<h3>Best pool of each size</h3>")
    a(POOL_HEAD + "".join(prow(pool(A["best_by_k"][k]["pool"]), A["best_by_k"][k]) for k in ("1", "2", "3", "4"))
      + prow("Today's four: " + pool(now["pool"]), now, "me") + prow("c20_9y alone", c9, "me") + "</tbody></table>")
    a("<h3>The 15 best pools by all-in total</h3>")
    a(POOL_HEAD + "".join(prow(pool(p["pool"]), p) for p in A["top"][:15]) + prow("Today's four: " + pool(now["pool"]), now, "me") + "</tbody></table>")
    a(f"<p><b>What the top pool really is.</b> Of its {top['all']['n']:,} trades, "
      + ", ".join(f"{v:,} came from {k}" for k, v in sorted(by.items(), key=lambda z: -z[1]))
      + f". It is the Leader plus a forecast book that trades about {by.get('p05_adaptive', 0) // len(days)} times a day and fills the gaps between "
      f"the Leader's trades. On its own p05_adaptive is ×{x(R['p05_adaptive']['all']['mult'])} and fade3x ×{x(R['fade3x']['all']['mult'])}: neither "
      "is strong alone. The pool's figure comes from many small trades compounding around the Leader's big days.</p>")
    a("<h3>Which books keep appearing in the best 100 pools</h3>")
    a("<table style='width:60%'><thead><tr><th class='l'>Book</th><th class='l'>Family</th><th>In how many of the best 100</th></tr></thead><tbody>"
      + "".join(f"<tr class='{'me' if b in NOW4 else ''}'><td class='l'>{b}</td><td class='l'>{fam(b)}</td><td>{n}</td></tr>" for b, n in A["book_in_top"][:12])
      + "</tbody></table>")
    a("<h3>The 10 best pools by the plain sum of day %</h3>")
    a(POOL_HEAD + "".join(prow(pool(p["pool"]), p) for p in A["top_sum"][:10]) + prow("Today's four: " + pool(now["pool"]), now, "me") + "</tbody></table>")

    # ---------- 6
    a("<h2 class='pb'>6. Does the best pool hold up on days it was not chosen on?</h2>")
    a(f"<p>Picking the best of {A['npools']:,} pools on the same days it is measured on will always find something that looks very good. The fair "
      "test is to choose on one set of days and read the result on another. Three such tests:</p>")
    a("<table><thead><tr><th class='l'>Test</th><th class='l'>Pool chosen</th><th>On the days it was chosen on</th><th>On the held-back days</th>"
      "<th>Its place there</th><th>Middle pool there</th><th>Today's four there</th><th>c20_9y alone there</th></tr></thead><tbody>")
    for h in hb:
        a(f"<tr><td class='l'>{h['label'][0].upper() + h['label'][1:]}</td><td class='l'>{pool(h['pick']['pool'])}</td><td>×{x(h['fit']['mult'])}</td>"
          f"<td><b>×{x(h['test']['mult'])}</b></td><td>{h['test_rank']:,} of {h['n']:,}</td><td>×{x(h['median_test'])}</td>"
          f"<td>×{x(h['bench_test']['now4']['mult'])}</td><td>×{x(h['bench_test']['c20_9y']['mult'])}</td></tr>")
    a("</tbody></table>")
    a("<ul>"
      f"<li><b>First half to second half:</b> the chosen pool made ×{x(hb[0]['fit']['mult'])} where it was chosen and ×{x(hb[0]['test']['mult'])} "
      f"afterwards. Today's four made ×{x(hb[0]['bench_test']['now4']['mult'])} on those same later days.</li>"
      f"<li><b>Second half to first half:</b> the pool that was best on the later days came {hb[1]['test_rank']:,}th of {hb[1]['n']:,} on the earlier "
      "days, near the bottom.</li>"
      f"<li><b>Replay to live:</b> the pool that was best on the 26 replayed days made ×{x(hb[2]['test']['mult'])} on the 10 live days; plain c20_9y "
      f"alone made ×{x(hb[2]['bench_test']['c20_9y']['mult'])} and today's four ×{x(hb[2]['bench_test']['now4']['mult'])}.</li></ul>")
    a("<div class='note'><b>What this means.</b> Being the best pool on one set of days said almost nothing about the next set. The search can name "
      "the pool that made the most on these 36 days; it cannot show that the same pool is the one to run next.</div>")
    a("<h3>The best pools on the 10 live days alone</h3>")
    a(POOL_HEAD + "".join(prow(pool(p["pool"]), p) for p in A["top_live"][:5]) + prow("Today's four: " + pool(now["pool"]), now, "me")
      + prow("c20_9y alone", c9, "me") + "</tbody></table>")
    a("<p class='small'>Ten days is a very short record, and these five are again picked with hindsight.</p>")

    # ---------- 7
    a("<h2>7. The finalists with the account's live rules</h2>")
    a("<p>The live account does not take every trigger. It has the same-side-after-a-loss rule, the falling-knife refusal for the Pullback and "
      "Opening-range books, and the at-or-in-the-money rule. The engine's own account walk applies them. These rules were built around today's "
      "four books, so this walk favours them.</p>")
    a("<table><thead><tr><th class='l'>Pool</th><th class='l'>Walk</th><th>Trades</th><th>Lost</th><th>Won</th><th>₹1 becomes</th><th>Sum of day %</th>"
      "<th>Days down</th><th>Worst day</th><th>Without best 2</th><th>10 live days</th></tr></thead><tbody>")
    for lab, plain, key in (("Today's four", now, "now4"), ("Best pool found: " + pool(top["pool"]), top, "top")):
        w = A["eng"][key]["walk"] or {}
        for wn, s, lv in (("plain", plain["all"], plain["live"]), ("live rules", w.get("all"), w.get("live"))):
            if s:
                a(f"<tr><td class='l'>{lab}</td><td class='l'>{wn}</td><td>{s['n']:,}</td><td>{s['lose']:,}</td><td>{s['n'] - s['lose']:,}</td>"
                  f"<td>×{x(s['mult'])}</td><td>{pct(s['sum'])}</td><td>{s['down']}</td><td class='neg'>{pct(s['worst'])}</td><td>×{x(s['mult_x2'])}</td>"
                  f"<td>×{x(lv['mult'])}</td></tr>")
    a("</tbody></table>")
    en, et = A["eng"]["now4"]["walk"]["all"], A["eng"]["top"]["walk"]["all"]
    a(f"<p>With the live rules, today's four make ×{x(en['mult'])} on {en['n']} trades ({en['lose']} lost), with a worst day of {pct(en['worst'])} "
      f"instead of {pct(now['all']['worst'])}. The best pool from the search, under the same rules, makes ×{x(et['mult'])} on {et['n']} trades: "
      "less than today's four. The rules turn away most of the forecast book's trades.</p>")

    # ---------- 8
    a("<h2>8. What charges would do</h2>")
    a("<p>No figure above includes brokerage, taxes or exchange charges. The table shows what an <b>assumed</b> cost per round trip, as a share of "
      "the premium traded, would do. These two rates are examples for scale, not your broker's actual charges.</p>")
    a("<table style='width:80%'><thead><tr><th class='l'>Book or pool</th><th>Trades</th><th>No charges</th><th>If each trade cost 0.5 %</th>"
      "<th>If each trade cost 1 %</th></tr></thead><tbody>")
    for lab, s in (("Today's four books", now["all"]), ("c20_9y alone", c9["all"]), ("Best pool found", top["all"]), (rank[0]["book"], rank[0]["all"])):
        a(f"<tr><td class='l'>{lab}</td><td>{s['n']:,}</td><td>×{x(s['mult'])}</td><td>×{x(s['mult'] * 0.995 ** s['n'])}</td>"
          f"<td>×{x(s['mult'] * 0.99 ** s['n'])}</td></tr>")
    a("</tbody></table>")
    a(f"<p>A pool that trades {top['all']['n']:,} times is hit far harder by costs than one that trades {now['all']['n']}. The more a pool's figure "
      "comes from many small trades, the less of it survives real charges.</p>")

    # ---------- 9
    a("<h2>9. What the count supports, and what it does not</h2>")
    a("<h3>Supported by the count</h3><ul>"
      "<li>The Leader's entries made the most on these days, whichever exit is attached.</li>"
      "<li>The Pullback and Opening-range books each made money alone, on replayed days and on live days.</li>"
      f"<li>Adding books to the Leader raised the total on these days: today's four made more than the Leader alone "
      f"(×{x(now['all']['mult'])} against ×{x(B['ts_c20_9y']['all']['mult'])} on the plain walk).</li>"
      f"<li>The Breakout book lost on the replayed days (a stand-in, ×{x(R['noise_brk']['replay']['mult'])}) and made money on the live days "
      f"(×{x(R['noise_brk']['live']['mult'])}, {R['noise_brk']['live']['n']} trades, {R['noise_brk']['live']['lose']} lost). The count does not settle it.</li></ul>")
    a("<h3>Not supported</h3><ul>"
      "<li>That the top pool of the search is better than today's four from here on. It failed all three held-back checks and did worse under the "
      "live rules.</li>"
      "<li>That any one Leader exit is the best. The order reverses between the replayed and the live days.</li>"
      "<li>Any rupee total as a forecast. Two days make most of it.</li></ul>")
    a("<h3>Not covered</h3><ul>"
      "<li>Pools of five or more books, and pools that include the near-copies set aside.</li>"
      "<li>Tiers and take-over between books; the walk treats every pool book alike.</li>"
      "<li>Books that began after the replays (itm_vw) are ranked only on their live days and are not in the pool search.</li>"
      "<li>Whether the forecast books' model had already seen the replayed days when the replay was run. If it had, their replay figures flatter "
      "them. This was not checked.</li></ul>")

    # ---------- appendix
    a("<h2 class='pb'>Appendix A. Every book</h2>")
    a(BOOK_HEAD + book_rows(rank) + "</tbody></table>")
    a("<h2 class='pb'>Appendix B. Day by day: today's four and the best pool found (plain walk)</h2>")
    a("<table style='width:86%'><thead><tr><th class='l'>Day</th><th class='l'>Source</th><th>Four: trades</th><th>Four: lost</th><th>Four: day %</th>"
      "<th>Best pool: trades</th><th>Best pool: lost</th><th>Best pool: day %</th></tr></thead><tbody>")
    tp = A["top_per"]
    for d in days:
        p, q = per[d], tp[d]
        a(f"<tr><td class='l'>{d}</td><td class='l'>{A['daysrc'][d]}</td><td>{p[1]}</td><td>{p[2]}</td>"
          f"<td class='{'neg' if p[0] < 0 else 'pos'}'>{pct(p[0])}</td><td>{q[1]}</td><td>{q[2]}</td>"
          f"<td class='{'neg' if q[0] < 0 else 'pos'}'>{pct(q[0])}</td></tr>")
    a("</tbody></table>")
    a("<p class='small'>Built by research/books12dec/build.py, analyse.py and report_pdf.py from data/replay/batch/today28_* (report 119) and "
      "data/paper. The figures are in research/books12dec/out/analysis.json.</p>")
    a("</body></html>")
    hp = os.path.join(OUT, "report.html")
    open(hp, "w", encoding="utf-8").write("".join(H))
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                        "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=180)
    print(r.stderr.strip()[-200:])
    print("written", PDF, os.path.getsize(PDF), "bytes")


if __name__ == "__main__":
    main()
