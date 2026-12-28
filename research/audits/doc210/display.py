"""Offline, read-only view of a Doc 210 paper session."""

from html import escape
from math import isfinite


def _text(value):
    return "—" if value is None else escape(str(value))


def _number(value):
    return type(value) in (int, float) and isfinite(value)


def _amount(value):
    return f"{value:,.2f}" if _number(value) else "—"


def _position(side):
    states = [label for key, label in (("open", "Holding"), ("pending", "Pending")) if side.get(key)]
    if states:
        return '<b class="active">' + " + ".join(states) + "</b>"
    return "Flat" if side.get("open") is False and side.get("pending") is False else "—"


def _book(name, book, comparable):
    sides = book.get("native") or {}, book.get("variant") or {}
    original, shadow = sides
    notes, skipped = [], []
    for label, side in zip(("Original", "Shadow"), sides):
        issue = side.get("issue")
        if issue or not all(_number(side.get(k)) for k in ("net", "fees")):
            notes.append(f"{label} · {_text(issue or 'Incomplete pricing')}")
        if side.get("unaffordable"):
            skipped.append(f"{label} · unaffordable orders {_text(side['unaffordable'])}")
    delta = None
    if comparable and not notes:
        delta = round(shadow["net"] - original["net"], 2)
    change, tone = "—", ""
    if delta is not None:
        change = f"{delta:+,.2f}" if delta else "0.00"
        tone = "up" if delta > 0 else "down" if delta < 0 else ""
    active = any(s.get("open") or s.get("pending") for s in sides)
    veto, unknown = book.get("veto"), book.get("unknown")

    def pair(label, values, cls=""):
        a, b = values
        return (f'<td data-label="{label}" class="{cls}"><span>{a}</span>'
                f'<span>{b}</span></td>')

    warning = ""
    if skipped:
        warning = f'<tr class="skipped"><td colspan="11">{" • ".join(skipped)}</td></tr>'
    if notes:
        warning += f'<tr class="issue"><td colspan="11">{" • ".join(notes)}</td></tr>'
    return f"""
<tbody data-delta="{delta if delta is not None else ''}" data-check="{int(bool(notes))}"
       data-active="{int(active)}" data-veto="{_text(veto)}" data-unknown="{_text(unknown)}">
<tr>
<th scope="row"><code>{_text(name)}</code><small>{_text(book.get('rule'))}</small></th>
{pair("Side", ("Original", "Shadow"), "side")}
{pair("Trades", (_text(s.get("trades")) for s in sides))}
{pair("Wins", (_text(s.get("wins")) for s in sides))}
{pair("Losses", (_text(s.get("losses")) for s in sides))}
{pair("Fees ₹", (_amount(s.get("fees")) for s in sides))}
{pair("Touch", (_text(s.get("touch")) for s in sides))}
{pair("Position", map(_position, sides))}
{pair("Net ₹", (_amount(s.get("net")) for s in sides), "net")}
<td class="delta {tone}">{change}</td>
<td class="checks"><span>Vetoes <b>{_text(veto)}</b></span><span>Unknown <b>{_text(unknown)}</b></span></td>
</tr>{warning}</tbody>"""


