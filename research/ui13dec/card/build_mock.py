"""Builds mock.html: card.css + card.js + sample.json (the preview server's real trade_card.json) in one file, no network.
Run:  py -3.13 research/ui13dec/card/build_mock.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def rd(n):
    with open(os.path.join(HERE, n), encoding="utf-8") as f:
        return f.read()


ROOT = """:root{--abyss:#040c13;--deep:#0a1721;--shelf:#12283a;--line:#1c3547;--ink:#e2edf3;--mist:#82a0b0;--up:#3ddc97;--down:#ff6b5e;
--beacon:#ffc24b;--refill:#6cb8ff;--num:"Chakra Petch","Segoe UI",system-ui,sans-serif;--txt:"Barlow","Segoe UI",system-ui,sans-serif;
--s1:#0a1721;--s2:#0f2130;--s3:#15304a;
--panel-bg:linear-gradient(180deg,rgba(120,180,220,.045) 0%,rgba(120,180,220,0) 38%),rgba(10,23,33,.86);
--card-bg:linear-gradient(180deg,rgba(255,255,255,.03),rgba(255,255,255,0) 60%),var(--s2);
--ink-2:#b9cdd8;--ink-dim:#5d7888;--hair:rgba(140,190,220,.09);--hair-2:rgba(140,190,220,.16);--line-strong:#2a4a60;--hi:rgba(255,255,255,.055);
--up-tint:rgba(61,220,151,.10);--up-line:rgba(61,220,151,.38);--down-tint:rgba(255,107,94,.10);--down-line:rgba(255,107,94,.38);
--glow-up:0 0 18px rgba(61,220,151,.35);--glow-down:0 0 18px rgba(255,107,94,.35);--focus:#7cc4ff;
--shadow-1:inset 0 1px 0 var(--hi),0 1px 0 rgba(0,0,0,.35),0 10px 28px -14px rgba(0,0,0,.7);--shadow-in:inset 0 1px 2px rgba(0,0,0,.45);
--fs-sm:13px;--track-label:.12em;--ease:cubic-bezier(.2,.7,.2,1);--dur-fast:140ms;--dur:220ms;--dur-slow:420ms;color-scheme:dark}
*{box-sizing:border-box}html{background:var(--abyss)}
body{margin:0;color:var(--ink);font:15px/1.45 var(--txt);min-height:100vh;overflow-x:hidden;-webkit-font-smoothing:antialiased;
background:radial-gradient(1100px 620px at 18% -6%,rgba(36,104,150,.22) 0%,transparent 62%),radial-gradient(900px 560px at 96% 4%,rgba(56,70,160,.12) 0%,transparent 60%),var(--abyss)}
b,.num{font-family:var(--num);font-variant-numeric:tabular-nums lining-nums}
h2{font:600 12.5px/1.25 var(--num);margin:0;letter-spacing:var(--track-label);text-transform:uppercase;color:var(--ink-2)}h2 small{text-transform:none;font-size:var(--fs-sm)}
main{padding:16px;display:grid;grid-template-columns:minmax(0,1fr);gap:16px;max-width:1900px;margin:0 auto}
section{position:relative;background:var(--panel-bg);border:1px solid var(--hair-2);border-radius:14px;padding:16px 18px;min-width:0;box-shadow:var(--shadow-1)}
.sec-head{display:flex;align-items:baseline;justify-content:space-between;gap:6px 12px;flex-wrap:wrap;margin:0 0 14px;padding-bottom:10px;border-bottom:1px solid var(--hair)}
.sec-head h2{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;min-width:0}
.sec-head h2::before{content:"";flex:none;width:6px;height:6px;border-radius:1px;align-self:center;background:var(--line-strong)}
.sec-head>span{color:var(--mist);font:500 var(--fs-sm)/1.3 var(--txt);font-variant-numeric:tabular-nums;text-align:right;min-width:0}
main>.tcard{grid-area:auto}
@media(max-width:900px){main{padding:8px}section{padding:14px 12px}.sec-head>span{text-align:left}}
.mock-bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font:500 12.5px/1.3 var(--txt);color:var(--mist)}
.mock-bar button{font:500 12.5px/1.3 var(--txt);color:var(--ink-2);background:var(--s2);border:1px solid var(--hair-2);border-radius:999px;padding:5px 12px;cursor:pointer}
.mock-bar button.on{background:var(--s3);color:var(--ink);border-color:var(--refill)}
"""

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Trade card: second design (mock)</title>
<style>
/* the dashboard's own variables and panel chrome, copied from apex/static/style.css */
%(root)s
/* ── card.css ── */
%(css)s
</style></head><body>
<main>
  <div class="mock-bar" id="mockbar"><span>Mock only. Pick a state:</span></div>
  <section class="tcard" id="tcard" aria-label="Trade card" hidden>
    <div class="sec-head"><h2>Trade card <small id="tcardsub"></small></h2><span id="tcardhint"></span></div>
    <div id="tcardbody"></div>
  </section>
  <div class="mock-bar"><span id="mocknote"></span></div>
</main>
<script>
(function () {
  "use strict";
  // what panels.js already has
  const $ = (id) => document.getElementById(id);
  const esc = (x) => String(x == null ? "" : x).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const P = {};
// ── card.js ──
%(js)s
// ── the mock: the preview server's real sample, plus the new fields with sample values ──
  const REAL = %(data)s;
  const clone = (x) => JSON.parse(JSON.stringify(x));
  const LEADERS = [   // INVENTED sample values: the engine does not send this yet
    { rank: 1, name: "c20_9t", label: "Leader, tight trail", day_pnl_pct: 18.4, trades: 3, lost: 1, won: 2, stance: "with", side: "CE", since: "13:12", open_pnl_pct: 6.1 },
    { rank: 2, name: "spot_orb45", label: "Opening range", day_pnl_pct: 11.2, trades: 2, lost: 0, won: 2, stance: "flat", side: null, since: "11:48", open_pnl_pct: null },
    { rank: 3, name: "noise_brk", label: "Breakout", day_pnl_pct: 7.9, trades: 4, lost: 2, won: 2, stance: "against", side: "PE", since: "13:26", open_pnl_pct: -1.8 }];
  const NOTE = "The 3 best of 120 books by profit so far today (open trades counted at the last price): 1 with the account's trade, 1 against, 1 flat.";
  const base = () => { const v = clone(REAL); v.leaders = clone(LEADERS); v.leaders_note = NOTE;
    v.headline.gain_pct = 4.2; v.headline.held_min = 7; v.headline.band = { lo: 60, hi: 70, happened: 72, n: 1326 }; return v; };
  const STATES = [
    ["In the trade (the real sample)", base, "The card as the sample server sends it. The three books are invented sample values."],
    ["First second of a trade", () => { const v = base(); v.headline.chance = null; v.headline.big = v.headline.lines[1]; v.headline.gain_pct = 0; v.headline.held_min = 0; return v; },
      "Before the trade is a minute old the dial shows the book's own record."],
    ["A low count", () => { const v = base(); v.headline.chance = { p: 31, k10: 3, words: "more of them lost than won" }; v.headline.gain_pct = -6.4; v.headline.held_min = 12;
      v.headline.band = { lo: 30, hi: 40, happened: 33, n: 842 }; v.leaders[0].stance = "against"; v.leaders[0].side = "PE"; return v; }, "Made-up numbers, to show the red end of the dial."],
    ["Desks not ready", () => { const v = base(); v.ready = false; v.why = "The desks' pictures need the first open-interest reading of the session."; v.desks = []; v.ruler = null; return v; },
      "Early in the session: the dial, the bar and the books show; the desks wait."],
    ["A lit light (made up)", () => { const v = base(); const r = v.desks[2].readings[0]; r.verdict = "more"; r.verdict_words = "more losers than usual on both sets of days";
      const q = v.desks[4].readings[3]; q.verdict = "fewer"; q.verdict_words = "fewer losers than usual on both sets of days"; return v; },
      "MADE UP, only to show what a lit light looks like. On the real record all five lights are grey."]];
  const bar = $("mockbar");
  STATES.forEach(([name, make, note], i) => {
    const b = document.createElement("button"); b.textContent = name;
    b.onclick = () => { [...bar.querySelectorAll("button")].forEach((x) => x.classList.toggle("on", x === b)); $("mocknote").textContent = note; renderCard(make()); };
    bar.appendChild(b); if (!i) b.click();
  });
})();
</script></body></html>
"""

if __name__ == "__main__":
    data = json.dumps(json.loads(rd("sample.json")), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = PAGE % {"root": ROOT, "css": rd("card.css"), "js": rd("card.js"), "data": data}
    with open(os.path.join(HERE, "mock.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("mock.html", len(html), "bytes")
