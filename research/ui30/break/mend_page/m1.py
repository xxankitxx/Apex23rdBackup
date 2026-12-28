"""Mender of page, 25 Dec: exact replacements in apex/static/app.js (first batch). py -3.13 m1.py ROOT
ROOT holds apex/static. Every old text must stand exactly once, else nothing is written. The file keeps its Windows line ends;
it is written beside the old one and swapped in one go (apex.fsutil.replace)."""
import sys
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace

ROOT = sys.argv[1].rstrip('/')
P = []
def rep(a, b, n=1): P.append((a, b, n))

# ---- K2-6 (B, proven by K2): after every connection the first batch of prices reads the list of options again
rep('''  ws.onopen = () => { tries.ticks = 0; };
''', '''  ws.onopen = () => { tries.ticks = 0; REGV = -2; };      // a system started again can give the same number to another list (K2-6)
''')

# ---- K2-1, app.js half (A, proven by K2): a page opened while the engine is away takes today's last publication, as old as it is
rep('''    const badClock=Number.isFinite(d.gateway_time_s) && (age>4.5||age<-.25);
''', '''    // K2-1: the first publication a page gets may be old (engine away, or ended for the day): it is shown, and the red line
    // says at once that it stands still. Without it the page said "No trade open" while a trade was held. Under 12 hours only.
    const first=!S && age<43200, badClock=Number.isFinite(d.gateway_time_s) && (age>4.5&&!first||age<-.25);
''')

# ---- K6-7 (A, K6's tested text) and K6-6 (B, K6's tested text)
rep('''      const d = JSON.parse(m.data);
      noteAges(d);
''', '''      const d = JSON.parse(m.data);
      if (waited(d)) return;
      noteAges(d);
''')
rep('''function connectState() {
''', '''// After every connection: a tab left open from an older version loads the page again, once. The gateway writes its stamp into the page (K6-6).
function newerPage() {
  const own = ($("buildStamp")?.textContent || "").trim();
  if (!own.startsWith("build ") || own === "build unknown" || typeof fetch !== "function") return;
  fetch("/api/build", { cache: "no-store" }).then((r) => r.ok ? r.json() : null).then((b) => { if (b?.label && own !== "build " + b.label) location.reload(); }).catch(() => {});
}

// A slow page: copies wait in line and would be drawn one by one, each older than the last, all called live (K6-7).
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
''')
rep('live.open = live.everOpen = true; };', 'live.open = live.everOpen = true; newerPage(); };')

# ---- K6-11 (C) and docs/194 panels 10, 246: the header light
rep('''  const el = $("lat"), dot = $("dot");
  if (!ages.length) { el.textContent = "no ticks"; dot.className = S && S.feed === "LIVE" ? "warn" : ""; return; }
''', '''  const el = $("lat"), dot = $("dot");
  // The light is red whenever the page says so in words: data stopped (K6-11), or the recording stopped, the quotes frozen or the
  // feed in its slow mode (docs/194 panels 10 and 246: these stood only in a closed fold).
  if (isStale()) { ages.length = 0; dot.className = "bad"; return; }
  if (!ages.length) { el.textContent = "no ticks"; dot.className = renderHealth.bad ? "bad" : S && S.feed === "LIVE" ? "warn" : ""; return; }
''')
rep('''  dot.className = mx > 3000 ? "bad" : p50 > 800 ? "warn" : "live";
''', '''  dot.className = renderHealth.bad || mx > 3000 ? "bad" : p50 > 800 ? "warn" : "live";
''')