def render(report) -> str:
    """Return a complete HTML snapshot. Never add the overlapping books together."""
    books = report.get("books") or {}
    issues = report.get("issues") or []
    comparable = report.get("comparable") is True and not issues and not report.get("gaps")
    rows = "".join(_book(name, book, comparable) for name, book in books.items())
    notice = ""
    if not comparable:
        detail = "".join(f"<li>{_text(i)}</li>" for i in issues)
        notice = ('<aside role="alert"><strong>Comparison unavailable.</strong> '
                  'Figures are for inspection only. Net differences are hidden.'
                  + (f"<ul>{detail}</ul>" if detail else "") + "</aside>")
    for warning in report.get("coverage") or ():
        notice += f'<aside>{_text(warning)}</aside>'
    if report.get("input_warning"):
        notice += f'<aside role="status"><strong>Last input</strong> · {_text(report["input_warning"])}</aside>'
    status, written = report.get("status"), report.get("written_at")
    origin = "Session" if status in ("Starting", "Tracking") else "Archived session"
    session = str(report.get("session") or "")[:8]
    stamp = written if status == "Tracking" and _number(written) else 0
    lag = report.get("lag_ms")
    timing = ""
    recent = " · ".join(
        f'{_text(p["step_ist"][:5])} IST <b>{p["us"] / 1000:.3f} ms</b>'
        for p in (report.get("minute_peaks") or ())[:2]
        if isinstance(p, dict) and isinstance(p.get("step_ist"), str) and _number(p.get("us")))
    if recent:
        recent = f'<small>Handoff highs by minute · {recent} · latest minute may be partial</small>'
    priority = report.get("worker_priority")
    if priority and priority != "BELOW_NORMAL_PRIORITY_CLASS":
        notice += (f'<aside role="status">Comparison worker priority · {_text(priority)}'
                   ' · expected below normal on Windows</aside>')
    if report.get("peak_frame") and _number(report.get("peak_budget_us")):
        left = report["peak_budget_us"] / 1000
        budget = f"{left:.2f} ms left" if left >= 0 else f"{-left:.2f} ms already late"
        clock = f' · Step {_text(report["peak_step_ist"])} IST' if report.get("peak_step_ist") else ""
        check = ""
        if "peak_check_us" in report:
            check = (f' (includes {_text(report["peak_check_us"])} µs worker check)'
                     if _number(report["peak_check_us"]) else " (no worker check)")
        timing = (f'<small>Peak at frame {_text(report["peak_frame"])}{clock} · {budget} at start'
                  f' · Prepare {_text(report.get("peak_prepare_us"))} µs{check}'
                  f' · Publish {_text(report.get("peak_publish_us"))} µs'
                  f' · Most time beyond budget added by handoff {_text(report.get("max_excess_us"))} µs</small>')
    n = len(books)
    ready = sum(all(not side.get("issue") and _number(side.get("net")) and _number(side.get("fees"))
                    for side in (b.get("native") or {}, b.get("variant") or {}))
                for b in books.values()) if comparable else 0
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Shadow books · {_text(report.get('day'))}</title>
<style>{_STYLE}</style></head>
<body><main>
<header><div><div class="kicker">ApexOptions &nbsp; / &nbsp; Paper only</div>
<h1>Shadow books</h1></div>
<div class="time"><strong id="status">{_text(status)}</strong>
<span id="period">
<span>{_text(report.get('day'))} &nbsp; {_text(report.get('start'))} – {_text(report.get('asof'))} IST</span>
</span>
<button type="button" id="refresh">Refresh</button></div></header>
<div id="summary">
<div class="stats">
<span>Book pairs <b>{n}</b></span><span>Steps <b>{_text(report.get('steps'))}</b></span>
<span>Comparable <b>{ready} / {n}</b></span>
<span>Lag <b>{f'{lag:,.0f} ms' if _number(lag) else '—'}</b></span>
<span>Frames sent / processed <b>{_text(report.get('sent'))} / {_text(report.get('steps'))}</b></span></div>
{recent}<small>{origin} {_text(session)} · Peak handoff {_text(report.get('max_capture_us'))} µs (session)
 · Crossed 95 ms during handoff {_text(report.get('budget_crossings'))} times
 · Already late {_text(report.get('already_late'))} times</small>{timing}
<aside id="stale" data-stamp="{stamp}" role="alert" {'hidden' if status != 'Tracking' else ''}>
<strong>Snapshot age unverified.</strong> Refresh to check the latest file.</aside>
{notice}
</div>
<p>All-in paper P&amp;L in rupees. Net includes modeled costs on closed trades only.
Open positions are excluded. <strong>Δ net = shadow − original.</strong>
These books overlap. Do not sum their results.</p>
<section aria-label="Book comparisons">
<div class="tools">
<input id="query" type="search" placeholder="Find a book or rule" aria-label="Find a book or rule">
<select id="filter" aria-label="Filter pairs">
<option value="">All pairs</option><option value="active">Holding or pending</option>
<option value="veto">With vetoes</option><option value="unknown">Unknown checks</option>
<option value="check">Pricing issues</option><option value="delta">Net changed</option>
</select>
<select id="sort" aria-label="Sort pairs">
<option value="name">Book A–Z</option><option value="high">Highest Δ net</option>
<option value="low">Lowest Δ net</option><option value="veto">Most vetoes</option>
</select><output id="count" aria-live="polite">{n} of {n} pairs</output>
</div>
<table aria-label="Closed paper trades and current positions">
<thead><tr><th>Book / entry rule</th><th>Side</th><th>Trades</th><th>Wins</th><th>Losses</th>
<th>Fees ₹</th><th>Touch</th><th>Position</th><th>Net ₹</th><th>Δ net ₹</th><th>Entry checks</th></tr></thead>
{rows}</table>
<p id="empty" {'hidden' if n else ''}>{"No matching pairs." if n else "No book snapshots available."}</p>
</section>
<footer><b>Touch</b> counts legs that fell back to the best quote.
Position follows the book. Unaffordable orders have no cash effect.
<b>Vetoes</b> count declined proposals. Some would never have filled.
<b>Unknown</b> means the check lacked inputs and kept the original decision.
An em dash indicates an unavailable value.</footer>
</main><script>{_SCRIPT}</script><!-- live-refresh --></body></html>"""


_STYLE = """
*{box-sizing:border-box} [hidden]{display:none!important}
body{margin:0;background:#f4f6f8;color:#152d40;font:14px/1.5 'Segoe UI',sans-serif;
  font-variant-numeric:tabular-nums}
