"""10 Dec 2026: the owner's report of research/winners/compound_report.py as a PDF, in plain words.

Reads out/compound_report.json and out/compound_c20_9y.json, writes out/compound_report.html and prints it to
docs/126_ONE_LAKH_ALL_IN_FROM_THE_FIRST_TAPE_10DEC.pdf with headless Chrome (text and vector charts only).

    py -3.13 research/winners/compound_pdf.py"""
import collections
import glob
import html
import json
import math
import os
import subprocess
import sys
from datetime import date

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compound_report as C                                                # noqa: E402
import system_report as SR                                                 # noqa: E402

OUT = SR.OUT
PDF = os.path.join(ROOT, "docs", "126_ONE_LAKH_ALL_IN_FROM_THE_FIRST_TAPE_10DEC.pdf")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
RS = "\u20b9"
MINUS = "\u2212"
HELPER = {"ts_c20_9y": "Leader", "spot_orb45": "Opening-range", "apex_edge": "Pullback", "noise_brk": "Early breakout"}
KIND = {"replay": "Replayed tape", "rebuilt": "Rebuilt from live books", "live": "Live paper account"}
WHY = [("FWD_TRAIL", "Price turned back (trailing stop)"), ("STALL_LOCK", "Stopped moving, profit kept"),
       ("RAMP_LOCK", "Profit locked"), ("BE_LOCK", "Fell back to the buying price"), ("STALL", "Price stopped moving"),
       ("TARGET", "Profit target reached"), ("TP", "Profit target reached"), ("STOP", "Stop loss"), ("SL", "Stop loss"),
       ("TIME", "Time was up"), ("BOOK", "Profit booked at a price level"), ("LOCK", "Profit locked"),
       ("TRAIL", "Price turned back (trailing stop)"), ("FLOOR", "Profit floor"), ("FLAT", "End of day")]


def inr(x, sign=False):
    """whole rupees with Indian commas: 23,98,67,099"""
    n = int(round(abs(x)))
    s = str(n)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    pre = (MINUS if x < 0 else "+") if sign else (MINUS if x < 0 else "")
    if sign and int(round(abs(x))) == 0:
        pre = ""
    return pre + RS + s


def words(x):
    a = abs(x)
    if a >= 1e7:
        return f"{a / 1e7:.2f} crore"
    if a >= 1e5:
        return f"{a / 1e5:.2f} lakh"
    return f"{a / 1e3:.1f} thousand"


def pct(x, d=1):
    return ("+" if x > 0 else MINUS if x < 0 else "") + f"{abs(x):,.{d}f} %"


def cls(x):
    return "up" if x > 0 else "dn" if x < 0 else ""


def why(reason):
    r = reason.replace("COUNCIL ", "").strip()
    for k, v in WHY:
        if r.startswith(k):
            return v
    return html.escape(r[:28]) or "Not recorded"


def dname(d, short=False):
    y, m, dd = (int(x) for x in d.split("-"))
    x = date(y, m, dd)
    return f"{x:%a} {dd} {x:%b}" if short else f"{x:%A} {dd} {x:%B} {y}"


def expiry_days():
    out = set()
    for d, (_src, books) in SR.load(C.noise_walk()).items():
        if any(t.get("expiry") == d for b in books.values() for t in b["trades"]):
            out.add(d)
    for p in glob.glob(os.path.join(ROOT, "data", "paper", "2026-12-??.json")):
        d = os.path.basename(p)[:10]
        J = json.load(open(p, encoding="utf-8"))
        if any(t.get("expiry") == d for b in J.values() if isinstance(b, dict) for t in (b.get("trades") or [])):
            out.add(d)
    return out


def recompute(trades, **kw):
    return C.compound([{k: t[k] for k in ("day", "src", "book", "strike", "rr", "entry", "exit", "t_in", "time_in", "time_out", "reason", "expiry")}
                       for t in trades], **kw)


def real_account():
    """the paper account's own live trades from its first day (9 Nov), with the rules it had on each day."""
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "2026-1?-??.json"))):
        d = os.path.basename(p)[:10]
        J = json.load(open(p, encoding="utf-8"))
        for t in sorted((J.get("conductor") or {}).get("trades") or [], key=lambda x: x["t_in"]):
            if t.get("exit") is not None and t.get("entry"):
                rows.append(C.row(d, "live", t, t.get("src") or ""))
    return C.compound(rows) if rows else []