# ---- K2-2 (A) and K2-3 (A): the laptop's line no longer blinks at its limit, and a paused score is said
rep('''  if (h && !nil(h.lag_s) && h.lag_s < -1) out.push("LAPTOP CLOCK IS SLOW. In Windows Date & time settings, press Sync now.");
''', '''  // K2-2: one limit to show and a lower one to hide. With one limit a clock that stood at it switched the red line 270 times in 22
  // minutes (24 Dec 15:24). K2-3: the score pauses when prices are over 5 s late or the clock over 5 s slow, and counts again
  // within 4.5 s (insights.js LAG_BACK): the same two limits here, so the line stands exactly while the score is paused.
  const lag = h && !nil(h.lag_s) ? h.lag_s : null, st = laptopAlert;
  st.slow = lag !== null && lag < (st.slow ? -.5 : -1);
  st.off = lag !== null && lag < (st.off ? -4.5 : -5);
  st.late = lag !== null && lag > (st.late ? 4.5 : 5);
  if (st.slow) out.push(`LAPTOP CLOCK IS SLOW${st.off ? ", THE SCORE IS PAUSED" : ""}. In Windows Date & time settings, press Sync now.`);
  if (st.late) out.push("SCORE PAUSED: prices look 5 s late or more. If that stays, the laptop clock is fast: in Windows Date & time settings, press Sync now.");
''')

# ---- docs/194 panels 10, 246: what turns the light
rep('''  if (!h) { el.textContent = ""; el.className = "dhealth"; return; }
''', '''  if (!h) { el.textContent = ""; el.className = "dhealth"; renderHealth.bad = ""; renderHealth.since = 0; return; }
''')
rep('''  el.className = "dhealth" + (bad ? " bad" : warn ? " warn" : "");
''', '''  el.className = "dhealth" + (bad ? " bad" : warn ? " warn" : "");
  // docs/194 panels 10 and 246: these three reach the header light and stand in the place of "Live". A reason must stand 5 s first:
  // at the open every option is "frozen" until its first trade of the day. Counts that never go back (drops, packet errors) stay in the fold.
  const why = fr.length ? "Frozen quotes" : h.rec_state === -1 ? "Recorder stopped" : h.feed_sync === -1 ? "Feed slow mode" : "";
  if (!why) renderHealth.since = 0; else renderHealth.since ||= Date.now();
  renderHealth.bad = why && Date.now() - renderHealth.since >= 5000 ? why : "";
  renderHealth.line = parts.join(" · ");
''')

# ---- the word beside the light: K2-5 (B), K6-12 (C), K2-10 (C), panels 10 and 246
rep('''  put($("feed"), ({ LIVE: "Live", SIM: "Simulated", REPLAY: "Replay", RECONNECTING: "Reconnecting", DEAD: "Feed down", LOGIN: "Broker login refused", CONNECTING: "Connecting", DONE: "Session over" }[s.feed] || s.feed)
    + (bo.on ? ` · paused${nil(bo.resume_in) ? "" : ` ${fmt(bo.resume_in, 0)} s`}` : ""));
  $("feed").classList.toggle("gap", !!bo.on);
  $("feed").title = $("feed").textContent + (bo.on ? ` · buys paused: ${bo.why || "data gap"}` : "")
''', '''  // While data is stopped one place writes the word (checkStale): written here too, it flipped twice a second (K2-5). Before 09:15 a
  // pause is no fault and came and went all morning (K6-12). After the close a feed that still runs is not "Live" beside "closed"
  // (K2-10). A stopped recorder, frozen quotes or the slow feed mode stand in the place of "Live" (docs/194 panels 10, 246).
  const gap = !!bo.on && s.phase !== "PRE", sick = s.feed === "LIVE" && renderHealth.bad ? renderHealth.bad : "";
  const fw = { LIVE: "Live", SIM: "Simulated", REPLAY: "Replay", RECONNECTING: "Reconnecting", DEAD: "Feed down", LOGIN: "Broker login refused", CONNECTING: "Connecting", DONE: "Session over" }[s.feed] || s.feed;
  if (!isStale()) put($("feed"), gap ? fw + ` · paused${nil(bo.resume_in) ? "" : ` ${fmt(bo.resume_in, 0)} s`}` : sick || (s.feed === "LIVE" && s.phase === "CLOSED" ? "Session over" : fw));
  $("feed").classList.toggle("gap", gap || !!sick);
  $("feed").title = $("feed").textContent + (sick ? ` · ${renderHealth.line}` : "") + (bo.on ? ` · buys paused: ${bo.why || "data gap"}` : "")
''')