main{max-width:1520px;margin:auto;padding:32px 3vw}
header,.time,.stats,.tools{display:flex;align-items:center;flex-wrap:wrap;gap:12px}
header{justify-content:space-between}
h1{font-size:clamp(30px,3vw,40px);line-height:1.2;letter-spacing:-.04em;margin:6px 0}
.kicker{font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#007369}
.time strong{padding:3px 10px;border-radius:6px;background:#dfe8f1}
button,input,select{font:inherit;padding:7px 12px;background:white;color:inherit;
  border:1px solid #c9d4de;border-radius:6px;max-width:100%}
button,select{cursor:pointer}button{color:white;background:#17354b;border-color:#17354b}
button:hover{background:#005e59} :focus-visible{outline:3px solid #00897e;outline-offset:2px}
.stats{gap:8px 30px;color:#506376;margin:16px 0;padding:12px 0;border-block:1px solid #d6dfe7}
.stats b{color:#152d40;margin-left:6px}
.skipped td{text-align:left;color:#506376}
aside,.issue td{background:#fff1d7;color:#804000;overflow-wrap:anywhere;text-align:left}
main:has(#stale:not([hidden])) td.delta {visibility:hidden}
aside{margin:10px 0;padding:12px 16px;border-left:4px solid #bd6800}
ul{margin:6px 0 0;padding-left:20px}
p,footer,output,small{color:#506376}footer{font-size:13px;margin-top:16px}
section{background:white;border:1px solid #d6dfe7;border-radius:10px}
.tools{padding:16px;gap:8px}.tools input{flex:1;max-width:340px}output{margin-left:auto}
table{width:100%;border-spacing:0;font-size:13px}
th,td{padding:10px clamp(5px,.8vw,14px);text-align:right}
th:first-child,.side,thead th:nth-child(2){text-align:left}
thead th{position:sticky;top:0;background:#17354b;color:white;font-size:12px;font-weight:600}
tbody:nth-child(odd){background:#f8fafb}tbody:hover{background:#edf6f6}
tbody th,td{border-bottom:1px solid #e1e7ec}td>span,small{display:block;line-height:23px}
code{font:600 13px Consolas,monospace;overflow-wrap:anywhere}small{font-weight:400;font-size:12px}
.side,.checks{font-size:12px;color:#53687a}.checks b{display:inline-block;min-width:18px;color:#152d40}
.side span+span,.active{color:#006a75;font-weight:650}.net,.delta{font-weight:650}
.delta{background:#567da60a;font-size:14px}.up{color:#007058}.down{color:#ac3342}
#empty{text-align:center;padding:22px}
@media(min-width:1041px){td[data-label],.checks{white-space:nowrap}}
@media(max-width:1040px){
  main{padding:20px 3vw}.tools input{flex-basis:100%;max-width:100%}
  thead{display:none}table,tbody,tr{display:block}tbody{border-top:2px solid #cbd9e3}
  tbody tr:first-child{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr)}
  th,td{padding:5px 12px}tbody th,.delta{padding-block:12px;align-content:center}
  .delta{grid-area:1/2}.delta,td>span,small{overflow-wrap:anywhere}
  .delta:before{content:'Δ net ₹';display:block;color:#506376;font-size:12px;font-weight:400}
  td:not(.delta){grid-column:1/-1}
  td[data-label]{display:grid;grid-template-columns:34% 33% 33%;text-align:right}
  td[data-label]:before{content:attr(data-label);text-align:left;color:#506376;align-self:center}
  .checks{display:flex;gap:24px}.checks b{min-width:auto}.issue td,.skipped td{display:block}
}
"""


_SCRIPT = """
const byId = id => document.getElementById(id);
let ageTimer;
function checkAge() {
  clearTimeout(ageTimer);
  const stale = byId('stale'), stamp = Number(stale.dataset.stamp);
  if (!(stamp > 0)) return;
  const remaining = stamp * 1000 + 45000 - Date.now();
  stale.hidden = remaining >= 0;
  if (stale.hidden) ageTimer = setTimeout(checkAge, Math.min(remaining + 1, 45001));
  else stale.textContent = 'Snapshot over 45 seconds old. Refresh to check for newer data.';
}
checkAge();
byId('refresh').onclick = () => location.reload();
const query = byId('query'), filter = byId('filter'), sort = byId('sort');
const table = document.querySelector('table'), pairs = Array.from(table.tBodies);
function update() {
  const term = query.value.trim().toLowerCase(), key = filter.value;
  let shown = 0;
  pairs.sort((a, b) => {
    const x = a.dataset, y = b.dataset;
    if (sort.value === 'veto') return y.veto - x.veto;
    if (sort.value === 'name') return a.querySelector('code').textContent.localeCompare(b.querySelector('code').textContent);
    if (!x.delta || !y.delta) return Number(!x.delta) - Number(!y.delta);
    return sort.value === 'high' ? y.delta - x.delta : x.delta - y.delta;
  });
  for (const pair of pairs) {
    pair.hidden = !pair.querySelector('th').textContent.toLowerCase().includes(term)
               || (key && !Number(pair.dataset[key]));
    if (!pair.hidden) shown++;
    table.append(pair);
  }
  byId('count').textContent = shown + ' of ' + pairs.length + ' pairs';
  byId('empty').hidden = shown > 0;
}
query.oninput = filter.onchange = sort.onchange = update;
update();
"""