def by_day(rows):
    days = collections.OrderedDict()
    for r in rows:
        days.setdefault(r["day"], []).append(r)
    return days


def chart_capital(days, start):
    W, H, L, R_, T, B = 720, 300, 74, 14, 16, 44
    pts = [("start", start)] + [(d, v[-1]["cap_after"]) for d, v in days.items()]
    lo, hi = 4.5, 8.6
    X = lambda i: L + (W - L - R_) * i / (len(pts) - 1)
    Y = lambda v: T + (H - T - B) * (1 - (math.log10(v) - lo) / (hi - lo))
    s = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial" font-size="10">']
    for e, lab in ((5, "1 lakh"), (6, "10 lakh"), (7, "1 crore"), (8, "10 crore")):
        s.append(f'<line x1="{L}" x2="{W - R_}" y1="{Y(10 ** e):.1f}" y2="{Y(10 ** e):.1f}" stroke="#c9d1dc" stroke-width="0.8"/>')
        s.append(f'<text x="{L - 6}" y="{Y(10 ** e) + 3.5:.1f}" text-anchor="end" fill="#333">{RS}{lab}</text>')
    path = " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(v):.1f}" for i, (_d, v) in enumerate(pts))
    s.append(f'<path d="{path}" fill="none" stroke="#1f5fbf" stroke-width="2"/>')
    for i, (d, v) in enumerate(pts):
        prev = pts[i - 1][1] if i else v
        s.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="2.6" fill="{"#1a8a3a" if v >= prev else "#c62828"}"/>')
        if i and (i - 1) % 3 == 0:
            s.append(f'<text x="{X(i):.1f}" y="{H - B + 14}" text-anchor="middle" fill="#333">{dname(d, True)[4:]}</text>')
    s.append(f'<text x="{L}" y="{H - 6}" fill="#555">Each dot is the money in the piggy bank at the end of one day. Green dot: the day made money. Red dot: the day lost money.</text>')
    s.append("</svg>")
    return "".join(s)


def chart_days(days):
    W, H, L, R_, T, B = 720, 250, 74, 14, 22, 40
    v = [100.0 * (x[-1]["cap_after"] / x[0]["cap_before"] - 1.0) for x in days.values()]
    cap = 250.0
    zero = T + (H - T - B) * cap / (cap + 60.0)
    k = (zero - T) / cap
    n = len(v)
    bw = (W - L - R_) / n
    s = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial" font-size="10">']
    for g in (-50, 0, 100, 200):
        y = zero - g * k
        s.append(f'<line x1="{L}" x2="{W - R_}" y1="{y:.1f}" y2="{y:.1f}" stroke="{"#555" if g == 0 else "#c9d1dc"}" stroke-width="0.8"/>')
        s.append(f'<text x="{L - 6}" y="{y + 3.5:.1f}" text-anchor="end" fill="#333">{pct(g, 0)}</text>')
    for i, (d, x) in enumerate(zip(days, v)):
        h = min(abs(x), cap) * k
        x0 = L + i * bw + 2
        y0 = zero - h if x >= 0 else zero
        s.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{bw - 4:.1f}" height="{max(h, 0.8):.1f}" fill="{"#1a8a3a" if x >= 0 else "#c62828"}"/>')
        if x > cap:
            s.append(f'<text x="{x0 + (bw - 4) / 2:.1f}" y="{T - 6}" text-anchor="middle" fill="#1a8a3a" font-weight="600">{pct(x, 0)}</text>')
        if i % 3 == 0:
            s.append(f'<text x="{x0 + (bw - 4) / 2:.1f}" y="{H - B + 14}" text-anchor="middle" fill="#333">{dname(d, True)[4:]}</text>')
    s.append(f'<text x="{L}" y="{H - 6}" fill="#555">One bar for each day. Green up: the day made money. Red down: it lost money. A bar taller than +250 % is cut off and shows its number.</text>')
    s.append("</svg>")
    return "".join(s)


