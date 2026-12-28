"""Mender of page, 25 Dec: fourth batch (what tester K2 found on the header installed at 22:46, and its open page items). py -3.13 m4.py ROOT
Exact replacements in apex/static/app.js. index.html and style.css: mk.py and css.py (m4_gen.py)."""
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
    # ---- K2-18: the page kept its own highest price beside the engine's, also one from before the open
    ('''    if (!nil(S.fut_hi)) futHi = futHi === null ? S.fut_hi : Math.max(futHi, S.fut_hi);
    if (!nil(S.fut_lo)) futLo = futLo === null ? S.fut_lo : Math.min(futLo, S.fut_lo);
''', '''    // K2-18: the engine's high and low are the day's, counted from 09:15. The page kept the highest price it had seen itself beside
    // them, also one from before the open: opened at 08:58 it said "H 25,555.00" until 15:30, the engine 25,515.80.
    if (!nil(S.fut_hi)) futHi = S.fut_hi;
    if (!nil(S.fut_lo)) futLo = S.fut_lo;
''', 1),
    # ---- K2-17: the high and low hang under the Nifty tile, on one small line
    ('''  // docs/194 panel 235 (the owner asked for it on 19 Oct, D-093): the day's high and low stand in the header again, the same two figures
  // as in the fold. They are the futures', and named so: the header's own figure is the index, which usually stands below the futures.
  // On a new day they are empty until the first futures price: never yesterday's.
  const hd = $("hdrange");
  if (hd) setHTML(hd, futHi !== null && futLo !== null ? `<small>Fut</small><span>H ${fmt(futHi, 2)}<br>L ${fmt(futLo, 2)}</span>` : "");
''', '''  // docs/194 panel 235 (the owner asked for it on 19 Oct, D-093): the day's high and low stand in the header again, the same two figures
  // as in the fold, on a small line under the Nifty tile. They are the futures', and named so: the header's own figure is the index,
  // which usually stands below the futures. In the header only once the engine has today's high and low: before 09:15, and on a new
  // day until then, the line is empty. Never yesterday's, never a price from before the open.
  const hd = $("hdrange");
  if (hd) setHTML(hd, S && !nil(S.fut_hi) && !nil(S.fut_lo) && futHi !== null && futLo !== null ? `<small>Fut</small>H ${fmt(futHi, 2)}<span>L ${fmt(futLo, 2)}</span>` : "");
''', 1),
    # ---- K2-19: a VIX change counted from the page's own first reading began again at 0.00 with every F5
    ('''// docs/194 panel 3: the line under the VIX figure is hidden in the one-line header, so the change and the word FEAR were written and
// seen nowhere. They stand beside the figure now: [what is shown, its tooltip]. The 5-minute change is the tooltip.
function vixBeside(vix, vref, v5, fear, sinceClose) {
  if (nil(vix)) return ["", ""];
  return [`${delta(vix, vref)}${fear ? "<i>FEAR</i>" : ""}`,
    `India VIX: change ${sinceClose ? "since yesterday's close" : "since the first reading today"}${nil(v5) || Math.abs(v5) < 0.05 ? "" : `, last 5 minutes ${sgn(v5)}`}${fear ? `. FEAR: at or above ${H.VIX_HOT}` : ""}.`];
}
''', '''// docs/194 panel 3: the line under the VIX figure is hidden in the one-line header, so the change and the word FEAR were written and
// seen nowhere. They hang under the tile now: [what is shown, its tooltip].
// K2-19: the change is shown against yesterday's close only, and the engine does not send that yet ("vix_prev": None). Counted from
// the first VIX this page saw, it began again at 0.00 with every F5: opened at 15:27 it said +0.01 on a day that stood at -0.36.
function vixBeside(vix, prev, fear) {
  if (nil(vix) || (nil(prev) && !fear)) return ["", ""];
  return [`${delta(vix, prev)}${fear ? "<i>FEAR</i>" : ""}`,
    `India VIX${nil(prev) ? "" : `: ${sgn(vix - prev)} since yesterday's close`}${fear ? `. FEAR: at or above ${H.VIX_HOT}` : ""}.`];
}
''', 1),
    ('''  if (vc) { const [vh, vt] = vixBeside(vix, vref, v5, lv === 4, !nil(s.vix_prev)); setHTML(vc, vh); if (vc.title !== vt) vc.title = vt; }
''', '''  if (vc) { const [vh, vt] = vixBeside(vix, s.vix_prev, lv === 4); setHTML(vc, vh); if (vc.title !== vt) vc.title = vt; }
''', 1),
    # ---- K2-14: on an expiry day the expiring options end at 15:30; that is not a frozen feed
    ('''function renderHealth(h) {
''', '''function renderHealth(h, s) {
''', 1),
    ('''  renderHealth(s.health);
''', '''  renderHealth(s.health, s);
''', 1),
    ('''  const why = fr.length ? "Frozen quotes" : h.rec_state === -1 ? "Recorder stopped" : h.feed_sync === -1 ? "Feed slow mode" : "";
''', '''  // K2-14: on an expiry day the expiring options end at 15:30 and the engine calls them frozen from then on (8, 15 and 22 December,
  // each time from 15:31:59). That is the end of their trading, not a fault: no red word and no red light for it. The fold still lists them.
  const ended = !!s?.expiry_close && String(s.now || "").slice(11, 16) >= s.expiry_close;
  const why = fr.length && !ended ? "Frozen quotes" : h.rec_state === -1 ? "Recorder stopped" : h.feed_sync === -1 ? "Feed slow mode" : "";
''', 1),
    # ---- K2-11: in the closing auction the index in the header runs on estimates
    ('''  hdrNum("spot", spot);
''', '''  hdrNum("spot", spot);
  // K2-11: in the closing auction the index is an estimate (24 Dec, 15:31 to 15:38: 25,264, 25,509, 25,264, the futures at 25,311).
  put($("t-spot").querySelector(".lbl"), /^CAS/.test(s.phase || "") ? "Nifty, auction" : "Nifty");
''', 1),
])
