// 6 Dec: three panels fed by two side files the live engine writes (never by the 2 Hz state, which stays small):
//   /static/live/indicators.json   once a minute  -> "Indicator count" and "Indicator breaches and setups"
//   /static/live/shadow_books.json every 5 s      -> "Shadow books today"
// Display only. A fault here cannot touch the trade band, the sound or the banner (app.js runs those first).
(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const esc = (x) => String(x == null ? "" : x).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  // Translate visible text only. Contract keys and CSS classes keep the exchange codes.
  const optionText=x=>String(x??"").replace(/(\d)(?=CE\b|PE\b)/g,"$1 ").replace(/\b(CE|PE)\b/g,s=>s==="CE"?"CALL":"PUT");
  const pct = (x) => (x == null || !isFinite(x) ? "–" : Math.round(x * 100) + " %");
  const sgn = (x, d) => (x == null || !isFinite(x) ? "–" : (x > 0 ? "+" : "") + Number(x).toFixed(d == null ? 1 : d));
  const WORD = { "1": "bullish", "-1": "bearish", "0": "sideways" };
  const chip = (s) => `<span class="chip3 ${s === 1 ? "s1" : s === -1 ? "s-1" : s === 0 ? "s0" : "sx"}">${s == null ? "not ready" : WORD[s].toUpperCase()}</span>`;
  const P = { ind: null, indSig: "", sh: null, shSig: "", open: new Set(), filter: "all", seen: new Set(), first: true };

  // a replay or simulator on its own port writes indicators_<port>.json; the live system (8780) the plain name
  const SUF = location.port && location.port !== "8780" ? "_" + location.port : "";
  // Reuse the existing requests. Count transport and rendering failures
  // separately from readiness. A valid JSON file can still be stale.
  const polls=window.apexPanelPolls=Object.create(null);
  // 23 Dec: the last payload each panel ACCEPTED, for the LIVE panel's one total (insight-model.js CALL).
  // Display only. A payload a panel refused (wrong fill, stale, another day) is cleared, never kept.
  const DATA=window.apexPanelData=window.apexPanelData||{};
  function get(name, ms, take) {
    const count=polls[name]={tries:0,received:0,errors:0,last:null,status:"Waiting",stamp:null};
    function observe(j){
      count.tries++;
      count.last=Date.now()/1000;
      count.stamp=Number.isFinite(j?.made)?j.made:null;
      count.status=!j?"No response":j.ok===false?"Not ready":"Received";
      if(j)count.received++;
      try {take(j);}
      catch(e){
        count.errors++;count.status='Render failed';
        if(name==='agree'||name==='trade_card')rest(name==='agree'?'agree':'tcard','failed','This update could not be drawn.');
        if(daily[name]) dayWait(name,'Could not draw this update.',true);
        console.warn('panels:',name,e);
      }
    }
    let miss = 0;                                             // 13 Dec: a file that is not there is asked for less often
    const run = () => {
      const ctl = new AbortController(); const tm = setTimeout(() => ctl.abort(), 4000);
      fetch(`/static/live/${name}${SUF}.json?ts=${Date.now()}`, { cache: "no-store", signal: ctl.signal })
        .then((r) => { miss = r.status === 404 ? miss + 1 : 0; return r.ok ? r.json() : null; }).then(observe,()=>observe(null))
        .finally(() => { clearTimeout(tm); setTimeout(run, (name !== "nifty_breadth" && document.visibilityState === "hidden" ? ms * 4 : ms) * (miss > 5 ? 5 : 1)); });
    };
    run();
  }

  // 25 Dec: one place for the day's rules. A late file or a pause never empties a panel: the last picture stays with the
  // time it was read (panel-state.js). Only another day, or nothing read yet, leaves the "waiting" line.
  const bodyOf = { indc: "indcbody", indb: "indbbody", phold: "pholdbody", swatch: "swatchbody", mmap: "mmapbody", shadow: "shbody" };
  const DAYWAIT = Infinity, HELD_WHY = "The last picture stays until a new one arrives.";
  function panelLive(id, day, at) { window.PanelState?.set($(id), "live", { id: day || "day", at, max: DAYWAIT }); P["on_" + id] = { day: day || "day", at }; }
  function panelRest(id, why, blank, day) {
    const was = P["on_" + id], box = $(bodyOf[id]);
    const keep = !!was && (!day || day === was.day) && (window.PanelState ? window.PanelState.set($(id), "old", { id: was.day, at: was.at, max: DAYWAIT, why: why || HELD_WHY }) : true);
    if (keep) return true;
    P["on_" + id] = null;
    window.PanelState?.set($(id), "waiting", { why });
    if (box) box.innerHTML = `<p class="ph-none">${esc(blank || why)}</p>`;
    return false;
  }
  // a few words on a closed fold's own line: <span data-glance="agree"></span>, placed by index.html
  function glance(name, text) {
    if (typeof document === "undefined" || !document.querySelectorAll) return;
    for (const el of document.querySelectorAll(`[data-glance="${name}"]`)) if (el.textContent !== text) el.textContent = text;
  }
  // The outer fold and the inner panels must agree. The money map has no
  // "made" in production. Its t is the closed minute in IST for BOTH walls.
  const daily = {
    indicators:{ids:["indc","indb"], hints:["indchint","indbhint"], fold:"ind", sig:"indSig", ttl:200, wait:"Waiting for today's first closed minute"},
    shadow_books:{ids:["shadow"], hints:["shhint"], fold:"shadow", sig:"shSig", ttl:60, wait:"Waiting for today's books"},
    money_map:{ids:["mmap"], hints:["mmaphint"], fold:"money", sig:"mmSig", ttl:300, wait:"Waiting for today's option chain"}
  };
  const ist = t => Number.isFinite(t) && t>0 && t<1e11 ? new Date((t+19800)*1000).toISOString() : "";
  const panelNow = () => reference && reference.mode!=="live" ? reference.t : Date.now()/1000;
  const today = () => ist(panelNow()).slice(0,10);
  function dayWait(name, why, clear=false) {
    const d=daily[name], old=P["on_"+d.ids[0]];
    const keep=!clear && old && old.day===today() && (!reference || old.day===reference.day) &&
      (name!=="money_map" || old.expiry===reference?.expiry);
    if(!keep) {
      P[d.sig]="";
      if(name==="shadow_books") {P.sh=null; P.open.clear();}
      if(name==="indicators") {P.ind=null; P.seen.clear(); P.first=true;}
      for(const id of d.hints) if($(id)) $(id).textContent="";
    }
    for(const id of d.ids){
      if(!keep) P["on_"+id]=null;
      panelRest(id,why||d.wait,why||d.wait);
    }
    d.until=null;
    glance(d.fold,keep?"Old · "+ist(old.at).slice(11,19)+" IST":d.wait);
  }
  function dayFile(name,v,summary) {
    const d=daily[name], money=name==="money_map", now=panelNow(), day=today();
    // A delayed calculation can write an old bar with a new "made". Check
    // both clocks in live mode. Off the live clock only t uses session time.
    const validTime=/^(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?$/.test(v.t);
    const stamp=validTime?Date.parse(v.day+"T"+v.t+"+05:30")/1000:NaN;
    const published=!money && (!reference || reference.mode==="live") ? v.made : stamp;
    const at=Math.min(stamp,published);
    if(!day || v.day!==day || reference && reference.day!==day || !Number.isFinite(published) || ist(at).slice(0,10)!==day ||
       Math.max(stamp,published)>now+1 ||
       (money && (!reference?.expiry || v.expiry!==reference.expiry || v.expiry<day))) {
      dayWait(name,money?"Waiting for today's option chain and matching expiry.":d.wait,true);
      return false;
    }
    const old=P["on_"+d.ids[0]];
    if(old && old.day===day && old.at>at) {
      dayWait(name,"An earlier file arrived. Waiting for the next update.");
      return false;
    }
    // The full broker chain can lag the minute even if the file was just written.
    const chainLag=!money ? 0 : Number.isFinite(v.chain_age) && v.chain_age>=0 ? v.chain_age : Infinity;
    d.until=at+d.ttl-chainLag;
    for(const id of d.ids) panelLive(id,day,at);
    if(money) P.on_mmap.expiry=v.expiry;
    if(now>d.until) dayWait(name,!Number.isFinite(chainLag)?"Chain age unavailable.":chainLag?"Option chain is old.":"No recent file update.");
    else glance(d.fold,summary);
    return true;
  }
  // Reuse the state heartbeat. A rollover or expiry change invalidates the
  // previous picture immediately, even if a file poll is still in flight.
  P.syncDaily=(scopeChanged)=>{
    const now=panelNow();
    if(!scopeChanged && now<P.nextDailyCheck && now>=P.nextDailyCheck-1)return;
    P.nextDailyCheck=Math.floor(now)+1;
    const day=today();
    for(const [name,d] of Object.entries(daily)) {
      const old=P["on_"+d.ids[0]];
      if(!old)continue;
      if(old.day!==day || (reference && old.day!==reference.day) || name==="money_map" && old.expiry!==reference?.expiry)
        dayWait(name,d.wait,true);
      else if(d.until!=null && now>d.until) dayWait(name,"No recent file update.");
    }
  };
  // a bar split in two or three, with its counts in words beside it: colour is never the only sign
  function split(parts, label) {
    const t = Math.max(1, parts.reduce((a, x) => a + x[0], 0));
    return `<div class="gl-split" role="img" aria-label="${esc(label)}"><div class="gl-words">${parts.map((x) => `<span class="${x[2]}"><b>${x[0]}</b> ${esc(x[1])}</span>`).join("")}</div>` +
      `<div class="gl-bar">${parts.map((x) => `<i class="${x[2]}" style="width:${(100 * x[0] / t).toFixed(1)}%"></i>`).join("")}</div></div>`;
  }

  // the counted record of one reading turning one way, as a sentence
  function recLine(rec, to) {
    if (!rec) return `<span class="rec">no counted record for this turn</span>`;
    const side = to === 1 ? "a call" : "a put";
    const few = rec.n < 60 ? ` · only ${rec.n} cases` : "";
    const held = rec.holds ? ` · <span class="held">beat the no-reason trade in both halves</span>` : "";
    return `<span class="rec">after such a turn, ${side} reached +10 before −10 in <b>${pct(rec.w10)}</b> of ${rec.n} (no reason: ${pct(rec.base)}); average ${sgn(rec.ev, 1)} pts${few}${held}</span>`;
  }

  function spark(h) {
    const b = h.bull || [], r = h.bear || [], n = b.length;
    if (n < 2) return "";
    const W = 600, H = 62, mx = Math.max(10, ...b.map((x, i) => Math.abs(x - r[i])));
    const x = (i) => (i / Math.max(374, n-1)) * W, y = (v) => H / 2 - (v / mx) * (H / 2 - 3);
    let d = "";
    for (let i = 0; i < n; i++) d += (i ? "L" : "M") + x(i).toFixed(1) + " " + y(b[i] - r[i]).toFixed(1);
    const last = b[n - 1] - r[n - 1];
    return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="bullish minus bearish through the day">
      <line x1="0" y1="${H / 2}" x2="${W}" y2="${H / 2}" stroke="var(--line-strong)" stroke-dasharray="3 4"/>
      <path d="${d}" fill="none" stroke="${last >= 0 ? "var(--up)" : "var(--down)"}" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>`;
  }

  function bar(bu, si, be) {
    const t = Math.max(1, bu + si + be);
    return `<div class="ic-bar"><i class="b1" style="width:${(100 * bu) / t}%"></i><i class="b2" style="width:${(100 * si) / t}%"></i><i class="b3" style="width:${(100 * be) / t}%"></i></div>`;
  }

  // 6 Dec: the four phases and the five scores of the owner's third document, each with its counted record
  function phaseBlock(p,status,notes) {
    if (!p) {
      const text=status==='insufficient_inputs'?'Waiting for enough valid observations.':
        String(status).startsWith('calculation_failed_')?'Phase calculation failed. Check indicator diagnostics ('+esc(status.slice(19))+').':
        'No status from this worker.';
      return '<p class="ic-note">Phase and its five scores unavailable for this minute. '+text+'</p>';
    }
    const dirw = p.dir === 1 ? "upward" : p.dir === -1 ? "downward" : "";
    const steps = ["compression", "pressure building", "breakthrough", "expansion"];
    const rail = steps.map((s, i) => `<span class="ph-step${p.code === i + 1 ? " on" + (p.dir === 1 ? " up" : p.dir === -1 ? " dn" : "") : ""}">${i + 1} ${esc(s)}</span>`).join(`<i>›</i>`);
    let rec = "";
    const b = p.base || {};
    if (p.rec && p.code >= 2 && p.rec.with_) {
      const w = p.rec.with_, basew = p.dir === 1 ? b.bull : b.bear;
      rec = `Counted: at minutes standing in this phase, ${p.dir === 1 ? "a call" : "a put"} reached +10 before −10 in <b>${pct(w.w10)}</b> of ${w.n} (halves ${pct(w.h1)} and ${pct(w.h2)}); with no reason ${pct(basew)}.`;
    } else if (p.rec && p.rec.call) {
      rec = `Counted: at minutes standing here, a call reached +10 before −10 in <b>${pct(p.rec.call.w10)}</b> of ${p.rec.call.n} and a put in <b>${pct(p.rec.put && p.rec.put.w10)}</b>; with no reason ${pct(b.bull)} and ${pct(b.bear)}.`;
    }
    const sc = (x) => {
      if (!x) return "";
      const v = x.v, w = v == null ? 0 : Math.min(50, Math.abs(v) / 2);
      const r = x.rec ? `${esc(optionText(x.rec.side))} ${pct(x.rec.w10)} of ${x.rec.n}` : (v == null ? "not ready" : x.cut == null ? "no counted record" : `under ±${x.cut}: no lean`);
      return `<div class="ph-sc${x.id === "composite" ? " all" : ""}"><span class="nm">${esc(x.name)}${x.id === "composite" ? "" : ` <small>${Math.round(x.w * 100)} %</small>`}</span>
        <span class="track"><i style="left:${v >= 0 ? 50 : 50 - w}%;width:${w}%;background:${v >= 0 ? "var(--up)" : "var(--down)"}"></i></span>
        <b class="${v > 0 ? "up" : v < 0 ? "down" : ""}">${v == null ? "–" : sgn(v, 0)}</b><span class="rc">${r}</span></div>`;
    };
    const trail = (p.trail || []).slice(0, 5).map((t) => `${esc(t.t)} ${esc(t.name)}${t.dir === 1 ? " ▲" : t.dir === -1 ? " ▼" : ""}`).join(" · ");
    const note = `<p class="ic-note">${rec} ${trail ? "Earlier today: " + trail + "." : ""} Scores run from −100 (bearish) to +100 (bullish); the weights are the document's own, which it calls illustrative. The figure beside a score is what the trade it points to did on the recorded days when the score stood this far out.</p>`;
    if (notes) notes.push(note);                          // 23 Dec: the sentences go behind the panel's "More" line
    return `<div class="ph">
      <div class="ph-head"><small>Phase of the move</small><b class="${p.dir === 1 ? "up" : p.dir === -1 ? "down" : ""}">${esc(p.name)}${dirw ? " " + dirw : ""}</b>
        <span>${p.since ? "since " + esc(p.since) : "since the open"}${p.share != null ? ` · the market stands here ${pct(p.share)} of the time` : ""}</span></div>
      <div class="ph-rail">${rail}</div>
      <div class="ph-scores">${(p.scores || []).map(sc).join("")}${sc(p.composite)}</div>
      ${notes ? "" : note}
    </div>`;
  }

  function renderInd(v) {
    const invalid = !v?.ok || !v.count || !Number.isInteger(v.nb) || v.nb <= 0 ||
      ![v.count.bull,v.count.side,v.count.bear].every(n=>Number.isSafeInteger(n)&&n>=0);
    const mismatch = !invalid && (["bull","side","bear"].some(k=>!Array.isArray(v.hist?.[k]) || v.hist[k].length!==v.nb)
      || [v.breaches,v.setups,v.rows].some(list=>Array.isArray(list) && list.some(row=>(row?.t||row?.since||"")>v.t)));
    if (invalid || mismatch) {
      const why = mismatch ? "This minute's file does not agree with itself. The next good one replaces it."
        : v?.ok === false ? "The indicators could not be worked out this minute." : "The first closed minute of the session brings them.";
      dayWait("indicators",why);
      return;
    }
    if(!dayFile("indicators",v,`${v.count.bull} up · ${v.count.side} flat · ${v.count.bear} down`))return;
    P.ind = v;
    const sig = `${v.day}|${v.nb}|${v.made}`;
    $("indchint").innerHTML = `${esc(v.t)}${v.count.off ? ` · ${v.count.off} of ${v.count.n} still filling` : ""}`;
    $("indbhint").innerHTML = `${(v.breaches || []).length} newest turns · ${v.n_setups || 0} setups today`;
    if (sig === P.indSig) return;
    P.indSig = sig;
    const c = v.count, lead = c.bull > c.bear && c.bull > c.side ? "bull" : c.bear > c.bull && c.bear > c.side ? "bear" : "side";
    const tile = (k, lab, n, sub) => `<div class="ic-tile ${k}${lead === k ? " lead" : ""}"><small>${lab}</small><b>${n}</b><span>${sub}</span></div>`;
    const cr = c.rec, rec = v.record;
    let note = "";
    if (rec && cr) {
      note = `<p class="ic-note"><b>What the count has been worth.</b> On ${rec.days} recorded days (${esc(rec.first)} to ${esc(rec.last)}), with bullish minus bearish where it stands now (${sgn(c.net, 0)}), a call bought at the ask reached +10 points before −10 in <b>${pct(cr.call.w10)}</b> of ${cr.call.n} cases and a put in <b>${pct(cr.put.w10)}</b> of ${cr.put.n}. With no reason at all: call ${pct(rec.base.bull)}, put ${pct(rec.base.bear)}. The count describes what price has just done; on these days it did not tell the next half-hour. ${rec.held} of ${rec.tested} single turns beat the no-reason trade in both halves, about what chance alone gives.</p>`;
    } else if (!rec) {
      note = `<p class="ic-note">No counted record yet: run research/indicators/study.py after the close.</p>`;
    }
    const notes = [], phase = phaseBlock(v.phase, v.phase_status, notes);
    // 25 Dec: the glance is one split bar. The count copies the last ten minutes and does not tell the next ten
    // (agent 16), so the phase, the five scores, the groups and the day's line are in the fold.
    $("indcbody").innerHTML = `
      ${split([[c.bull, "up", "up"], [c.side, "flat", "flat"], [c.bear, "down", "down"]], `${c.bull} up, ${c.side} flat, ${c.bear} down`)}
      <p class="gl-note">Describes the last ten minutes, not the next.</p>
      ${foldMore($("indcbody"), "the day's line · phase and scores · the nine groups · past days", `
      <div class="ic-top">
        ${tile("bull", "Bullish", c.bull, pct(c.bull / Math.max(1, c.n - c.off)) + " of the ready ones")}
        ${tile("bear", "Bearish", c.bear, pct(c.bear / Math.max(1, c.n - c.off)) + " of the ready ones")}
        ${tile("side", "Sideways / no lean", c.side, c.off ? `${c.off} still filling: they need more unbroken minutes` : "all readings ready")}
        <div class="ic-spark"><small>Bullish minus bearish through the day, now ${sgn(c.net, 0)}</small>${spark(v.hist || {})}</div>
      </div>
      ${phase}
      <div class="ic-cats">${(v.cats || []).map((k) => `<div class="ic-cat"><span class="nm">${esc(k.name)}</span>
        <span class="ct"><span class="up">${k.bull}</span> · ${k.side} · <span class="down">${k.bear}</span></span>${bar(k.bull, k.side, k.bear)}</div>`).join("")}</div>` + note + notes.join(""))}`;
    // breaches
    const fresh = (k) => { const f = !P.first && !P.seen.has(k); P.seen.add(k); return f ? " fresh" : ""; };
    const br = (v.breaches || []).map((b) => `<li class="to${b.to}${fresh(b.t + b.id + b.to)}"><span class="t">${esc(b.t)}</span>
        <span class="nm">${esc(b.name)}<small>${esc(WORD[b.frm])} → ${esc(WORD[b.to])}</small></span>${chip(b.to)}
        ${b.to === 0 ? `<span class="rec">back to no lean</span>` : recLine(b.rec, b.to)}</li>`).join("");
    const su = (v.setups || []).map((s) => `<li class="to${s.side}${fresh("s" + s.t + s.id + s.side)}" title="${esc(s.what)}"><span class="t">${esc(s.t)}</span>
        <span class="nm">${esc(s.name)}</span><span class="chip3 ${s.side === 1 ? "s1" : "s-1"}">${s.side === 1 ? "CALL SIDE" : "PUT SIDE"}</span>
        ${recLine(s.rec, s.side)}</li>`).join("");
    P.first = false;
    const cats = {};
    (v.rows || []).forEach((r) => { (cats[r.cat] = cats[r.cat] || []).push(r); });
    const all = (v.cats || []).map((k) => `<div class="ib-catname">${esc(k.name)} · ${k.bull} bullish, ${k.bear} bearish, ${k.side} sideways</div>
      <div class="ib-rows">${(cats[k.id] || []).map((r) => `<div class="ib-row" title="${r.rec ? esc(`turning ${WORD[r.s]}: +10 before -10 in ${pct(r.rec.w10)} of ${r.rec.n}; no reason ${pct(r.rec.base)}`) : ""}">${chip(r.s)}
        <span class="nm">${esc(r.name)}</span><span class="vl">${esc(r.val || "")}${r.since ? " · since " + esc(r.since) : ""}</span></div>`).join("")}</div>`).join("");
    const was = document.querySelector("#indbbody details.ib-all");
    const openAll = was ? was.open : false;
    const b0 = (v.breaches || [])[0], s0 = (v.setups || [])[0];
    $("indbbody").innerHTML = `
      <div class="gl-line">${b0 ? `<span><small>Newest turn</small><b>${esc(b0.name)}</b> ${chip(b0.to)} ${esc(b0.t)}</span>` : `<span>No reading has turned yet.</span>`}
        ${s0 ? `<span><small>Newest pattern</small><b>${esc(s0.name)}</b> <span class="chip3 ${s0.side === 1 ? "s1" : "s-1"}">${s0.side === 1 ? "CALL SIDE" : "PUT SIDE"}</span> ${esc(s0.t)}</span>` : ""}</div>
      <p class="gl-note">Turns and patterns did no better than chance on past days.</p>
      ${foldMore($("indbbody"), `every turn, every pattern, all ${c.n} readings and how they are counted`, `
      <div class="ib-grid">
        <div class="ib-col"><h3>Readings that turned (${(v.breaches || []).length} newest)</h3><ol class="ib-list">${br || `<li><span class="t">–</span><span class="nm">no reading has turned yet</span></li>`}</ol></div>
        <div class="ib-col"><h3>Setups completed today (${v.n_setups || 0}${(v.setups || []).length < (v.n_setups || 0) ? ", newest " + v.setups.length + " shown" : ""})</h3><ol class="ib-list">${su || `<li><span class="t">–</span><span class="nm">no setup has completed yet</span></li>`}</ol></div>
      </div>
      <details class="ib-all"${openAll ? " open" : ""}><summary>All ${c.n} readings, by group</summary>${all}</details>
      <p class="ib-foot">${rec ? `Counted record: ${esc(rec.rule)}; ${rec.days} recorded days, all of them the days the rules were looked at on (no independent check). A turn is not an order to trade. ` : ""}
      Readings with no direction of their own (width, range, volume, entropy) say sideways when quiet and take the direction of the move when active.
      Left out of your list: ${(v.left_out || []).map((x) => `${esc(x.name)} (${esc(x.why)})`).join("; ")}.</p>`)}`;
  }

  function renderShadow(v,redraw=false) {
    if (!v?.ok || !v.total || !Array.isArray(v.rows) ||
        ![v.total.up,v.total.down].every(n=>Number.isSafeInteger(n)&&n>=0)) {
      dayWait("shadow_books","Waiting for today's complete shadow book summary.");
      return;
    }
    const t = v.total;
    // A local filter click is never a successful refresh after a failed poll.
    if(redraw) {
      P.syncDaily(true);
      if(P.sh!==v)return;
    } else if(!dayFile("shadow_books",v,`${t.up || 0} up · ${t.down || 0} down`))return;
    P.sh = v;
    $("shhint").textContent = v.t || "";
    const sig = JSON.stringify([v.day, t, v.rows, P.filter, P.copies, P.liveBooks, [...P.open]]);
    if (sig === P.shSig) return;
    P.shSig = sig;
    const isLive = (r) => (P.liveBooks || []).includes(r.name);
    const pick = (v.rows || []).filter((r) => (P.filter === "open" ? r.open : P.filter === "acct" ? r.kind === "account" : true));
    // 25 Dec: many books are copies of one another (145 rows, 50 different trade lists on 24 Dec). Books whose trades
    // today are the same, to the second, stand on one line; the account's own book leads its line.
    const groups = new Map();
    for (const r of [...pick].sort((a, b) => isLive(b) - isLive(a))) {
      const o = r.open, k = JSON.stringify([r.n, o ? [o.k, o.rr, o.e, o.i] : 0, (r.trades || []).map((x) => [x.i, x.o, x.k, x.rr, x.e, x.x])]);
      if (groups.has(k)) groups.get(k).push(r); else groups.set(k, [r]);
    }
    const twins = new Map(); for (const g of groups.values()) for (const r of g) twins.set(r.name, g);
    const rows = P.copies ? pick : pick.filter((r) => twins.get(r.name)[0] === r);
    const recCell = (r) => (r.rec ? `<span class="rec">${pct(r.rec.won / r.rec.n)} won <small>of ${r.rec.n} live trades, ${sgn(r.rec.sum / r.rec.n, 1)} % a trade</small></span>` : `<span class="rec"><small>no earlier live trades</small></span>`);
    const netCell = (r) => (r.net == null ? `<span class="mist">${r.n ? "not priced" : "–"}</span>`
      : `<b class="${r.net > 0 ? "up" : r.net < 0 ? "down" : ""}">${sgn(r.net, 1)} %</b>${r.net_n < r.n ? `<small> ${r.net_n} of ${r.n} priced</small>` : ""}`);
    const body = rows.map((r) => {
      const o = r.open, ex = P.open.has(r.name);
      let h = `<tr class="bk${o ? " open" : ""}" data-n="${esc(r.name)}"><td class="nm"><span class="caret">${ex ? "▾" : "▸"}</span>${esc(nameOf(r.name))}${isLive(r) ? `<i class="gl-own">LIVE ACCOUNT'S BOOK</i>` : ""}<small>${r.kind === "account" ? "shadow account" : "book"}${!P.copies && twins.get(r.name).length > 1 ? ` · ${twins.get(r.name).length - 1} more with the same trades` : ""}</small></td>
        <td>${o ? `${esc(o.k)} ${esc(optionText(o.rr))} at ${esc(o.e)} since ${esc(o.i || "")} · <b class="${o.p > 0 ? "up" : o.p < 0 ? "down" : ""}">${sgn(o.p, 1)} pts (${sgn(o.r, 1)} %)</b>` : `<span class="mist">flat</span>`}</td>
        <td class="r">${r.n}</td><td class="r">${r.net_n && r.net_n === r.n ? `${r.net_lost} lost · ${r.n - r.net_lost} won` : `${r.lost} lost · ${r.won} won`}</td>
        <td class="r">${netCell(r)}</td><td class="r mist">${sgn(r.pct, 1)} %</td><td>${recCell(r)}</td></tr>`;
      if (ex) {
        const g = twins.get(r.name);
        if (!P.copies && g.length > 1) h += `<tr class="tr"><td colspan="7">Same trades today: ${g.slice(1).map((x) => esc(nameOf(x.name))).join(" · ")}</td></tr>`;
        h += (r.trades || []).map((x) => `<tr class="tr"><td>${esc(x.i || "")} → ${esc(x.o || "")}${x.src ? " · from " + esc(nameOf(x.src)) : ""}</td>
          <td>${esc(x.k)} ${esc(optionText(x.rr))} · in ${esc(x.e)} · out ${esc(x.x)}</td><td class="r"></td><td class="r">${esc(x.why || "")}</td>
          <td class="r">${x.a == null ? `<span class="mist">not priced</span>` : `<b class="${x.a > 0 ? "up" : x.a < 0 ? "down" : ""}">${sgn(x.a, 1)} %</b>`}</td><td class="r mist">${sgn(x.r, 1)} %</td><td></td></tr>`).join("") ||
          `<tr class="tr"><td colspan="7">no closed trade yet today</td></tr>`;
        if (r.n > (r.trades || []).length) h += `<tr class="tr"><td colspan="7">the newest ${(r.trades || []).length} of ${r.n} trades are shown</td></tr>`;
      }
      return h;
    }).join("");
    const btn = (k, lab) => `<button type="button" data-f="${k}" aria-pressed="${P.filter === k}">${lab}</button>`;
    const sc = document.querySelector("#shbody .sh-scroll"), top = sc ? sc.scrollTop : 0;
    $("shbody").innerHTML = split([[t.up || 0, "books up", "up"], [t.down || 0, "books down", "down"]], `${t.up || 0} books up, ${t.down || 0} down`) +
      `<p class="gl-note">${groups.size} different sets of trades: many books are copies.</p>` +
      foldMore($("shbody"), `${t.trades || 0} trades, ${t.lost || 0} lost, ${t.won || 0} won · every book`, `<div class="sh-tools">${btn("all", `All that traded (${(v.rows || []).length})`)}${btn("open", `Holding now (${t.open || 0})`)}${btn("acct", "Shadow accounts")}<button type="button" data-copies aria-pressed="${!!P.copies}">${P.copies ? "Hide copies" : "Show copies"}</button></div>
      <div class="sh-scroll"><table class="sh-t"><thead><tr><th>Book</th><th>Holding now</th><th class="r">Trades</th><th class="r">Lost · won</th><th class="r">After costs</th><th class="r">Before costs</th>
      <th>Counted record${v.rec_to ? ` to ${esc(v.rec_to)}` : ""}</th></tr></thead><tbody>${body || `<tr><td colspan="7" class="mist">nothing to show for this filter</td></tr>`}</tbody></table></div>
      <p class="ib-foot">"Won" is the share of this book's own earlier live paper trades that closed in profit (${v.rec_days || 0} live days): a count of what happened, not a forecast for the next trade. Every book starts each day with its own paper money and goes all-in. "After costs" buys at the seller's price, sells at the buyer's price and takes off charges; "before costs" uses the last traded price, which nobody may have been offering.</p>`);
    const sc2 = document.querySelector("#shbody .sh-scroll"); if (sc2) sc2.scrollTop = top;
  }

  document.addEventListener("click", (e) => {
    const b = e.target.closest && e.target.closest("#shbody .sh-tools button");
    if (b && b.dataset.copies != null) { P.copies = !P.copies; P.shSig = ""; renderShadow(P.sh,true); return; }
    if (b) { P.filter = b.dataset.f; P.shSig = ""; renderShadow(P.sh,true); return; }
    const r = e.target.closest && e.target.closest("#shbody tr.bk");
    if (r) { const n = r.dataset.n; if (P.open.has(n)) P.open.delete(n); else P.open.add(n); P.shSig = ""; renderShadow(P.sh,true); }
  });


  // ── 7 Dec: premium held up (apex/engine/revisit.py) ─────────────────────────────────────────────────────────────
  const f1 = (x) => (x == null || !isFinite(x) ? "–" : Number(x).toFixed(1));
  const SIDE = { CE: "call", PE: "put" };
  function recText(rec, side, c) {
    const r = rec && rec[side];
    const sat = c && c.rng != null;
    if (!r || !r.base || !(sat ? r.sat : r.held)) return `<div class="ph-rec">No counted record yet for this event.</div>`;
    const b = r.base;
    if (sat) {
      const h = r.sat, t = r.sat_tight;
      const tl = t && t.n ? ` ${c.tight ? "<b>This one stayed inside " + (rec.tight || 6) + " points.</b> That form" : "The form that stayed inside " + (rec.tight || 6) + " points"}: +10 % first in ${pct(t.win)} and −10 % first in ${pct(t.lose)} of ${t.n} (small sample).` : "";
      return `<div class="ph-rec">Counted on ${esc(rec.days)} taped days (in-sample): with the index sitting still, this ${SIDE[side]} bought at the ask when first flagged reached +10 % before −10 % in <b>${pct(h.win)}</b> of ${h.n} cases and −10 % first in ${pct(h.lose)}. The same ${SIDE[side]} bought for no reason: ${pct(b.win)} and ${pct(b.lose)} of ${b.n}.${tl}</div>`;
    }
    const h = r.held;
    const st = r.strong, isStrong = c && c.basis >= 2 && c.vol >= 2;
    const strong = st && st.n ? ` ${isStrong ? "<b>This one has both the forward and volatility up by 2 points or more.</b> That form" : "The form with both the forward and volatility up by 2 points or more"} reached +10 % first in ${pct(st.win)} of ${st.n} cases (−10 % first in ${pct(st.lose)}).` : "";
    return `<div class="ph-rec">Counted on ${esc(rec.days)} taped days (in-sample): bought at the ask when first flagged, this ${SIDE[side]} reached +10 % before −10 % in <b>${pct(h.win)}</b> of ${h.n} cases and −10 % first in ${pct(h.lose)}. The same ${SIDE[side]} bought for no reason: ${pct(b.win)} and ${pct(b.lose)} of ${b.n}.${strong}${rec.note ? " " + esc(rec.note) : ""}</div>`;
  }
  // 7 Dec: the chances beside an event (apex/engine/revprob.py): first-passage mathematics corrected to the tapes
  function chance(e, c, v) {
    const p = c.prob;
    if (!p || !p.win10) return `<div class="ph-prob none">Chance of winning: no checked model on file, so none is shown.</div>`;
    const one = (x) => {
      const w = p["win" + x], l = p["lose" + x], r = w.rel;
      const neither = Math.max(0, 100 - w.p - l.p);
      const thin = !r || r.n < 100;
      const chk = r ? `Checked on left-out days: when it said ${r.lo}–${r.hi} %, it happened <b>${f1(r.happened)} %</b> of ${r.n} times${r.ev_n ? ` (events alone: ${f1(r.ev_happened)} % of ${r.ev_n})` : ""}.` : "No check exists for a number this far out.";
      return `<div class="ph-prow"><span class="ph-pt">+${x} % before −${x} %</span><span class="ph-pv ${w.p >= 55 ? "hi" : w.p < 40 ? "lo" : ""}">${f1(w.p)} %</span><span class="ph-pb">likely range ${f1(w.lo)}–${f1(w.hi)} %${w.edge ? " · held at the edge of the range the tapes could check" : ""}</span>` +
        `<span class="ph-px">−${x} % first <b>${f1(l.p)} %</b> ${neither >= 1 ? ` · neither ${f1(neither)} %` : ""}</span><span class="ph-px">same option, no event: ${f1(w.base)} % · formula alone: ${f1(w.formula)} %</span>` +
        `<span class="ph-pc${thin ? " thin" : ""}">${chk}${thin ? " Few cases: treat this number with care." : ""}</span></div>`;
    };
    const s = e.prob_start, moved = s && s.win10 && Math.abs(s.win10.p - p.win10.p) >= 3 ? ` When first flagged the +10 % chance was ${f1(s.win10.p)} %.` : "";
    const pm = v && v.prob_model;
    return `<div class="ph-prob"><div class="ph-ph">Chance if bought at the ask now, followed 30 minutes on the bid</div>${one(5)}${one(10)}` +
      `<div class="ph-pf">From the spread, delta, gamma, decay and the index's speed (two-barrier first-passage formula), corrected to ${pm ? pm.days : ""} taped days.${moved} The event itself moves the number very little: on tape it did not change the odds.</div></div>`;
  }
  const OIW = { supports: "OI SUPPORTS", against: "OI AGAINST", mixed: "OI MIXED" };
  function oiTag(oi) {            // owner, 7 Dec: say on the card whether open interest is with or against the trade
    return `<span class="ph-oi ${oi || "wait"}">${OIW[oi] || "OI NOT READY"}</span>`;
  }
  function oiLine(e, c, rec) {
    // owner, 7 Dec: a call has support when put open interest rises AND call open interest falls; a put the mirror
    if (c.pcr == null || c.ce15 == null) return `<p class="ph-line">Open interest: not ready (needs 30 minutes of it).</p>`;
    const r = rec && rec[e.side], mv = (v) => `${v > 0 ? "up" : v < 0 ? "down" : "flat"} ${Math.abs(v).toFixed(2)} %`;
    const says = c.oi === "supports" ? `<b>open interest supports this ${SIDE[e.side]}</b>`
      : c.oi === "against" ? `<b>open interest is against this ${SIDE[e.side]}</b>`
      : `open interest is mixed (support needs ${e.side === "CE" ? "puts up and calls down" : "calls up and puts down"})`;
    let rcd = "";
    if (r && r.oi_sup && r.oi_ag && r.oi_sup.n) {
      const k = c.oi === "supports" ? r.oi_sup : c.oi === "against" ? r.oi_ag : r.oi_mixed;
      if (k && k.n) rcd = ` On tape in this state: +10 % first in ${pct(k.win)} and −10 % first in ${pct(k.lose)} of ${k.n} (with support ${pct(r.oi_sup.win)} of ${r.oi_sup.n}, against ${pct(r.oi_ag.win)} of ${r.oi_ag.n}).`;
    }
    const was = e.oi_start && e.oi_start !== c.oi ? ` When first flagged it was ${e.oi_start === "supports" ? "supporting" : e.oi_start === "against" ? "against" : "mixed"}.` : "";
    return `<p class="ph-line ph-oiline ${c.oi || ""}">Open interest near the money, last 15 minutes: puts <b>${mv(c.pe15)}</b>, calls <b>${mv(c.ce15)}</b>; put-call ratio ${Number(c.pcr).toFixed(2)}: ${says}.${was}${rcd}</p>`;
  }
  function holdCard(e, rec, v) {
    const c = e.cur || {}, other = e.side === "CE" ? "PE" : "CE";
    if (e.mode === "sat") {
      return `<div class="ph-card ${e.side.toLowerCase()} sat">
      <h3><b>${e.strike} ${esc(optionText(e.side))}</b> is growing while the index sits still ${oiTag(c.oi)}${c.tight ? `<span class="ph-tag">VERY STILL</span>` : ""}${e.active ? `<span class="ph-now">NOW</span>` : ""}</h3>
      <p class="ph-line">Index is at <b>${f1(c.s)}</b> and has not moved more than <b>${f1(c.rng)}</b> points from here since ${esc(e.cur_then_t)}. Then this ${SIDE[e.side]} cost <b>${f1(c.p0)}</b>; ${c.gap} minutes later it costs <b>${f1(c.p1)}</b>.</p>
      <p class="ph-line">Decay alone puts it at ${f1(c.fair)}. It is <b>${sgn(c.extra)}</b> dearer than that${c.raw != null ? ` (${sgn(c.raw)} against the start of the sit, like for like)` : ""}.</p>
      <div class="ph-split"><span>from the forward <b>${sgn(c.basis)}</b></span><span>from volatility <b>${sgn(c.vol)}</b></span><span>${e.strike} ${esc(optionText(other))} against decay <b>${c.other == null ? "–" : sgn(c.other)}</b></span></div>
      <p class="ph-line">${e.why ? esc(e.why.charAt(0).toUpperCase() + e.why.slice(1)) + "." : ""} Flagged for ${e.mins} minute${e.mins === 1 ? "" : "s"} since ${esc(e.start)}.</p>
      ${chance(e, c, v)}
      ${oiLine(e, c, rec)}
      <p class="ph-line">Since first flagged (${f1(e.start_px)}): now <b>${f1(e.now_px)}</b> (${sgn(e.since_pct)} %), best ${sgn(e.best_pct)} %, worst ${sgn(e.worst_pct)} %.</p>
      ${recText(rec, e.side, c)}
    </div>`;
    }
    const came = c.exc < 0 ? `dipped ${Math.abs(Math.round(c.exc))} points and came back` : `rose ${Math.abs(Math.round(c.exc))} points and came back`;
    return `<div class="ph-card ${e.side.toLowerCase()}">
      <h3><b>${e.strike} ${esc(optionText(e.side))}</b> costs more than it did at this level ${oiTag(c.oi)}${e.active ? `<span class="ph-now">NOW</span>` : ""}</h3>
      <p class="ph-line">Index is back at <b>${f1(c.s)}</b>. It was here at ${esc(e.cur_then_t)}, ${came}. Then this ${SIDE[e.side]} cost <b>${f1(c.p0)}</b>; ${c.gap} minutes later it costs <b>${f1(c.p1)}</b>.</p>
      <p class="ph-line">Decay alone puts it at ${f1(c.fair)}. It is <b>${sgn(c.extra)}</b> dearer than that${c.raw != null ? ` (${sgn(c.raw)} against the first visit, like for like)` : ""}.</p>
      <div class="ph-split"><span>from the forward <b>${sgn(c.basis)}</b></span><span>from volatility <b>${sgn(c.vol)}</b></span><span>${e.strike} ${esc(optionText(other))} against decay <b>${c.other == null ? "–" : sgn(c.other)}</b></span></div>
      <p class="ph-line">${e.why ? esc(e.why.charAt(0).toUpperCase() + e.why.slice(1)) + "." : ""} Dearer than at <b>${c.beats} of ${c.refs}</b> earlier visits to this level in the last hour. Flagged for ${e.mins} minute${e.mins === 1 ? "" : "s"} since ${esc(e.start)}.</p>
      ${chance(e, c, v)}
      ${oiLine(e, c, rec)}
      <p class="ph-line">Since first flagged (${f1(e.start_px)}): now <b>${f1(e.now_px)}</b> (${sgn(e.since_pct)} %), best ${sgn(e.best_pct)} %, worst ${sgn(e.worst_pct)} %.</p>
      ${recText(rec, e.side, c)}
    </div>`;
  }
  // 23 Dec: the glance of one held-up option: what it is and its figures. The sentences are in the fold. 25 Dec: the
  // chance moved there too (30.1 % against 32.5 % for any option: it says nothing).
  function holdGlance(e) {
    const c = e.cur || {}, n = (lab, val, cl) => `<span><small>${lab}</small><b class="${cl || ""}">${val}</b></span>`;
    return `<div class="ph-card ${e.side.toLowerCase()}${e.mode === "sat" ? " sat" : ""}"><h3><b>${e.strike} ${e.side === "CE" ? "CALL" : e.side === "PE" ? "PUT" : "—"}</b> ${e.mode === "sat" ? "dearer, index still" : "dearer than before here"} ${oiTag(c.oi)}${e.active ? `<span class="ph-now">NOW</span>` : ""}</h3>` +
      `<div class="ph-nums">${n(`then, ${esc(e.cur_then_t)}`, f1(c.p0))}${n("now", f1(c.p1))}${n("above time decay", sgn(c.extra))}` +
      `${n("since flagged", sgn(e.since_pct) + " %", e.since_pct > 0 ? "up" : e.since_pct < 0 ? "down" : "")}</div></div>`;
  }
  function renderHold(v) {
    const box = $("pholdbody"), sec = $("phold"), hint = $("pholdhint");
    if (!box) return;
    if (!v || !v.ok) {      // a missed poll leaves the last reading for 30 s, then the picture is OLD and nothing is counted
      if (!P.holdAt || performance.now() - P.holdAt > 30000) { DATA.hold = null; if (!panelRest("phold", (v && v.why) || "The premium file has not arrived.", "The first minutes of the session bring this.")) { P.holdSig = ""; glance("hold", "waiting"); } }
      return;
    }
    DATA.hold = v; P.holdAt = performance.now();
    panelLive("phold", v.day, v.made);
    const sig = JSON.stringify([v.t, v.events && v.events.length, v.events && v.events[0]]);
    if (sig === P.holdSig) return; P.holdSig = sig;
    const ev = v.events || [], act = ev.filter((e) => e.active);
    act.sort((x, y) => ((y.cur || {}).extra || 0) - ((x.cur || {}).extra || 0));      // the strongest first
    sec.classList.toggle("on", act.length > 0);
    if (hint) hint.textContent = `${!SUF && v.day && v.day !== new Date().toLocaleDateString("en-CA") ? v.day + " · " : ""}${v.t ? "to " + v.t : ""}${ev.length ? " · " + ev.length + " today" : ""}`;
    let h = "";
    if (act.length) h += `<div class="ph-cards">${act.map(holdGlance).join("")}</div>`;
    else h += `<p class="ph-none">Nothing held up right now.</p>`;
    glance("hold", act.length ? `${act[0].strike} ${act[0].side === "CE" ? "CALL" : "PUT"} ${sgn((act[0].cur || {}).extra)}` : "quiet");
    const old = ev.filter((e) => !e.active);
    // 23 Dec (docs/187 item 3): the cards above are the glance. The earlier-events table and the paragraphs
    // on how it is found sit behind one line; the fold stays as the owner left it across the minute's redraw.
    const top = h; h = "";
    if (act.length) h += `<div class="ph-cards">${act.map((e) => holdCard(e, v.record, v)).join("")}</div>`;
    else h += `<p class="ph-line">Every option near the money is at or below what it cost the last time the index stood here, and none is growing while the index sits.</p>`;
    if (old.length) {
      h += `<table class="ph-tbl"><thead><tr><th>Flagged</th><th>Kind</th><th>Option</th><th>Index</th><th>Cost there before</th><th>When flagged</th><th>Extra over decay</th><th>Lasted</th><th>Chance of +10 % when flagged</th><th>Open interest</th><th>Now</th><th>Best since</th><th>Worst since</th></tr></thead><tbody>` +
        old.map((e) => `<tr><td>${esc(e.start)}–${esc(e.last)}</td><td>${e.mode === "sat" ? "sat still" : "came back"}</td><td><b>${e.strike} ${esc(optionText(e.side))}</b></td><td>${f1(e.level)}</td><td>${f1(e.then_px)} at ${esc(e.then_t)}</td><td>${f1(e.start_px)}</td><td>${sgn(e.extra_start)} (peak ${sgn(e.extra_max)})</td><td>${e.mins} min</td><td>${e.prob_start && e.prob_start.win10 ? f1(e.prob_start.win10.p) + " %" : "–"}</td><td class="ph-oitd ${(e.cur || {}).oi || ""}">${e.oi_start ? (e.oi_start === (e.cur || {}).oi ? e.oi_start : e.oi_start + ", then " + ((e.cur || {}).oi || "–")) : "–"}</td>` +
          `<td class="${e.since_pct > 0 ? "up" : e.since_pct < 0 ? "dn" : ""}">${f1(e.now_px)} (${sgn(e.since_pct)} %)</td><td class="up">${sgn(e.best_pct)} %</td><td class="dn">${sgn(e.worst_pct)} %</td></tr>`).join("") + `</tbody></table>`;
    }
    const r = v.rule || {};
    h += `<p class="ph-foot">How it is found: once a minute, the ${r.strikes} strikes nearest the index on each side. The index must be within ${r.tol} points of where it stood ${r.gap_min} to ${r.gap_max} minutes ago, having been at least ${r.away} points away in between. A second kind, "sat still", is the same test when the index never went ${r.away} points away in that time (marked very still inside ${r.tight} points). The option must cost at least ${r.min_dearer || 4} points more than then, like for like, and at least ${r.min_extra} points more than decay allows. "From the forward" means the futures stand higher over the same index (calls dearer, puts cheaper); "from volatility" means both sides are dearer.${v.err ? " Reading error: " + esc(v.err) : ""}</p>`;
    box.innerHTML = top + foldMore(box, `${old.length ? old.length + " earlier today · " : ""}how it is found · the record`, h);
  }
  // One line and "more": the wordy part of a panel, closed until asked for. It keeps the state the owner left it in.
  function foldMore(box, label, inner) {
    const was = box.querySelector && box.querySelector("details.ph-more");
    return `<details class="ph-more"${was && was.open ? " open" : ""}><summary><b>More</b> <span>${label}</span></summary>${inner}</details>`;
  }

  // 10 Dec (owner): the account's trade against every other book, and the counted win chance as that moves.
  const nameOf = (b) => { const N = window.ApexBooks; return N ? N.name(b) : String(b ?? ""); };      // book-names.js: the one list of names
  function agList(rows) {
    return rows.map((x) => `<li class="${x.acct ? "acct" : ""}${x.held ? " held" : ""}"><b title="${esc(x.book)}">${esc(nameOf(x.book))}</b>${x.acct ? ` <span class="ag-tag">account book</span>` : ""} <span>${esc(optionText(x.how))}</span></li>`).join("");
  }
  function agPath(path) {
    const pts = (path || []).filter((x) => x.p != null);
    if (pts.length < 2) return "";
    const W = 360, H = 46, lo = Math.min(...pts.map((x) => x.p)) - 2, hi = Math.max(...pts.map((x) => x.p)) + 2;
    const xy = pts.map((x, i) => `${(4 + (W - 8) * i / (pts.length - 1)).toFixed(1)},${(H - 4 - (H - 8) * (x.p - lo) / (hi - lo)).toFixed(1)}`).join(" ");
    return `<svg class="ag-spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true"><polyline points="${xy}" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>`;
  }
  function agSteps(path) {
    const p = (path || []).slice(-8).reverse();
    if (!p.length) return "";
    return `<table class="ph-tbl ag-steps"><thead><tr><th>Time</th><th>Agree</th><th>Disagree</th><th>Silent</th><th>Win chance</th></tr></thead><tbody>` +
      p.map((x) => `<tr><td>${esc(x.t)}</td><td class="up">${x.a}</td><td class="dn">${x.d}</td><td>${x.s == null ? "–" : x.s}</td><td><b>${x.p == null ? "–" : f1(x.p) + " %"}</b></td></tr>`).join("") + `</tbody></table>`;
  }
  // The periodic desk card and event-driven broad agreement have different
  // clocks, but must both belong to the primary fill currently on screen.
  let reference=null;
  const lastStamp={agree:0,tcard:0};
  // 25 Dec: the trade card and "who agrees" keep their place all day. Three cases when the newest file does not fit:
  //  the same trade  -> the last picture stays, dated (OLD or PAUSED); nothing old is handed to the score
  //  the trade ended -> the last picture stays as that trade's, dated, until the next purchase
  //  another trade   -> the picture is taken away and one line says what is awaited
  const SHOWN={};
  function rest(id,state,why) {
    const sec=$(id);
    if(!sec)return;
    (window.apexPanelData||{})[id==='tcard'?'card':'agree']=null;
    if(id==='tcard')P.tcLast=null;
    const r=reference,mine=SHOWN[id],same=!!mine&&(r?.held?mine.fill===r.fill:mine.day===r?.day||!r);
    if(same&&window.PanelState?.set(sec,state==='waiting'?'old':state==='failed'?'old':state,{id:mine.fill,at:mine.at,max:Infinity,why}))return;
    SHOWN[id]=null;
    window.PanelState?.set(sec,r?.held?'waiting':'none',{why,word:'NO TRADE'});
    const box=$(id+'body'),hint=$(id+'hint'),text=r?.held?why:'Fills in when the account buys.';
    if(hint)hint.textContent='';
    if(box&&box.textContent!==text)box.textContent=text;
    if(id==='tcard'){P.tcSig='';P.tcWas=null;P.tcShown=null;}
    else{sec.classList.remove('on');P.agreeSig='';}
    if(typeof glance==='function')glance(id==='tcard'?'card':'agree',r?.held?'waiting':'no trade');
  }
  function shown(id,made) {
    SHOWN[id]={fill:reference.fill,day:reference.day,at:made};
    window.PanelState?.set($(id),'live',{id:reference.fill,at:made,max:Infinity});
  }
  window.syncTradePanels=(s,stale)=>{
    const p=s?.pos, held=!!p&&!p.unresolved&&!p.adjustment&&s.phase!=='CLOSED';
    const active=held&&!stale&&!s.blackout?.on&&!s.conductor?.inputs?.paused&&(s.mode!=='live'||s.feed==='LIVE');
    const day=s?.now?.slice(0,10),fill=held?JSON.stringify([s.mode,day,s.champion,p.key,p.t_in,p.src]):null;
    const changed=!reference||reference.fill!==fill||reference.day!==day, was=reference?.active;
    const scopeChanged=reference?.day!==day || reference?.expiry!==s?.w0 || reference?.mode!==s?.mode;
    reference={fill,held,active,mode:s?.mode,day,t:s?.published_s,expiry:s?.w0,
      contract:p?.key,side:p?.rr,strike:p?.strike,src:p?.src||s?.champion,at:p?.t_in};
    P.syncDaily?.(scopeChanged);
    P.liveBooks=s?.conductor?.policy==='pair'?(s.conductor.members||[]).map(m=>m.book):[];
    if(changed){
      lastStamp.tcard=lastStamp.agree=0;
      rest('tcard',held?'waiting':'old',held?'Waiting for this trade’s card.':'This trade is closed.');
      rest('agree',held?'waiting':'old',held?'Waiting for the other books.':'This trade is closed.');
    }else if(held&&!active){
      if(was!==false)for(const id of ['tcard','agree'])rest(id,'paused',s.blackout?.why||'Prices are paused.');
    }else if(active&&reference.mode==='live'&&P.tcLast&&reference.t-P.tcLast.made>12)
      rest('tcard','old','The card is late.');
    if(typeof drawLights==='function')drawLights();
  };
  // one poll that brought nothing is not a reason to call a good reading old: the same limits as for a new file
  let agreeMiss=0;
  function missed(id) {
    if(id==='tcard'){if(reference?.active&&P.tcLast&&reference.t-P.tcLast.made<=12)return;}
    else if(reference?.active&&window.apexPanelData?.agree&&++agreeMiss<=10)return;
    rest(id,reference?.held&&!reference.active?'paused':'old','The file for this trade has not arrived.');
  }
  function matchesFill(id,v){
    const t=v?.trade, r=reference;
    if(!r?.active||!v?.ok||!t||!(id==='agree'?t.open:v.held))return false;
    if(r.mode!=='live')return true;
    const contract=id==='agree'?t.key:t.name;
    if(!Number.isFinite(v.made)||!Number.isFinite(r.t)||!Number.isFinite(r.at)||v.made<r.at||
       v.made<lastStamp[id]||v.made>r.t+3 ||   // 24 Dec: the card may be up to 3 s newer than the page's last state; it blinked
        id==='tcard'&&r.t-v.made>12 ||
       id==='agree'&&v.day!==r.day || contract!==r.contract || t.t_in!==r.at ||
       (t.side||t.rr)!==r.side || t.strike!==r.strike || t.book!==r.src)return false;
    lastStamp[id]=v.made;
    return true;
  }
  function renderAgree(v) {
    const box = $("agreebody"), hint = $("agreehint"), sec = $("agree");
    if(!box)return;
    if(!v)return missed('agree');
    if(!matchesFill('agree',v))return rest('agree',reference?.held&&!reference.active?'paused':'old','Waiting for the other books on this trade.');
    agreeMiss=0;shown('agree',v.made);
    (window.apexPanelData||{}).agree = v.trade && v.trade.open ? v : null;
    const sig = JSON.stringify([v.made,v.t, v.trade && v.trade.time_in, v.trade && v.trade.open]);
    if (sig === P.agreeSig) return; P.agreeSig = sig;
    const tb = v.table, t = v.trade;
    if (hint) hint.textContent = v.t ? `last change ${v.t}` : "";
    sec.classList.toggle("on", !!(t && t.open));
    if (!t) { box.innerHTML = `<p class="ph-none">No trade yet today. When the account buys, this panel names the book that gave the trade and lists every other book as agreeing, disagreeing or silent.</p>`; return; }
    const side = t.rr === "CE" ? "call" : "put";
    let h = `<p class="ag-head"><b>${esc(nameOf(t.book))}</b> gave this trade${t.acct_book ? "" : " (not one of the account's own books)"} at ${esc(t.time_in)}. <span class="ag-why">${esc(optionText(t.why || ""))}</span></p>`;
    if (!t.open) {
      const l = v.last, f = v.first;
      h += `<p class="ph-line">Sold at ${esc(t.time_out)}: <b class="${t.true_fill ? "" : t.ret_pct > 0 ? "up" : "dn"}">${sgn(t.ret_pct)} %</b>${t.true_fill ? ` at signal prices, before charges. Account <b class="${typeof t.net_rs === "number" && isFinite(t.net_rs) ? (t.net_rs > 0 ? "up" : t.net_rs < 0 ? "dn" : "") : ""}">${typeof t.net_rs === "number" && isFinite(t.net_rs) ? (Math.round(t.net_rs) < 0 ? "−" : "+") + "₹" + Math.abs(Math.round(t.net_rs)).toLocaleString("en-IN") + " after charges" : "result unknown"}</b>` : ""}. ${esc(t.reason || "")}</p>`;
      if (f) h += `<p class="ph-line">At the start <b>${f.a}</b> books agreed and <b>${f.d}</b> disagreed (win chance ${f.p == null ? "–" : f1(f.p) + " %"}). At the end <b>${l ? l.a : "–"}</b> agreed and <b>${l ? l.d : "–"}</b> disagreed (${l && l.p != null ? f1(l.p) + " %" : "–"}).</p>`;
      h += agSteps(v.path);
      box.innerHTML = h; return;
    }
    const c = v.chance, f = v.first, ag = v.agree || [], dis = v.disagree || [], sil = v.silent || [];
    const mv = c && f && f.p != null ? c.p - f.p : null;
    // 25 Dec: the glance is the count of books, as one split bar. The percentage moved 47 to 59 all day on 24 Dec while the
    // count went from 9 against 4 to 60 against 6, so it is in the fold with its record.
    const why = h;
    h = `<div class="ag-top">${split([[ag.length, "agree", "up"], [dis.length, "disagree", "down"]], `${ag.length} books agree, ${dis.length} disagree`)}</div>` +
      `<p class="gl-note">Many are copies of one another. ${sil.length} say nothing.</p>`;
    glance("agree", `${ag.length} agree · ${dis.length} disagree`);
    const head = h; h = "";
    h += why + `<p class="ph-line">Past trades with this much agreement won <b>${c ? f1(c.p) + " %" : "–"}</b>${mv ? ` (${sgn(mv)} points since entry)` : ""}.</p>${agPath(v.path)}`;
    if (tb) h += `<p class="ph-line">Counted on ${tb.n} past trades over ${tb.days} days: ${tb.n - tb.won} lost, ${tb.won} won.</p>`;
    if (c) h += `<p class="ph-line">How it is counted: ${esc(c.group)}, ${c.after_s ? Math.round(c.after_s / 60) + (c.after_s < 90 ? " minute" : " minutes") + " into the trade" : "at entry"}. Of <b>${c.n}</b> past trades like that, <b>${c.lost}</b> lost and <b>${c.won}</b> won. All ${c.base_n} past trades together won ${f1(c.base)} %. This is a count of book agreement only; it is not the book's own record or the reach card.</p>`;
    else h += `<p class="ph-line">No counted record yet, so no chance is shown. The lists below are live.</p>`;
    h += `<div class="ag-cols"><div><h4 class="up">Agree: ${side} (${ag.length})</h4><ul>${agList(ag) || "<li>none</li>"}</ul></div>` +
      `<div><h4 class="dn">Disagree: ${side === "call" ? "put" : "call"} (${dis.length})</h4><ul>${agList(dis) || "<li>none</li>"}</ul></div>` +
      `<div><h4>Silent (${sil.length})</h4><p class="ag-sil">${sil.map((b) => esc(nameOf(b))).join(", ") || "none"}</p></div></div>`;
    h += agSteps(v.path);
    h += `<p class="ph-foot">A book agrees when it holds the same side now, or bought that side in the last ${Math.round((v.recent_s || 600) / 60)} minutes. It disagrees when that is the other side. Otherwise it is silent. Accounts that only copy books and the control books are left out. Many shadow books are close copies of one another, so 30 books agreeing is not 30 separate opinions.</p>`;
    box.innerHTML = head + foldMore(box, "which books · past record · the last steps", h);
  }

  // ── 13 Dec: the open-interest money map (apex/engine/moneymap.py). A picture only: docs/131 ─────────────────────
  const cr = (x, d) => (x == null || !isFinite(x) ? "–" : Number(x).toLocaleString("en-IN", { maximumFractionDigits: d == null ? 0 : d, minimumFractionDigits: d == null ? 0 : d }));
  const lakh = (x) => (x == null || !isFinite(x) ? "–" : (x / 1e5).toFixed(1));
  const scr = (x) => (x == null || !isFinite(x) ? "–" : (x > 0 ? "+" : x < 0 ? "−" : "") + cr(Math.abs(x), Math.abs(x) < 10 ? 1 : 0));
  const cls = (x) => (x > 0 ? "mm-up" : x < 0 ? "mm-dn" : "");
  function mmSide(nm, s, k, minutes) {
    const w = s.pnl_cr, o = s.near_oi_chg30;
    return `<div class="mm-st ${k}"><span>${nm}s sold, near the money · estimate</span><b class="${cls(w)}">${scr(w)} cr</b>` +
      `<i>${w < 0 ? "a loss" : w > 0 ? "a gain" : "no quoted strikes yet"} on ₹${cr(s.collected_cr)} cr, if still held</i><i>open interest ${o == null ? "–" : sgn(o, 1) + " %"} in ${minutes} min · ₹${cr(s.itm_cr)} cr in the money</i></div>`;
  }
  function renderMoney(v) {
    const box = $("mmapbody"), hint = $("mmaphint");
    if (!box) return;
    if (!v?.ok || !v.call || !v.put || [v.cwall,v.pwall].some(w=>w!=null && !(Number.isFinite(w.k)&&w.k>0))) {
      dayWait("money_map",v?.why||"Waiting for both sides of the option chain.");
      return;
    }
    if(!dayFile("money_map",v,v.cwall && v.pwall ? `calls ${cr(v.cwall.k)} · puts ${cr(v.pwall.k)}` : "No paired walls"))return;
    const minutes = Number.isFinite(v.ref_min) && v.ref_min > 0 ? v.ref_min : 30;
    const sig = [v.day,v.t,v.expiry,v.F,minutes,v.cwall?.k,v.pwall?.k,v.chain_age].join('|'); if (sig === P.mmSig) return;
    const mp = v.gap, sl = v.step_cr_100 == null ? v.slope_cr_100 : v.step_cr_100;
    const inTable = (k) => (v.rows || []).some((x) => x.k === k), out = [v.cwall, v.pwall].filter((x) => x && !inTable(x.k)).map((x) => cr(x.k));
    const three = (lab, val, sub, c) => `<div class="gl-fig ${c}"><small>${lab}</small><b>${val}</b><span>${sub}</span></div>`;
    const top = `<div class="gl-figs">` + three("Most calls at", v.cwall ? cr(v.cwall.k) : "–", v.cwall ? cr(v.cwall.dist) + " points up" : "", "ce") +
      three("Most puts at", v.pwall ? cr(v.pwall.k) : "–", v.pwall ? cr(v.pwall.dist) + " points down" : "", "pe") +
      three("Settle level", cr(v.maxpain), Math.abs(mp) < 5 ? "Nifty is on it" : cr(Math.abs(mp)) + " points " + (mp > 0 ? "down" : "up"), "") + `</div><p class="gl-note">Where the big positions are. Follows Nifty, does not lead it.</p>`;
    let h = `<div class="mm-top">` +
      `<div class="mm-st"><span>Forward</span><b>${cr(v.F, 1)}</b><i>${v.f30 == null ? "" : sgn(v.f30, 0) + " points in " + minutes + " min"}</i></div>` +
      mmSide("Call", v.call, "ce", minutes) + mmSide("Put", v.put, "pe", minutes) +
      `<div class="mm-st"><span>Max pain</span><b>${cr(v.maxpain)}</b><i>the forward is ${Math.abs(mp) < 5 ? "on it" : cr(Math.abs(mp)) + " points " + (mp > 0 ? "above" : "below")}</i><i>100 points higher ${sl >= 0 ? "costs" : "saves"} sellers about ₹${cr(Math.abs(sl))} cr</i></div>` +
      `<div class="mm-st"><span>Biggest strikes</span><b>${v.cwall ? v.cwall.k : "–"} <small>/</small> ${v.pwall ? v.pwall.k : "–"}</b><i>calls above: ${v.cwall ? lakh(v.cwall.oi) + " lakh, " + cr(v.cwall.dist) + " pts away" : "–"}</i><i>puts below: ${v.pwall ? lakh(v.pwall.oi) + " lakh, " + cr(v.pwall.dist) + " pts away" : "–"}</i></div></div>`;
    const cell = (s, wall) => {
      const q = s.px != null, d = s.d_oi;
      return { oi: `<td${wall ? ' class="wall"' : ""}>${lakh(s.oi)}</td>`, d: `<td class="${cls(d)}">${d == null ? "–" : sgn(d / 1e5, 1)}</td>`,
        w: `<td>${q ? cr(s.worth_cr, 1) : '<span class="mm-off">no quote</span>'}</td>`, c: `<td>${s.cost == null ? "–" : cr(s.cost, 1)}</td>`,
        p: `<td>${q ? cr(s.px, 1) : "–"}</td>`, be: `<td>${s.be == null ? "–" : cr(s.be)}</td>`, pl: `<td class="${cls(s.pnl_cr)}">${s.pnl_cr == null ? "–" : scr(s.pnl_cr)}</td>` };
    };
    h += `<div class="mm-wrap"><table class="mm-tbl"><thead><tr><th class="g" colspan="7">CALLS</th><th class="mm-bc"></th><th></th><th class="mm-bc"></th><th class="g" colspan="7">PUTS</th></tr>` +
      `<tr><th>sellers ₹ cr</th><th>breakeven</th><th>paid</th><th>now</th><th>worth ₹ cr</th><th>today</th><th>OI lakh</th><th class="mm-bc"></th><th>strike</th><th class="mm-bc"></th><th>OI lakh</th><th>today</th><th>worth ₹ cr</th><th>now</th><th>paid</th><th>breakeven</th><th>sellers ₹ cr</th></tr></thead><tbody>`;
    for (const r of v.rows || []) {
      const c = cell(r.c, r.cwall), p = cell(r.p, r.pwall);
      h += `<tr class="${r.atm ? "atm" : ""}">${c.pl}${c.be}${c.c}${c.p}${c.w}${c.d}${c.oi}<td class="mm-bc"><i class="mm-bar" style="width:${Math.round(100 * (r.c.bar || 0))}%"></i></td>` +
        `<td class="k">${r.k}${r.cwall ? '<span class="mm-tag">CALLS</span>' : ""}${r.pwall ? '<span class="mm-tag">PUTS</span>' : ""}</td>` +
        `<td class="mm-bc"><i class="mm-bar pe" style="width:${Math.round(100 * (r.p.bar || 0))}%"></i></td>${p.oi}${p.d}${p.w}${p.p}${p.c}${p.be}${p.pl}</tr>`;
    }
    h += `</tbody></table></div>`;
    if (out.length) h += `<p class="ph-line">The strike${out.length > 1 ? "s" : ""} holding the most (${out.join(" and ")}) ${out.length > 1 ? "are" : "is"} outside this table, which shows the strikes near Nifty.</p>`;
    h = top + foldMore(box, "every strike · how to read this table · why it is not a signal", h + `<p class="ph-foot">How to read it. "Paid" is the average price this open interest was put on at, counted from ${esc(v.book_from)}; "sellers" is an estimate: what a seller who still holds it would have gained (+) or lost (−). "Today" is the change in open interest since the engine's first chain today. Tagged strikes hold the most call open interest above the forward and the most put open interest below it. ` +
      `<b>This is a record, not a signal.</b> On 37 taped sessions this money followed the index by 1 to 30 minutes and never led it; walls held no better than round numbers; the index did not drift to max pain; and no entry rule built from it removed losing trades without removing winning ones (report 131). No decision in the system reads it. ` +
      `Open interest is published about once a minute and nets openings against closings; the feed does not say who holds a position or whether it is hedged. ${v.n_quoted} of ${v.n_strikes} strikes have a live quote and the feed’s own open interest; the rest show open interest only, from the broker chain${v.chain_age != null ? " (" + Math.max(1, Math.round(v.chain_age / 60)) + " min old)" : ""}.</p>`);
    box.innerHTML = h;
    if (hint) hint.textContent = `${v.day} · ${v.t} · expiry ${v.expiry}` + (v.chain_age != null && v.chain_age > 300 ? ` · chain ${Math.round(v.chain_age / 60)} min old` : "");
    P.mmSig = sig;
  }

  // 13 Dec (report 131, section 15): the trade card. apex/engine/tradecard writes it every 5 s while a trade is held.
  // A record, not an instruction: every count is of the account's past trades entered in the same state, losers first.
  // 13 Dec, second design (owner: "so aesthetically beautiful that it becomes very easy to judge"). The trade card.
  // Drop-in for panels.js: replaces tcRec, tcRuler and renderCard. Uses the file's own $, esc and P; needs nothing else.
  // apex/engine/tradecard writes the data every 5 s while a trade is held. A record, not an instruction: every count is
  // of past trades, losers first. Colour is used only where the counted record supports it.
  const tcN = (x, d) => (x == null || !isFinite(x) ? "–" : Number(x).toLocaleString("en-IN", { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }));
  const tcS = (x, d) => (x == null || !isFinite(x) ? "–" : (x > 0 ? "+" : x < 0 ? "−" : "") + Math.abs(x).toFixed(d == null ? 1 : d));
  const tcCalm = () => !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  const tcIn10 = (a, n) => (n ? Math.min(10, Math.max(0, Math.round(10 * a / n))) : null);
  const TC_DESK = { stat: "Base record", futures: "Move before entry", writer: "Option sellers", dealer: "Settle level", flow: "New money" };
  const TC_LEAD = { stat: "week", futures: "move30", writer: "breakeven", dealer: "settle_level", flow: "in_money" };   // the one value a grey desk shows
  const TC_VERDICT = { more: "more losers", fewer: "fewer losers", split: "days disagree", thin: "too few trades", same: "no edge" };

  // what the dial shows: the in-trade count once there is one, the book's own record before that
  // 25 Dec: the live pair sends its chance in another form (net_odds: apex/engine/summit_odds.py), and the dial was
  // skipped for it. Same dial: the counted share now when there is one, else the book's own record of trades.
  function tcChance(hl) {
    const o = hl.net_odds, own = o && o.book_n > 0 && o.book_won >= 0;
    if (o) {
      const live = o.source === "held estimate" && o.p != null && isFinite(o.p), p = live ? o.p : own ? 100 * o.book_won / o.book_n : null;
      return { live, net: true, p: p == null ? null : Math.min(100, Math.max(0, p)), k: p == null ? null : Math.min(10, Math.max(0, Math.round(p / 10))),
        run: own ? { n: o.book_n, lost: o.book_n - o.book_won, won: o.book_won, counted: true, net: true } : null };
    }
    const ch = hl.chance, run = hl.run && hl.run.n ? hl.run : null, live = !!(ch && ch.k10 != null);
    const won = run ? run.small + run.ran : 0;
    return { live, run,
      k: live ? Math.min(10, Math.max(0, Math.round(ch.k10))) : run ? tcIn10(won, run.n) : null,
      p: live && ch.p != null && isFinite(ch.p) ? Math.min(100, Math.max(0, ch.p)) : run ? 100 * won / run.n : null };
  }

  const tcBook = (hl) => (P.tcBook ? nameOf(P.tcBook) : hl.book || "This book");
  function tcDial(hl, c) {
    const pt = (deg) => { const a = Math.PI * (1 - deg / 180); return `${(126 + 100 * Math.cos(a)).toFixed(1)} ${(126 - 100 * Math.sin(a)).toFixed(1)}`; };
    let segs = "";
    for (let i = 0; i < 10; i++) segs += `<path class="tc-seg${c.k != null && i < c.k ? " on" : ""}" style="transition-delay:${i * 30}ms" d="M${pt(i * 18 + 1.3)} A100 100 0 0 1 ${pt(i * 18 + 16.7)}"/>`;
    const tone = c.k == null ? "" : c.k <= 3 ? " t-lo" : c.k <= 6 ? " t-mid" : " t-hi";
    const words = c.net ? (c.live ? `of the pair's past trades standing here won` : c.run ? `won, of this book's own ${c.run.n} trades` : "no counted record yet")
      : c.live ? (hl.chance.words && hl.chance.words.split(/\s+/).length <= 6 ? hl.chance.words : "ended in profit from here")
      : c.run ? (c.run.counted ? "the book's own counted record" : "all four books' counted record") : "no counted record yet";
    let chips = "";
    if (c.live && hl.gain_pct != null) chips += `<span class="tc-chip">now <b>${tcS(hl.gain_pct, 1)} %</b></span>`;
    if (c.live && hl.held_min != null) chips += `<span class="tc-chip">held <b>${tcN(hl.held_min)} min</b></span>`;
    if (c.live && hl.band) chips += `<span class="tc-chip" title="On days the table had not seen: when it said ${esc(hl.band.lo)} to ${esc(hl.band.hi)} in 100, ${tcN(hl.band.happened)} in 100 ended in profit (${tcN(hl.band.n)} readings).">checked on unseen days <b>${tcN(hl.band.happened)} in 100</b></span>`;
    if (!c.net && !c.live && c.run) chips += `<span class="tc-chip">in-trade count starts at <b>1 min</b></span>`;
    return `<div class="tc-box tc-dial${tone}" title="${esc(hl.big || "")}">` +
      `<span class="tc-cap">Chance of ending in profit · ${c.live ? "now" : "at entry"}</span>` +
      `<svg class="tc-gauge" viewBox="0 0 252 142" role="img" aria-label="${c.k == null ? "No counted record" : "About " + c.k + " in 10 ended in profit"}">${segs}` +
      (c.p == null ? "" : `<line class="tc-pin" x1="4" y1="126" x2="13" y2="126" style="transform:rotate(${(c.p * 1.8).toFixed(1)}deg)"/>`) +
      `<text class="tc-end" x="26" y="140" text-anchor="middle">0</text><text class="tc-end" x="226" y="140" text-anchor="middle">10</text>` +
      `<text x="126" y="120" text-anchor="middle"><tspan class="tc-k">${c.k == null ? "–" : c.k}</tspan><tspan class="tc-u" dx="8">in 10</tspan></text></svg>` +
      `<div class="tc-book">${esc(tcBook(hl))}</div><div class="tc-line">${esc(words)}</div>` +
      (chips ? `<div class="tc-chips">${chips}</div>` : "") + `</div>`;
  }

  const tcCols = (run) => [run.lost, run.small, run.ran].map((n) => `minmax(84px, ${Math.max(n, 0.001)}fr)`).join(" ");
  function tcOutcome(hl, c) {
    const run = c.run;
    if (!run) return `<div class="tc-box tc-out"><span class="tc-cap">How its trades ended</span><p class="tc-none">No counted record for this book yet.</p></div>`;
    if (run.net) {
      const cols = [run.lost, run.won].map((n) => `minmax(84px, ${Math.max(n, 0.001)}fr)`).join(" "), one = (k, n, lab) => `<div class="${k}"><b>${n}</b><span>${lab}</span><em>${tcIn10(n, run.n)} in 10</em></div>`;
      return `<div class="tc-box tc-out" title="After charges, on this book's own trades."><div class="tc-row"><span class="tc-cap">How this book's past trades ended</span><span><b>${run.n}</b> closed trades</span></div>` +
        `<div class="tc-bar" style="grid-template-columns:${cols}"><i class="l"></i><i class="r"></i></div><div class="tc-cnt" style="grid-template-columns:${cols}">${one("l", run.lost, "lost")}${one("r", run.won, "won")}</div></div>`;
    }
    const cols = tcCols(run), who = run.counted ? "this book's" : "the account's";
    const one = (cls, n, lab, sub) => `<div class="${cls}"><b>${n}</b><span>${lab}</span><em>${sub}</em><em>${tcIn10(n, run.n)} in 10</em></div>`;
    return `<div class="tc-box tc-out" title="Closed trades on the recorded days (replay to 27 Nov, live after). Ran means the trade closed at +10 % or more on the price paid.">` +
      `<div class="tc-row"><span class="tc-cap">How ${who} past trades ended</span><span><b>${run.n}</b> closed trades</span></div>` +
      `<div class="tc-bar" style="grid-template-columns:${cols}"><i class="l"></i><i class="s"></i><i class="r"></i></div>` +
      `<div class="tc-cnt" style="grid-template-columns:${cols}">` + one("l", run.lost, "lost", "ended down") +
      one("s", run.small, "small win", "under +10 %") + one("r", run.ran, "ran", "+10 % or more") + `</div></div>`;
  }

  // today's top three books and where each stands against this trade. Takes v.leaders as a list, or as leaders.py gives it ({books, note}).
  function tcLeaders(v) {
    const raw = v.leaders, L = Array.isArray(raw) ? raw : raw && Array.isArray(raw.books) ? raw.books : null;
    if (!L) return "";
    const note = v.leaders_note || (raw && raw.note) || "";
    const n = { with: 0, against: 0, flat: 0 };
    let h = "";
    L.slice(0, 3).forEach((b, i) => {
      const st = b.stance === "with" || b.stance === "against" ? b.stance : "flat"; n[st]++;
      const side = b.side === "CE" ? "call" : b.side === "PE" ? "put" : "";
      const lost = b.lost != null ? b.lost : (b.trades || 0) - (b.won || 0);
      const d = b.day_pnl_pct, held = st !== "flat" || !!side;
      const det = held ? `${side}${b.since ? " since " + esc(String(b.since).slice(0, 5)) : ""}${b.open_pnl_pct != null ? " · open " + tcS(b.open_pnl_pct, 1) + " %" : ""}`
        : !b.trades ? "not traded today" : b.since ? "out since " + esc(String(b.since).slice(0, 5)) : "no trade open";
      h += `<div class="tc-bk"><span class="tc-rk">${b.rank || i + 1}</span>` +
        `<div class="tc-nm"><b>${esc(b.key || b.name ? nameOf(b.key || b.name) : b.label || "")}${b.is_source ? '<i class="tc-src">this trade</i>' : ""}</b>` +
        `<span>${b.trades ? `${b.trades} trade${b.trades === 1 ? "" : "s"} · ${lost} lost, ${b.won || 0} won` : "no closed trade yet"}</span></div>` +
        `<div class="tc-pl ${d > 0 ? "up" : d < 0 ? "down" : ""}">${tcS(d, 1)} %<small>today</small></div>` +
        `<div class="tc-st ${st}"><b>${st === "with" ? "WITH YOU" : st === "against" ? "AGAINST" : "FLAT"}</b><span>${det}</span></div></div>`;
    });
    const o = raw && raw.own, tot = raw && raw.counted;
    const ownTxt = o ? `<span class="tc-own">This trade's book: place <b>${o.rank}</b>${tot ? " of " + tot : ""} today, <b class="${o.day_pnl_pct > 0 ? "up" : o.day_pnl_pct < 0 ? "down" : ""}">${tcS(o.day_pnl_pct, 1)} %</b></span>` : "";
    return `<div title="${esc(note)}"><div class="tc-row"><span class="tc-cap">Today's three best other books</span>${ownTxt}` +
      `<span><b>${n.with}</b> with you · <b>${n.against}</b> against · <b>${n.flat}</b> flat</span></div>` +
      (h ? `<div class="tc-lead">${h}</div>` : `<div class="tc-wait">${esc(note || "No book has traded today yet.")}</div>`) + `</div>`;
  }

  // one light per desk. Lit only when a reading's counted record differs from the usual one on both sets of days.
  function tcDesks(v) {
    let all = 0, differ = 0, h = "";
    for (const d of v.desks || []) {
      const rs = d.readings || [], more = rs.filter((r) => r.verdict === "more"), fewer = rs.filter((r) => r.verdict === "fewer");
      all += rs.length; differ += more.length + fewer.length;
      const cls = fewer.length && !more.length ? "fewer" : more.length && !fewer.length ? "more" : "";
      const count = !rs.length ? "no reading yet"
        : cls ? `${(fewer.length || more.length)} of ${rs.length} · ${cls} losers`
        : more.length ? `${more.length} more, ${fewer.length} fewer · mixed`
        : `${rs.length} reading${rs.length === 1 ? "" : "s"} · ${rs.every((r) => r.verdict === "thin") ? "too few trades" : "no edge"}`;
      const lead = d.lead || fewer[0] || more[0] || rs.find((r) => r.id === TC_LEAD[d.desk] && r.value) || rs.find((r) => r.value);
      h += `<div class="tc-dk ${cls}" title="${esc(d.title || "")}"><i class="tc-lt"></i><h3>${esc(TC_DESK[d.desk] || d.title || d.desk)}</h3><span class="c">${count}</span>` +
        (lead ? `<div class="v" title="${esc(lead.says || "")}"><i>${esc(lead.title || "")}</i><b>${esc(lead.value || "–")}</b></div>` : "") + `</div>`;
    }
    return `<div title="${esc(v.summary || "")}"><div class="tc-row"><span class="tc-cap">Five desks · what each sees now</span>` +
      `<span>${differ ? `<b>${differ}</b> of ${all} readings` : "none"} with a past record that differs</span></div><div class="tc-desks">${h}</div></div>`;
  }

  // the level ruler: drawn after the card is in the page, to the width it really has
  function tcRulerBox(r) {
    if (!r || r.F == null || !isFinite(r.F)) return "";
    const up = r.side === "CE";
    let mv = "";
    for (const [n, d] of [["30 min", r.f30], ["15 min", r.f15], ["5 min", r.f5]]) {
      if (d == null || !isFinite(d)) continue;
      const flat = Math.abs(d) < 5, way = (d > 0) === up;
      mv += `<span class="tc-mv ${flat ? "" : way ? "way" : "agn"}">${n} <b>${tcS(d, 0)}</b> ${flat ? "flat" : way ? "your way" : "against you"}</span>`;
    }
    if (r.own_be != null && isFinite(r.own_be)) mv += `<span class="tc-mv" title="The index level at which this option, kept to expiry, gives back the price paid.">break-even at expiry <b>${tcN(r.own_be)}</b></span>`;
    return `<div class="tc-box tc-ruler"><div class="tc-row"><span class="tc-cap">Levels</span><span>your ${up ? "call gains as the index rises" : "put gains as the index falls"}</span></div>` +
      `<div class="tc-rl"></div>` + (mv ? `<div class="tc-moves">${mv}</div>` : "") + `</div>`;
  }
  function tcRulerDraw(el, r) {
    const W = Math.max(240, el.clientWidth || 0), up = r.side === "CE";
    const marks = [["w", "most puts", r.pwall], ["", "settle level", r.maxpain], ["w", "most calls", r.cwall], ["sb", "sellers lose past", r.sell_be]]
      .filter((m) => m[2] != null && isFinite(m[2]));
    let lo = Math.min(r.F - 120, ...marks.map((m) => m[2])), hi = Math.max(r.F + 120, ...marks.map((m) => m[2]));
    const pad = (hi - lo) * 0.05; lo -= pad; hi += pad;
    const X = (x) => Math.round(W * (x - lo) / (hi - lo)), fit = (x, w) => Math.round(Math.min(Math.max(x - w / 2, 0), W - w));
    const items = marks.map(([cls, lab, val]) => { const num = tcN(val), w = Math.round(lab.length * 6.4 + num.length * 8 + 16), x = X(val); return { cls, lab, num, w, x, l: fit(x, w) }; })
      .sort((a, b) => a.x - b.x);
    const ends = [];
    for (const it of items) { let k = 0; while (ends[k] != null && ends[k] + 8 > it.l) k++; ends[k] = it.l + it.w; it.lane = k; }
    const xf = X(r.F), iw = 138;
    let h = (r.pwall != null && r.cwall != null && r.cwall > r.pwall ? `<i class="tc-zone" style="left:${X(r.pwall)}px;width:${X(r.cwall) - X(r.pwall)}px"></i>` : "") + `<i class="tc-track"></i>`;
    for (const it of items) h += `<i class="tc-tick ${it.cls}" style="left:${it.x}px;height:${22 + it.lane * 22}px"></i>` +
      `<span class="tc-lab ${it.cls}" style="left:${it.l}px;width:${it.w}px;top:${52 + it.lane * 22}px">${it.lab} <b>${it.num}</b></span>`;
    h += `<i class="tc-stem" style="left:${xf}px"></i><span class="tc-ix" style="left:${fit(xf, iw)}px;width:${iw}px">Index <b>${tcN(r.F, 1)}</b></span><i class="tc-dot" style="left:${xf}px"></i>` +
      `<svg class="tc-arw" viewBox="0 0 40 16" style="left:${up ? xf + 11 : xf - 51}px" aria-hidden="true"><path d="${up ? "M2 8H37M30 2l8 6-8 6" : "M38 8H3M10 2L2 8l8 6"}"/></svg>`;
    el.style.height = (52 + ends.length * 22 + 2) + "px";
    el.setAttribute("role", "img");
    el.setAttribute("aria-label", `Index ${tcN(r.F, 1)}. ` + items.map((it) => `${it.lab} ${it.num}`).join(", "));
    el.innerHTML = h;
  }

  // the fold: every reading with its counted record, and the small print
  function tcFold(v, first) {
    const rec = (x) => (!x || !x[0] ? "none" : `<b>${x[1]}</b> lost · ${x[0] - x[1]} won<small>${tcS(x[2], 1)} % in all</small>`);
    let n = 0, rows = "";
    for (const d of v.desks || []) {
      rows += `<div class="tc-tr g"><div title="${esc(d.title || "")}">${esc(TC_DESK[d.desk] || d.title || d.desk)}</div></div>`;
      for (const r of d.readings || []) {
        n++;
        const none = r.bin_in === "none";
        rows += `<div class="tc-tr"><div class="t" title="${esc(r.how || "")}">${esc(r.title)}</div>` +
          `<div data-l="Now" title="${esc(r.says || "")}">${esc(r.value || "no reading yet")}</div>` +
          `<div data-l="State at entry">${none ? "no reading at entry" : esc(r.label_in)}${r.moved && r.bin !== "none" ? `<small>now: ${esc(r.label_now)}</small>` : ""}` +
          ((r.steps || []).length ? `<div class="tc-steps">${r.steps.map((s) => `<i class="${s.in ? "in" : ""}${s.now ? " now" : ""}" title="${esc(s.label)}"></i>`).join("")}</div>` : "") + `</div>` +
          `<div data-l="To 20 Nov">${none ? "–" : rec(r.disc)}</div><div data-l="After 20 Nov">${none ? "–" : rec(r.held)}</div>` +
          `<div data-l="Against usual"><span class="tc-v ${esc(r.verdict)}" title="${esc((r.verdict_words || "") + ". " + (r.note || ""))}">${TC_VERDICT[r.verdict] || esc(r.verdict_words || "")}</span></div></div>`;
      }
    }
    const b = v.base, hl = v.headline || {};
    const fine = [hl.big].concat(hl.lines || [], [v.summary, v.leaders_note || (v.leaders && v.leaders.note),
      b ? `The account's usual record, for comparison: to 20 Nov ${b.disc[1]} lost of ${b.disc[0]}; after, ${b.held[1]} lost of ${b.held[0]}.` : "",
      v.foot, `In each strip the filled step is the state at entry${v.entry && v.entry.late ? " (taken at " + v.entry.t + ", after the entry, because the engine started mid-trade)" : ""}; the outlined step is the state now.`,
      v.fresh]).filter(Boolean);
    return `<details class="tc-fold"${P.tcOpen ? " open" : ""}><summary><b>More</b> <span>· today's best books · five desks${n ? ` · all ${n} readings` : ""}</span></summary>` + (first || "") +
      (n ? `<div class="tc-tbl"><div class="tc-tr h"><div>Reading</div><div>Now</div><div>State at entry</div><div>To 20 Nov</div><div>After 20 Nov</div><div>Against usual</div></div>${rows}</div>` : "") +
      `<ul class="tc-fine">${fine.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></details>`;
  }

  const tcSide = (t) => (t.side === "CE" ? "CALL" : t.side === "PE" ? "PUT" : "");
  function renderCard(v) {
    const sec = $("tcard"), box = $("tcardbody"), hint = $("tcardhint"), sub = $("tcardsub");
    if (!sec || !box) return;
    if(!v)return missed('tcard');
    if(!matchesFill('tcard',v))return rest('tcard',reference?.held&&!reference.active?'paused':'old','Waiting for this trade’s card.');
    P.tcLast = v; (window.apexPanelData||{}).card = v;
    shown('tcard',v.made);
    if (!P.tcRz) {                                        // the ruler is drawn to the width it has: again when that changes, or a fold opens
      P.tcRz = true;
      const again = () => { const el = box.querySelector(".tc-rl"); if (el && P.tcShown?.ruler && el.clientWidth && el.clientWidth !== P.tcW) { P.tcW = el.clientWidth; tcRulerDraw(el, P.tcShown.ruler); } };
      if (typeof ResizeObserver === "function") new ResizeObserver(again).observe(box); else window.addEventListener("resize", again);
    }
    const sig = JSON.stringify(v);                       // drawn again only when the data changed
    if (sig === P.tcSig) return; P.tcSig = sig; P.tcShown = v;
    const t = v.trade || {}, hl = v.headline || {}; P.tcBook = t.book;
    const c = tcChance(hl), R = v.ruler || {};
    if (sub) sub.textContent = "past records of trades like this · not advice";
    if (hint) hint.textContent = `${t.strike || ""} ${tcSide(t)} · ${t.time_in || ""}`;
    glance("card", R.pwall != null && R.cwall != null ? `most puts ${tcN(R.pwall)} · most calls ${tcN(R.cwall)}` : c.k == null ? "" : `${c.k} in 10 won`);
    // the glance: where Nifty stands between the big strikes, the dial and how such trades ended. The other books and the
    // five desks are in the fold with every reading: none of them has told a winner from a loser at entry.
    const wait = `<div class="tc-wait">${esc(v.why || "The desks are waiting for their first reading.")}</div>`;
    box.innerHTML = (v.ready ? tcRulerBox(v.ruler) : wait) + `<div class="tc-top">${tcDial(hl, c)}${tcOutcome(hl, c)}</div>` +
      tcFold(v, tcLeaders(v) + (v.ready ? tcDesks(v) : ""));
    const rl = box.querySelector(".tc-rl"); if (rl && v.ruler) { P.tcW = rl.clientWidth; tcRulerDraw(rl, v.ruler); }
    const fold = box.querySelector(".tc-fold"); if (fold) fold.addEventListener("toggle", () => { P.tcOpen = fold.open; });
    // a changed value moves from where it stood: the dial's steps, its pin and the bar's three parts
    const now = { k: c.k, p: c.p, cols: c.run && !c.run.net ? tcCols(c.run) : "" }, was = P.tcWas; P.tcWas = now;
    if (was && !tcCalm() && (was.k !== now.k || was.p !== now.p || was.cols !== now.cols)) {
      const segs = box.querySelectorAll(".tc-seg"), pin = box.querySelector(".tc-pin"), grids = box.querySelectorAll(".tc-bar, .tc-cnt");
      segs.forEach((s, i) => s.classList.toggle("on", was.k != null && i < was.k));
      if (pin && was.p != null) pin.style.transform = `rotate(${(was.p * 1.8).toFixed(1)}deg)`;
      if (was.cols) grids.forEach((g) => { g.style.gridTemplateColumns = was.cols; });
      void box.offsetWidth;                               // the old state is laid out once, then the new one eases in
      segs.forEach((s, i) => s.classList.toggle("on", now.k != null && i < now.k));
      if (pin && now.p != null) pin.style.transform = `rotate(${(now.p * 1.8).toFixed(1)}deg)`;
      if (now.cols) grids.forEach((g) => { g.style.gridTemplateColumns = now.cols; });
    }
  }

  // 16 Dec: the side watch (apex/engine/sidewatch.py). Two badges: which side to stay away from, by the owner's chart
  // rule (the in-the-money put and call against the AVWAP anchored at yesterday's first candle). Display only.
  const SW_WORD = { away: "AGAINST", clear: "WITH", unsettled: "UNCLEAR" }, SW_MARK = { away: "✗", clear: "✓", unsettled: "–" };
  function swWhy(o) {
    if (!o || o.px == null) return `${o ? esc(o.strike) + " " + esc(optionText(o.side)) : "–"}: no reading`;
    const g = o.gap_pct;
    return (o.want != null && o.want !== o.strike ? `(${o.want} has no figures from yesterday) ` : "") + `${o.strike} ${esc(optionText(o.side))} ${tcN(o.px, 1)} is ${Math.abs(g).toFixed(1)} % ${g >= 0 ? "over" : "under"} its line ${tcN(o.line, 1)}` +
      (o.state === -1 ? " · no whole candle on one side yet" : ` · candles ${o.word}` + (o.since ? ` since ${esc(o.since)}` : ""));
  }
  const swSince = (opp, own) => [opp.since, own.since].filter(Boolean).sort().pop() || "";      // both candles stood by then
  function swBadge(name, k, opp, own) {
    const since = k === "unsettled" ? "the two charts disagree" : swSince(opp, own) ? `since ${esc(swSince(opp, own))}` : "";
    return `<div class="sw-b ${k}"><span>${name}</span><b>${SW_MARK[k] || ""} ${SW_WORD[k] || "–"}</b><i>${since}</i></div>`;
  }
  // 17 Dec: a reading that is not this minute's must not look like one. A file from another day says so in place of
  // the badges; a file the engine has stopped renewing (over 200 s old) keeps its badges, greyed, with its age.
  function swOld(v) {
    if (!SUF && v.day && v.day !== new Date().toLocaleDateString("en-CA")) return { day: true };
    const age = v.made ? Date.now() / 1000 - v.made : 0;
    return age > 200 ? { min: Math.round(age / 60) } : null;
  }
  function renderSide(v) {
    const box = $("swatchbody"), hint = $("swatchhint");
    const good = v && typeof v === "object" && v.ok && v.call && v.put;
    if (!good) {
      // 25 Dec: a poll that failed is not a reading that changed. The last pair stays with its own time for as long as its
      // readers accept it (200 s; insight-levels.js 90 s); after that, or when the engine says "not ready", nothing is counted.
      const keep = !v && DATA.side && Date.now() / 1000 - DATA.side.made <= 200;
      if (!keep) { window.apexSideWatch = v || null; DATA.side = v || null; }
      if (!box || keep) return;
      if (!panelRest("swatch", (v && v.why) || "The chart file has not arrived.", "The first 15-minute candle brings this.")) { P.swSig = ""; P.swShown = null; if (hint) hint.textContent = ""; glance("side", "waiting"); drawLights(); }
      return;
    }
    window.apexSideWatch = v; DATA.side = v;              // one poll for the panel, the lights and the score
    if (!box) return;
    const old = swOld(v);
    if (old && old.day) {
      if (P.swSig !== "day" + v.day) { P.swSig = "day" + v.day; P.swShown = null; P.on_swatch = null; window.PanelState?.set($("swatch"), "waiting", {}); box.innerHTML = `<p class="ph-none">Nothing yet today. The last reading is from ${esc(v.day)}.</p>`; if (hint) hint.textContent = ""; glance("side", "waiting for today"); drawLights(); }
      return;
    }
    panelLive("swatch", v.day, v.made);
    if (old) panelRest("swatch", `Last read ${old.min} minutes ago.`);
    P.swShown = v; glance("side", `calls ${SW_WORD[v.calls] || "–"} · puts ${SW_WORD[v.puts] || "–"}`.toLowerCase()); drawLights();
    const sig = v.day + v.t + v.calls + v.puts + v.call.px + v.put.px + (old ? "old" + old.min : ""); if (sig === P.swSig) return; P.swSig = sig;
    if (hint) hint.textContent = v.t || "";
    const more = (() => { try { return window.ApexSideView?.html(v) || null; } catch { return null; } })();      // 30 Dec: the charts, what is missing, the day's turns
    box.innerHTML = (more?.head || "") + `<div class="sw-top gl-two">` + swBadge("Chart for calls", v.calls, v.put, v.call) + swBadge("Chart for puts", v.puts, v.call, v.put) + `</div>` +
      (more?.body || "") +
      foldMore(box, "how it is read, and its record", `<p class="ph-line">${swWhy(v.put)}</p><p class="ph-line">${swWhy(v.call)}</p>` +
      (v.missed ? `<p class="ph-line">${v.missed} candle${v.missed > 1 ? "s" : ""} not watched (restart).</p>` : "") +
      `<p class="ph-foot">The line is the average price since 09:15 on ${esc(v.asof || "the day before")}. Each badge comes from the last 15-minute candle that stayed wholly on one side of it, so it can be hours old. Counted on 38 recorded days it did not pick winners: trades against it lost 25 of 85, trades with it 26 of 101.</p>`);
  }

  // 25 Dec: the row of lights on the page itself. Sign, word and colour, always the same places: the chart rule for calls and
  // for puts, Nifty's lean for the next two minutes, and the four steps of the owner's AVWAP rule (ApexInsights.view()).
  const STEP = { pass: ["✓", "yes", "up"], fail: ["✗", "no", "down"], wait: ["○", "waiting", "none"], blind: ["?", "not seen", "none"] };
  // The rule for a CALL watches the PUT and the other way round, so the waiting row names the other side (docs/196 point 17).
  const STEP4 = (side) => ["15m " + (side === "CE" ? "put " : side === "PE" ? "call " : "") + "below", "Futures", "5m bounce", "1m hold"];
  function lightRow() {
    const v = P.swShown, x = (() => { try { return window.ApexInsights?.view?.() || null; } catch { return null; } })();
    const late = !!v && Number.isFinite(v.made) && Date.now() / 1000 - v.made > 200;
    const cell = (lab, mark, word, tone, sub) => `<span class="lt ${tone}"><small>${esc(lab)}</small><b><i aria-hidden="true">${mark}</i> ${esc(word)}</b>${sub ? `<em>${esc(sub)}</em>` : ""}</span>`;
    const chart = (lab, k, a, b) => (v ? cell(lab, SW_MARK[k] || "–", SW_WORD[k] || "–", late ? "none" : k === "clear" ? "up" : k === "away" ? "down" : "none", late ? "OLD " + (v.t || "") : k === "unsettled" ? "" : swSince(a, b) && "since " + swSince(a, b)) : cell(lab, "○", "waiting", "none"));
    const L = (x?.rows || []).find((r) => r.id === "lab"), ok = !!L && L.value != null && (L.state === "live" || L.state === "old");
    const way = ok ? Math.sign(L.value) * (x.side === "PE" ? -1 : 1) : null, dim = !ok || L.state !== "live";
    const next = cell("Nifty, next 2 min", way == null ? "○" : way > 0 ? "▲" : way < 0 ? "▼" : "–", way == null ? "waiting" : way > 0 ? "up" : way < 0 ? "down" : "no lean",
      dim || !way ? "none" : way > 0 ? "up" : "down", ok && L.state === "old" ? `OLD ${Math.round((L.ageMs || 0) / 1000)} s` : "");
    const steps = (x?.avwap?.length ? x.avwap : STEP4(x?.side).map((label) => ({ label, state: "wait" }))).slice(0, 4), cold = x && x.state !== "live" && x.state !== "waiting";
    const four = steps.map((q) => { const g = STEP[q.state] || STEP.blind; return cell(q.label, g[0], g[1], cold ? "none" : g[2]); }).join("");
    return `<div class="lt-row">${v ? chart("Chart for calls", v.calls, v.put, v.call) + chart("Chart for puts", v.puts, v.call, v.put) : chart("Chart for calls") + chart("Chart for puts")}${next}</div>` +
      `<div class="lt-row lt-four"><span class="lt-cap">Average price rule${x?.side ? ` · ${x.strike || ""} ${x.side === "CE" ? "CALL" : "PUT"}` : ""}${cold ? " · old" : ""}</span>${four}</div>`;
  }
  function drawLights() {
    const el = typeof document === "undefined" ? null : $("lights"); if (!el) return;
    const h = lightRow(); if (h !== P.lights) { P.lights = h; el.innerHTML = h; }
  }
  if (typeof document !== "undefined" && document.addEventListener) document.addEventListener("apex:view", () => drawLights());

  // Live only. Retain the prior report when the latest is ahead of the engine clock.
  window.beginNiftyBreadth = () => {
    window.beginNiftyBreadth = null;
    get("nifty_breadth", 1000, v => {
      if (v && Array.isArray(v.stocks) && Number.isFinite(v.made) && v.made>0) {
        // Match the recorder buffer. Repeated reads of an ahead-of-clock
        // file must not evict the latest eligible observation.
        const older=(window.niftyBreadth||[]).filter(x=>x.made!==v.made);
        window.niftyBreadth=[v,...older].sort((a,b)=>b.made-a.made).slice(0,3);
      }
    });
  };
  function start() {
    drawLights();
    for (const id of ["agree", "tcard"]) if ($(id)) rest(id, "none", "No trade yet today.");
    if ($("swatch")) get("side_watch", 15000, renderSide);      // 16 Dec: rewritten once a minute, under 1 KB
    if ($("tcard")) get("trade_card", 1000, renderCard);        // 13 Dec: rewritten every 5 s while a trade is held, about 30 KB
    if ($("mmap")) get("money_map", 15000, renderMoney);        // 13 Dec: rewritten once a minute, about 25 KB
    if ($("agree")) get("agree", 1000, renderAgree);            // 10 Dec: about 4 KB, rewritten only when it changes
    if ($("phold")) get("premium_hold", 2000, renderHold);      // 7 Dec, owner: "faster" (was 10 s; the file is about 5 KB)
    if (!$("indc") || !$("shadow")) return;
    get("indicators", 10000, renderInd);
    get("shadow_books", 5000, renderShadow);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
