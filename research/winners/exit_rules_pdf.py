"""10 Dec 2026 (owner): a plain-words PDF on how the live system books profit and takes stop losses.

Reads the rules' numbers from the code's own tables (no retyping), counts each selling reason on the 251 trades of
research/winners/out/compound_report.json (made by compound_report.py) and prints docs/127 with headless Chrome.
Reads only; writes the PDF and an HTML copy under research/winners/out.
"""
import collections
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from apex import config                                                    # noqa: E402
from apex.engine.council import c20_08, c20_8x, c20_9x, c20_9y_st15, c20_9y_tp60   # noqa: E402

OUT = os.path.join(ROOT, "research", "winners", "out")
PDF = os.path.join(ROOT, "docs", "127_HOW_THE_SYSTEM_BOOKS_PROFIT_AND_TAKES_STOP_LOSSES_10DEC.pdf")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
M = "\u2212"
HELPER = {"ts_c20_9y": "Leader", "spot_orb45": "Opening-range", "apex_edge": "Pullback", "noise_brk": "Early breakout"}

E, N_, X, R = c20_08.EXP, c20_08.NORM, c20_8x.EXTRA, c20_9x.R9P
ST, TP = c20_9y_st15.ST, c20_9y_tp60.TP_EXPIRY
ORB, EDGE = config.VARIANTS["spot_orb45"], config.VARIANTS["apex_edge"]


def pc(x, d=0):
    return f"{100 * x:.{d}f}"


def sgn(x, d=1):
    return ("+" if x > 0 else M if x < 0 else "") + f"{abs(x):.{d}f} %"


def cls(x):
    return "g" if x > 0 else "r" if x < 0 else ""


def kind(t):
    r = str(t["reason"]).replace("COUNCIL ", "")
    if t["book"] in ("ts_c20_9y", "noise_brk"):
        return "FORCED" if r.startswith("TIME (council") else r.split(" ")[0]
    if r.startswith("STOP"):
        return "STOP"
    if r.startswith("LOCK"):
        return "LOCK"
    if r.startswith("BOOK"):
        return "BOOKL" if "locked" in r else "BOOK"
    if r.startswith("TARGET"):
        return "TARGET"
    return "TIME" if "max hold" in r else "FLATTEN"


# (key, plain name, family) in the order the report explains them
NAMES = {
    "ts_c20_9y": [("SL", "Stop loss", "stop"), ("FWD_TRAIL", "Trailing stop (index turned back)", "trail"),
                  ("BE_LOCK", "Safety floor (small profit kept)", "floor"), ("STALL_LOCK", "Stall floor (stopped rising)", "floor"),
                  ("RAMP_LOCK", "Rising floor (big profit kept)", "floor"), ("TP", "Profit target, expiry day", "target"),
                  ("STALL", "Going nowhere after 15 minutes", "clock"), ("TIME", "Time is up", "clock"), ("FORCED", "End of day", "clock")],
    "noise_brk": [("SL", "Stop loss", "stop"), ("FWD_TRAIL", "Trailing stop (index turned back)", "trail"),
                  ("BE_LOCK", "Safety floor (small profit kept)", "floor"), ("STALL_LOCK", "Stall floor (stopped rising)", "floor"),
                  ("RAMP_LOCK", "Rising floor (big profit kept)", "floor"), ("TIME", "Time is up", "clock")],
    "spot_orb45": [("STOP", "Stop loss", "stop"), ("BOOK", "Booked at a price level", "target"),
                   ("BOOKL", "Booked at a price level, lock already on", "target"), ("LOCK", "Profit lock (fell back from its best)", "floor")],
    "apex_edge": [("STOP", "Stop loss", "stop"), ("TARGET", "Profit target", "target"), ("TIME", "Time is up (30 minutes)", "clock"),
                  ("FLATTEN", "End of day", "clock")],
}


def svg_path(pts, x0, x1, y0, y1, lo, hi):
    n = len(pts) - 1
    return " ".join(f"{x0 + (x1 - x0) * i / n:.1f},{y1 - (y1 - y0) * (v - lo) / (hi - lo):.1f}" for i, v in enumerate(pts))


