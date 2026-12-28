P="D:/ApexOptions/apex/static/panels.js"
s=open(P,encoding="utf8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def cut(a,z,b):
    global s
    i=s.index(a); j=s.index(z,i); s=s[:i]+b+s[j:]
r("""      const today = !SUF ? new Date().toLocaleDateString("en-CA") : null;
""","")
r("panelRest(id, why, why, v?.day || today)","panelRest(id, why, why, v?.day)")
r("""    $("shhint").textContent = `${v.t || ""}`;""","""    $("shhint").textContent = `${notToday(v)}${v.t || ""}`;""")
r("""  // a few words on a closed""","""  const notToday = (v) => (!SUF && v && v.day && v.day !== new Date().toLocaleDateString("en-CA") ? v.day + ", not today · " : "");
  // a few words on a closed""")
# --- premium held up
r("""`${n("chance of +10 % first", w ? f1(w.p) + " %" : "not known")}${n("since flagged",""","""`${n("since flagged",""")
r("""    const c = e.cur || {}, w = c.prob && c.prob.win10, n = (lab""","""    const c = e.cur || {}, n = (lab""")
r("""  // 23 Dec: the glance of one held-up option: what it is, three figures, one chance. The sentences are in the fold.
""","""  // 23 Dec: the glance of one held-up option: what it is and its figures. The sentences are in the fold. 25 Dec: the
  // chance moved there too (30.1 % against 32.5 % for any option: it says nothing).
""")
r("""    if (!v || !v.ok) { DATA.hold = null; return; }
    DATA.hold = v;
""","""    if (!v || !v.ok) {      // a missed poll leaves the last reading for 30 s, then the picture is OLD and nothing is counted
      if (!P.holdAt || performance.now() - P.holdAt > 30000) { DATA.hold = null; if (!panelRest("phold", (v && v.why) || "The premium file has not arrived.", "The first minutes of the session bring this.")) { P.holdSig = ""; glance("hold", "waiting"); } }
      return;
    }
    DATA.hold = v; P.holdAt = performance.now();
    panelLive("phold", v.day, v.made);
""")
r("""    else h += `<p class="ph-none">Nothing held up right now.</p>`;""","""    else h += `<p class="ph-none">Nothing held up right now.</p>`;
    glance("hold", act.length ? `${act[0].strike} ${act[0].side === "CE" ? "CALL" : "PUT"} ${sgn((act[0].cur || {}).extra)}` : "quiet");""")
# --- names
r("""  const nameOf = (b) => (typeof BOOK_NAME !== "undefined" && BOOK_NAME[b]) || b;      // voice.js: the names used on the rest of the page""",
"""  const nameOf = (b) => { const N = window.ApexBooks; return N ? N.name(b) : String(b ?? ""); };      // book-names.js: the one list of names""")
# --- the held-trade panels
cut("  function invalidate(id,message) {\n","  function matchesFill(","""  // 25 Dec: the trade card and "who agrees" keep their place all day. Three cases when the newest file does not fit:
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
    reference={fill,held,active,mode:s?.mode,day,t:s?.published_s,
      contract:p?.key,side:p?.rr,strike:p?.strike,src:p?.src||s?.champion,at:p?.t_in};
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
""")
r("""    if(!box || !matchesFill('agree',v))return invalidate('agree','Wider book activity unavailable for the current fill.');
    sec.hidden = !(v.trade && v.trade.open);              // 11 Dec (owner): shown only while a trade is on
""","""    if(!box)return;
    if(!v)return missed('agree');
    if(!matchesFill('agree',v))return rest('agree',reference?.held&&!reference.active?'paused':'old','Waiting for the other books on this trade.');
    agreeMiss=0;shown('agree',v.made);
""")
r("""    if (hint) hint.textContent = `${v.t ? "at " + v.t : ""}${tb ? ` · counted on ${tb.n} past trades (${tb.n - tb.won} lost, ${tb.won} won), ${tb.days} days` : " · no counted record yet"}`;
""","""    if (hint) hint.textContent = v.t ? `last change ${v.t}` : "";
""")
r("""    h += `<div class="ag-top"><div class="ag-num"><span>Past trades with this much agreement won</span><b>${c ? f1(c.p) + " %" : "–"}</b>` +
      `<i class="${mv > 0 ? "up" : mv < 0 ? "dn" : ""}">${mv == null ? "" : mv === 0 ? "unchanged since entry" : sgn(mv) + " points since entry (" + f1(f.p) + " %)"}</i></div>` +
      `<div class="ag-cnt"><span class="up"><b>${ag.length}</b> agree</span><span class="dn"><b>${dis.length}</b> disagree</span><span><b>${sil.length}</b> silent</span></div>${agPath(v.path)}</div>`;
    const head = h; h = "";
""","""    // 25 Dec: the glance is the count of books, as one split bar. The percentage moved 47 to 59 all day on 24 Dec while the
    // count went from 9 against 4 to 60 against 6, so it is in the fold with its record.
    const why = h;
    h = `<div class="ag-top">${split([[ag.length, "agree", "up"], [dis.length, "disagree", "down"]], `${ag.length} books agree, ${dis.length} disagree`)}</div>` +
      `<p class="gl-note">Many are copies of one another. ${sil.length} say nothing.</p>`;
    glance("agree", `${ag.length} agree · ${dis.length} disagree`);
    const head = h; h = "";
    h += why + `<p class="ph-line">Past trades with this much agreement won <b>${c ? f1(c.p) + " %" : "–"}</b>${mv ? ` (${sgn(mv)} points since entry)` : ""}.</p>${agPath(v.path)}`;
    if (tb) h += `<p class="ph-line">Counted on ${tb.n} past trades over ${tb.days} days: ${tb.n - tb.won} lost, ${tb.won} won.</p>`;
""")
r('"which books · how it is counted · the last steps"','"which books · past record · the last steps"')
r("""<b title="${esc(t.book)}">${esc(nameOf(t.book))}</b> gave this trade${t.acct_book ? "" : " (not one of the account's own books)"}: <b>${t.strike} ${esc(t.rr)}</b> bought at ${Number(t.entry).toFixed(2)} at ${esc(t.time_in)}. <span class="ag-why">${esc(t.why || "")}</span></p>`;""",
"""<b>${esc(nameOf(t.book))}</b> gave this trade${t.acct_book ? "" : " (not one of the account's own books)"} at ${esc(t.time_in)}. <span class="ag-why">${esc(t.why || "")}</span></p>`;""")
# --- money map
r("""    if (!v || !v.ok) { if (v && v.why && !P.mmSig) box.innerHTML = `<p class="ph-none">${esc(v.why)}</p>`; return; }
""","""    if (!v || !v.ok) { if (!panelRest("mmap", (v && v.why) || "The open-interest file has not arrived.", "The session's first open-interest reading brings this.")) { P.mmSig = ""; glance("money", "waiting"); } return; }
    panelLive("mmap", v.day, v.made);
    if (lateFile(v, 300)) panelRest("mmap", "The open-interest file has stopped renewing.");
""")
r("""    let h = `<div class="mm-top">` +
      `<div class="mm-st"><span>Forward""","""    const inTable = (k) => (v.rows || []).some((x) => x.k === k), out = [v.cwall, v.pwall].filter((x) => x && !inTable(x.k)).map((x) => cr(x.k));
    const three = (lab, val, sub, c) => `<div class="gl-fig ${c}"><small>${lab}</small><b>${val}</b><span>${sub}</span></div>`;
    const top = `<div class="gl-figs">` + three("Most calls at", v.cwall ? cr(v.cwall.k) : "–", v.cwall ? cr(v.cwall.dist) + " points up" : "", "ce") +
      three("Most puts at", v.pwall ? cr(v.pwall.k) : "–", v.pwall ? cr(v.pwall.dist) + " points down" : "", "pe") +
      three("Settle level", cr(v.maxpain), Math.abs(mp) < 5 ? "Nifty is on it" : cr(Math.abs(mp)) + " points " + (mp > 0 ? "down" : "up"), "") + `</div><p class="gl-note">Where the big positions are. Follows Nifty, does not lead it.</p>`;
    glance("money", v.cwall && v.pwall ? `calls ${cr(v.cwall.k)} · puts ${cr(v.pwall.k)}` : "");
    let h = `<div class="mm-top">` +
      `<div class="mm-st"><span>Forward""")
r("""    h += foldMore(box, "how to read this table · why it is not a signal", `<p class="ph-foot">How to read it.""","""    if (out.length) h += `<p class="ph-line">The strike${out.length > 1 ? "s" : ""} holding the most (${out.join(" and ")}) ${out.length > 1 ? "are" : "is"} outside this table, which shows the strikes near Nifty.</p>`;
    h = top + foldMore(box, "every strike · how to read this table · why it is not a signal", h + `<p class="ph-foot">How to read it.""")
# --- trade card
r("""  function tcChance(hl) {
    const ch = hl.chance, run = hl.run && hl.run.n ? hl.run : null, live = !!(ch && ch.k10 != null);
""","""  // 25 Dec: the live pair sends its chance in another form (net_odds: apex/engine/summit_odds.py), and the dial was
  // skipped for it. Same dial: the counted share now when there is one, else the book's own record of trades.
  function tcChance(hl) {
    const o = hl.net_odds, own = o && o.book_n > 0 && o.book_won >= 0;
    if (o) {
      const live = o.source === "held estimate" && o.p != null && isFinite(o.p), p = live ? o.p : own ? 100 * o.book_won / o.book_n : null;
      return { live, net: true, p: p == null ? null : Math.min(100, Math.max(0, p)), k: p == null ? null : Math.min(10, Math.max(0, Math.round(p / 10))),
        run: own ? { n: o.book_n, lost: o.book_n - o.book_won, won: o.book_won, counted: true, net: true } : null };
    }
    const ch = hl.chance, run = hl.run && hl.run.n ? hl.run : null, live = !!(ch && ch.k10 != null);
""")
r("""    const words = c.live ? (hl.chance""","""    const words = c.net ? (c.live ? `of the pair's past trades standing here won` : c.run ? `won, of this book's own ${c.run.n} trades` : "no counted record yet")
      : c.live ? (hl.chance""")
r("""    if (!c.live && c.run) chips""","""    if (!c.net && !c.live && c.run) chips""")
r("""<div class="tc-book">${esc(hl.book || "This book")}</div>""","""<div class="tc-book">${esc(tcBook(hl))}</div>""")
r("""  function tcDial(hl, c) {""","""  const tcBook = (hl) => (P.tcBook ? nameOf(P.tcBook) : hl.book || "This book");
  function tcDial(hl, c) {""")
r("""    const cols = tcCols(run), who = run.counted ? esc(hl.book) + "'s" : "the account's";
""","""    if (run.net) {
      const cols = [run.lost, run.won].map((n) => `minmax(84px, ${Math.max(n, 0.001)}fr)`).join(" "), one = (k, n, lab) => `<div class="${k}"><b>${n}</b><span>${lab}</span><em>${tcIn10(n, run.n)} in 10</em></div>`;
      return `<div class="tc-box tc-out" title="After charges, on this book's own trades."><div class="tc-row"><span class="tc-cap">How this book's past trades ended</span><span><b>${run.n}</b> closed trades</span></div>` +
        `<div class="tc-bar" style="grid-template-columns:${cols}"><i class="l"></i><i class="r"></i></div><div class="tc-cnt" style="grid-template-columns:${cols}">${one("l", run.lost, "lost")}${one("r", run.won, "won")}</div></div>`;
    }
    const cols = tcCols(run), who = run.counted ? "this book's" : "the account's";
""")
r("""<b title="${esc(b.name || "")}">${esc(b.label || b.name || "")}${b.is_source""","""<b>${esc(b.key || b.name ? nameOf(b.key || b.name) : b.label || "")}${b.is_source""")
r("""Your trade's book, <b>${esc(o.label || o.name || "")}</b>: place""","""This trade's book: place""")
r("""<span class="tc-cap">Five desks · a light is on only when the record differs</span>""","""<span class="tc-cap">Five desks · what each sees now</span>""")
r("""`<span><b>${differ}</b> of ${all} readings differ from the usual record</span>""","""`<span>${differ ? `<b>${differ}</b> of ${all} readings` : "none"} with a past record that differs</span>""")
cut("  function renderCard(v) {\n","    // a changed value moves from","""  const tcSide = (t) => (t.side === "CE" ? "CALL" : t.side === "PE" ? "PUT" : "");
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
""")
r("""cols: c.run ? tcCols(c.run) : "" }""","""cols: c.run && !c.run.net ? tcCols(c.run) : "" }""")
r("""  function tcFold(v) {""","""  function tcFold(v, first) {""")
r("""<summary>${n ? `Details: all ${n} readings and the small print` : "Details: the small print"}</summary>` +
""","""<summary><b>More</b> <span>today's best books · five desks${n ? ` · all ${n} readings` : ""}</span></summary>` + (first || "") +
""")
# --- side watch
r("""  const SW_WORD = { away: "CHART AGAINST", clear: "CHART IN FAVOUR", unsettled: "NO CLEAR READING" };""","""  const SW_WORD = { away: "AGAINST", clear: "WITH", unsettled: "UNCLEAR" }, SW_MARK = { away: "✗", clear: "✓", unsettled: "–" };""")
cut("  function swBadge(name, k, opp, own) {","  // 17 Dec: a reading that is not","""  const swSince = (opp, own) => [opp.since, own.since].filter(Boolean).sort().pop() || "";      // both candles stood by then
  function swBadge(name, k, opp, own) {
    const since = k === "unsettled" ? "the two charts disagree" : swSince(opp, own) ? `since ${esc(swSince(opp, own))}` : "";
    return `<div class="sw-b ${k}"><span>${name}</span><b>${SW_MARK[k] || ""} ${SW_WORD[k] || "–"}</b><i>${since}</i></div>`;
  }
""")
cut("    window.apexSideWatch = v || null;","    const old = swOld(v);","""    const box = $("swatchbody"), hint = $("swatchhint");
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
""")
r("""      if (P.swSig !== "day" + v.day) { P.swSig = "day" + v.day; box.innerHTML = `<p class="ph-none">No reading yet today. The last one is from ${esc(v.day)}.</p>`; if (hint) hint.textContent = "waiting for today's session"; }
      return;
    }
    if (!v.ok) { box.innerHTML = `<p class="ph-none">No reading: ${esc(v.why || "not ready")}.</p>`; if (hint) hint.textContent = v.day ? `${v.day}` : ""; P.swSig = ""; return; }
    if (!v.call || !v.put) return;
""","""      if (P.swSig !== "day" + v.day) { P.swSig = "day" + v.day; P.swShown = null; P.on_swatch = null; window.PanelState?.set($("swatch"), "waiting", {}); box.innerHTML = `<p class="ph-none">Nothing yet today. The last reading is from ${esc(v.day)}.</p>`; if (hint) hint.textContent = ""; glance("side", "waiting for today"); drawLights(); }
      return;
    }
    panelLive("swatch", v.day, v.made);
    if (old) panelRest("swatch", `Last read ${old.min} minutes ago.`);
    P.swShown = v; glance("side", `calls ${SW_WORD[v.calls] || "–"} · puts ${SW_WORD[v.puts] || "–"}`.toLowerCase()); drawLights();
""")
i=s.index("    if (hint) hint.innerHTML = `${esc(v.day)} · ${esc(v.t)} · line anchored"); j=s.index("  // Live only. Retain the prior report",i)
s=s[:i]+"""    if (hint) hint.textContent = v.t || "";
    box.innerHTML = `<div class="sw-top gl-two">` + swBadge("Chart for calls", v.calls, v.put, v.call) + swBadge("Chart for puts", v.puts, v.call, v.put) + `</div>` +
      `<p class="gl-note">For a new trade, not the one held.</p>` +
      foldMore(box, "the two charts behind it", `<p class="ph-line">${swWhy(v.put)}</p><p class="ph-line">${swWhy(v.call)}</p>` +
      (v.missed ? `<p class="ph-line">${v.missed} candle${v.missed > 1 ? "s" : ""} not watched (restart).</p>` : "") +
      `<p class="ph-foot">The line is the average price since 09:15 on ${esc(v.asof || "the day before")}. Each badge comes from the last 15-minute candle that stayed wholly on one side of it, so it can be hours old.</p>`);
  }

  // 25 Dec: the row of lights on the page itself. Sign, word and colour, always the same places: the chart rule for calls and
  // for puts, Nifty's lean for the next two minutes, and the four steps of the owner's AVWAP rule (ApexInsights.view()).
  const STEP = { pass: ["✓", "yes", "up"], fail: ["✗", "no", "down"], wait: ["○", "waiting", "none"], blind: ["?", "not seen", "none"] };
  const STEP4 = ["15m call below", "Futures", "5m bounce", "1m hold"];
  function lightRow() {
    const v = P.swShown, x = (() => { try { return window.ApexInsights?.view?.() || null; } catch { return null; } })();
    const late = !!v && Number.isFinite(v.made) && Date.now() / 1000 - v.made > 200;
    const cell = (lab, mark, word, tone, sub) => `<span class="lt ${tone}"><small>${esc(lab)}</small><b><i aria-hidden="true">${mark}</i> ${esc(word)}</b>${sub ? `<em>${esc(sub)}</em>` : ""}</span>`;
    const chart = (lab, k, a, b) => (v ? cell(lab, SW_MARK[k] || "–", SW_WORD[k] || "–", late ? "none" : k === "clear" ? "up" : k === "away" ? "down" : "none", late ? "OLD " + (v.t || "") : k === "unsettled" ? "" : swSince(a, b) && "since " + swSince(a, b)) : cell(lab, "○", "waiting", "none"));
    const L = (x?.rows || []).find((r) => r.id === "lab"), ok = !!L && L.value != null && (L.state === "live" || L.state === "old");
    const way = ok ? Math.sign(L.value) * (x.side === "PE" ? -1 : 1) : null, dim = !ok || L.state !== "live";
    const next = cell("Nifty, next 2 min", way == null ? "○" : way > 0 ? "▲" : way < 0 ? "▼" : "–", way == null ? "waiting" : way > 0 ? "up" : way < 0 ? "down" : "no lean",
      dim || !way ? "none" : way > 0 ? "up" : "down", ok && L.state === "old" ? `OLD ${Math.round((L.ageMs || 0) / 1000)} s` : "");
    const steps = (x?.avwap?.length ? x.avwap : STEP4.map((label) => ({ label, state: "wait" }))).slice(0, 4), cold = x && x.state !== "live" && x.state !== "waiting";
    const four = steps.map((q) => { const g = STEP[q.state] || STEP.blind; return cell(q.label, g[0], g[1], cold ? "none" : g[2]); }).join("");
    return `<div class="lt-row">${v ? chart("Chart for calls", v.calls, v.put, v.call) + chart("Chart for puts", v.puts, v.call, v.put) : chart("Chart for calls") + chart("Chart for puts")}${next}</div>` +
      `<div class="lt-row lt-four"><span class="lt-cap">Average price rule${x?.side ? ` · ${x.strike || ""} ${x.side === "CE" ? "CALL" : "PUT"}` : ""}${cold ? " · old" : ""}</span>${four}</div>`;
  }
  function drawLights() {
    const el = typeof document === "undefined" ? null : $("lights"); if (!el) return;
    const h = lightRow(); if (h !== P.lights) { P.lights = h; el.innerHTML = h; }
  }
  if (typeof document !== "undefined" && document.addEventListener) document.addEventListener("apex:view", () => drawLights());

"""+s[j:]
r("""  function start() {
""","""  function start() {
    drawLights();
    for (const id of ["agree", "tcard"]) if ($(id)) rest(id, "none", "No trade yet today.");
""")
open(P,"w",encoding="utf8",newline="").write(s)
