"""K6: the page fixes of K6.md as exact replacements, for a COPY of the tree or (by a mender) for the project itself.
py -3.13 page_fixes.py ROOT        ROOT holds apex/static. Each line must be found exactly once, else nothing is written."""
import pathlib,sys
R=pathlib.Path(sys.argv[1])/'apex/static'; T={}
def rep(f,a,b,why):
    s=T.get(f) or (R/f).read_text('utf-8'); assert s.count(a)==1,(why,f,s.count(a),a[:70]); T[f]=s.replace(a,b)
rep('live-card.js',": pause ? 'PAUSED' : !t && !v ? 'WAITING' :",": pause ? 'PAUSED' : ts === 'waiting' && vs === 'waiting' ? 'WAITING' :",'K6-10')
rep('app.js','''  const el = $("lat"), dot = $("dot");
''','''  const el = $("lat"), dot = $("dot");
  if (document.body.classList.contains("stale")) { ages.length = 0; dot.className = "bad"; return; }
''','K6-11')
rep('index.html','&display=swap" rel="stylesheet">','&display=swap" rel="stylesheet" media="print" onload="this.media=\'all\'">','K6-14')
rep('app.js',"      const d = JSON.parse(m.data);\n      noteAges(d);\n","      const d = JSON.parse(m.data);\n      if (waited(d)) return;\n      noteAges(d);\n",'K6-7')
rep('app.js',"function connectState() {\n","""// A slow page: copies wait in line and would be drawn one by one, each older than the last, all called live.
// A copy that waited over 1.5 s longer than the quickest one is thrown away unread; the newest follows at once.
function waited(d) {
  if (!Number.isFinite(d.gateway_time_s)) return false;
  const late = Date.now() / 1000 - d.gateway_time_s, p = performance.now();
  live.quick = Math.min(live.quick ?? late, late);
  if (late - live.quick <= 1.5) { live.skipFrom = 0; return false; }
  if (p - (live.skipFrom ||= p) < 5000) return true;
  live.quick = late; live.skipFrom = 0; return false;      // no queue lasts this long: a clock was set
}

function connectState() {
""",'K6-7')
rep('app.js','''    + (bo.on ? ` · paused${nil(bo.resume_in) ? "" : ` ${fmt(bo.resume_in, 0)} s`}` : ""));
  $("feed").classList.toggle("gap", !!bo.on);
''','''    + (s.phase === "PRE" ? " · opens 09:15" : bo.on ? ` · paused${nil(bo.resume_in) ? "" : ` ${fmt(bo.resume_in, 0)} s`}` : ""));
  $("feed").classList.toggle("gap", !!bo.on && s.phase !== "PRE");
''','K6-12')
rep('app.js','bestRs = Number.isFinite(top1) ? top1 : null;','bestRs = top1 > 0 ? top1 : null;','K6-15')
rep('app.js','live.open = live.everOpen = true; };','live.open = live.everOpen = true; newerPage(); };','K6-6')
rep('app.js',"// A slow page: copies wait in line","""// After every connection: a tab left open from an older version loads the page again, once. The gateway writes its stamp into the page.
function newerPage() {
  const own = ($("buildStamp")?.textContent || "").trim();
  if (!own.startsWith("build ") || own === "build unknown" || typeof fetch !== "function") return;
  fetch("/api/build", { cache: "no-store" }).then((r) => r.ok ? r.json() : null).then((b) => { if (b?.label && own !== "build " + b.label) location.reload(); }).catch(() => {});
}

// A slow page: copies wait in line""",'K6-6')
for f,s in T.items(): (R/f).write_text(s,'utf-8',newline='\r\n' if b'\r\n' in (R/f).read_bytes() else '\n')      # the files keep their Windows line ends (test_ui_layout)
print('written',sorted(T))