def fig_stop():
    W, H, L, Rr, T, B = 520, 190, 52, 150, 16, 28
    lo, hi = 80, 106
    y = lambda v: B_y - (B_y - T) * (v - lo) / (hi - lo)   # noqa: E731
    B_y = H - B
    p = [100, 101, 99.5, 100.5, 98, 99, 96.5, 97.5, 95, 96, 93, 94, 91, 92, 89.5, 90.5, 88, 89, 86.5, 85]
    s = [f"<svg viewBox='0 0 {W} {H}' width='100%' xmlns='http://www.w3.org/2000/svg' font-family='Segoe UI, Arial' font-size='10'>"]
    s.append(f"<line x1='{L}' x2='{W - Rr}' y1='{y(100)}' y2='{y(100)}' stroke='#8a94a3' stroke-dasharray='4 3'/>")
    s.append(f"<line x1='{L}' x2='{W - Rr}' y1='{y(85)}' y2='{y(85)}' stroke='#c62828' stroke-width='1.6'/>")
    s.append(f"<polyline fill='none' stroke='#1f5fbf' stroke-width='2' points='{svg_path(p, L, W - Rr, T, B_y, lo, hi)}'/>")
    s.append(f"<circle cx='{L}' cy='{y(100)}' r='4' fill='#1b7f3b'/><circle cx='{W - Rr}' cy='{y(85)}' r='4' fill='#c62828'/>")
    s.append(f"<text x='{L - 6}' y='{y(100) + 3}' text-anchor='end'>100</text><text x='{L - 6}' y='{y(85) + 3}' text-anchor='end'>85</text>")
    s.append(f"<text x='{W - Rr + 8}' y='{y(100) + 3}' fill='#444'>Bought at 100</text>")
    s.append(f"<text x='{W - Rr + 8}' y='{y(85) + 3}' fill='#c62828'>Stop line: sold here</text>")
    s.append(f"<text x='{L}' y='{H - 8}' fill='#555'>Time goes this way. The blue line is the ticket's price.</text></svg>")
    return "".join(s)


def fig_trail():
    W, H, L, Rr, T, B = 520, 200, 52, 150, 16, 28
    lo, hi = -48, 110
    B_y = H - B
    y = lambda v: B_y - (B_y - T) * (v - lo) / (hi - lo)   # noqa: E731
    p = [0, 8, 5, 18, 14, 30, 26, 45, 40, 58, 52, 70, 64, 82, 76, 90, 84, 72, 78, 62, 50]
    best, tr = [], []
    m = -1e9
    for v in p:
        m = max(m, v)
        best.append(m)
        tr.append(m - 40)
    s = [f"<svg viewBox='0 0 {W} {H}' width='100%' xmlns='http://www.w3.org/2000/svg' font-family='Segoe UI, Arial' font-size='10'>"]
    s.append(f"<polyline fill='none' stroke='#c62828' stroke-width='1.6' stroke-dasharray='5 3' points='{svg_path(tr, L, W - Rr, T, B_y, lo, hi)}'/>")
    s.append(f"<polyline fill='none' stroke='#1f5fbf' stroke-width='2' points='{svg_path(p, L, W - Rr, T, B_y, lo, hi)}'/>")
    s.append(f"<circle cx='{L}' cy='{y(0)}' r='4' fill='#1b7f3b'/><circle cx='{W - Rr}' cy='{y(50)}' r='4' fill='#c62828'/>")
    xb = L + (W - Rr - L) * 15 / 20
    s.append(f"<line x1='{xb}' x2='{xb}' y1='{y(90)}' y2='{y(50)}' stroke='#555' stroke-width='0.8'/>")
    s.append(f"<text x='{xb - 5}' y='{y(52) + 3}' text-anchor='end' fill='#555'>40 points</text>")
    s.append(f"<text x='{xb}' y='{y(90) - 6}' text-anchor='middle' fill='#1b7f3b'>Best so far</text>")
    s.append(f"<text x='{L - 6}' y='{y(0) + 3}' text-anchor='end'>Buy</text>")
    s.append(f"<text x='{W - Rr + 8}' y='{y(50) + 3}' fill='#c62828'>Sold: 40 points below</text><text x='{W - Rr + 8}' y='{y(50) + 15}' fill='#c62828'>the best</text>")
    s.append(f"<text x='{L}' y='{H - 8}' fill='#555'>Blue: the index (for a call ticket). Red dashes: the trailing line. It only ever moves up.</text></svg>")
    return "".join(s)