def main():
    R = json.load(open(os.path.join(OUT, "compound_report.json"), encoding="utf-8"))
    T = R["trades"]
    start, final = R["start"], R["final"]
    days = by_day(T)
    exp = expiry_days()
    n, lost = len(T), sum(t["pnl"] <= 0 for t in T)
    dpc = {d: 100.0 * (v[-1]["cap_after"] / v[0]["cap_before"] - 1.0) for d, v in days.items()}
    d_dn = sum(x < 0 for x in dpc.values()); d_up = sum(x > 0 for x in dpc.values())
    best = max(dpc, key=dpc.get); worst = min(dpc, key=dpc.get)
    low = min(T, key=lambda t: t["cap_after"])
    peak, mdd, mdd_at = start, 0.0, None
    for t in T:
        peak = max(peak, t["cap_before"])
        if 1 - t["cap_after"] / peak > mdd:
            mdd, mdd_at = 1 - t["cap_after"] / peak, (t, peak)
    big = max(T, key=lambda t: t["lots"])
    kinds = collections.Counter(v[0]["src"] for v in days.values())
    # the honesty checks
    half = R["final_half_pct_cost"]
    no_best = recompute([t for t in T if t["day"] != best])[-1]["cap_after"]
    top3 = sorted(dpc, key=dpc.get, reverse=True)[:3]
    no_top3 = recompute([t for t in T if t["day"] not in top3])[-1]["cap_after"]
    live = recompute([t for t in T if t["src"] == "live"])
    live_days = by_day(live)
    c20 = json.load(open(os.path.join(OUT, "compound_c20_9y.json"), encoding="utf-8"))
    c20_half = recompute(c20, cost_pct=0.5)[-1]["cap_after"]
    real = real_account()
    real_days = by_day(real)
    books = collections.OrderedDict((b, [0, 0, 0.0]) for b in HELPER)
    for t in T:
        b = books[t["book"]]
        b[0 if t["pnl"] <= 0 else 1] += 1
        b[2] += t["ret"]

    css = """
@page { size: A4; margin: 14mm 12mm 14mm 12mm; }
@page wide { size: A4 landscape; margin: 12mm 10mm 12mm 10mm; }
* { box-sizing: border-box; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 11pt; line-height: 1.45; color: #1b1f24; margin: 0; }
h1 { font-size: 22pt; line-height: 1.2; margin: 0 0 4pt 0; }
h2 { font-size: 15pt; margin: 18pt 0 6pt 0; padding-bottom: 3pt; border-bottom: 1.5pt solid #1f5fbf; break-after: avoid; }
h3 { font-size: 12pt; margin: 12pt 0 4pt 0; break-after: avoid; }
p { margin: 0 0 7pt 0; }
ul { margin: 0 0 7pt 0; padding-left: 16pt; }
li { margin-bottom: 3pt; }
.sub { color: #444; font-size: 11pt; margin-bottom: 10pt; }
.cards { display: flex; gap: 8pt; margin: 10pt 0; }
.card { flex: 1; border: 1pt solid #c9d1dc; border-radius: 5pt; padding: 8pt 9pt; break-inside: avoid; }
.card .k { font-size: 8.5pt; text-transform: uppercase; letter-spacing: 0.4pt; color: #555; }
.card .v { font-size: 15pt; font-weight: 700; margin: 2pt 0; }
.card .n { font-size: 9pt; color: #444; }
.warn { border: 1.5pt solid #c62828; border-radius: 5pt; padding: 8pt 10pt; margin: 10pt 0; background: #fff6f5; break-inside: avoid; }
.warn h3 { margin-top: 0; color: #a31515; }
.note { border-left: 3pt solid #1f5fbf; padding: 5pt 9pt; margin: 8pt 0; background: #f3f7fd; break-inside: avoid; }
.fig { margin: 8pt 0 12pt 0; break-inside: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8.6pt; margin: 6pt 0 10pt 0; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
table.keep, .keepall { break-inside: avoid; }
th { background: #e9eef6; text-align: right; padding: 3.5pt 4pt; border: 0.6pt solid #b9c2cf; font-weight: 600; vertical-align: bottom; }
td { text-align: right; padding: 2.8pt 4pt; border: 0.6pt solid #d3d9e2; white-space: nowrap; font-variant-numeric: tabular-nums; }
th.l, td.l { text-align: left; }
td.w { white-space: normal; }
tbody tr:nth-child(even) td { background: #fafbfd; }
.up { color: #146c2e; font-weight: 600; }
.dn { color: #b3261e; font-weight: 600; }
.daysep td { border-top: 1.4pt solid #6b7787; }
.wide { page: wide; break-before: page; }
.wide table { font-size: 7.9pt; }
.small { font-size: 9pt; color: #444; }
.pb { break-before: page; }
"""
    H = []
    A = H.append
    A(f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>One lakh, all-in, from the first tape (21 Oct to 9 Dec 2026)</title><style>{css}</style></head><body>")
    A("<h1>What if the piggy bank started with one lakh rupees?</h1>")
    A(f"<p class='sub'>Today's live system, all-in on every trade, from the first usable recorded day ({dname(next(iter(days)))}) "
      f"to {dname(list(days)[-1])}. Paper money only. Report written on 10 December 2026.</p>")
    A("<div class='cards'>"
      f"<div class='card'><div class='k'>Money at the start</div><div class='v'>{inr(start)}</div><div class='n'>One lakh rupees on the first morning</div></div>"
      f"<div class='card'><div class='k'>Money at the end, on paper</div><div class='v'>{inr(final)}</div><div class='n'>About {RS}{words(final)}, after {len(days)} trading days</div></div>"
      f"<div class='card'><div class='k'>Trades</div><div class='v'>{lost} lost, {n - lost} won</div><div class='n'>{n} trades in all. {d_dn} days lost money, {d_up} days made money</div></div>"
      "</div>")
    A("<div class='warn'><h3>Please read this first: this is a pretend number</h3>"
      "<p>Nobody could really have turned one lakh into this much. The number is what the sums give when every rule works perfectly on paper. Four reasons it is too big:</p><ul>"
      f"<li><b>The shop does not have that many tickets.</b> Near the end, the sums buy up to {big['lots']:,} lots in one go "
      f"(on {dname(big['day'], True)}). No one can buy that many at one price. A real buyer of that size would push the price up against themself.</li>"
      f"<li><b>No charges are counted.</b> If every trade costs just half a rupee for every hundred rupees, the end money falls to {inr(half)} (about {RS}{words(half)}).</li>"
      f"<li><b>One lucky day does most of the work.</b> {dname(best, True)} made {pct(dpc[best], 0)} in a single day. Leave that one day out and the end money is {inr(no_best)} (about {RS}{words(no_best)}).</li>"
      f"<li><b>The rules were chosen after seeing these days.</b> The robot's rules were tuned on these same recordings, so they fit the past better than they will fit the future. Only the last {kinds['live']} days are the real live paper account.</li>"
      "</ul><p>This report shows what happened on paper. It is not a promise about any future day, and it is not advice to put in real money.</p></div>")

    A("<h2>1. The story, in simple words</h2>")
    A("<p>Think of a piggy bank with one lakh rupees in it. A robot looks after it.</p>")
    A("<ul><li><b>The market is a ticket shop.</b> The robot buys a ticket (an option on the Nifty index). If the ticket's price goes up, the robot sells it for more and the piggy bank grows. If the price goes down, the piggy bank shrinks.</li>"
      "<li><b>All-in.</b> Every time, the robot spends <b>all</b> the money in the piggy bank on tickets. It keeps nothing aside. So a good trade makes the whole piggy bank bigger, and a bad trade makes the whole piggy bank smaller.</li>"
      "<li><b>One trade at a time.</b> The robot holds only one kind of ticket at a time. It must sell before it can buy again.</li>"
      "<li><b>Tickets come in packs of 65.</b> One pack is called a lot. The robot buys as many whole packs as the money allows. A few rupees that cannot buy a whole pack wait in the piggy bank.</li>"
      "<li><b>Tomorrow starts with what is left today.</b> Whatever is in the piggy bank in the evening is what the robot starts with the next morning. Profit or loss, it all carries on.</li></ul>")
    A("<div class='keepall'><h3>The robot's four helpers</h3><p>Four helpers tell the robot when to buy. Whoever calls first, while the piggy bank is free, gets the trade.</p>")
    A("<table class='keep'><thead><tr><th class='l'>Helper</th><th class='l'>Name in the system</th><th class='l'>What it looks for</th><th>Lost</th><th>Won</th><th>Trades</th><th>Average result of one trade</th></tr></thead><tbody>")
    what = {"ts_c20_9y": "A strong push in the index. It is the leader and goes first.", "spot_orb45": "The index breaking out of its first 45 minutes' range.",
            "apex_edge": "A small step back inside a bigger move.", "noise_brk": "An unusually big move early in the day. It rests on weekly expiry days."}
    for b, (lo_, wo, s_) in books.items():
        A(f"<tr><td class='l'>{HELPER[b]}</td><td class='l'>{b}</td><td class='l w'>{what[b]}</td><td>{lo_}</td><td>{wo}</td><td>{lo_ + wo}</td><td class='{cls(s_)}'>{pct(s_ / max(lo_ + wo, 1), 2)}</td></tr>")
    A("</tbody></table>")
    A("<p class='small'>A trade counts as lost when it sold at or below its buying price.</p></div>")

    A("<h2>2. How the days were counted</h2>")
    A(f"<p>The laptop began recording the market in October. The first full recording (19 October) has a known fault in its data and is not used, so the count starts on {dname(next(iter(days)))}. There are {len(days)} trading days up to 9 December. They are of three kinds:</p>")
    A("<table><thead><tr><th class='l'>Kind of day</th><th>Days</th><th class='l'>Dates</th><th class='l'>Where the trades come from</th></tr></thead><tbody>"
      f"<tr><td class='l'>Replayed tape</td><td>{kinds['replay']}</td><td class='l'>21 Oct to 27 Nov</td><td class='l w'>The recording was played back through the system and each helper's trades were saved. Today's rules then decide which of those trades the piggy bank takes. The opening-range helper's stop loss (10 % since 2 December) is applied afterwards on the recorded prices. The early-breakout helper did not exist yet, so it is stepped through the recorded prices separately.</td></tr>"
      f"<tr><td class='l'>Rebuilt from live books</td><td>{kinds['rebuilt']}</td><td class='l'>30 Nov, 1 Dec, 2 Dec</td><td class='l w'>The helpers really traded live on paper on these days, but the account still held a different set of helpers. Today's rules are applied to the helpers' real live trades.</td></tr>"
      f"<tr><td class='l'>Live paper account</td><td>{kinds['live']}</td><td class='l'>3 Dec to 9 Dec</td><td class='l w'>The account's own trades, exactly as the live system took them on paper. Nothing is rebuilt.</td></tr>"
      "</tbody></table>")
    A("<div class='note'><b>Two checks were made on the sums.</b> First, with the older 20 % stop loss, every one of the 29 replayed and rebuilt days gives the same result as the study of 3 December. Second, the piggy bank was added up again trade by trade and ends on the same rupee. "
      "A played-back recording does not buy and sell at exactly the prices a live day would, so the replayed days are a little kinder than real life.</div>")

    A("<h2 class='pb'>3. How the piggy bank grew</h2>")
    A("<p>The steps on the left are special: each step up is <b>ten times</b> more money than the step below. Without that, the first weeks would be too small to see.</p>")
    A(f"<div class='fig'>{chart_capital(days, start)}</div>")
    A("<h3>Profit or loss of each day, in per cent</h3>")
    A(f"<div class='fig'>{chart_days(days)}</div>")
    t_, pk = mdd_at
    A("<h3>The scary parts</h3><ul>"
      f"<li><b>A bad start.</b> After the first two days the piggy bank had only {inr(days[list(days)[1]][-1]['cap_after'])} left of its {inr(start)}. Its lowest point was {inr(low['cap_after'])}, on {dname(low['day'], True)}.</li>"
      f"<li><b>The biggest fall.</b> From a high of {inr(pk)} the piggy bank fell to {inr(t_['cap_after'])} by {dname(t_['day'], True)}. That is {mdd * 100:.0f} out of every 100 rupees gone, because all the money is in every trade.</li>"
      f"<li><b>The worst day</b> was {dname(worst, True)}: {pct(dpc[worst])}. <b>The best day</b> was {dname(best, True)}: {pct(dpc[best])}.</li>"
      f"<li><b>Losing days come often.</b> {d_dn} of the {len(days)} days ended with less money than they started with.</li></ul>")

    A("<h2 class='pb'>4. The diary: every day's profit or loss</h2>")
    A("<p>Each row is one trading day. The morning money of a day is the evening money of the day before. A star marks a weekly expiry day.</p>")
    A("<table><thead><tr><th>Day</th><th class='l'>Date</th><th class='l'>Kind of day</th><th>Trades</th><th>Lost</th><th>Won</th><th>Morning money</th><th>Profit or loss of the day</th><th>Evening money</th><th>Day in %</th></tr></thead><tbody>")
    for i, (d, v) in enumerate(days.items(), 1):
        p = v[-1]["cap_after"] - v[0]["cap_before"]
        nl = sum(t["pnl"] <= 0 for t in v)
        A(f"<tr><td>{i}</td><td class='l'>{dname(d, True)}{' *' if d in exp else ''}</td><td class='l'>{KIND[v[0]['src']]}</td><td>{len(v)}</td><td>{nl}</td><td>{len(v) - nl}</td>"
          f"<td>{inr(v[0]['cap_before'])}</td><td class='{cls(p)}'>{inr(p, True)}</td><td>{inr(v[-1]['cap_after'])}</td><td class='{cls(p)}'>{pct(dpc[d])}</td></tr>")
    A(f"<tr><td colspan='3' class='l'><b>All {len(days)} days</b></td><td><b>{n}</b></td><td><b>{lost}</b></td><td><b>{n - lost}</b></td><td><b>{inr(start)}</b></td>"
      f"<td class='up'>{inr(final - start, True)}</td><td><b>{inr(final)}</b></td><td class='small'>{final / start:,.0f} times the start</td></tr>")
    A("</tbody></table>")

    A("<h2 class='pb'>5. Honest checks: the same sums, done other ways</h2>")
    A("<p>The big number depends a lot on how it is counted. Here is the same piggy bank counted in other fair ways. Every row starts with one lakh rupees and goes all-in.</p>")
    A("<table><thead><tr><th class='l'>How it is counted</th><th>Days</th><th>Lost</th><th>Won</th><th>Trades</th><th>Money at the end</th><th class='l'>In words</th></tr></thead><tbody>")

    def line(name, rows, fin=None, nd=None):
        fin = rows[-1]["cap_after"] if fin is None else fin
        l_ = sum(t["pnl"] <= 0 for t in rows)
        A(f"<tr><td class='l w'>{name}</td><td>{nd if nd is not None else len(by_day(rows))}</td><td>{l_}</td><td>{len(rows) - l_}</td><td>{len(rows)}</td><td><b>{inr(fin)}</b></td><td class='l'>{RS}{words(fin)}</td></tr>")
    line("<b>Today's system, as in this report</b> (no charges)", T)
    line("The same, but every trade costs 0.5 % of the money put in", T, half)
    line(f"The same, leaving out the single best day ({dname(best, True)})", [t for t in T if t["day"] != best], no_best)
    line("The same, leaving out the three best days (" + ", ".join(dname(d, True)[4:] for d in sorted(top3)) + ")", [t for t in T if t["day"] not in top3], no_top3)
    line("Only the days the live account really traded these rules (3 to 9 Dec), starting again from one lakh", live)
    line("The helper c20_9y trading alone on the same days, the usual yardstick for this system (no charges)", c20)
    line("c20_9y alone, with the 0.5 % charge on every trade", c20, c20_half)
    if real:
        line(f"The paper account as it really ran live from {dname(next(iter(real_days)), True)}, with the rules it had on each day", real)
    A("</tbody></table>")
    lv_l = sum(t["pnl"] <= 0 for t in live)
    A("<ul>"
      f"<li><b>The truest part is the smallest.</b> In the {len(live_days)} really-live days the account took {len(live)} trades, lost {lv_l} and won {len(live) - lv_l}, and one lakh became {inr(live[-1]['cap_after'])}. "
      f"Almost all of that came from one day ({dname(max(live_days, key=lambda d: live_days[d][-1]['cap_after'] / live_days[d][0]['cap_before']), True)}). Five days is far too few to judge any system.</li>"
      "<li><b>Per cent is the fair way to read this.</b> A lost trade late in the story costs crores only because the piggy bank is already huge by then. The same per cent loss in October cost a few thousand rupees.</li>"
      "<li><b>All-in means no cushion.</b> The piggy bank more than halved twice on the way. A real person living through that would feel very differently from a row in a table.</li>"
      "<li><b>These are paper results from past days.</b> They do not say what the system will do next, and this report is not advice to trade real money.</li></ul>")

    A("<div class='wide'><h2 style='margin-top:0'>6. Every trade, one after another</h2>")
    A(f"<p>All {n} trades in the order they happened. The piggy bank after one trade is the money for the next trade. A thick line starts a new day. CE is a call (gains when the index rises), PE is a put (gains when the index falls).</p>")
    A("<table><thead><tr><th>No.</th><th class='l'>Date</th><th>Bought</th><th>Sold</th><th class='l'>Helper</th><th>Ticket</th><th>Buy price</th><th>Sell price</th><th>Lots</th><th>Result</th><th>Profit or loss</th><th>Piggy bank after</th><th class='l'>Why it was sold</th></tr></thead><tbody>")
    prev = None
    for i, t in enumerate(T, 1):
        A(f"<tr{' class=daysep' if t['day'] != prev else ''}><td>{i}</td><td class='l'>{dname(t['day'], True)}</td><td>{t['time_in']}</td><td>{t['time_out']}</td>"
          f"<td class='l'>{HELPER.get(t['book'], t['book'])}</td><td>{t['strike']} {t['rr']}</td><td>{t['entry']:.2f}</td><td>{t['exit']:.2f}</td><td>{t['lots']:,}</td>"
          f"<td class='{cls(t['ret'])}'>{pct(t['ret'], 2)}</td><td class='{cls(t['pnl'])}'>{inr(t['pnl'], True)}</td><td>{inr(t['cap_after'])}</td><td class='l'>{why(t['reason'])}</td></tr>")
        prev = t["day"]
    A("</tbody></table>")
    A("<div class='keepall'><h3>Words used in this report</h3><ul class='small'>"
      "<li><b>Lot:</b> a pack of 65 option units. Options are bought in whole lots.</li>"
      "<li><b>All-in:</b> all the money in the piggy bank goes into every trade.</li>"
      "<li><b>Stop loss:</b> a rule that sells a losing ticket before the loss grows bigger.</li>"
      "<li><b>Trailing stop:</b> a rule that sells when the price turns back by a set amount from its best.</li>"
      "<li><b>Expiry day:</b> the last day of a weekly option. Prices move fastest on that day.</li>"
      "<li><b>Paper trading:</b> pretend trading. Prices are real, but no order goes to the market and no real money moves.</li></ul>"
      "<p class='small'>Sources: research/winners/compound_report.py (the sums), research/winners/out/compound_report.json (every trade), data/paper (live paper files), data/replay/batch/today28_&lt;day&gt; (replayed tapes).</p></div></div>")
    A("</body></html>")
    hp = os.path.join(OUT, "compound_report.html")
    open(hp, "w", encoding="utf-8").write("".join(H))
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                        "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=180)
    print(r.stderr.strip()[-300:])
    print("written", PDF, os.path.getsize(PDF), "bytes")
    print(dict(final=final, half=half, no_best=no_best, no_top3=no_top3, live=live[-1]["cap_after"], c20=c20[-1]["cap_after"], c20_half=c20_half,
               real=(real[-1]["cap_after"], len(real), sum(t["pnl"] <= 0 for t in real), len(real_days)) if real else None,
               best=(best, dpc[best]), worst=(worst, dpc[worst]), mdd=mdd, low=(low["day"], low["cap_after"]), big=(big["day"], big["lots"]), exp=sorted(exp)))


if __name__ == "__main__":
    main()