# ---- docs/194 panel 222: the sentence "No spike yet today" is written on a page that opens without a spike
rep('''let swSig = "";
''', '''let swSig = null;      // not "": that is also the mark of a day without a spike, so its sentence was never written (docs/194 panel 222)
''')

# ---- docs/194 rows 60/96: a sold trade without a readable result is left out of the sums; now the line says how many
rep("""  const how = ba ? `${weak ? `${weak} leg${weak === 1 ? "" : "s"} at a best-price estimate. ` : ""}${ba.reconciled === true ? "Cash checked: opening cash and closes add up. " : ""}By the rules' prices, before charges: ${sinr(b.pnl_rs)}.` : "";
""", """  // paper.py (docs/186 A10): a sold trade whose rule-price result is missing or not a number is left out of the won and the money by
  // the rules' prices, and nothing said so (docs/194 rows 60/96). A book's line now says how many; an account's own sums (its cash)
  // are counted apart and already say "unknown", so there the word goes to the rule-price figure in the tooltip.
  const un = b.unreadable > 0 ? b.unreadable : 0;
  const how = ba ? `${weak ? `${weak} leg${weak === 1 ? "" : "s"} at a best-price estimate. ` : ""}${ba.reconciled === true ? "Cash checked: opening cash and closes add up. " : ""}By the rules' prices, before charges: ${sinr(b.pnl_rs)}${un ? `, ${un} trade${un === 1 ? "" : "s"} not counted (no readable result)` : ""}.` : "";
""")
rep("""    : `<span class="tsum">${n} · ${b.wins} won · <span class="${tone(b.pnl_rs)}">${sinr(b.pnl_rs)}</span> · ${sgn(b.pnl_pts)} pts${more}</span>`;
""", """    : `<span class="tsum">${n}${un ? ` · <span class="down" title="The result of a sold trade is missing or not a number: it is in the count of trades, not in the won or the money.">${un} not counted</span>` : ""} · ${b.wins} won · <span class="${tone(b.pnl_rs)}">${sinr(b.pnl_rs)}</span> · ${sgn(b.pnl_pts)} pts${more}</span>`;
""")

# ---- docs/194 panel 59: "full-size prices" stood under every result and told nothing; only another basis is printed, the usual one is the tooltip
rep('''${Number.isFinite(ta.net) ? ` title="${sinr2(ta.net)}"` : ""}>${sinr(ta.net)}<small>${prEsc(basis)}</small></td>`''',
    '''${Number.isFinite(ta.net) ? ` title="${sinr2(ta.net)} · ${prEsc(basis)}"` : ` title="${prEsc(basis)}"`}>${sinr(ta.net)}${basis === "full-size prices" ? "" : `<small>${prEsc(basis)}</small>`}</td>`''')

# ---- docs/194 rows 35, 105, 177 and the second half of row 62: the strip "Conductor books"
rep('''  function unavailable(){ render('<span>Conductor books · Current positions unavailable</span>','unavailable'); }
  function hide(){render('','inactive');}
  function pause(s){                                  // frozen picture for the same fill only; `shown` is dropped so it can never pass as verified
    if(target&&!target.hidden&&target._html&&target._fill&&target._fill===fillOf(s)){target.dataset.state='paused';shown=null;verified='';}
    else hide();
  }
''', '''  // docs/194 rows 35, 105, 177: the strip keeps its place. With nothing to compare it says so in one line; it used to empty and vanish
  // with every sale, pause and flat stretch. Row 62: an unavailable comparison says why (insight-model.js peerView carries the reason).
  function unavailable(why){ render('<span>Conductor books · '+(why?'unavailable: '+esc(why):'Current positions unavailable')+'</span>','unavailable'); }
  function hide(s){
    const cur=s||(typeof S!=='undefined'?S:null);
    render('<span>Conductor books · '+(!cur?'waiting for data':!cur.pos?'no trade on':'not compared now')+'</span>','inactive');
  }
  function pause(s){                                  // frozen picture for the same fill only; `shown` is dropped so it can never pass as verified
    if(target&&!target.hidden&&target._html&&target.dataset.state!=='inactive'&&target._fill&&target._fill===fillOf(s)){target.dataset.state='paused';shown=null;verified='';}
    else hide(s);
  }
''')
rep('''    if(!v)return s?.pos && s.champion==='conductor'?unavailable():hide();
    if(v.state==='inactive')return hide();
    if(v.state==='unavailable')return unavailable();
''', '''    if(!v)return s?.pos && s.champion==='conductor'?unavailable():hide(s);
    if(v.state==='inactive')return hide(s);
    if(v.state==='unavailable')return unavailable(v.why);
''')