def floor_norm(g):
    """Normal-day floor (% of entry) for a peak gain g %, without the stall rule: c20_9x._floor0."""
    g /= 100.0
    if g < R["R_ARM"]:
        return None
    if g < R["R0"]:
        return 100 * X["BE_LOCK"]
    if g < R["R1"]:
        u = (g - R["R0"]) / (R["R1"] - R["R0"])
        return 100 * max(X["BE_LOCK"], g * (R["K0"] + (R["K1"] - R["K0"]) * u))
    return 100 * R["K1"] * g


def floor_exp(g):
    g /= 100.0
    if g >= X["GB_ARM"]:
        return 100 * X["GB_KEEP"] * g
    if g >= X["BE_ARM"]:
        return 100 * max(X["BE_LOCK"], X["MID_KEEP"] * g)
    return None


def fig_floor():
    W, H, L, Rr, T, B = 520, 210, 52, 150, 16, 28
    lo, hi = -6, 46
    B_y = H - B
    y = lambda v: B_y - (B_y - T) * (v - lo) / (hi - lo)   # noqa: E731
    p = [0, 3, 1, 6, 4, 9, 7, 13, 11, 18, 15, 24, 21, 30, 27, 36, 33, 40, 34, 28, floor_norm(40)]
    fl, m, best = [], -1e9, None
    for v in p:
        m = max(m, v)
        f = floor_norm(m)
        best = f if best is None else (best if f is None else max(best, f))
        fl.append(best)
    n = len(p) - 1
    xs = [L + (W - Rr - L) * i / n for i in range(len(p))]
    s = [f"<svg viewBox='0 0 {W} {H}' width='100%' xmlns='http://www.w3.org/2000/svg' font-family='Segoe UI, Arial' font-size='10'>"]
    for v in (0, 10, 20, 30, 40):
        s.append(f"<line x1='{L}' x2='{W - Rr}' y1='{y(v)}' y2='{y(v)}' stroke='#e1e5ea'/><text x='{L - 6}' y='{y(v) + 3}' text-anchor='end'>{'+' if v else ''}{v} %</text>")
    d = ""
    for i, f in enumerate(fl):
        if f is None:
            continue
        d += (f"M{xs[i]:.1f},{y(f):.1f} " if not d else f"H{xs[i]:.1f} V{y(f):.1f} ")
    s.append(f"<path d='{d}' fill='none' stroke='#c62828' stroke-width='1.8'/>")
    s.append(f"<polyline fill='none' stroke='#1f5fbf' stroke-width='2' points='{svg_path(p, L, W - Rr, T, B_y, lo, hi)}'/>")
    s.append(f"<circle cx='{L}' cy='{y(0)}' r='4' fill='#1b7f3b'/><circle cx='{W - Rr}' cy='{y(p[-1])}' r='4' fill='#c62828'/>")
    s.append(f"<text x='{W - Rr + 8}' y='{y(p[-1]) + 3}' fill='#c62828'>Sold at the floor:</text><text x='{W - Rr + 8}' y='{y(p[-1]) + 15}' fill='#c62828'>about {fl[-1]:.0f} % profit kept</text>")
    s.append(f"<text x='{W - Rr + 8}' y='{y(40) + 3}' fill='#1b7f3b'>Best: +40 %</text>")
    s.append(f"<text x='{L}' y='{H - 8}' fill='#555'>Blue: the ticket's profit. Red steps: the floor under it. The floor climbs but never comes down.</text></svg>")
    return "".join(s)


