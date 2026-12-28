"""Mender of page, 25 Dec: second batch, exact replacements in apex/static/app.js and folds.js. py -3.13 m2.py ROOT
index.html and style.css of this batch are made by research/ui30/build/B6_work/mk.py and css.py (changed there)."""
import sys
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
ROOT = sys.argv[1].rstrip('/')

def sub(rel, pairs):
    p = ROOT + '/' + rel
    s = open(p, encoding='utf-8', newline='').read(); crlf = '\r\n' in s
    for a, b, n in pairs:
        if crlf: a, b = a.replace('\n', '\r\n'), b.replace('\n', '\r\n')
        assert s.count(a) == n, (rel, s.count(a), a[:90])
        s = s.replace(a, b)
    t = p + '.new195p'
    with open(t, 'w', encoding='utf-8', newline='') as f: f.write(s)
    replace(t, p)
    print('written', rel, len(pairs), 'replacements')

sub('apex/static/app.js', [
    # ---- docs/194 panel 235: the day's high and low in the header again (the owner asked for it on 19 Oct, D-093)
    ('''    put(el, `H ${fmt(futHi, 2)}  ·  L ${fmt(futLo, 2)}`);
  }
''', '''    put(el, `H ${fmt(futHi, 2)}  ·  L ${fmt(futLo, 2)}`);
  }
  // docs/194 panel 235 (the owner asked for it on 19 Oct, D-093): the day's high and low stand in the header again, the same two figures
  // as in the fold. They are the futures', and named so: the header's own figure is the index, which usually stands below the futures.
  // On a new day they are empty until the first futures price: never yesterday's.
  const hd = $("hdrange");
  if (hd) setHTML(hd, futHi !== null && futLo !== null ? `<small>Fut</small><span>H ${fmt(futHi, 2)}<br>L ${fmt(futLo, 2)}</span>` : "");
''', 1),
    # ---- docs/194 panel 3: the VIX change and the word FEAR were written under the figure and hidden there by the one-line header
    ('''function renderHeader(s, now) {
''', '''// docs/194 panel 3: the line under the VIX figure is hidden in the one-line header, so the change and the word FEAR were written and
// seen nowhere. They stand beside the figure now: [what is shown, its tooltip]. The 5-minute change is the tooltip.
function vixBeside(vix, vref, v5, fear, sinceClose) {
  if (nil(vix)) return ["", ""];
  return [`${delta(vix, vref)}${fear ? "<i>FEAR</i>" : ""}`,
    `India VIX: change ${sinceClose ? "since yesterday's close" : "since the first reading today"}${nil(v5) || Math.abs(v5) < 0.05 ? "" : `, last 5 minutes ${sgn(v5)}`}${fear ? `. FEAR: at or above ${H.VIX_HOT}` : ""}.`];
}
function renderHeader(s, now) {
''', 1),
    ('''    (lv === 4 ? ` <b class="vup">FEAR</b>` : ""));
''', '''    (lv === 4 ? ` <b class="vup">FEAR</b>` : ""));
  const vc = $("vixchg");
  if (vc) { const [vh, vt] = vixBeside(vix, vref, v5, lv === 4, !nil(s.vix_prev)); setHTML(vc, vh); if (vc.title !== vt) vc.title = vt; }
''', 1),
    # ---- docs/194 panel 175: the row "if Nifty moves" for the held option
    ('''  labTry("labglance", labGlance, LAB.p || p || {});
''', '''  labTry("labglance", labGlance, LAB.p || p || {});
  labTry("labif", labIf, LAB.p || p || {});
''', 1),
    ('''function labStrip(p) {
''', '''// docs/194 panel 175: the row "if Nifty moves" for the held option was a box nobody filled. One row: what the held option gains or
// loses against its bid now, five minutes on, for each move of the Nifty future (the forecaster's own what-if, as in the table below
// it). It keeps its place when no trade is on and says so.
function labIf(p) {
  const el = $("labif"); if (!el) return;
  const o = LAB.stale ? null : ((p && p.options) || []).find((x) => x.tag === "held"), hd = o ? labHeld(p) : null;
  const w = o && o.whatif, c = w && (w.cells || []).find((x) => x.h === 300), q = hd && hd.qty;
  if (!c || !w.moves || !(o.bid > 0) || !(q > 0) || (c.row || []).length !== w.moves.length) {
    labPut(el, `<small>If Nifty moves</small><span>${LAB.stale ? "no forecast now" : o || labHolding(p) ? "no what-if for the held option right now" : "shown while a trade is on"}</span>`);
    labAttr(el, "title", ""); return;
  }
  labPut(el, `<small>If Nifty moves · in 5 min</small>` + w.moves.map((m, i) => {
    const d = (c.row[i][0] - o.bid) * q;
    return `<span>${m === 0 ? "flat" : labSgn(m, 0)}<b class="${d > 0 ? "up" : d < 0 ? "down" : ""}">${sinr(d)}</b></span>`;
  }).join(""));
  labAttr(el, "title", `The forecaster's estimate, not a promise: what ${fmt(o.strike, 0)} ${o.side} (${q} units) would gain or lose against its bid now (${labRs(o.bid, 2)}) if sold at the bid five minutes on, for each move of the Nifty future. Decay and the usual volatility response are in it; charges are not.`);
}
function labStrip(p) {
''', 1),
])
sub('apex/static/folds.js', [
    # ---- K2-3: the short form of the laptop's note keeps the new line "SCORE PAUSED ..." too (it kept only sentences that begin with LAPTOP)
    ('''.filter((x) => /^LAPTOP/.test(x)).join(' ');''', '''.filter((x) => /^(LAPTOP|SCORE)/.test(x)).join(' ');''', 1),
])