# ---- K6-15 (C, K6's text): a trade that never paid its charges has no "best" after the sale either
rep('bestRs = Number.isFinite(top1) ? top1 : null;', 'bestRs = top1 > 0 ? top1 : null;')

# ---- K2-9 (B, proven by K2): the profit's age counts from the last price; a page opened in a pause knows that age too
rep('''if (!old && Number.isFinite(px)) { mem.now = px; mem.at = Number.isFinite(tick) ? nowMs : seen; }''',
    '''if ((!old || !mem.at) && Number.isFinite(px)) { mem.now = px; mem.at = Number.isFinite(tick) && !old ? nowMs : Math.min(seen, live.at - (live.feedAge ?? 0)); }''')

# ---- docs/194 row 40: one voice gives the order. The forecaster's own order words are not printed; its reason is.
rep('''function labPlain(p) {
''', '''// docs/194 row 40: no two orders on the screen at once. HOLD, WATCH, PROTECT GAINS, UNDER PRESSURE and WAIT are the forecaster's own
// orders (judge 16: HOLD on 298 of 428 readings of a put sold at -9.9 %). They are not printed: the reason beside them is, and in
// the small row its first part. A lean (CALLS FAVOURED, TILT TO ...) is no order and stays.
const labWord = (v) => /^(HOLD|WATCH|PROTECT GAINS|UNDER PRESSURE|WAIT)$/.test(String((v || {}).word || "").trim()) ? "" : String((v || {}).word || "");
const labFirst = (v) => String((v || {}).why || "").split(/[,:;]|\\.(?:\\s|$)/)[0].trim();
function labPlain(p) {
''')
rep('''  labPut(X.verdict, v ? `<small>Forecaster's read</small><b>${labE(v.word)}</b><span class="fx-conf">confidence: ${labE(v.conf || "—")}</span>` : `<small>Forecaster</small><b>WAIT</b>`);
''', '''  labPut(X.verdict, v ? `<small>Forecaster's read</small>${labWord(v) ? `<b>${labE(labWord(v))}</b>` : ""}<span class="fx-conf">confidence: ${labE(v.conf || "—")}</span>` : `<small>Forecaster</small><b>NO READ YET</b>`);
''')
rep('''  chips.push({ k: "read", lab: "Forecaster's read", val: rd ? rd.word : "—", cls''', '''  chips.push({ k: "read", lab: "Forecaster's read", val: rd ? labWord(rd) || labFirst(rd) || "—" : "—", cls''')

def run(path):
    s = open(path, encoding='utf-8', newline='').read(); crlf = '\r\n' in s
    for a, b, n in P:
        if crlf: a, b = a.replace('\n', '\r\n'), b.replace('\n', '\r\n')
        assert s.count(a) == n, (path, s.count(a), a[:90])
        s = s.replace(a, b)
    t = path + '.new195p'
    with open(t, 'w', encoding='utf-8', newline='') as f: f.write(s)
    replace(t, path)
    print('written', path, len(P), 'replacements')

run(ROOT + '/apex/static/app.js')