def main():
    J = json.load(open(os.path.join(OUT, "compound_report.json"), encoding="utf-8"))
    T = J["trades"]
    days = sorted({t["day"] for t in T})
    S = collections.defaultdict(list)
    for t in T:
        S[(t["book"], kind(t))].append(t["ret"])
    for (b, k) in S:
        assert any(k == x[0] for x in NAMES[b]), (b, k)
    rets = [t["ret"] for t in T]
    lost = [x for x in rets if x <= 0]
    won = [x for x in rets if x > 0]
    fam = collections.defaultdict(list)
    for b, rows in NAMES.items():
        for k, _nm, f in rows:
            fam[f] += S.get((b, k), [])
    deep = sum(1 for x in rets if x < -16)

    css = """
@page { size: A4; margin: 14mm 12mm 14mm 12mm; }
* { box-sizing: border-box; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 11pt; line-height: 1.45; color: #1b1f24; margin: 0; }
h1 { font-size: 22pt; line-height: 1.2; margin: 0 0 4pt 0; }
h2 { font-size: 15pt; margin: 18pt 0 6pt 0; padding-bottom: 3pt; border-bottom: 1.5pt solid #1f5fbf; break-after: avoid; }
h3 { font-size: 12pt; margin: 12pt 0 4pt 0; break-after: avoid; }
p { margin: 0 0 7pt 0; }
ul, ol { margin: 0 0 7pt 0; padding-left: 16pt; }
li { margin-bottom: 3pt; }
.sub { color: #444; margin-bottom: 10pt; }
.cards { display: flex; gap: 8pt; margin: 10pt 0; }
.card { flex: 1; border: 1pt solid #c9d1dc; border-radius: 5pt; padding: 8pt 9pt; break-inside: avoid; }
.card .k { font-size: 8.5pt; text-transform: uppercase; letter-spacing: 0.4pt; color: #555; }
.card .v { font-size: 15pt; font-weight: 700; margin: 2pt 0; }
.card .n { font-size: 9pt; color: #444; }
.warn { border: 1.5pt solid #c62828; border-radius: 5pt; padding: 8pt 10pt; margin: 10pt 0; background: #fff6f5; break-inside: avoid; }
.warn h3 { margin-top: 0; color: #a31515; }
.note { border-left: 3pt solid #1f5fbf; padding: 5pt 9pt; margin: 8pt 0; background: #f3f7fd; break-inside: avoid; }
.fig { margin: 6pt 0 10pt 0; break-inside: avoid; border: 0.6pt solid #d3d9e2; border-radius: 4pt; padding: 6pt; }
.keepall { break-inside: avoid; }
.pb { break-before: page; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 6pt 0 10pt 0; break-inside: avoid; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th { background: #e9eef6; text-align: right; padding: 3.5pt 5pt; border: 0.6pt solid #b9c2cf; font-weight: 600; vertical-align: bottom; }
td { text-align: right; padding: 3pt 5pt; border: 0.6pt solid #d3d9e2; font-variant-numeric: tabular-nums; vertical-align: top; }
th.l, td.l { text-align: left; }
td.g { color: #1b7f3b; font-weight: 600; } td.r { color: #c62828; font-weight: 600; }
.small { font-size: 9pt; color: #444; }
"""
    H = []
    A = H.append
    A(f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>How the system books profit and takes stop losses</title><style>{css}</style></head><body>")
    A("<h1>How the robot decides when to sell</h1>")
    A("<p class='sub'>How today's live system books a profit and how it takes a stop loss, rule by rule, with what each rule did "
      f"on the {len(T)} recorded trades ({len(days)} trading days, 21 October to 9 December 2026). Paper money only. Written on 10 December 2026.</p>")
    A("<div class='cards'>"
      f"<div class='card'><div class='k'>Trades looked at</div><div class='v'>{len(lost)} lost, {len(won)} won</div><div class='n'>{len(T)} trades of the four helpers</div></div>"
      f"<div class='card'><div class='k'>A usual losing trade</div><div class='v'>{sgn(sum(lost) / len(lost))}</div><div class='n'>The worst one was {sgn(min(rets))}</div></div>"
      f"<div class='card'><div class='k'>A usual winning trade</div><div class='v'>{sgn(sum(won) / len(won))}</div><div class='n'>The best one was {sgn(max(rets))}</div></div></div>")
    A("<div class='note'><b>The short answer.</b> The robot never decides by feeling. Every second it checks a short list of rules. "
      "A <b>stop loss</b> sells a losing ticket before the loss gets big. A <b>trailing stop</b> and a <b>floor</b> sell a winning ticket when it starts "
      "falling back, so some profit is kept. A <b>target</b> sells when the profit is big enough. A <b>clock</b> sells a ticket that takes too long. "
      "Whichever rule says \"sell\" first, wins.</div>")

    A("<h2>1. The story, in simple words</h2>")
    A("<p>Think of a piggy bank and a robot. The robot buys a <b>ticket</b> (an option on the Nifty index) with all the money in the piggy bank. "
      "If the ticket's price goes up, the piggy bank grows. If it goes down, the piggy bank shrinks.</p>")
    A("<p>Buying is only half the job. The other half is knowing <b>when to sell</b>. Sell too early and a good trade stays small. "
      "Sell too late and a good trade can turn into a bad one. So the robot has rules for selling, and it follows them every single second.</p>")
    A("<p>There are five kinds of selling rule:</p>")
    A("<table><thead><tr><th class='l'>Kind of rule</th><th class='l'>What it is like</th><th class='l'>What it is for</th><th>Trades</th><th>Lost</th><th>Average result</th></tr></thead><tbody>")
    like = [("stop", "Stop loss", "A safety net under a tightrope walker.", "Sells a losing ticket before the loss grows."),
            ("trail", "Trailing stop", "A dog on a lead that follows you uphill but will not go back down.", "Lets a winner run, sells when the index turns back."),
            ("floor", "Floor (profit lock)", "A staircase: once you climb a step, you cannot fall below it.", "Makes sure a ticket that was well up is not sold at a loss."),
            ("target", "Target", "A finish line.", "Sells when the profit has reached a set size."),
            ("clock", "Clock", "A school bell.", "Sells a ticket that is taking too long, and everything at day end.")]
    for f, nm, lk, fr in like:
        r = fam[f]
        A(f"<tr><td class='l'><b>{nm}</b></td><td class='l'>{lk}</td><td class='l'>{fr}</td><td>{len(r)}</td><td>{sum(1 for x in r if x <= 0)}</td>"
          f"<td class='{cls(sum(r) / len(r))}'>{sgn(sum(r) / len(r))}</td></tr>")
    A("</tbody></table>")
    A("<p class='small'>A trade counts as lost when it sold at or below its buying price. \"Average result\" is the average rise or fall of the ticket's price, in per cent of the buying price.</p>")
    A("<p>The robot has <b>four helpers</b>. Each helper finds its own trades and each has its own selling rules. "
      "When the piggy bank follows a helper into a trade, it also sells exactly when that helper sells. The piggy bank has no extra selling rule of its own.</p>")

    # ---- 2 leader
    A("<h2 class='pb'>2. The Leader's rules (ts_c20_9y) and the Early-breakout helper (noise_brk)</h2>")
    A("<p>These two helpers share one set of selling rules. The Leader takes about half of all trades, so these rules matter most. "
      "The numbers change on a <b>weekly expiry day</b> (the last day of the ticket's life, when prices move fastest). "
      "The Early-breakout helper does not trade on expiry days at all.</p>")
    A(f"<h3>Rule 1: the stop loss, {pc(N_['sl'])} %</h3>")
    A(f"<p>If the price a buyer would pay for the ticket falls <b>{pc(N_['sl'])} % below the buying price</b>, the robot sells. "
      f"Bought at 100, the stop line is at {100 - 100 * N_['sl']:.0f}. It is the same on every kind of day.</p>")
    A(f"<div class='fig'>{fig_stop()}</div>")
    A(f"<h3>Rule 2: the trailing stop on the index</h3>")
    A(f"<p>This rule watches the <b>index</b>, not the ticket. The robot remembers the best level the index has reached since it bought. "
      f"If the index comes back <b>{N_['trail']:.0f} points</b> from that best level on a normal day, or <b>{E['trail']:.0f} points</b> on an expiry day, it sells. "
      f"On a normal day the {N_['trail']:.0f} points shrink towards {N_['trail'] * R['DT_LO']:.0f} as the ticket gains, so a winner is held on a shorter lead.</p>")
    A("<p>If the index never went the right way, this rule sells at a loss. If the index ran a long way first, it sells at a profit. That is why this one rule has both the biggest winners and many small losers.</p>")
    A(f"<div class='fig'>{fig_trail()}</div>")
    A("<h3>Rule 3: the floor, so a winner does not become a loser</h3>")
    A("<p>Once a ticket has been up by a certain amount, the robot draws a floor under it. If the price falls back to the floor, it sells. "
      "The floor can only go up, never down.</p>")
    A("<div class='keepall'><table><thead><tr><th class='l'>Kind of day</th><th class='l'>When the ticket's best profit has been</th><th class='l'>The floor is at</th><th class='l'>Name in the system</th></tr></thead><tbody>")
    A(f"<tr><td class='l'>Normal day</td><td class='l'>{pc(R['R_ARM'])} % or more</td><td class='l'>+{pc(X['BE_LOCK'])} % (a tiny profit)</td><td class='l'>BE_LOCK</td></tr>")
    A(f"<tr><td class='l'>Normal day</td><td class='l'>{pc(R['R_ARM'])} % or more, and no new best for {R['STALL_TIME'] // 60} minutes</td><td class='l'>{pc(R['STALL_LOCK'])} % of the best profit (best +10 % gives a floor at +{10 * R['STALL_LOCK']:.1f} %)</td><td class='l'>STALL_LOCK</td></tr>")
    A(f"<tr><td class='l'>Normal day</td><td class='l'>{pc(R['R0'])} % to {pc(R['R1'])} %</td><td class='l'>{pc(R['K0'])} % of the best profit, rising to {pc(R['K1'])} % (best +30 % gives about +{floor_norm(30):.0f} %)</td><td class='l'>RAMP_LOCK</td></tr>")
    A(f"<tr><td class='l'>Normal day</td><td class='l'>{pc(R['R1'])} % or more</td><td class='l'>{pc(R['K1'])} % of the best profit (best +60 % gives +{floor_norm(60):.0f} %)</td><td class='l'>GIVEBACK</td></tr>")
    A(f"<tr><td class='l'>Expiry day</td><td class='l'>{pc(X['BE_ARM'])} % or more</td><td class='l'>+{pc(X['BE_LOCK'])} %, or {pc(X['MID_KEEP'])} % of the best profit if that is more (best +30 % gives +{floor_exp(30):.0f} %)</td><td class='l'>BE_LOCK</td></tr>")
    A("</tbody></table></div>")
    A(f"<div class='fig'>{fig_floor()}</div>")
    A(f"<h3>Rule 4: the profit target, expiry days only (+{pc(TP)} %)</h3>")
    A(f"<p>On an expiry day a ticket can jump and fall back within a minute. So when the Leader's ticket is <b>{pc(TP)} % up</b>, it sells at once and takes the money. "
      "On a normal day there is no target: the trailing stop and the floors decide.</p>")
    A("<h3>Rule 5: the clocks</h3>")
    A(f"<ul><li><b>Expiry day:</b> a ticket is held for {E['hold'] // 60} minutes at most. On its last day a ticket loses a little value every minute just by waiting, like ice melting.</li>"
      f"<li><b>Normal day:</b> a ticket is held for {N_['hold'] // 60} minutes at most.</li>"
      f"<li><b>Going nowhere (Leader only, normal days):</b> after {ST['AFTER'] // 60} minutes, if the ticket was never {pc(ST['PK'])} % up and sits within {pc(ST['BAND'])} % of the buying price, it is sold. The money is freed for the next trade.</li>"
      "<li><b>End of day:</b> anything still held is sold at 15:00 on an expiry day and at 15:20 on a normal day.</li></ul>")
    A("<div class='keepall'><h3>What each of these rules did on the recorded trades</h3>")
    A("<table><thead><tr><th class='l'>Helper</th><th class='l'>Why it sold</th><th>Trades</th><th>Lost</th><th>Won</th><th>Average result</th><th>Worst</th><th>Best</th></tr></thead><tbody>")

    def rows(b):
        for k, nm, _f in NAMES[b]:
            r = S.get((b, k))
            if not r:
                continue
            lo_ = sum(1 for x in r if x <= 0)
            A(f"<tr><td class='l'>{HELPER[b]}</td><td class='l'>{nm}</td><td>{len(r)}</td><td>{lo_}</td><td>{len(r) - lo_}</td>"
              f"<td class='{cls(sum(r) / len(r))}'>{sgn(sum(r) / len(r))}</td><td class='{cls(min(r))}'>{sgn(min(r))}</td><td class='{cls(max(r))}'>{sgn(max(r))}</td></tr>")
    rows("ts_c20_9y")
    rows("noise_brk")
    A("</tbody></table>")
    A("<p class='small'>The Leader's stop losses, safety floors, targets and 15-minute time exits were almost all on expiry days. "
      "A safety floor aims at a tiny profit, but the sale happens at the next price that arrives, so a few of them ended a little below zero.</p></div>")

    # ---- 3 ORB
    A("<h2>3. The Opening-range helper's rules (spot_orb45)</h2>")
    A("<p>This helper buys when the index breaks out of the range it made between 09:15 and 10:00. It sells in one of these ways:</p>")
    A(f"<ul><li><b>Stop loss, {ORB['prem_hard_stop']:.0f} %.</b> If the ticket is {ORB['prem_hard_stop']:.0f} % below its buying price, it is sold. This was 20 % until 1 December; the owner changed it to {ORB['prem_hard_stop']:.0f} % from 2 December.</li>"
      "<li><b>Back inside the range.</b> If the index goes all the way back through the other side of the opening range, the reason for the trade is gone and it is sold. "
      "On the recorded trades the 10 % stop always came first.</li>"
      f"<li><b>Booked at a price level.</b> When it buys, the helper notes the next well-known level ahead that is at least {ORB['orb_gap']:.0f} index points away: yesterday's high, low or close, or a pivot level. "
      "When the index reaches that level, the ticket is sold and the profit is booked. This is its finish line.</li>"
      f"<li><b>Profit lock.</b> Once the ticket is {ORB['lock_pct']:.0f} % up, a lock switches on. From then, if the ticket falls {ORB['lock_trail_pct']:.0f} % from its best price, it is sold. "
      "Example from 21 October: bought at 192.20, best price 235.90, sold at 211.10, a profit of 9.8 %.</li>"
      f"<li><b>End of day.</b> Anything still held is sold at {ORB['pb_flatten'][0]}:{ORB['pb_flatten'][1]:02d}.</li></ul>")
    A("<table><thead><tr><th class='l'>Helper</th><th class='l'>Why it sold</th><th>Trades</th><th>Lost</th><th>Won</th><th>Average result</th><th>Worst</th><th>Best</th></tr></thead><tbody>")
    rows("spot_orb45")
    A("</tbody></table>")

    # ---- 4 pullback
    A("<h2>4. The Pullback helper's rules (apex_edge)</h2>")
    A("<p>This helper has the simplest rules of all: a box around the buying price, and a timer.</p>")
    A(f"<ul><li><b>Profit target, +{EDGE['prem_tgt']:.0f} %.</b> Bought at 100, sold at {100 + EDGE['prem_tgt']:.0f}.</li>"
      f"<li><b>Stop loss, {M}{EDGE['prem_stop']:.0f} %.</b> Bought at 100, sold at {100 - EDGE['prem_stop']:.0f}.</li>"
      f"<li><b>Timer, {EDGE['max_hold_s'] // 60} minutes.</b> If neither line is touched in {EDGE['max_hold_s'] // 60} minutes, it is sold at whatever the price is.</li>"
      f"<li><b>End of day.</b> Anything still held is sold at {EDGE['pb_flatten'][0]}:{EDGE['pb_flatten'][1]:02d}.</li></ul>")
    A(f"<p>The target is twice as far away as the stop. So this helper can lose two trades for every one it wins on target and still come out level.</p>")
    A("<table><thead><tr><th class='l'>Helper</th><th class='l'>Why it sold</th><th>Trades</th><th>Lost</th><th>Won</th><th>Average result</th><th>Worst</th><th>Best</th></tr></thead><tbody>")
    rows("apex_edge")
    A("</tbody></table>")

    # ---- 5 order, fills
    A("<h2>5. Which rule goes first, and how the sale happens</h2>")
    A("<p>For the Leader, the rules are checked in this order every second. The first one that says \"sell\" is the one that counts:</p>")
    A("<ol><li>Stop loss.</li><li>Profit target (expiry days).</li><li>The floor, if one has been drawn.</li><li>Trailing stop on the index.</li><li>The clocks.</li></ol>")
    A("<ul><li><b>The sale happens at the next price that arrives.</b> When a rule says \"sell\", the robot sells at the next fresh price of that ticket, not at the line itself. "
      f"That is why a {pc(N_['sl'])} % stop shows results like {M}14 % or {M}16 %, and once {sgn(min(rets))}.</li>"
      "<li><b>The robot does not decide on old prices.</b> If prices stop arriving for a few seconds, the price rules wait for a fresh one. The clock rules never wait.</li>"
      "<li><b>If the index number itself goes stale</b>, the trailing stop switches to watching the ticket's own price until the index comes back.</li>"
      "<li><b>The whole system closes everything by 15:40</b> (from 7 December), and a ticket that expires that day by 15:25.</li></ul>")
    A("<h3>What the system does not have</h3>")
    A("<ul><li><b>No daily loss limit.</b> After a losing trade, or a losing morning, it keeps trading. That is the owner's rule.</li>"
      "<li><b>No smaller bets after a loss.</b> Every trade uses all the money in the piggy bank.</li>"
      "<li><b>No selling half.</b> A ticket is sold all at once, never in parts.</li>"
      "<li><b>No rule on the piggy bank itself.</b> It simply copies the helper it followed.</li></ul>")

    A("<h2>6. Honest notes</h2>")
    A("<div class='warn'><h3>A stop loss is a rule, not a promise</h3><ul>"
      f"<li><b>Losses can be bigger than the line.</b> {deep} of the {len(T)} trades lost more than 16 %, and the worst lost {abs(min(rets)):.1f} %, because the price jumped past the stop before the sale.</li>"
      f"<li><b>Because every trade is all-in, a stop loss costs that share of the whole piggy bank.</b> A {pc(N_['sl'])} % stop means about {pc(N_['sl'])} rupees gone out of every 100. Three in a row leave about {100 * (1 - N_['sl']) ** 3:.0f}.</li>"
      "<li><b>On paper, a sale always finds a buyer.</b> In a real market a big order moves the price, so real sales would be worse than these.</li>"
      f"<li><b>Most of these trades are replayed recordings.</b> Only the last 5 of the {len(days)} days are the live paper account, and the rules were tuned on these same days. They say how the rules behaved in the past, not how they will behave next.</li>"
      "</ul><p>This report explains how the system works. It is not advice to trade real money.</p></div>")
    A("<div class='keepall'><h3>Words used in this report</h3><ul class='small'>"
      "<li><b>Ticket:</b> an option on the Nifty index. A call gains when the index rises; a put gains when it falls.</li>"
      "<li><b>Index points:</b> the Nifty's own number. If the Nifty goes from 26,000 to 26,040 it has moved 40 points.</li>"
      "<li><b>Expiry day:</b> the last day of a weekly option's life.</li>"
      "<li><b>All-in:</b> all the money in the piggy bank goes into every trade.</li>"
      "<li><b>Paper trading:</b> pretend trading. Prices are real, but no order goes to the market and no real money moves.</li></ul>"
      "<p class='small'>Where the rules live in the code: apex/engine/council/c20_08.py (stop, trail, clocks), c20_8x.py and c20_9x.py (floors), c20_9y_tp60.py (target), "
      "c20_9y_st15.py (going nowhere), apex/config.py and apex/engine/paper.py (Opening-range and Pullback helpers). "
      "The counts come from research/winners/out/compound_report.json, the same 251 trades as report 126.</p></div>")
    A("</body></html>")
    hp = os.path.join(OUT, "exit_rules_report.html")
    open(hp, "w", encoding="utf-8").write("".join(H))
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                        "file:///" + hp.replace("\\", "/")], capture_output=True, text=True, timeout=180)
    print(r.stderr.strip()[-200:])
    print("written", PDF, os.path.getsize(PDF), "bytes")
    print({f: (len(v), sum(1 for x in v if x <= 0), round(sum(v) / len(v), 2)) for f, v in fam.items()}, "deep", deep)


if __name__ == "__main__":
    main()
