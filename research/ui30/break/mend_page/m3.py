"""Mender of page, 25 Dec: third batch (faults of K4 and K5 that came into faults_all.json at 22:45). py -3.13 m3.py ROOT
Exact replacements in apex/static/app.js and commentary.js. index.html and style.css: mk.py and css.py."""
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
    # ---- K5-4: green "+Rs 25,269 with this trade" stood over a trade at -Rs 8,880
    ('''  const dp = `<span class="${tone(day)}" title="${prEsc(tip)}">${day === null ? "Open result unavailable" : sinr(day) + " with this trade"}</span>`;
''', '''  // K5-4: the figure is the day with the open trade in it. It said "with this trade" and was read as the trade's own result: a green
  // "+25,269 with this trade" stood over a trade at -8,880. It says "today" now; the tooltip gives both parts.
  const dp = `<span class="${tone(day)}" title="${prEsc(tip)}">${day === null ? "Open result unavailable" : sinr(day) + " today"}</span>`;
''', 1),
    # ---- K5-11: the strip named another option in code words while a trade was held
    ('''  const f = kind === "learn" || kind === "premium" ? { head: { learn: "DAY LEARNED", premium: "PREMIUM GROWING, INDEX AT THE SAME LEVEL" }[kind], main: window.ApexBooks ? window.ApexBooks.text(e.x) : String(e.x), more: "" } : flashText(e, kind);
''', '''  // K5-11: an option that holds up, in words, and whether it is the held one. The engine's line ("25300 PE costs 98.1 at index 25334;
  // it cost 90.3 here at 10:16 ...") stood in the strip as it came, also while another option was held.
  const up = kind === "premium" && /^(\\d+) (CE|PE) costs ([\\d.]+) at index (\\d+); it cost ([\\d.]+) here at ([\\d:]+)( and the index has sat here since)?/.exec(e.x || ""), own = S?.pos;
  const f = up ? { head: "OPTION HOLDING UP", main: `${up[1]} ${sideWord(up[2])} costs ${up[3]} now, ${up[5]} at ${up[6]}, with Nifty at the same ${up[4]}${up[7] ? " since then" : ""}`,
      more: own ? (String(own.strike) === up[1] && own.rr === up[2] ? "your option" : "not your option") : "" }
    : kind === "learn" || kind === "premium" ? { head: { learn: "DAY LEARNED", premium: "OPTION HOLDING UP" }[kind], main: window.ApexBooks ? window.ApexBooks.text(e.x) : String(e.x), more: "" } : flashText(e, kind);
''', 1),
    # ---- K5-17: the tag "Premium growing" was cut to "PREMIUM GRO..." on every such line; K5-15: PE and CE in the events list
    ('''SPIKE: "Straddle spike", SHIFT: "ATM rolled", GAP: "Data gap", PREMIUM: "Premium growing" };
  const said = (x) => window.ApexBooks ? window.ApexBooks.text(x) : x;
''', '''SPIKE: "Straddle spike", SHIFT: "ATM rolled", GAP: "Data gap", PREMIUM: "Holding up" };      // K5-17: "Premium growing" was cut off; "Holding up" is the name of its tile
  const said = (x) => { const t = window.ApexBooks ? window.ApexBooks.text(x) : x; return typeof t === "string" ? t.replace(/\\b(CE|PE)\\b/g, sideWord) : t; };      // K5-15: CALL and PUT, not CE and PE
''', 1),
    # ---- K5-15: the trade band and the trigger text
    ('''<span class="k">${p.strike} ${p.rr}</span>''', '''<span class="k">${p.strike} ${sideWord(p.rr)}</span>''', 1),
    ('''${prEsc(ex.thesis || "No trigger description recorded.")}''', '''${prEsc(String(ex.thesis || "No trigger description recorded.").replace(/\\b(CE|PE)\\b/g, sideWord))}''', 1),
    # ---- K4-10: the chips under the fourteen heavyweights had no label
    ('''  $("hw2").hh = (s.eq || []).filter(e => !e.wn).map(e => `<span>${e.sym} <b class="${tone(e.chg)}">${sgn(e.chg)}%</b></span>`).join("") || "";
''', '''  // K4-10: these chips had no label. They are the other watched stocks (banks, finance, insurance), outside the fourteen above.
  const hw2 = (s.eq || []).filter(e => !e.wn).map(e => `<span>${e.sym} <b class="${tone(e.chg)}">${sgn(e.chg)}%</b></span>`).join("");
  $("hw2").hh = hw2 ? `<small>Other bank and finance stocks · since the close</small>${hw2}` : "";
''', 1),
])
sub('apex/static/commentary.js', [
    # ---- K5-7: the remark row changed every 17 s and said WARNING nearly all the time, also in the best trade
    ('''// The one remark on the page itself (#oneRemark). A warning shows at once and stays its minute; otherwise the newest
// remark that is more than plain information replaces it, at most once a minute. The full list is in the fold.
''', '''// The one remark on the page itself (#oneRemark). A remark stands its minute, a warning too (K5-7: a fresh warning replaced the
// standing remark at once, so the row had a new text every 17 s: 27 texts in 225 s, 113 of 270 stood under 10 s). When the minute
// is over a fresh warning comes first, otherwise the newest remark that is more than plain information. The full list is in the fold.
''', 1),
    ('''  const warn = its.find(x => x.tone === "warning" && now - at(x) < CMT.ONE_S);
  if (warn) return warn;
  if (here && now - curAt < CMT.ONE_S) return here;
''', '''  if (here && now - curAt < CMT.ONE_S) return here;
  const warn = its.find(x => x.tone === "warning" && now - at(x) < CMT.ONE_S);
  if (warn) return warn;
''', 1),
    ('''const ONE_WORD = { warning: "WARNING", caution: "CAREFUL", lesson: "LESSON", praise: "GOOD", confidence: "GOOD", information: "NOTE" };
''', '''// K5-7: the page's own two words, not an alarm: WARNING stood 3,850 of 4,653 held seconds, 969 of 1,017 in the trade that won most
const ONE_WORD = { warning: "AGAINST", caution: "CAREFUL", lesson: "LESSON", praise: "FOR", confidence: "FOR", information: "NOTE" };
''', 1),
    # ---- K4-11: "best +19.40" had no unit
    ('''`best <b class="${best > 0.5 ? "up" : ""}">${sgn(Math.max(best, p.peak_pts || 0), 2)}</b> · now''',
     '''`best <b class="${best > 0.5 ? "up" : ""}" title="Option points over the rule's entry price ${fmt(p.entry)}">${sgn(Math.max(best, p.peak_pts || 0), 2)} pts</b> · now''', 1),
])
