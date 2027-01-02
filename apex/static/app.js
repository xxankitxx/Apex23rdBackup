// ApexOptions dashboard.
// Ticks arrive straight from the shared table (/ws/ticks) and are written to the
// page the moment they land; the engine's regular view arrives ~2 times a second
// (/ws/state). The Triangle is drawn every animation frame from both.
"use strict";

const $ = (id) => document.getElementById(id);
const nil = (x) => x === null || x === undefined || Number.isNaN(x);
const NFC = new Map();      // one Intl.NumberFormat per decimal count: building one on every call cost about 40x more
const NF = (d) => { let f = NFC.get(d); if (!f) { f = new Intl.NumberFormat("en-IN", { minimumFractionDigits: d, maximumFractionDigits: d }); NFC.set(d, f); } return f; };
const fmt = (x, d = 2) => nil(x) ? "—" : NF(d).format(Number(x));
const sgn = (x, d = 2) => nil(x) ? "—" : (x > 0 ? "+" : x < 0 ? "−" : "") + fmt(Math.abs(x), d);
const inr = (x) => nil(x) ? "—" : (x < 0 && Math.round(-x) ? "−" : "") + "₹" + Math.round(Math.abs(x)).toLocaleString("en-IN");
const tone = (x) => x > 0 ? "up" : x < 0 ? "down" : "";
// docs/184 (183 C-02): an ACCOUNT's own money beside the rule price. From 23 Dec a Conductor account books its own fill
// (order-book prices, less charges): net_rs is what moved its cash, while entry / exit / pnl_pts / pnl_rs stay the SOURCE
// book's prices, which the trading rules read. acctOf() is null for every other row (a source book, an earlier session)
// and those rows are drawn exactly as before. Unknown stays "—". Display only: nothing here reaches the engine.
const inr2 = (x) => !Number.isFinite(x) ? "—" : (x < 0 ? "−" : "") + "₹" + Math.abs(x).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const sinr2 = (x) => !Number.isFinite(x) ? "—" : (x > 0 ? "+" : "") + inr2(x);
const LEG_WORD = { sweep: "order book", touch: "best price", ltp: "no quote (signal price)" };
function accountDebit(p,qty) {
  return Number.isSafeInteger(qty) && qty>0 && Number.isFinite(p.fill_entry) && p.fill_entry>0 &&
    Number.isFinite(p.buy_fee) && p.buy_fee>=0 ? p.fill_entry*qty+p.buy_fee : null;
}
function acctOf(t, open) {
  if (!t || t.true_fill !== true) return null;
  const buy = LEG_WORD[t.fill_in] || "unknown", sell = open ? null : (LEG_WORD[t.fill_out] || "unknown");
  const why = [t.fill_in_why, open ? null : t.fill_out_why].filter(Boolean).join("; ");
  return { net: Number.isFinite(t.net_rs) ? t.net_rs : null, adj: !!t.adjustment,
    est: t.fill_in !== "sweep" || (!open && t.fill_out !== "sweep"),
    unpriced: t.fill_in === "ltp" || (!open && t.fill_out === "ltp"),
    legs: `buy ${buy}${open ? "" : ` · sell ${sell}`}`,
    why: why + (Number.isFinite(t.fill_in_age) ? `${why ? "; " : ""}buy packet age ${fmt(t.fill_in_age, 1)} s, quote age unverified` : "") };
}
// doc 195: what the profit lock keeps, in whole per cent of the price paid, rounded down (null = floor not known)
const lockGain = (p) => { const paid = p.true_fill === true && p.fill_entry > 0 ? p.fill_entry : p.entry; return p.lock_floor > 0 && paid > 0 ? Math.floor(100 * (p.lock_floor / paid - 1)) : null; };
const acctTag = (a) => `after charges · ${a.legs}${a.est ? ` · <span class="chip warn" title="${String(a.why || "A leg was not priced through the whole visible order book").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;")}">estimated</span>` : ""}${a.adj ? ` · <span class="chip">recovery adjustment</span>` : ""}`;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const C = { up: css("--up"), down: css("--down"), beacon: css("--beacon"), ink: css("--ink"), mist: css("--mist"),
            shelf: css("--shelf"), line: css("--line"), deep: css("--deep"), refill: css("--refill") };
const NUMF = '"Chakra Petch", "Segoe UI", sans-serif';

let INST = {}, REGV = -1, loading = false;
const instrumentIds = new Map();
const tickQ = [];
let S = null;
const last = {};            // id -> last ltp
const legs = {};            // id -> {el, px}
const ATM = { ce: -1, pe: -1 };
// /ws/ticks reports age of the packet, not time of the last execution. Preserve
// that age through the instrument-list queue and across state heartbeats.
const QUOTE_MS = 4500;
let quotes = Object.create(null), tickDown = false;
const validPrice = (x) => Number.isFinite(x) && x > 0;
const recentQuote = (q, now) => !tickDown && q && now >= q.at && now - q.at <= QUOTE_MS;
const twoSided = (q) => validPrice(q?.bid) && validPrice(q.ask) && q.ask >= q.bid;
const heldBlocked = (s, p) => p.mark_stale || p.stale || p.adjustment || p.unresolved ||
  s.blackout?.on && !s.blackout.exits_ok || s.mode === "live" && (s.feed !== "LIVE" || s.phase === "CLOSED");
function heldQuote(p, now) {
  const q = quotes[p.id], owner = q?.owner;
  if (!owner || !recentQuote(q, now) || INST[p.id]?.key !== p.key) return null;
  return owner === p || owner.key === p.key && (owner.t_in ?? owner.time_in) === (p.t_in ?? p.time_in) &&
    owner.trigger_t === p.trigger_t && owner.src === p.src && owner.source_instance === p.source_instance &&
    owner.exit_plan === p.exit_plan ? q : null;
}
// Publication time is not the time of the held quote. A newer state can
// contain an older sample. Only trust an age tied to this exact contract.
function heldSampleAt(s, p, seen, held) {
  if (s?.mode !== "live" || !Array.isArray(s.heroes) || !Number.isInteger(p.id) ||
      s.w0 !== p.expiry || p.key !== `NIFTY|OPT|${s.w0}|${p.strike}|${p.rr}`) return seen;
  let match = null;
  for (const h of s.heroes) {
    if (h?.id !== p.id && !(h?.strike === p.strike && h?.rr === p.rr)) continue;
    if (match || h.id !== p.id || h.strike !== p.strike || h.rr !== p.rr ||
        h.key != null && h.key !== p.key || h.expiry != null && h.expiry !== p.expiry) return seen;
    match = h;
  }
  // The option may move outside the eight published rows. A repeated,
  // unchanged mark without an observation time cannot supersede a fresh
  // exact-fill tick that already beat it. Never extend the tick's own age.
  if (!match && held?.beatMark && held.owner.last === p.last) return held.beatMark;
  return Number.isFinite(match?.age_s) && match.age_s >= 0 ? seen - match.age_s * 1000 : seen;
}
let heroSig = "";
const ages = [];
let sound = false, actx = null, master = null, lastEvKey = "", tapePrimed = false, flashAt = -1e9, flashDir = 1;
const SOUND_KEY = "apex.sound";
const futBuf = [];          // [t_s, fut] from state, virtual clock
// 25 Dec: the five-minute line was blank after every reload. This tab keeps its own last five minutes (same day only);
// what is still missing comes from the forecaster's record of the last 30 minutes. Real recorded prices, or a gap.
const FUT_KEY = "apex.futline";
function keepFut(s, now) {
  if (now - (keepFut.at ?? -9) < 5 && now >= keepFut.at) return;
  keepFut.at = now;
  try { sessionStorage.setItem(FUT_KEY, JSON.stringify([s.mode, (s.now || "").slice(0, 10), futBuf])); } catch (e) { /* no storage: the line fills as before */ }
}
function refillFut(s, now) {
  const day = (s.now || "").slice(0, 10), first = futBuf.length ? futBuf[0][0] : now, ok = (x) => Array.isArray(x) && x.length === 2 && x[1] > 0 && x[0] < first - 1 && now - x[0] <= 300;
  let old = [];
  if (!refillFut.kept) {
    refillFut.kept = true;
    try { const k = JSON.parse(sessionStorage.getItem(FUT_KEY) || "null"); if (k && k[0] === s.mode && k[1] === day && Array.isArray(k[2])) old = k[2].filter(ok); } catch (e) { }
  }
  const p = typeof LAB !== "undefined" && !LAB.stale ? LAB.p : null;
  if (!old.length && first > now - 280 && p && p.day === day && p !== refillFut.lab && Array.isArray(p.hist)) {
    refillFut.lab = p; const t0 = hms(p.now);
    if (Math.abs(now - t0) <= 60) old = p.hist.map((x) => Array.isArray(x) ? [t0 + x[0], x[1]] : null).filter(ok);
  }
  if (old.length) futBuf.unshift(...old);
}
const pnlBuf = [];          // [t_s, pts] for the open position
function pushPnl(t, v) {    // past 3000 points, thin the older half to every other point (its highest point kept)
  if (pnlBuf.length && t < pnlBuf[pnlBuf.length - 1][0]) pnlBuf.length = 0;
  pnlBuf.push([t, v]);
  if (pnlBuf.length <= 3000) return;
  const half = pnlBuf.length >> 1; let hi = 0;
  for (let i = 1; i < half; i++) if (pnlBuf[i][1] > pnlBuf[hi][1]) hi = i;
  const old = pnlBuf.slice(0, half).filter((_, i) => i % 2 === 0 || i === hi);
  pnlBuf.splice(0, half, ...old);
}
let posKey = "";
const RM = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : { matches: false };

// ── data in ─────────────────────────────────────────────────────────────────
async function loadInstruments() {
  // A hung registry request must not hold up both sockets on startup or
  // keep a recovered socket queued behind a previous connection's loader.
  const ws = tickLink.socket, request = new AbortController();
  tickLink.request = request;
  const deadline = setTimeout(() => request.abort(), 3000);
  try {
    const prevV = REGV;
    const d = await (await fetch("/api/instruments", { cache: "no-store", signal: request.signal })).json();
    if (ws !== tickLink.socket || request.signal.aborted || tickLink.request !== request) return;
    if (prevV !== -1 && prevV !== d.version) {
      for (const k in last) delete last[k];
      ATM.ce = -1; ATM.pe = -1; quotes = Object.create(null);
      for (const key of ["topFut","topCE","topPE","topFutInfo","topCEInfo","topPEInfo"]) put($(key), "—");
    }
    INST = {}; for (const it of d.items) INST[it.id] = it;
    instrumentIds.clear();
    for (const id in INST) {
      const key = INST[id].key;
      if (!instrumentIds.has(key)) instrumentIds.set(key, +id);
    }
    REGV = d.version;
    watchHeldDepth();
    if (tickDown && tickQ.some(b => b.v === REGV && b.rows.length && b.at > 0 && Date.now() - b.at <= QUOTE_MS)) tickDown = false;
    if (S) setAtmIds(S);
    if (tickQ.length) {
      const pending = tickQ.splice(0, tickQ.length);
      for (const batch of pending) {
        if (batch.v === REGV) {
          applyTicks(batch.rows, batch.at, batch.sample);
        } else if (batch.v > REGV) {
          tickQ.push(batch);
        }
      }
    }
    if (S) renderAtm(S);
  } catch (e) { /* retried when the next batch needs this version */ }
  finally {
    clearTimeout(deadline);
    if (tickLink.request === request) tickLink.request = null;
  }
}

// Reconnect with jittered backoff: 1 s × 1.3^n (±25 %), capped at 10 s; n resets on open.
const tries = { ticks: 0, state: 0 };
function retry(name, fn) {
  const base = Math.min(10000, 1000 * Math.pow(1.3, tries[name]++));
  setTimeout(fn, Math.min(10000, base * (0.75 + 0.5 * Math.random())));
}

function tickSampleAt(d, received) {
  // Older gateways have no packet clock. Newer ones stamp the sampling
  // instant, so a delayed batch cannot renew a stale quote on arrival.
  if (!Number.isFinite(d.gateway_time_s)) return received;
  const offset = localGateway() ? (live.skew || 0) : live.quick;
  if (!Number.isFinite(offset)) return received;
  // A wait can only make a tick look older. One that looks newer than now means the clock correction is wrong,
  // never that the price is: it counts as arriving now. (30 Dec: these were thrown away, and prices vanished.)
  return Math.min(received, 1000 * (d.gateway_time_s + offset));
}

// Independent from /ws/state. A healthy state socket says nothing about this tab's
// tick transport. Only a timely packet (or the opt-in quiet pulse) proves it is alive.
const tickLink = { socket: null, heard: 0, next: 0, delay: 6000, request: null };
function recoverTicks() {
  const old = tickLink.socket;
  if (!old || old.readyState === 3 || S?.mode !== "live" || !/^(CTS|CAS)/.test(S.phase) || S.feed !== "LIVE") return;
  const now = performance.now(), limit = old.readyState === 0 ? 12000 : QUOTE_MS;
  if (now < tickLink.next || now - tickLink.heard < limit) return;
  tickLink.next = now + tickLink.delay;
  tickLink.delay = Math.min(24000, tickLink.delay * 2);
  tickLink.socket = null;    // invalidate callbacks before close, even on a synchronous close
  tickDown = true;
  old.close();
  connectTicks();
}

// Ask for the already-copied levels of one row on this socket. No other
// instrument receives a ladder. A reconnect or registry reload must rebind.
function watchHeldDepth() {
  const ws=tickLink.socket,p=S?.pos;
  if (!ws || ws.readyState!==1 || REGV<0 || typeof ws.send!=='function') return;
  const id=S?.mode==='live' && S.phase==='CTS' && Number.isSafeInteger(p?.id) &&
    p.id>=0 && p.key && INST[p.id]?.key===p.key ? p.id : -1;
  const hint='held:'+REGV+':'+id;
  if (hint===ws.heldHint || id===-1 && !ws.heldHint) return;
  try { ws.send(hint); ws.heldHint=hint; } catch { /* old connection closing */ }
}

function applyTicks(rows, at, sample, book) {
  // A held row can be at the back of a wide packet. Pass its first
  // occurrence through immediately. Every other row, including later
  // observations for the same instrument, still runs once in order.
  const id = S?.pos?.id;
  let first = -1;
  if (Number.isInteger(id) && rows.length > 1) {
    for (let i=0; i<rows.length; i++) {
      if (rows[i][0] === id) { first=i; onTick(rows[i], at, sample, book); break; }
    }
  }
  for (let i=0; i<rows.length; i++) if (i !== first) onTick(rows[i], at, sample, rows.length===1?book:null);
}

function connectTicks() {
  const ws = new WebSocket(`ws://${location.host}/ws/ticks?clock=1&fast=1&cadence=1&hb=1&held=1`);
  tickLink.socket = ws;
  tickLink.heard = performance.now();
  tickLink.request?.abort();
  loading = false;
  ws.onopen = () => {
    if (ws !== tickLink.socket) return;
    tickLink.heard = performance.now();
    tries.ticks = 0; REGV = -2; tickQ.length = 0;  // a restart can assign the same version to a different list
  };
  ws.onmessage = (m) => {
    if (ws !== tickLink.socket) return;
    const d = JSON.parse(m.data);
    const pulse = d.hb === 1 && Number.isFinite(d.gateway_time_s);
    // An empty initial batch can carry a registry version. Load that
    // mapping before the first price, without counting it as a live quote.
    if (!pulse && (!Array.isArray(d.r) || (!d.r.length && (!Number.isInteger(d.v) || d.v===REGV || loading)))) return;
    const received = Date.now(), at = tickSampleAt(d, received);
    const timely = (pulse || d.r.length>0) && at > 0 && received - at <= QUOTE_MS;
    if (timely) {
      tickLink.heard = Math.max(tickLink.heard, performance.now() - (received - at));
      tickLink.delay = 6000;
    }
    if (pulse || !at) return;    // a pulse is not a quote or registry update
    if (d.v !== REGV || loading) {
      if (REGV >= 0 && d.v !== REGV) tickDown = true;
      tickQ.push({ v: d.v, rows: d.r, at, sample: 1000 * d.gateway_time_s });
      if (tickQ.length > 512) tickQ.shift();
      if (!loading) {
        loading = true;
        loadInstruments().finally(() => {
          if (ws !== tickLink.socket) return;
          loading = false;
          if (tickQ.some((b) => b.v !== REGV)) {
            loading = true;
            loadInstruments().finally(() => { if (ws === tickLink.socket) loading = false; });
          }
        });
      }
      return;
    }
    if (timely) tickDown = false;
    applyTicks(d.r, at, 1000 * d.gateway_time_s, d.held);
  };
  ws.onclose = () => {
    if (ws !== tickLink.socket) return;
    tickLink.socket = null;
    tickDown = true;
    retry("ticks", () => { if (!tickLink.socket) connectTicks(); });
  };
}

function onTick([id, ltp, bid, ask, bq, aq, ttq, oi, age], received = Date.now(), sample = NaN, book = null) {
  if (!validPrice(ltp) || !Number.isFinite(age) || age < 0) return;
  const q = quotes[id] ??= {};
  // Depth-only packets preserve the original quote receipt. Reconstructing
  // that time from two rounded clocks can otherwise reject the newer ladder.
  const stamped=book?.id===id && id===S?.pos?.id && validPrice(book.quote_s) &&
    Number.isFinite(sample) && book.quote_s*1000<=sample;
  const made = stamped ? book.quote_s*1000 : Number.isFinite(sample) ? sample - age : NaN;
  let at = received - (stamped ? Math.max(age,sample-made) : age);
  if (!Number.isFinite(at) || at <= 0) return;
  // An older quote must never replace a newer one. Judge that by the server's own times: they do not move when this
  // page's clock correction does. A sampling time that itself runs backwards means the server's clock was set back.
  if (Number.isFinite(made) && Number.isFinite(q.made)) {
    if (sample >= q.sample && made < q.made) return;
    if (stamped && sample>=q.sample && made===q.made && validPrice(book.depth_s) &&
        q.depthStamp>book.depth_s) return;
    if (at < q.at && q.at <= Date.now()) at = q.at;      // the correction changed in between: the price is new, its time never runs back
  } else if (at < q.at && q.at <= Date.now()) return;
  q.made = made; q.sample = sample;
  if (stamped) q.depthStamp=book.depth_s;
  // Include time waiting on the socket, registry lookup and browser queue.
  // Health reads a sorted distribution. Replace the oldest sample in
  // place rather than shifting 499 entries for each packet in a burst.
  const receivedAge = Math.max(age, Date.now() - at);
  if (ages.length < 500) { ages.push(receivedAge); ages.next = 0; }
  else { ages[ages.next] = receivedAge; ages.next = (ages.next+1)%500; }
  const priorBid = q.bid;
  q.at = at; q.px = ltp; q.bid = bid; q.ask = ask; q.owner = null; q.beatMark = null;
  const prev = last[id]; last[id] = ltp;
  const it = INST[id];
  if (S?.pos?.id === id && S.phase !== "CLOSED" && S.feed !== "DONE" && it?.key === S.pos.key && recentQuote(q, Date.now()) &&
      window.ApexTrade?.observe?.(S.pos, ltp, q.at, q)) {
    // Record every accepted high/low above. A burst gets one trailing paint
    // with the newest packet. A sale or new purchase invalidates this owner.
    q.owner = S.pos;
    // A temporary loss of cover must survive coalescing. A later tick can
    // restore the top before the next paint, but cannot verify a past ladder.
    // Ignore fluctuations in surplus quantity above the entire holding.
    if (!twoSided(q) || !Number.isSafeInteger(bq) || bq <= 0 ||
        priorBid !== undefined && priorBid !== bid ||
        q.bq !== undefined && q.bq !== bq && (q.bq < S.pos.qty || bq < S.pos.qty))
      { q.bidRevision = at; q.revised_s=stamped?book.quote_s:null; }
    q.bq = bq;
    q.book=stamped?book:null;
    window.ApexTrade?.paintQuote?.(S.pos,q,received);
    if (!onTick.queued) {
      onTick.queued = true;
      requestAnimationFrame(() => {
        onTick.queued = false;
        const held = S?.pos && heldQuote(S.pos, Date.now());
        if (!held || S.phase === "CLOSED" || S.feed === "DONE") return;
        const view = window.ApexTrade.refresh(undefined, true);
        if (view?.state === "live" && validPrice(view.now)) livePos(view.now, false, false, view.premiumHigh);
      });
    }
  }
  if (it && it.key === "NIFTY|FUT") {
    paintPx($("fut"), ltp, prev);   // 29 Oct: never paint a 0 / missing print
    paintQuoteStrip(id);
    updateDayRange();
  }
  if (it && it.key === "NIFTY|SPOT") {
    hdrNum("spot", spotNow(S));
    paintQuoteStrip(id);
    q.spotDay = S?.phase === "CTS" ? S.day || S.now?.slice(0, 10) : "";
    updateDayRange();
  }
  if (id === ATM.ce || id === ATM.pe) {                             // the ATM CE / PE tiles likewise
    paintQuoteStrip(id);
  }
  const L = legs[id];
  if (L) {
    if (S?.pos && S.pos.id !== id && id !== ATM.ce && id !== ATM.pe) {
      if (L.lastPx !== ltp || L.lastBid !== bid || L.lastAsk !== ask) queueOtherLeg(id);
      return;
    }
    paintPx(L.px, ltp, prev, !!(S && S.pos && S.pos.id !== id));   // while holding, only the held leg flashes
    put(L.ba, `${fmt(bid)} / ${fmt(ask)}`);
    L.lastPx=ltp; L.lastBid=bid; L.lastAsk=ask;
  }
}

// All samples have already updated the quote table. Only formatting the
// unrelated lower ladder waits until the held price gets its paint turn.
// Bounded by the current ladder. Never retain or apply an old DOM node.
const otherLegs = new Set();
function queueOtherLeg(id) {
  otherLegs.add(id);
  if (queueOtherLeg.pending) return;
  queueOtherLeg.pending = true;
  requestAnimationFrame(() => setTimeout(() => {
    queueOtherLeg.pending = false;
    const now = Date.now();
    for (const i of otherLegs) {
      const leg = legs[i], quote = quotes[i];
      if (!leg || !recentQuote(quote, now)) continue;
      paintPx(leg.px, quote.px, undefined, true);
      put(leg.ba, `${fmt(quote.bid)} / ${fmt(quote.ask)}`);
      leg.lastPx=quote.px; leg.lastBid=quote.bid; leg.lastAsk=quote.ask;
    }
    otherLegs.clear();
  }, 0));
}

function paintPx(el, v, prev, quiet) {
  const text = fmt(v);
  if (!el.firstChild) el.textContent = text;
  else if (el.firstChild.nodeValue !== text) el.firstChild.nodeValue = text;
  // Every price above is written immediately. Only the decorative colour
  // waits for a frame. In a burst the last move wins, even on a reversal.
  if (quiet || RM.matches) { el._flashDir = null; return; }
  if (prev === undefined || v === prev) return;
  el._flashDir = v > prev ? "flash-up" : "flash-down";
  el._flashUntil = performance.now() + 320;
  if (el._flashQueued) return;
  el._flashQueued = true;
  clearTimeout(el._t);
  el.classList.remove("flash-up", "flash-down");
  requestAnimationFrame(() => {
    el._flashQueued = false;
    const left = el._flashUntil - performance.now();
    // A suspended tab can resume after the whole flash has expired.
    if (left <= 0 || !el._flashDir || RM.matches || el.isConnected === false) return;
    el.classList.add(el._flashDir);
    el._t = setTimeout(() => el.classList.remove("flash-up", "flash-down"), left);
  });
}

// Staleness (C-08). The gateway stamps every state frame with engine_age_ms, and sends a small
// {"hb":1, engine_age_ms, feed_age_ms} frame when the engine's state has not changed for 1 s.
const live = { at: Date.now(), engineAge: undefined, feedAge: undefined, open: false, everOpen: false };
function noteAges(d) {
  live.at = (live.receivedAt ?? Date.now()) - (live.transit || 0);
  live.heard = performance.now();
  live.accepted = (live.accepted || 0) + 1;
  live.engineAge = d.engine_age_ms; live.feedAge = d.feed_age_ms; live.loginRefused = !!d.login_refused;
}

// Reject an older state before a new price, holding or diagnostic is painted.
// Gateway and publisher share a clock. Browser wall clocks need not agree.
function installState(d, deliveryMs) {
  window.DashboardHealth?.received(d);
  if(d.mode==='live'){
    const t=d.published_s, age=d.gateway_time_s-t;
    // K2-1: the first publication a page gets may be old (engine away, or ended for the day): it is shown, and the red line
    // says at once that it stands still. Without it the page said "No trade open" while a trade was held. Under 12 hours only.
    const first=!S && age<43200, badClock=Number.isFinite(d.gateway_time_s) && (age>4.5&&!first||age<-.25);
    if(!Number.isFinite(t)||t<=0||badClock||S?.mode==='live' && t<S.published_s){
      live.rejected='SOURCE STALE — waiting for a current market publication';
      checkStale();
      return;
    }
  }
  // A delayed publication has used part of the freshness budget before
  // delivery. Repeated reads and healthy heartbeats cannot buy it new time.
  const spent=d.mode==='live' && Number.isFinite(d.gateway_time_s)
    ? Math.max(0,1000*(d.gateway_time_s-d.published_s)) : 0;
  // Use the same corrected receipt as the socket. Work in noteAges,
  // health reporting or the browser scheduler must not move the market
  // clock backwards and turn a newer, valid depth packet into a future bid.
  const observed=(deliveryMs ?? (Date.now()-(live.transit || 0)))-spent;
  live.sourceSeen=S?.mode===d.mode && S?.published_s===d.published_s && Number.isFinite(live.sourceSeen)
    ? Math.min(live.sourceSeen,observed) : observed;
  live.rejected='';
  S=d;
  if (typeof watchHeldDepth==='function') watchHeldDepth();
  checkStale(true);
  try { render(d); }
  finally {
    // docs/194 row 2: the old fill's book list and desk card go BEFORE the new fill is scored, shown or saved.
    try { window.syncTradePanels?.(d,document.body.classList.contains('stale')); } catch (e) { console.log(e); }
    window.ApexTrade?.refresh();
    // A broken optional module cannot prevent a valid peer comparison.
    if(window.ApexInsights)window.ApexInsights.update(d);
    else {
      const host=$('liveEvidence');
      if(host)host.hidden=false;
      if(document.body.classList.contains('stale')||d.feed!=='LIVE'||d.blackout?.on||
        d.phase==='CLOSED'||d.health?.lag_s>5||d.conductor?.inputs?.paused||
        d.mode==='live'&&(!Number.isFinite(d.health?.lag_s)||d.health.lag_s< -5))window.ApexPeers.hide();
      else window.ApexPeers.show(d);
      window.DashboardHealth?.report(d,null,'Score module unavailable');
    }
  }
}

// After every connection: a tab left open from an older version loads the page again, once. The gateway writes its stamp into the page (K6-6).
function newerPage() {
  const own = ($("buildStamp")?.textContent || "").trim();
  if (!own.startsWith("build ") || own === "build unknown" || typeof fetch !== "function") return;
  fetch("/api/build", { cache: "no-store" }).then((r) => r.ok ? r.json() : null).then((b) => { if (b?.label && own !== "build " + b.label) location.reload(); }).catch(() => {});
}

// A slow page can queue old state frames for many seconds. They never get a
// new timestamp just because the queue persisted. Loopback shares our clock.
// For a remote viewer only an independent bounded HTTP read can rebase it.
function localGateway() {
  return typeof location !== "undefined" && ["localhost","127.0.0.1","[::1]"].includes(location.hostname);
}

function waited(d) {
  live.transit = 0;
  live.receivedAt = Date.now();
  if (!Number.isFinite(d.gateway_time_s)) return false;
  const late = live.receivedAt / 1000 - d.gateway_time_s;
  if (localGateway()) {
    // The page and the gateway read one clock, yet a browser can lag a Windows clock correction by up to a
    // minute. A queue drains in a burst; a set clock shows the same offset on frames that keep their rhythm.
    const off = late - (live.skew || 0), p = performance.now(), k = live.step;
    if (late >= -.25 && late <= .5) { live.skew = 0; live.step = null; }      // the clocks agree: no correction outlives that
    else if (off >= -.25 && off <= 1.5) live.step = null;
    // A queue only adds delay. A frame less late than the correction allows proves the correction wrong at once:
    // a busy spell had been taken for a clock change, or the clock was set again. No three-second wait for that.
    else if (late >= -.25 && late <= 1.5) { live.skew = 0; live.step = null; }
    else if (off < 0) { live.skew = late; live.step = null; }
    else if (k && Math.abs(late - k.late) <= .3 && Math.abs((p - k.p) / 1000 - (d.gateway_time_s - k.g)) <= .3) {
      if (++k.n >= 3 && p - k.p >= 3000) { live.skew = late; live.step = null; }
      else return true;
    } else { live.step = {late, p, g:d.gateway_time_s, n:1}; return true; }
    live.quick = live.skew || 0;
  } else live.quick = Math.min(live.quick ?? late, late);
  live.transit = 1000 * Math.max(0, late - live.quick);
  return live.transit > 1500;
}

async function recoverState() {
  const old = live.socket, start = performance.now();
  if (!old || live.probing || start < (live.probeAfter || 0) ||
      start - (live.heard ?? live.connecting) < STALE_MS ||
      (S && S.mode !== "live") || old.readyState === 3 ||
      (old.readyState === 0 && start - live.connecting < 12000)) return;
  // A healthy heartbeat with a stopped feed/engine is not a broken socket.
  // Detach the queue first. Under load an HTTP snapshot can itself be
  // delayed, and waiting on it would keep the screen on the stalled stream.
  const seq = live.accepted, abort = new AbortController();
  live.probing = true;
  live.probeAfter = start + (live.retryDelay || 6000);
  live.retryDelay = Math.min(24000, (live.retryDelay || 6000) * 2);
  const deadline = setTimeout(() => abort.abort(), 3000);
  try {
    live.socket = null;
    live.open = false;
    old.close();
    connectState();
    const ws = live.socket;
    const response = await fetch("/api/state", {cache:"no-store", signal:abort.signal});
    if (!response.ok) return;
    const d = await response.json(), took = performance.now() - start;
    if (live.socket !== ws || seq !== live.accepted || ws.readyState > 1 ||
        took > 1500 || d?.mode !== "live" || !d.now || !Number.isFinite(d.gateway_time_s) ||
        !Number.isFinite(d.published_s) || d.published_s <= 0 ||
        S && d.published_s <= S.published_s) return;
    const age = 1000 * (d.gateway_time_s - d.published_s);
    if (age < -250 || age + took > STALE_MS) return;
    if (!localGateway()) live.quick = Date.now()/1000 - d.gateway_time_s - took/1000;
    if (waited(d) || age + live.transit > STALE_MS) return;
    noteAges(d);
    installState(d, live.at);
  } catch (e) {
    // The normal stale warning stays visible. Retry on the next budget.
  } finally {
    clearTimeout(deadline);
    live.probing = false;
  }
}

function connectState() {
  const ws = new WebSocket(`ws://${location.host}/ws/state`);
  live.socket = ws;
  live.connecting = performance.now();
  live.heard = null;
  ws.onopen = () => { if (ws !== live.socket) return; tries.state = 0; live.open = live.everOpen = true; newerPage(); };
  ws.onmessage = (m) => {
    if (ws !== live.socket) return;
    try {
      const d = JSON.parse(m.data);
      if (waited(d)) {
        // A busy message queue can outpace timers. Use the same bounded
        // recovery here, only when the state stream itself has gone stale.
        if (performance.now() - (live.heard ?? live.connecting) >= STALE_MS) void recoverState();
        return;
      }
      live.retryDelay = 6000;
      noteAges(d);
      if (d.hb || nil(d.now)) { checkStale(); return; }
      installState(d, live.at);
    } catch (e) { console.log(e); }
  };
  ws.onclose = () => {
    if (ws !== live.socket) return;
    live.open = false;
    checkStale();
    retry("state", () => { if (ws === live.socket) connectState(); });
  };
}

const STALE_MS = 4500;
function checkStale(installing = false) {
  if (typeof recoverTicks === "function") recoverTicks();
  const since = Date.now() - live.at;
  let msg = "";
  let more = "";
  if (since > STALE_MS || (!live.open && live.everOpen)) msg = "DISCONNECTED — prices frozen, reconnecting";
  else if (live.loginRefused) {
    msg = (!nil(live.engineAge) && live.engineAge + since > STALE_MS ? `ENGINE STALE ${Math.round((live.engineAge + since) / 1000)} s and ` : "") + "BROKER LOGIN REFUSED — token expired, save a fresh one in the launcher";
    more = "Today's session token is expired or wrong. Leave the launcher window open and save a fresh one: that window shows how. The feed then starts by itself." + (S?.pos ? " The open trade's price and stop are frozen until then." : "");
  }
  else if (live.engineAge === null) msg = "ENGINE STALE — no engine heartbeat yet";
  else if (!nil(live.engineAge) && live.engineAge + since > STALE_MS) msg = `ENGINE STALE ${Math.round((live.engineAge + since) / 1000)} s — prices and stop are frozen`;
  else if (S?.mode === "live" && (live.feedAge === null || live.feedAge + since > STALE_MS)) msg = "FEED STALE — waiting for market data";
  else if (live.rejected) msg=live.rejected;
  else if(S?.mode==='live' && S.feed==='LIVE' && S.phase!=='CLOSED' && Date.now()-live.sourceSeen>STALE_MS)
    msg='SOURCE STALE — no new market publication';
  const b = $("stale");
  if (b.textContent !== msg) b.textContent = msg;
  if (b.title !== more) b.title = more;
  b.hidden = !msg;
  document.body.classList.toggle("stale", !!msg);
  if (msg) {
    window.ApexPeers?.pause(S);
    window.syncTradePanels?.(S,true);
    window.ApexInsights?.pause();
  } else if (!installing) window.ApexInsights?.checkAge(STALE_MS);
  // An accepted state refreshes both views below. Avoid repeating the
  // previous publication's score and trade work before the new one.
  if (msg || !installing && Date.now() - (checkStale.at || 0) > 1000) { checkStale.at = Date.now(); window.ApexTrade?.refresh(); }
  window.DashboardHealth?.tick(msg);
  const fz = $("pbfrozen");
  if (fz && msg) {
    const secs = since > STALE_MS || !live.open ? since : (live.engineAge ?? 0) + since;
    fz.textContent = `FROZEN ${Math.max(1, Math.round(secs / 1000))} s · last known`;
  }
  if (msg) {                                     // nothing is drawn while data is stopped: the words that say "live" change here
    const f = $("feed"); if (f && f.textContent !== "No new data") f.textContent = "No new data";
    if (S?.pos && $("pbtag") && typeof oldTag === "function") { $("posband").dataset.state = "stale"; oldTag(S, posKey); }
  }
  if (!nil(live.feedAge)) $("health").title = `feed health · feed heartbeat ${fmt(live.feedAge / 1000, 1)} s old`;
}
setInterval(checkStale, 250);
setInterval(recoverState, 1000);

let futHi = null, futLo = null;
let spotHi = null, spotLo = null, spotDay = "", spotId = -1, spotVersion = -1, spotRequest = 0;
const spotSession = s => s?.mode === "live" && s.phase && !/^PRE/.test(s.phase) ? s.day || s.now?.slice(0, 10) : "";
let futDay = null;
function updateDayRange() {
  if (S) {
    const curDay = S.day || (S.now ? S.now.slice(0, 10) : "");
    if (curDay && curDay !== futDay) {
      futDay = curDay;
      futHi = null;
      futLo = null;
      const fid0 = idOf("NIFTY|FUT");
      if (fid0 >= 0 && typeof last !== "undefined" && last && last[fid0] !== undefined) {
        last[fid0] = null;
      }
    }
    // K2-18: the engine's high and low are the day's, counted from 09:15. The page kept the highest price it had seen itself beside
    // them, also one from before the open: opened at 08:58 it said "H 25,555.00" until 15:30, the engine 25,515.80.
    if (!nil(S.fut_hi)) futHi = S.fut_hi;
    if (!nil(S.fut_lo)) futLo = S.fut_lo;
  }
  const fid = idOf("NIFTY|FUT");
  const px = fid >= 0 && typeof last !== "undefined" && last ? last[fid] : null;
  // K2-18: a price counts for the day's high and low only once the engine has sent its first ones (09:15); between two publications
  // it shows a new high at once. Prices from before the open stood as the day's: wrong on 7 of 15 recorded days, on 21 December
  // "H 28,195.00" from one stray price at 09:00:00 (the day's own high was 25,793.2).
  if (px && px > 0) {
    if (futHi !== null) futHi = Math.max(futHi, px);
    if (futLo !== null) futLo = Math.min(futLo, px);
  }
  const el = $("dayrange");
  if (el && futHi !== null && futLo !== null) {
    put(el, `H ${fmt(futHi, 2)}  ·  L ${fmt(futLo, 2)}`);
  }
  // docs/194 panel 235 (the owner asked for it on 19 Oct, D-093): the day's high and low stand in the header again, the same two figures
  // as in the fold, on a small line under the Nifty tile. They are the futures', and named so: the header's own figure is the index,
  // which usually stands below the futures. In the header only once the engine has today's high and low: before 09:15, and on a new
  // day until then, the line is empty. Never yesterday's, never a price from before the open.
  // 29 Dec (owner): the futures' high and low now stand in the futures cell below, so this line is the index's own: the feed's day high
  // and low for Nifty spot (asked from the gateway, /api/dayrange), widened at once by a newer spot price. Empty until the feed has them.
  const hd = $("hdrange"), sid = idOf("NIFTY|SPOT");
  if (spotDay && (spotDay !== spotSession(S) || sid !== spotId || REGV !== spotVersion)) {
    spotHi = spotLo = null; spotDay = "";
  }
  const q = spotDay && quotes[sid];
  if (q && q.spotDay === spotDay && recentQuote(q, Date.now())) {
    spotHi = Math.max(spotHi, q.px); spotLo = Math.min(spotLo, q.px);
  }
  if (hd) setHTML(hd, spotDay ? `H ${fmt(spotHi, 2)}<span>L ${fmt(spotLo, 2)}</span>` : "");
  // 29 Dec: the same two figures, under the same rule, as the third line of the header's futures cell
  put($("topFutRange"), S && !nil(S.fut_hi) && !nil(S.fut_lo) && futHi !== null && futLo !== null ? `H ${fmt(futHi, 2)} · L ${fmt(futLo, 2)}` : "H — · L —");
}
async function loadSpotRange() {
  try {
    const sid = idOf("NIFTY|SPOT"), day = spotSession(S), version = REGV, request = ++spotRequest;
    if (sid < 0 || version < 0 || !day) return;
    const r = await fetch("/api/dayrange?id=" + sid, { cache: "no-store" }); if (!r.ok) return;
    const d = await r.json();
    if (request !== spotRequest || day !== spotSession(S) || day !== d.day || version !== REGV ||
        version !== d.version || sid !== idOf("NIFTY|SPOT") || !validPrice(d.low) || !validPrice(d.high) || d.low > d.high) return;
    spotHi = d.high; spotLo = d.low; spotDay = day; spotId = sid; spotVersion = version;
    updateDayRange();
  } catch (e) { }
}
setInterval(loadSpotRange, 15000); setTimeout(loadSpotRange, 2500);

let liveHoldBase = null;
let liveHoldSince = 0;
// 12 Dec (docs/130, apex/engine/winchance.py): the held trade's chance of ending in profit, from its book, the minutes
// held and the gain on the bid now. 13 Dec: in the first minute the engine sends the book's own record as `p_show`
// (`source` says which); an older engine sends only `p`. Shown as a half ring, with what it was counted on beneath.
const winShown = (w) => (!w || (nil(w.p_show) && nil(w.p))) ? null : Number(nil(w.p_show) ? w.p : w.p_show);
const prTone = (v) => nil(v) ? "none" : v < 40 ? "lo" : v < 60 ? "mid" : "hi";       // the colour of the numeral only
const prInt = (x) => nil(x) ? "—" : Math.round(Number(x)).toLocaleString("en-IN");
const prEsc = (t) => String(t ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const prLbl = (t) => String(t ?? "").replace(/(^|\s)-(?=\d)/g, "$1−");            // the engine writes a plain hyphen for minus
function winBadge(w) { const v = winShown(w); return v === null ? "Chance of ending in profit: not counted for this book" : `ENDS IN PROFIT NOW: ${fmt(v, 0)} IN 100`; }
function winLine(w) {
  const v = winShown(w);
  if (v === null) return "";
  if (w.source === "book record")
    return `<span class="pr-basis">This book's record: <b>${winBook(w)}</b> taped trades</span>` +
      `<span class="pr-check">The first minute shows the record; after that the reading moves with the trade</span>`;
  const b = w.band;
  return `<span class="pr-basis">Counted on <b>${nil(w.trades) ? "the" : prInt(w.trades)} taped trades</b>${nil(w.days) ? "" : `, ${prInt(w.days)} days`}</span>` +
    (b ? `<span class="pr-check">Checked on unseen days: readings of ${b.lo} to ${b.hi} ended in profit <b>${fmt(b.happened, 0)} in 100</b> (${prInt(b.n)} readings)</span>` : "");
}
// the book's own record, losers first
const winBook = (w) => (nil(w.book_n) || nil(w.book_won)) ? "not recorded" : `${prInt(w.book_n - w.book_won)} lost, ${prInt(w.book_won)} won of ${prInt(w.book_n)}`;
function winTitle(w) {
  if (winShown(w) === null) return "No count exists for this book: the table covers the account's four counted books, not the filler.";
  return "The chance this trade ends in profit, from its book, the minutes held and the gain on the bid now. " +
    `In the first minute it is the book's own share of winners (this book: ${winBook(w)} taped trades). Half way round the ring is 50 in 100.` +
    (nil(w.brier) || nil(w.brier_flat) ? "" : ` On days the table had not seen, its error score was ${fmt(w.brier, 3)} against ${fmt(w.brier_flat, 3)} for one flat number (lower is better).`);
}
// the ring, the numeral and the line beneath: called once a second, writes only what changed
function prGaugeSet(w) {
  const g = E.hudgauge; if (!g || !g.isConnected) return;
  const v = winShown(w), key = v === null ? "none" : `${Math.round(v)}|${w.source || ""}|${w.band ? w.band.lo : ""}`;
  if (g.dataset.k === key) return;
  const was = g.dataset.n;
  g.dataset.k = key; g.dataset.n = v === null ? "" : String(Math.round(v)); g.dataset.tone = prTone(v);
  g.title = winTitle(w);
  if (E.hudarc) E.hudarc.style.strokeDasharray = `${v === null ? 0 : clamp(v, 0, 100)} 100`;
  if (E.hudneedle) E.hudneedle.style.transform = `rotate(${(v === null ? 0 : clamp(v, 0, 100)) * 1.8}deg)`;
  put(E.hudwinp, v === null ? "—" : fmt(v, 0));
  put(E.hudbadge, winBadge(w));
  if (E.hudwin) E.hudwin.hh = v === null ? `<span class="pr-basis">Not counted for this book: the table covers the four counted books, not the filler</span>` : winLine(w);
  if (was && was !== g.dataset.n && Math.abs(Number(was) - Math.round(v ?? 0)) >= 5) pop(E.hudwinp);      // a jump of 5 or more flares once
}
function updateLiveHold() {
  if (!S || !S.pos || !E.poshold) return;
  const p = S.pos;
  prGaugeSet(p.win_chance || null);
  let secs = p.hold_s;
  if (liveHoldBase !== null && liveHoldSince > 0) {
    secs = Math.max(0, liveHoldBase + Math.floor((Date.now() - liveHoldSince) / 1000));
  } else if (p.time_in && S.now) {
    const curNow = hm(S.now.slice(11)), inNow = hm(p.time_in);
    secs = Math.max(0, curNow - inNow);
  }
  put(E.poshold, dur(secs));
  // the card's own clock (the third way the race ends), beside the distance
  const mins = ((p.conviction || {}).reach || {}).minutes;
  if (E.hudclock && !nil(mins) && mins > 0 && !nil(secs)) {
    put(E.hudclock, dur(Math.min(secs, mins * 60)));
    const wd = clamp(secs / (mins * 60), 0, 1) * 100 + "%";
    if (E.hudclockbar && E.hudclockbar.style.width !== wd) E.hudclockbar.style.width = wd;
  }
}
setInterval(updateLiveHold, 1000);

setInterval(() => {
  const el = $("lat"), dot = $("dot");
  if (S) renderAtm(S);  // age both the strip and the fold, even without another publication
  // The light is red whenever the page says so in words: data stopped (K6-11), or the recording stopped, the quotes frozen or the
  // feed in its slow mode (docs/194 panels 10 and 246: these stood only in a closed fold).
  if (isStale()) { ages.length = 0; dot.className = "bad"; return; }
  if (!ages.length) { el.textContent = "no ticks"; dot.className = renderHealth.bad ? "bad" : S && S.feed === "LIVE" ? "warn" : ""; return; }
  const a = [...ages].sort((x, y) => x - y); ages.length = 0;
  const p50 = a[a.length >> 1], mx = a[a.length - 1];
  el.title = `Feed receipt to browser handling · ${a.length} recent quotes · p95 ${fmt(a[Math.ceil(.95*a.length)-1],0)} ms. Excludes exchange transit and screen refresh.`;
  el.textContent = `tick age ${fmt(p50, 0)} ms, worst ${fmt(mx, 0)} ms`;
  dot.className = renderHealth.bad || mx > 3000 ? "bad" : p50 > 800 ? "warn" : "live";
}, 1000);

// D-103: data health from EXCHANGE stamps — the receive-time "tick age" could not see frozen quotes
// 24 Dec: the two laptop faults that cost a session, in words nobody can miss. A display; it stops no trade.
function laptopAlert(h) {
  const out = [];
  if (h && !nil(h.on_battery)) out.push(`LAPTOP ON BATTERY${h.on_battery >= 0 ? ` · ${h.on_battery}% left` : ""}. Plug the charger in now.`);
  // K2-2: one limit to show and a lower one to hide. With one limit a clock that stood at it switched the red line 270 times in 22
  // minutes (24 Dec 15:24). K2-3: the score pauses when prices are over 5 s late or the clock over 5 s slow, and counts again
  // within 4.5 s (insights.js LAG_BACK): the same two limits here, so the line stands exactly while the score is paused.
  const lag = h && !nil(h.lag_s) ? h.lag_s : null, st = laptopAlert;
  st.slow = lag !== null && lag < (st.slow ? -.5 : -1);
  st.off = lag !== null && lag < (st.off ? -4.5 : -5);
  st.late = lag !== null && lag > (st.late ? 4.5 : 5);
  if (st.slow) out.push(`LAPTOP CLOCK IS SLOW${st.off ? ", THE SCORE IS PAUSED" : ""}. In Windows Date & time settings, press Sync now.`);
  if (st.late) out.push("SCORE PAUSED: prices look 5 s late or more. If that stays, the laptop clock is fast: in Windows Date & time settings, press Sync now.");
  return out.join(" ");
}
function renderHealth(h, s) {
  const al = $("laptopalert");
  if (al) { const txt = laptopAlert(h); if (al.textContent !== txt) al.textContent = txt; if (al.hidden === !!txt) al.hidden = !txt; }
  const el = $("dhealth");
  if (!el) return;
  if (!h) { el.textContent = ""; el.className = "dhealth"; renderHealth.bad = ""; renderHealth.since = 0; return; }
  const pct = (x) => (nil(x) ? "—" : `${Math.round(x * 100)}%`);
  const parts = [];
  if (!nil(h.ce_live) || !nil(h.pe_live)) parts.push(`calls ${pct(h.ce_live)} · puts ${pct(h.pe_live)} trading`);
  if (!nil(h.lag_s)) parts.push(h.lag_s < -.5 ? `laptop clock about ${fmt(.7 - h.lag_s, 0)} s slow: sync it in Windows date settings` : `data ${fmt(h.lag_s, 1)} s behind`);
  const fr = (h.frozen || []);
  if (fr.length) parts.push(`FROZEN: ${fr.slice(0, 3).join(", ")}${fr.length > 3 ? " …" : ""}`);
  if (h.feed_sync === -1) parts.push("FEED SLOW MODE (D-106)");   // 7 Nov: sync dispatch not installed
  if (h.rec_state === -1) parts.push("RECORDER STOPPED");
  if (h.rec_dropped > 0) parts.push(h.rec_dropped + " recording drops");
  if (h.packet_errors > 0) parts.push(h.packet_errors + " packet errors");
  if (h.rec_backlog >= 10000) parts.push(h.rec_backlog + " waiting to record");
  put(el, parts.join(" · "));
  const bad = h.rec_state === -1 || h.rec_dropped > 0 || h.packet_errors > 0 || h.feed_sync === -1 || fr.length || (!nil(h.ce_live) && h.ce_live < 0.5) || (!nil(h.pe_live) && h.pe_live < 0.5);
  const warn = h.rec_backlog >= 10000 || (!nil(h.lag_s) && (h.lag_s > 3 || h.lag_s < -.5));
  el.className = "dhealth" + (bad ? " bad" : warn ? " warn" : "");
  // docs/194 panels 10 and 246: these three reach the header light and stand in the place of "Live". A reason must stand 5 s first:
  // at the open every option is "frozen" until its first trade of the day. Counts that never go back (drops, packet errors) stay in the fold.
  // K2-14: on an expiry day the expiring options end at 15:30 and the engine calls them frozen from then on (8, 15 and 22 December,
  // each time from 15:31:59). That is the end of their trading, not a fault: no red word and no red light for it. The fold still lists them.
  const ended = !!s?.expiry_close && String(s.now || "").slice(11, 16) >= s.expiry_close;
  const why = fr.length && !ended ? "Frozen quotes" : h.rec_state === -1 ? "Recorder stopped" : h.feed_sync === -1 ? "Feed slow mode" : "";
  if (!why) renderHealth.since = 0; else renderHealth.since ||= Date.now();
  renderHealth.bad = why && Date.now() - renderHealth.since >= 5000 ? why : "";
  renderHealth.line = parts.join(" · ");
  el.title = "From exchange time stamps: share of this week's options that traded in the last minute, the hero contracts with no trade for 5+ minutes, and how far the feed runs behind the exchange.";
}

// ── T03 header: four tiles, one accent each ─────────────────────────────────
// Spot (gold), ATM CE (green), ATM PE (coral), VIX (violet→magenta ladder), ATM IV (cyan), Clock (white on ink + phase ring).
// Display thresholds only (nothing here decides a trade): VIX_HOT, IV_JUMP, LATE = last 15 min.
const H = {
  vixBuf: [],              // [t_s, vix] last 5 min of engine time, for the VIX 5-min arrow
  spotOpen: undefined,     // first spot seen this session: fallback for s.spot_prev
  vixOpen: undefined,      // first VIX seen this session: fallback for s.vix_prev
  prev: {},                // id -> last rendered number, for the change flash
  VIX_HOT: 24,             // tile pulses at or above this
  IV_JUMP: 1.0,            // |iv5| in IV points that earns a POP / CRUSH tag
  FLATTEN: "15:35",        // fallback only — the engine's flatten_at field wins when present
};
const hms = (s) => { const t = (s || "").split(":").map(Number); return t.length >= 2 ? t[0] * 3600 + t[1] * 60 + (t[2] || 0) : NaN; };
const mins = (secs) => Math.max(0, Math.ceil(secs / 60));
const hhmm = (secs) => `${String(Math.floor(secs / 3600)).padStart(2, "0")}:${String(Math.floor(secs / 60) % 60).padStart(2, "0")}`;

// one flash rule for every header numeral: white for 300 ms, then back to the tile colour
function hdrNum(id, v, d = 2) {
  const el = $(id); if (!el) return;
  const txt = fmt(v, d), prev = H.prev[id];
  if (el.textContent !== txt) el.textContent = txt;
  H.prev[id] = v;
  if (prev === undefined || nil(v) || v === prev || RM.matches || isStale()) return;
  el.classList.add("flash");
  clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove("flash"), 300);
}
const delta = (v, ref, d = 2, pct = false) => nil(v) || nil(ref) || !ref ? "" :
  `<b class="${tone(v - ref)}">${sgn(v - ref, d)}${pct ? ` (${sgn((v - ref) / ref * 100, 2)}%)` : ""}</b>`;
const setHTML = (el, h) => { if (el.dataset.h !== h) { el.innerHTML = h; el.dataset.h = h; } };
// 10 Dec: el.hh = html writes the DOM only when the text differs from the last write (the state arrives twice a second
// and most panels' text is unchanged; rebuilding ~150 table rows each time was the page's main cost). Use it only on
// elements written nowhere else.
Object.defineProperty(Element.prototype, "hh", { set(h) { if (this._hh !== h) { this.innerHTML = h; this._hh = h; } }, configurable: true });

// docs/194 panel 3: the line under the VIX figure is hidden in the one-line header, so the change and the word FEAR were written and
// seen nowhere. They hang under the tile now: [what is shown, its tooltip].
// K2-19: the change is shown against yesterday's close only, and the engine does not send that yet ("vix_prev": None). Counted from
// the first VIX this page saw, it began again at 0.00 with every F5: opened at 15:27 it said +0.01 on a day that stood at -0.36.
function vixBeside(vix, prev, fear) {
  if (nil(vix) || (nil(prev) && !fear)) return ["", ""];
  return [`${delta(vix, prev)}${fear ? "<i>FEAR</i>" : ""}`,
    `India VIX${nil(prev) ? "" : `: ${sgn(vix - prev)} since yesterday's close`}${fear ? `. FEAR: at or above ${H.VIX_HOT}` : ""}.`];
}
function setAtmIds(s, now = Date.now()) {
  // A display-only reference. Never write it back into s.atm, the strategies or the observer.
  // Only published spot has passed the engine's stale/invalid index guard. A raw spot tick or
  // last known number in spotNow() cannot move this pair. Prices still paint directly on ticks.
  const day = s.now?.slice(0, 10), age = s.spot_range?.age;
  const elapsed = now - live.sourceSeen;
  const fresh = Number.isFinite(live.sourceSeen) && elapsed >= 0 && elapsed <= QUOTE_MS &&
    !tickDown && !isStale() && !s.blackout?.on && (s.mode !== "live" || s.feed === "LIVE");
  const expiry = /^\d{4}-\d{2}-\d{2}$/.test(s.w0) && day && (!s.day || s.day === day) &&
    s.w0 >= day && Number.isFinite(Date.parse(s.w0)) && new Date(s.w0).toISOString().slice(0, 10) === s.w0;
  const active = fresh && expiry && s.phase === "CTS";
  const trusted = active && validPrice(s.spot) && Number.isFinite(age) && age >= 0 && 1000 * age + elapsed <= 5000;
  // Nifty weekly contracts are 50 points apart. Keep the lower strike at the exact midpoint.
  const near = trusted ? Math.ceil((s.spot - 25) / 50) * 50 : null;
  const strike = validPrice(near) ? near : null;
  const model = active && validPrice(s.atm) && s.atm % 50 === 0 ? s.atm : null;
  const [ce, pe] = weeklyPair(s, strike);
  const [modelCE, modelPE] = model === strike ? [ce, pe] : weeklyPair(s, model);
  const missing = !expiry ? "Awaiting expiry" : !active ? /^CAS/.test(s.phase) ? "Closing auction" : "Awaiting market" :
    !trusted ? validPrice(s.spot) ? "Spot out of date" : "Awaiting spot" : "Pair unavailable";
  const until = trusted ? live.sourceSeen + Math.min(QUOTE_MS, 5000 - age * 1000) : 0;
  Object.assign(ATM, { strike, ce, pe, model, modelCE, modelPE, missing, elapsed, until, expiry: expiry ? s.w0 : null });
}
function weeklyPair(s, strike) {
  if (!strike) return [-1, -1];
  const prefix = `NIFTY|OPT|${s.w0}|${strike}|`;
  function lookup(rr) {
    const key = prefix + rr, id = idOf(key), it = INST[id];
    return id >= 0 && it?.key === key && (it.id == null || it.id === id) &&
      (it.strike == null || it.strike === strike) && (it.expiry == null || it.expiry === s.w0) &&
      (it.rr == null || it.rr === rr) ? id : -1;
  }
  const ce = lookup("CE"), pe = lookup("PE");
  // Never display an orphaned leg, an adjacent strike, or a different expiry as its mate.
  return ce >= 0 && pe >= 0 && ce !== pe ? [ce, pe] : [-1, -1];
}
function exactOption(s, id, strike, rr) {
  const p = s.pos;
  return !!(p && id >= 0 && !p.unresolved && p.id === id && p.strike === strike && p.rr === rr &&
    p.expiry === s.w0 && p.key === `NIFTY|OPT|${s.w0}|${strike}|${rr}` && INST[id]?.key === p.key);
}
function paintQuoteStrip(changed) {
  const now = Date.now(), s = S || {}, closed = s.phase === "CLOSED";
  const halted = closed ? "Closed" : isStale() ? "Paused" : tickDown ? "Feed reconnecting" : "";
  const all = changed === undefined;
  if (all) setAtmIds(s, now);
  // A new option packet cannot renew the spot snapshot between age checks.
  else if (ATM.strike && (halted || now > ATM.until)) return renderAtm(s);
  const spot = quotes[idOf("NIFTY|SPOT")], fid = idOf("NIFTY|FUT");
  function show(name, id, fallback) {
    const q = quotes[id], active = recentQuote(q, now);
    const leg = name !== "topFut";
    const snap = !active && validPrice(fallback), px = snap ? fallback : leg && !active ? null : q?.px;
    if (leg && !all) hdrNum(id === ATM.ce ? "atmce" : "atmpe", px);
    let info = halted, stale = !!halted;
    if (!info && leg && id < 0) info = ATM.missing;
    else if (!info && leg && q && !active) { info = "Quote too old"; stale = true; }
    else if (!info && !validPrice(px)) info = id < 0 ? "Awaiting contract" : "Awaiting price";
    else if (!info && !active) {
      info = snap ? "Last known" : `Last · ${Math.ceil((now - q.at) / 1000)}s old`;
      stale = true;
    } else if (!info && name === "topFut") {
      info = ATM.strike && recentQuote(spot, now) ? `${sgn(px - s.spot)} vs spot` : "Last traded price";
    } else if (!info) {
      info = twoSided(q) ? `Bid ${fmt(q.bid)} · Ask ${fmt(q.ask)}` : "Bid / ask unavailable";
    }
    const el = $(name);
    put(el, validPrice(px) ? fmt(px) : "—");
    put($(name + "Info"), info);
    el?.parentElement?.classList.toggle("q-stale", stale);
  }
  if (all || changed === fid || changed === idOf("NIFTY|SPOT")) show("topFut", fid, s.fut_ltp);
  if (all || changed === ATM.ce) show("topCE", ATM.ce);
  if (all || changed === ATM.pe) show("topPE", ATM.pe);
  if (all) {
    put($("topStrike"), ATM.strike ? fmt(ATM.strike, 0) : "—");
    put($("topModelStrike"), ATM.model ? fmt(ATM.model, 0) : "—");
    put($("topExpiry"), ATM.expiry ? `Expires ${dmy(ATM.expiry)}` : "Expiry pending");
    const label = $("topStrike");
    const hint = ATM.strike ? `Verified Nifty spot ${fmt(s.spot)} · nearest weekly 50-point strike, lower on a tie.` : ATM.missing;
    if (label && label.title !== hint) label.title = hint;
  }
}
// 29 Dec: the second and third lines of the header's cells, from the engine's publication (the first lines come from the tick stream,
// above). The owner could no longer see the implied volatility: it stood only in the closed fold "Market prices". Each leg's IV and
// delta come from the same heroes row the fold's tiles read, the at-the-money IV and its 5-minute change from atm_iv and iv5 with the
// fold's own POP / CRUSH rule (H.IV_JUMP), the straddle from the engine's straddle (call + put at the money, and its VWAP of today).
// A figure that is not there is a dash, never an old one.
const STRADDLE_WORD = { EXPANDING: "Expanding", COMPRESSING: "Compressing", "ABOVE VWAP": "Above VWAP", "BELOW VWAP": "Below VWAP" };
const ivDelta = (h) => `IV ${h && !nil(h.iv) ? fmt(h.iv, 1) : "—"} · Δ ${h && !nil(h.delta) ? (h.delta < 0 ? "−" : "") + fmt(Math.abs(h.delta), 2) : "—"}`;
function atmReading(s) {
  const now = Date.now();
  const fresh = id => id >= 0 && recentQuote(quotes[id], now) && validPrice(quotes[id].px);
  const leg = (id, strike, rr) => fresh(id) && s.heroes?.find(x =>
    x.id === id && x.strike === strike && x.rr === rr && (x.expiry == null || x.expiry === s.w0) &&
    (x.key == null || x.key === INST[id]?.key) &&
    (x.age_s === undefined || Number.isFinite(x.age_s) && x.age_s >= 0 && 1000 * x.age_s + ATM.elapsed <= QUOTE_MS));
  const ce = leg(ATM.ce, ATM.strike, "CE"), pe = leg(ATM.pe, ATM.strike, "PE");
  const mc = ATM.model === ATM.strike ? ce : leg(ATM.modelCE, ATM.model, "CE");
  const mp = ATM.model === ATM.strike ? pe : leg(ATM.modelPE, ATM.model, "PE");
  const both = ATM.model != null && fresh(ATM.modelCE) && fresh(ATM.modelPE);
  // The engine can keep its previous IV when neither leg has one, and its old straddle across a strike roll.
  const iv = both && (validPrice(mc?.iv) || validPrice(mp?.iv)) && validPrice(s.atm_iv) ? s.atm_iv : null;
  const st = both && s.straddle?.atm === ATM.model && (s.straddle.expiry == null || s.straddle.expiry === s.w0) &&
    validPrice(s.straddle.px) ? s.straddle : {};
  return { ce, pe, iv, iv5: iv && Number.isFinite(s.iv5) ? s.iv5 : null, st };
}
function paintQuoteExtras(s) {
  const reading = atmReading(s), { ce, pe, iv, iv5, st } = reading;
  put($("topCEIv"), ivDelta(ce));
  put($("topPEIv"), ivDelta(pe));
  const kind = nil(iv5) ? "" : iv5 >= H.IV_JUMP ? "POP" : iv5 <= -H.IV_JUMP ? "CRUSH" : "Steady";
  put($("topIv"), nil(iv) ? "—" : fmt(iv, 2));
  put($("topIvInfo"), nil(iv) ? "—" : nil(iv5) ? "5-min change —" : `${iv5 > 0 ? "▲" : iv5 < 0 ? "▼" : "•"} ${sgn(iv5)} in 5 min`);
  put($("topIvTag"), kind);
  const cell = $("topIvCell");
  if (cell?.dataset) {
    const t = nil(iv5) ? "" : tone(iv5);
    if (cell.dataset.tone !== t) cell.dataset.tone = t;
    if (cell.dataset.kind !== kind) cell.dataset.kind = kind;
  }
  const spx = st.px;
  put($("topStraddle"), nil(spx) ? "—" : fmt(spx, 2));
  put($("topStraddleInfo"), nil(spx) ? "—" : validPrice(st.vwap) ? `${sgn(spx - st.vwap, 1)} vs VWAP` : "VWAP —");
  put($("topStraddleState"), validPrice(st.vwap) ? STRADDLE_WORD[st.state] || "" : "");
  const left = ATM.expiry && s.now ? Math.round((Date.parse(ATM.expiry) - Date.parse(s.now.slice(0, 10))) / 864e5) : NaN;
  put($("topExpiryLeft"), !(left >= 0) ? "—" : left === 0 ? "Expiry day" : left === 1 ? "1 day left" : `${left} days left`);
  return reading;
}
function renderAtm(s) {
  paintQuoteStrip();
  const reading = paintQuoteExtras(s);
  const K = ATM.strike, now = Date.now();
  for (const rr of ["CE", "PE"]) {
    const lc = rr.toLowerCase();
    const id = ATM[lc];
    const px = id >= 0 && recentQuote(quotes[id], now) ? quotes[id].px : null, h = reading[lc];
    const held = exactOption(s, id, K, rr), tile = $(`t-${lc}`);
    tile.classList.toggle("nodata", nil(px));
    tile.classList.toggle("held", held);
    $(`${lc}held`).hidden = !held;
    hdrNum(`atm${lc}`, px);
    const flag = $(rr === "CE" ? "topCEHeld" : "topPEHeld");
    if (flag) flag.hidden = !held;
    const kTxt = nil(K) ? "" : `· ${fmt(K, 0)}`;
    if ($(`${lc}k`).textContent !== kTxt) $(`${lc}k`).textContent = kTxt;
    const ba = quotes[id];
    setHTML($(`${lc}sub`), nil(px) ? `<span class="mist">${nil(K) ? (s.phase === "PRE" ? "chain after the open" : ATM.missing) : id < 0 ? "contract not in the feed" : ba ? "quote too old" : "waiting for a print"}</span>` :
      (twoSided(ba) ? `<b class="ba">${fmt(ba.bid)} / ${fmt(ba.ask)}</b>` : "") +
      (h ? `<span class="mist">Δ <b>${fmt(h.delta, 2)}</b> IV <b>${fmt(h.iv, 1)}</b></span>` : ""));
    // Tick timestamps use the browser's clock. Undo the measured gateway offset for the IST tooltip.
    const at = nil(px) ? "" : new Date(ba.at - (live.quick || 0) * 1000 + 19800000).toISOString().slice(11, 19);
    const ttl = nil(K) ? ATM.missing :
      `NIFTY ${K} ${sideWord(rr)}, expiry ${s.w0} (spot ATM). ${at ? "Quote at refresh " + at + " IST. IV and delta from the engine." : "Waiting for a fresh quote."}`;
    if (tile.title !== ttl) tile.title = ttl;
    const price = $("top" + rr);
    if (price && price.title !== ttl) price.title = ttl;
  }

  // ── ATM IV: cyan; sub-line = 5-min change with arrow; POP / CRUSH tag at ±IV_JUMP ────────
  const { iv, iv5 } = reading;
  const ti = $("t-iv");
  ti.classList.toggle("nodata", nil(iv));
  ti.classList.toggle("pop", !nil(iv5) && iv5 >= H.IV_JUMP);
  ti.classList.toggle("crush", !nil(iv5) && iv5 <= -H.IV_JUMP);
  hdrNum("atmiv", iv);
  const ivk = nil(ATM.model) ? "" : `· ${fmt(ATM.model, 0)}`;
  if ($("ivk").textContent !== ivk) $("ivk").textContent = ivk;
  setHTML($("ivsub"), nil(iv) ? (s.phase === "PRE" ? "chain after the open" : "no chain yet") :
    nil(iv5) ? `<span class="mist">5-min change soon</span>` :
    `<b class="${tone(iv5)}">${iv5 > 0 ? "▲" : iv5 < 0 ? "▼" : "•"} ${sgn(iv5)} · 5m</b>` +
    (iv5 >= H.IV_JUMP ? `<span class="tag">POP</span>` : iv5 <= -H.IV_JUMP ? `<span class="tag">CRUSH</span>` : ""));
}

function renderHeader(s, now) {
  // ── Spot: gold numeral; sub-line = change vs previous close (green/red) ─────────────────
  const spot = spotNow(s);
  if (H.spotOpen === undefined && s.spot > 0) H.spotOpen = s.spot;
  const spotRef = !nil(s.spot_prev) ? s.spot_prev : H.spotOpen;   // engine field or session-first
  $("t-spot").classList.toggle("nodata", nil(spot));
  hdrNum("spot", spot);
  // K2-11: in the closing auction the index is an estimate (24 Dec, 15:31 to 15:38: 25,264, 25,509, 25,264, the futures at 25,311).
  put($("t-spot").querySelector(".lbl"), /^CAS/.test(s.phase || "") ? "Nifty, auction" : "Nifty");
  const r = s.spot_range || {};
  setHTML($("spotsub"), nil(spot) ? (nil(spotRef) ? (s.phase === "PRE" ? "waiting for the open" : "no index quote") : `<span class="mist">prev close</span> <b>${fmt(spotRef)}</b>`) :
    `${delta(spot, spotRef, 2, true)}<span class="mist">${!nil(s.spot_prev) ? "vs close" : "vs first"}</span>` +
    (nil(r.hi) || nil(r.lo) ? "" : `<span class="mist rng">12-min range ${fmt(r.lo, 0)} – ${fmt(r.hi, 0)}</span>`));

  renderAtm(s);

  // ── VIX: violet → magenta by level; sub-line = day change and 5-min arrow in the tile hue ──
  const vix = s.vix > 0 ? s.vix : null;
  if (H.vixOpen === undefined && !nil(vix)) H.vixOpen = vix;
  if (!nil(vix)) { H.vixBuf.push([now, vix]); while (H.vixBuf.length && now - H.vixBuf[0][0] > 300) H.vixBuf.shift(); }
  const v5 = H.vixBuf.length > 1 ? vix - H.vixBuf[0][1] : null;
  const lv = nil(vix) ? 2 : vix < 13 ? 1 : vix < 18 ? 2 : vix < H.VIX_HOT ? 3 : 4;
  const tv = $("t-vix"), tvc = `ht ht-vix lv${lv}${nil(vix) ? " nodata" : ""}`;
  if (tv.className !== tvc) tv.className = tvc;
  hdrNum("vix", vix);
  const vref = !nil(s.vix_prev) ? s.vix_prev : H.vixOpen;
  setHTML($("vixsub"), nil(vix) ? "no VIX yet" :
    `${delta(vix, vref)}<span class="mist">${!nil(s.vix_prev) ? "vs close" : "vs first"}</span>` +
    (nil(v5) || Math.abs(v5) < 0.05 ? "" : ` <b class="${v5 > 0 ? "vup" : "vdn"}">${v5 > 0 ? "▲" : "▼"} ${sgn(v5)} 5m</b>`) +
    (lv === 4 ? ` <b class="vup">FEAR</b>` : ""));
  const vc = $("vixchg");
  if (vc) { const [vh, vt] = vixBeside(vix, s.vix_prev, lv === 4); setHTML(vc, vh); if (vc.title !== vt) vc.title = vt; }

  // ── Clock: white on ink; phase chip; ring = where we are in the entry window ─────────────
  const t = (s.now || "").slice(11);
  if ($("clock").textContent !== (t || "—")) $("clock").textContent = t || "—";
  // 25 Dec: both live books stop buying at 14:45 (their own pb_entry_end); the engine's window runs to 15:30
  const w0 = (s.entry_window || ENTRY_WINDOW).split("-")[0], wEnd = (s.entry_window || ENTRY_WINDOW).split("-")[1];
  const bu = buysUntil(s), w1 = bu && hms(bu) < hms(wEnd) ? bu : wEnd, bo = s.blackout || {};
  const open = hms("09:15"), e0 = hms(w0), e1 = hms(w1);
  const flat = hms((s.pos && s.pos.time_exit) || s.flatten_at || H.FLATTEN);
  const foClose = s.fo_close || "15:45", close = hms(foClose);          // 7 Dec 2026: F&O to 15:45
  let ph, frac = 0, ringTxt = "", sub = "";
  if (s.phase === "PRE" || now < open)        { ph = "PRE";    frac = 0;                                ringTxt = `${mins(open - now)}m`; sub = `open 09:15`; }
  else if (now < e0)                          { ph = "PRE";    frac = (now - open) / (e0 - open);       ringTxt = `${mins(e0 - now)}m`;   sub = `entries ${w0}`; }
  else if (now < e1)                          { ph = "CTS";    frac = (now - e0) / (e1 - e0);           ringTxt = `${mins(e1 - now)}m`;   sub = `until ${w1}`; }
  else if (now < flat)                        { ph = "LATE";   frac = (now - e1) / (flat - e1);         ringTxt = `${mins(flat - now)}m`; sub = `flat by ${hhmm(flat)}`; }
  else if (s.phase === "CAS-ENTRY" || s.phase === "CAS-MATCH") { ph = "CAS"; frac = 1; ringTxt = "CAS"; sub = (s.phase === "CAS-MATCH" ? "matching" : "stocks in auction") + (s.expiry_close ? ` · expiring options ended ${s.expiry_close}` : ` · F&O to ${foClose}`); }
  else if (now < close)                       { ph = "POST";   frac = 1;                                ringTxt = `${mins(close - now)}m`; sub = s.expiry_close ? `expiring options end ${s.expiry_close}` : `F&O to ${foClose}`; }
  else                                        { ph = "CLOSED"; frac = 1;                                ringTxt = "—";                    sub = "session over"; }
  if (ph === "CTS" && e1 - now <= 15 * 60) ph = "LATE";          // last 15 min of entries: amber
  const tc = $("t-clock"), tcc = `ht ht-clock ph-${ph}`;
  if (tc.className !== tcc) tc.className = tcc;
  const chip = $("phase");
  const paused = bo.on && now >= e0 && now < e1;
  const chipTxt = paused ? "buys paused" : ({ PRE: now < open ? "pre-open" : `buys from ${w0}`, CTS: `buys until ${w1}`, LATE: now < e1 ? `last buys · until ${w1}` : "no more buys", CAS: "auction", POST: "stocks closed", CLOSED: "closed" })[ph];
  if (paused) sub = nil(bo.resume_in) ? "waiting for clean prices" : `back in ${fmt(bo.resume_in, 0)} s`;
  else if (ph === "CTS" || ph === "LATE" && now < e1 || ph === "PRE" && now >= open) sub = "";
  if (ph !== "CAS" && /^CAS/.test(s.phase || "")) sub = `CAS · ${sub}`;   // CAS test: entries run into the auction; say so
  if (chip.textContent !== chipTxt) chip.textContent = chipTxt;
  tc.title = `Engine clock · phase ${s.phase || "—"}${s.cas_test ? " (CAS test)" : ""} · buys ${w0}–${w1} · flatten ${hhmm(flat)}`;
  chip.hidden = false;
  if ($("clocksub").textContent !== sub) $("clocksub").textContent = sub;
  const off = (119.4 * (1 - clamp(isNaN(frac) ? 0 : frac, 0, 1))).toFixed(1);
  if ($("ringarc").getAttribute("stroke-dashoffset") !== off) $("ringarc").setAttribute("stroke-dashoffset", off);
  if ($("ringtxt").textContent !== ringTxt) $("ringtxt").textContent = ringTxt;
}

// ── state → page ───────────────────────────────────────────────────────────
let ENTRY_WINDOW = "09:25-15:15";
const PHASE_TXT = { "CAS-ENTRY": "Closing auction · stocks not trading · F&O open", "CAS-MATCH": "Closing auction · matching · F&O open", POST: "Cash closed · F&O open" };
const clockSecs = (s) => { const t = (s || "").slice(11).split(":").map(Number); return t.length === 3 ? t[0] * 3600 + t[1] * 60 + t[2] : 0; };

// The header's day figure while flat. An account with true-fill trades (book.acct, docs/184): the change in its cash
// after charges leads and the rule-price total sits under it, labelled. Any other book: the line it always had.
function dayPnlHtml(b) {
  const a = b && b.acct;
  if (!a) return null;
  return `<span class="${tone(a.day_rs)}" title="After charges${a.estimated ? ", part of it at a best-price estimate" : ""}. By the signal prices, before charges: ${sinr(b.pnl_rs)}.">${Number.isFinite(a.day_rs) ? sinr(a.day_rs) : "—"} today</span>`;
}
function renderDayPnl(b) {
  const d = $("daypnl"), h = dayPnlHtml(b);
  if (h === null) { put(d, `${inr(b.pnl_rs)} today, ${sgn(b.pnl_pts)} points`); d.className = tone(b.pnl_rs); d.dataset.h = ""; return; }
  if (d.dataset.h !== h) { d.innerHTML = h; d.dataset.h = h; }
  d.className = "";
}
function render(s) {
  LOT = Number.isSafeInteger(s.lot_size) && s.lot_size>0 ? s.lot_size :
    s.pos?.lots && s.pos?.qty ? s.pos.qty/s.pos.lots : null;
  try { tapeSound(s); } catch (e) { console.log(e); }      // first: the cue and the banner never wait for a panel
  renderAccounts(s); // Refresh every account row even when an unrelated painter fails.
  spin();
  const now = clockSecs(s.now);
  put($("mode"), s.mode === "live" ? "Paper · live" : s.mode === "sim" ? "Paper · sim" : "Paper · replay");
  if (!nil(s.fut_ltp)) $("fut").title = `Bid/ask midpoint (what the system trades on). Last traded: ${fmt(s.fut_ltp, 2)}`;
  renderHealth(s.health, s);
  if (s.entry_window) ENTRY_WINDOW = s.entry_window;
  renderHeader(s, now);                            // T03: spot / atm ce / atm pe / vix / atm iv / clock tiles
  const bo = s.blackout || {};
  // While data is stopped one place writes the word (checkStale): written here too, it flipped twice a second (K2-5). Before 09:15 a
  // pause is no fault and came and went all morning (K6-12). After the close a feed that still runs is not "Live" beside "closed"
  // (K2-10). A stopped recorder, frozen quotes or the slow feed mode stand in the place of "Live" (docs/194 panels 10, 246).
  const gap = !!bo.on && s.phase !== "PRE", sick = s.feed === "LIVE" && renderHealth.bad ? renderHealth.bad : "";
  const fw = { LIVE: "Live", SIM: "Simulated", REPLAY: "Replay", RECONNECTING: "Reconnecting", DEAD: "Feed down", LOGIN: "Broker login refused", CONNECTING: "Connecting", DONE: "Session over" }[s.feed] || s.feed;
  if (!isStale()) put($("feed"), gap ? fw + ` · paused${nil(bo.resume_in) ? "" : ` ${fmt(bo.resume_in, 0)} s`}` : sick || (s.feed === "LIVE" && s.phase === "CLOSED" ? "Session over" : fw));
  $("feed").classList.toggle("gap", gap || !!sick);
  $("feed").title = $("feed").textContent + (sick ? ` · ${renderHealth.line}` : "") + (bo.on ? ` · buys paused: ${bo.why || "data gap"}` : "")
    + (bo.opening_pause_s ? ` · opening recovery ${bo.opening_pause_s} s` : "")
    + ((bo.outages_today??bo.gaps_today) ? ` · ${bo.outages_today??bo.gaps_today} gap${(bo.outages_today??bo.gaps_today)>1?"s":""} today` : "");
  updateDayRange();
  // 29 Oct: before the first futures trade (pre-open) the engine falls back to Nifty spot for its own use; the
  // header must not show that spot number as "Nifty futures".
  const futTraded = s.fut_ltp > 0 || last[idOf("NIFTY|FUT")] > 0;
  if (!futTraded) {
    $("fut").textContent = "—";
    $("fut").title = "No Nifty futures trade yet today (futures open at 09:15). Until then the engine uses Nifty spot internally.";
    $("futchg").textContent = "no futures trade yet"; $("futchg").className = "q-chg";
  } else if (!nil(s.fut) && !(last[idOf("NIFTY|FUT")] > 0)) $("fut").textContent = fmt(s.fut);
  if (futTraded && !nil(s.fut_prev) && !nil(s.fut)) { const fl = last[idOf("NIFTY|FUT")], c = (fl > 0 ? fl : s.fut) - s.fut_prev; $("futchg").textContent = `${sgn(c)} (${sgn(c / s.fut_prev * 100)}%)`; $("futchg").className = "q-chg " + tone(c); }
  if (s.book && !s.pos) {
    put($("caplabel"), "Paper capital");
    put($("cap"), inr(s.book.capital));
    renderDayPnl(s.book);
  }
  if (!nil(s.fut)) { if (futBuf.length && now < futBuf[futBuf.length - 1][0]) futBuf.length = 0; refillFut(s, now); futBuf.push([now, s.fut]); while (futBuf.length && now - futBuf[0][0] > 300) futBuf.shift(); keepFut(s, now); }
  renderVerdict(s); renderLadder(s); renderPos(s, now);
  if (typeof renderVoice === "function") { try { renderVoice(s); } catch (e) { const v = $("voicecard"); if (v) { v._body = null; v.textContent = "Voice panel error: " + e.message; } } }   // voice.js (13 Nov)
  if (typeof renderCommentary === "function") renderCommentary(s, now);   // commentary.js (T09)
  // No sampled input, score, audio, history or trade event goes through
  // this visual-only queue. Do not force canvas layout before a held quote.
  if (s.pos && s.mode === 'live' && s.phase === 'CTS') {
    if (!secondaryViews.pending) {
      secondaryViews.pending = true;
      requestAnimationFrame(() => setTimeout(() => {
        secondaryViews.pending = false;
        if (S?.pos && S.mode === 'live' && S.phase === 'CTS' && !isStale()) secondaryViews(S);
      }, 0));
    }
  } else secondaryViews(s);
  renderHeavy(s); renderTrades(s); renderBooks(s); renderTape(s);
}

function secondaryViews(s) {
  paintLadderDetails(s);
  renderStraddle(s, clockSecs(s.now));
  drawTrace(s); drawOI(s); renderQuant(s);
  renderIdeas(s);
  try { renderForecast(s); } catch (e) { const g = $("fcgrid"); if (g) g.textContent = "Forecast panel error: " + e.message; }
}

const idOf = (key) => instrumentIds.get(key) ?? -1;

function isSpotMode(s) { return !!((s && s.params) || {}).spot_dc; }
function spotNow(s) {
  const id = idOf("NIFTY|SPOT");
  return [recentQuote(quotes[id], Date.now()) ? last[id] : null, s?.spot, s?.pos?.spot_now, s?.pos?.on_spot ? s.pos.fut_now : null, last[id]]
    .find(x => Number.isFinite(x) && x > 0) ?? null;
}
function spotCorners(s) {
  // D-124: the spot-breakout champion has three conditions — the break, a free swing, fresh data
  const r = s.spot_range || {}, sp = spotNow(s), p = s.params || {};
  if (nil(r.hi) || nil(r.lo) || nil(sp)) return { dir: 1, push: 0, crowd: 0, fresh: (nil(r.age) || r.age <= 5) ? 1 : 0, ep: false, closed: false, spot: true, warming: true };
  const W = Math.max(r.hi - r.lo, 1e-6), mid = (r.hi + r.lo) / 2;
  const dir = sp >= mid ? 1 : -1;
  const push = dir > 0 ? (sp - r.lo) / W : (r.hi - sp) / W;          // 1.0 = at the edge; beyond = a break
  const sl = r.swing_last, free = !(sl && sl.d === dir && (sp - sl.best) * dir <= 0);
  const fresh = (nil(r.age) || r.age <= 5) ? 1 : 0;
  return { dir, push, crowd: free ? 1 : Math.max(0.05, 1 - Math.min(1, Math.abs(sp - (sl ? sl.best : sp)) / Math.max(p.spot_trail || 12, 1))),
           fresh, ep: true, closed: push >= 1 && free && fresh >= 1, spot: true, hi: r.hi, lo: r.lo, sp, free, age: r.age };
}

function corners(s) {
  if (isSpotMode(s)) return spotCorners(s);
  const d0 = s.domino || {}, p = s.params || { m_star: 2, s_star: .5 };
  const ep = s.episode;
  const dir = ep ? ep.dir : (d0.dir || 1);
  const push = Math.max(0, (d0.z || 0) * dir) / p.m_star;
  const crowd = (dir > 0 ? d0.S_up : d0.S_dn) / p.s_star || 0;
  let fresh = 0.35;                                   // no move under way
  if (ep && !nil(s.late)) fresh = s.late < 1 ? 1 + 0.25 * (1 - s.late) : Math.max(0, 2 - s.late);
  return { dir, push, crowd, fresh, ep: !!ep, closed: push >= 1 && crowd >= 1 && ep && fresh >= 1 };
}

// council books (c20_9x and family): their exit codes and entry reasons, in words
const COUNCIL_WHY = { BE_LOCK: "Break-even floor: sold near the price paid", SL: "Premium stop −15 %", TIME: "Hold clock ran out",
  FWD_TRAIL: "Forward trail", GIVEBACK: "Give-back floor (keeps 70 % of the peak)", RAMP_LOCK: "Ramp floor", RENT_TRAIL: "Rent trail", EXP_TRAIL: "Expiry give-back trail (6 pts off the peak bid)", HALF_LOCK: "Half-of-peak floor",
  PREM_TRAIL: "Premium trail (8 % off the peak bid)", STALE_PTRAIL: "Premium trail (forward stale)", LVL_BOOK: "Booked at a level",
  PGB: "Premium give-back", EXH: "Exhaustion", RENT: "Rent too low", TP: "Take profit", COUNCIL: "Council exit" };
function councilWhy(r) {
  if (/^TIME \(council forced flat\)/.test(r || "")) return "Forced flat (council clock)";
  const w = (r || "").split(" ");
  if (w[0] !== "COUNCIL") return null;
  return COUNCIL_WHY[w[1]] || COUNCIL_WHY[(w[1] || "").split("_")[0]] || `Council: ${w.slice(1).join(" ")}`;
}
function councilEntry(r) {
  const m = /^COUNCIL (EXP|NORM) (brk|pb) v=([+-]?\d+)/.exec(r || "");
  if (!m) return null;
  const mode = m[1] === "EXP" ? "expiry mode" : "normal mode", how = m[2] === "brk" ? "broke out of its range" : "pulled back and resumed";
  return `Council book, ${mode}: the parity forward ${how} with velocity ${m[3]} pts. Entering.`;
}
function councilText(s) {
  const p = s.params || {}, r = (s.pos && s.pos.rules) || null;
  const exp = r ? r.mode === "expiry" : (s.now || "").slice(0, 10) === s.w0;
  const nums = r ? `−${fmt(r.sl_pct, 0)} % premium stop, ${fmt(r.trail_pts || 25, 0)}-pt forward trail, ${Math.round((r.hold_s || 900) / 60)}-min clock` :
    exp ? "−15 % premium stop, 25-pt forward trail, 15-min clock" : "−15 % premium stop, 40-pt forward trail (delta-scaled), 90-min clock";
  const floors = exp ? "break-even floor after +15 %, keep 70 % after +60 %, premium trail after +70 %" : "ramp floor from +15 %";
  return `Lead book ${s.champion} (council, ${exp ? "expiry" : "normal"} mode): buys the ATM/ITM option when the parity forward ${exp ? "breaks out of its 10-min range with 20 pts of velocity" : "pulls back after a 40-pt impulse and resumes"}; exits on a ${nums}; floors: ${floors}. Flat at ${exp ? "15:00" : "15:20"}.`;
}
function humanReason(r, s) {
  const ce = councilEntry(r); if (ce) return ce;
  const p = s.params || {};
  let m;
  if (!r) return "Waiting for data";
  if (/^flat: no eligible trigger\.?$/.test(r)) return "No signal qualifies yet.";
  if (r === "no episode") return "Calm. Waiting for a move to start.";
  if (r === "spot range warming") return nil(s.spot) ? "No Nifty index quote is arriving. The spot book cannot trade without it." : "Learning the 12-minute spot range. Ready about 12 minutes after the open or a restart.";
  if ((m = r.match(/^spot ([\d.]+) inside its (\d+)-min range ([\d.]+)-([\d.]+)/))) return `Nifty ${fmt(+m[1], 1)} is inside its ${m[2]}-minute range ${fmt(+m[3], 1)} – ${fmt(+m[4], 1)}. Waiting for a break either way.`;
  if ((m = r.match(/^same swing: spot must pass ([\d.]+) before another (CE|PE)/))) return `Already traded this swing. Another ${m[2]} needs Nifty past ${fmt(+m[1], 1)}.`;
  if ((m = r.match(/^spot quote (\d+) s old/))) return `The Nifty index quote is ${m[1]} s old. No entry until it is fresh.`;
  if (/^spot [\d.]+ broke its/.test(r)) return "Nifty broke its 12-minute range. Entering.";
  if (r.startsWith("KILL switch")) return "Kill switch is on (data\\KILL exists). No new entries in any book.";
  if (r.startsWith("expiry day")) return "Expiry day: " + r.replace(/^expiry day:\s*/, "") + ".";
  if (r === "in position") return "In a trade.";
  if (r.startsWith("DAILY STOP")) return "Stopped for the day: " + r.slice(12) + ".";
  if (r.startsWith("pause:")) return "Paused after three losses in a row (" + r.split(", ")[1] + ").";
  if (r.startsWith("gate regime")) return "Market regime says no: " + r.replace(/^gate regime:\s*/, "") + ".";
  if (r.startsWith("cool-down")) return "Cooling down after the last exit (" + r.split(": ")[1] + ").";
  if (r === "episode began in a data gap") return "This move started while the data was paused, so it can't be trusted. Waiting for the next one.";
  if (r.startsWith("DATA GAP")) return "Data paused: " + r.replace(/^DATA GAP:\s*/, "") + ". No entries until it is clean.";
  if (r === "outside entry window") return `Outside entry hours (${ENTRY_WINDOW.replace("-", " to ")}).`;
  if (r === "already traded this episode") return "Already traded this move. Waiting for the next one.";
  if (r === "impulse against the episode") return "Futures are pushing against the move that started.";
  if ((m = r.match(/^impulse z (-?[\d.]+) < ([\d.]+)/))) return `Push is ${m[1]} of the ${m[2]} needed.`;
  if ((m = r.match(/^synchrony ([\d.]+) < ([\d.]+)/))) return `${Math.round(m[1] * 100)}% of heavyweight weight is moving together; ${Math.round(m[2] * 100)}% needed.`;
  if ((m = r.match(/^LATE: futures already (\d+) pts/))) return `Too late: futures already ran ${m[1]} points since the move began.`;
  if ((m = r.match(/^LATE: ATM IV \+([\d.]+)/))) return `Too late: option IV already up ${m[1]} points since the move began.`;
  if ((m = r.match(/^gate (\w+): (.*)/))) return `Blocked by a learned rule (${ADV[m[1]] || m[1]}): ${m[2]}.`;
  if (/^no (CE|PE) in delta band/.test(r)) return "No contract in the right delta band right now.";
  if (/move (UP|DOWN)/.test(r)) return "All three corners met. Entering.";
  return r;
}

const ADV = { iv_late: "IV not stretched", room: "Room to the next wall", coherence: "Hero contracts agree",
              force: "Level not holding firm", episode: "Basket led the move", book: "Orders on the contract",
              premium: "Premium being bought", quiet: "Market awake", bank: "Bank Nifty agrees", event: "No event today",
              gamma_leg: "Straddle leg agrees", gex_room: "Dealer gamma allows it", regime: "Market state suits it" };

// 25 Dec: the triangle, its colour and the thirteen chips measure the 12-minute break of a book the account left in
// October. With the pair live they are taken off the page; the panel says what the two live books wait for instead.
const pairOn = (s) => s?.champion === "conductor" && s?.conductor?.policy === "pair";
function waitsHtml(v) {
  const until = v.status === "closed" ? "The market is closed" : v.buysOpen ? `Buys until ${v.buysUntil}` : v.state === "paused" || v.state === "old" ? "Buys paused" : v.buysUntil ? `Buys ${v.buysUntil <= (S?.now || "").slice(11, 16) ? "ended at" : "until"} ${v.buysUntil}` : "";
  const far = (w) => [w.side ? sideWord(w.side) : "", Number.isFinite(w.points) ? w.points > 0 ? `${fmt(w.points, 0)} points away` : "at a signal" : w.state || "", w.used === true ? "both sides done today" : w.used ? `${sideWord(w.used)} done today` : ""].filter(Boolean).join(" · ");
  return v.waits.map((w) => `<div class="wait-row"><b>${prEsc(w.name)}</b><span>${prEsc(v.status === "held" && v.src === w.src ? "in a trade" : v.status === "held" ? "after this trade is sold" : far(w) || "no reading yet")}</span>${w.text ? `<small>${prEsc(w.text.charAt(0).toUpperCase() + w.text.slice(1))}</small>` : ""}</div>`).join("") +
    `<p class="wait-foot">${prEsc(until)}${v.skippedN ? ` · ${v.skippedN} signal${v.skippedN === 1 ? "" : "s"} skipped` : " · no signal skipped today"}</p>`;
}
function renderWaits(s) {
  const box = document.querySelector?.(".vortex"), on = pairOn(s); let host = $("waits");
  if (!host && box && on) {
    host = document.createElement("div"); host.id = "waits"; host.className = "waits"; box.prepend(host);
    box.setAttribute("aria-label", "What the two live books wait for");
  }
  for (const el of [box?.querySelector?.(".v-stage"), $("verdict"), $("episode"), $("advisors")]) if (el && el.hidden !== on) el.hidden = on;
  if (host) { host.hidden = !on; if (on) host.hh = waitsHtml(window.ApexTrade.view()); }
}
function renderVerdict(s) {
  const v = $("verdict");
  if (!v) return;
  if (pairOn(s)) { put($("champ"), "The account follows these two books only."); renderRefused(s.conductor); return; }     // renderWaits() draws the rest
  const c = corners(s);
  if (s.pos) {
    put(v, `In a trade (${s.pos.strike} ${s.pos.rr}). The position is at the top of the page.`);
    v.className = "verdict quiet";
  } else {
    put(v, humanReason(s.reason, s));
    v.className = "verdict" + (c.closed ? " fire" : c.ep && Math.min(c.push, c.crowd, c.fresh) >= 0.8 ? " near" : "");
  }
  const ep = s.episode;
  $("episode").hh = ep
    ? `Move <b class="${ep.dir > 0 ? "up" : "down"}">${ep.dir > 0 ? "up" : "down"}</b>, ${fmt(ep.age, 0)} s old. ${{ "BASKET-LED": "Heavyweights moved first", "FUTURES-LED": "Futures moved first", "SINGLE-NAME": "One stock is doing it alone", "CO-FIRST": "Heavyweights and futures moved together", "FORMING": "Still forming" }[ep.type] || ep.type}${ep.first ? `, first was <b>${ep.first}</b>` : ""}; ${ep.n_cross} ${ep.n_cross === 1 ? "name" : "names"} joined. IV ${s.iv_rise === null ? "—" : sgn(s.iv_rise)} since it began.`
    : "No move under way.";
  const a = s.advisors || {}, gates = s.gates || [];
  $("advisors").hh = Object.keys(ADV).map(k => {
    const x = a[k];
    const cls = !x ? "idle" : x.veto ? "veto" : "";
    return `<li class="${cls}${gates.includes(k) ? " gate" : ""}" title="${x ? x.why.replace(/"/g, "'") : "waits for a move"}">${ADV[k]}${gates.includes(k) ? " (rule)" : ""}${x && x.veto ? ": no" : ""}</li>`;
  }).join("");
  const p = s.params || {};
  if (!p.conductor) renderRefused(null);                    // 17 Dec: another lead book on show: the account's list is hidden, not left as it was
  if (p.conductor) {
    const cd = s.conductor || {}, mem = cd.members || [];
    if (cd.parallel?.length || cd.features?.length || cd.fault) {
      put($("champ"), summitLabel(cd) + " · " +
        (cd.src ? "In a trade of: " + bookFull(cd.src) : cd.owner ? "Buying for: " + bookFull(cd.owner) : plainFlat(cd.reason)));
    } else {
      const pairs = mem.length ? mem.map(m => `${m.book}${m.rule ? " [" + m.rule + "]" : ""}`).join(", ") : "none yet";
      put($("champ"), `Conductor: one account, one position, all-in. It takes the first pool book whose trigger passes its rule and copies that book's fill and exit. Pool (${mem.length}): ${pairs}. ` +
        (cd.src ? `Holding via ${cd.src}.` : cd.owner ? `Entry pending via ${cd.owner}.` : `${plainFlat(cd.reason)}.`));
    }
    renderRefused(cd);
  } else if (p.council) $("champ").textContent = councilText(s);
  else if (isSpotMode(s)) {
    const r = s.spot_range || {}, c2 = c;
    $("champ").textContent = `Lead book ${s.champion}: buys a CALL when Nifty spot breaks above its ${Math.round(p.spot_dc / 60)}-minute high, a PUT below its low; exits ${p.spot_trail} spot points off the best. ` +
      (c2.warming ? "Range not ready yet." : `Range now ${fmt(r.lo, 1)} – ${fmt(r.hi, 1)}${c2.free ? "" : " · same swing as the last trade"}${!nil(r.age) && r.age > 5 ? ` · spot quote ${fmt(r.age, 0)} s old` : ""}.`) +
      ` ${gates.length ? "Learned rules: " + gates.map(g => ADV[g]).join(", ") + "." : "No learned rules."}`;
  } else
  $("champ").textContent = `Lead book ${s.champion}: push ≥ ${p.m_star}, together ≥ ${Math.round((p.s_star || 0) * 100)}%, stop ${p.d_star} futures points. ${gates.length ? "Learned rules: " + gates.map(g => ADV[g]).join(", ") + "." : "No learned rules yet."}`;
}

function renderLadder(s) {
  const hs = s.heroes || [];
  // Moving a highlight does not change the contracts. Keep their price
  // nodes and the latest spread intact when spot crosses a half-strike.
  const sig = hs.map(h => h.id + ":" + h.strike + h.rr).join(",") + "|" + s.w0;
  if (sig !== heroSig) {
    const by = {};
    for (const h of hs) (by[h.strike] = by[h.strike] || {})[h.rr] = h;
    const ks = Object.keys(by).map(Number).sort((a, b) => b - a);
    heroSig = sig;
    renderLadder.strikes=new Map();
    renderLadder.highlight=null;
    const box = $("lad"); box.innerHTML = "";
    for (const k in legs) delete legs[k];
    for (const k of ks) {
      for (const side of ["CE", "K", "PE"]) {
        const el = document.createElement("div");
        if (side === "K") {
          renderLadder.strikes.set(k,el);
          el.textContent = k; box.appendChild(el); continue;
        }
        const h = by[k][side];
        el.className = "leg " + side.toLowerCase();
        el.innerHTML = `<div class="px">—<small></small></div><div class="tug"><i></i></div><div class="meta"></div><div class="meta ord"></div>`;
        box.appendChild(el);
        if (h) {
          const px = el.querySelector(".px");
          legs[h.id] = { el, px, ba: px.querySelector("small"), tug: el.querySelector(".tug i"), meta: el.querySelector(".meta"), ord: el.querySelector(".ord") };
          if (last[h.id] !== undefined) px.firstChild.nodeValue = fmt(last[h.id]);
        }
      }
    }
  }
  const highlight = [ATM.strike,ATM.ce,ATM.model].join("|");
  if (highlight !== renderLadder.highlight) {
    for (const [k,el] of renderLadder.strikes) {
      const spot=k===ATM.strike && ATM.ce>=0, model=k===ATM.model;
      el.className="k"+(spot?" atm":"")+(model?" model-atm":"");
      el.title=spot&&model?"Spot and model ATM":spot?"Spot ATM":model?"Model ATM":"Strike";
    }
    renderLadder.highlight=highlight;
  }
  for (const h of hs) {
    const L=legs[h.id];
    if (L) L.el.classList.toggle("held", exactOption(s,h.id,h.strike,h.rr));
  }
}

// Only descriptive cells of the lower ladder move out of the held-price
// path. Quote storage, high/low tracking and contract identity stay synchronous.
function paintLadderDetails(s) {
  for (const h of s.heroes || []) {
    const L = legs[h.id]; if (!L) continue;
    const b = h.sb, a = h.ss;
    const sized = Number.isFinite(b) && Number.isFinite(a) && b >= 0 && a >= 0 && b + a > 0;
    L.tug.parentElement.style.visibility = sized ? "" : "hidden";
    if (sized) L.tug.style.width = (b / (b + a) * 100) + "%";
    L.meta.hh = `<span>Δ <b>${fmt(h.delta, 2)}</b> IV <b>${fmt(h.iv, 1)}</b></span><span>${nil(h.vol_s) ? "—" : fmt(h.vol_s / 1000, 1) + "k/s"}</span><span title="Change in open interest over the readings kept: up to 31 minutes, less after a restart">OI, up to 31 min <b class="${tone(h.oi_chg)}">${nil(h.oi_chg) ? "—" : sgn(h.oi_chg / 1000, 0) + "k"}</b></span><span class="c-${h.cls_s}" title="Ask-side quantity · ${h.cls_s}">${SH[h.cls_s] || "—"}</span>`;
    const oppO = h.rr === "CE" ? h.cls_so : h.cls_bo;
    const leadCls = h.lead >= 0.3 ? "up" : h.lead <= -0.3 ? "down" : "mist";
    L.ord.hh = `<span title="Resting orders · bid vs ask">orders <b>${fmt(h.sbo, 0)}</b> v <b>${fmt(h.sso, 0)}</b></span><span class="c-${oppO}" title="Change in resting order count">${h.rr === "CE" ? "ask" : "bid"} orders ${SH[oppO] || "—"}</span><span class="${leadCls}" title="does this contract's book lead its price? (−1 to +1)">book→px ${sgn(h.lead, 2)}</span>`;
    L.el.classList.toggle("hot", (h.run_up || 0) >= 0.3);
  }
  const st = atmReading(s).st;
  $("expiry").hh = `expiry ${s.w0 || "—"}, spot ATM ${ATM.strike ?? "—"} · model ATM ${ATM.model ?? "—"} · model straddle <b>${fmt(st.px, 1)}</b>${st.vwap ? ` vs VWAP ${fmt(st.vwap, 1)} <b class="${/EXPAND|ABOVE/.test(st.state) ? "up" : "down"}">${(st.state || "").toLowerCase()}</b>` : ""} · together up ${pct(s.K_up)} down ${pct(s.K_dn)}`;
}
const SH = { "REFILLING": "refill", "HOLDING": "hold", "DRAIN-SLOW": "drain", "DRAIN-FAST": "drain fast", "PULLED": "pulled" };
const pct = (x) => nil(x) ? "—" : Math.round(x * 100) + "%";

// ── the position band (design council RESOLVED.md; v2 per T04) ─────────────
// One full-width band under the sticky bar. Flat: one quiet mist line. Open: the loudest thing on
// the page (56 px P&L with a glow, stop rail, premium path, ten tiles). Exit: a 60 s receipt.
// One data-state drives one colour variable: fresh ice, profit green, loss red, locked gold,
// near-stop amber, pending violet, stale mist. Display only, no trading logic.
const sinr = (x) => nil(x) ? "—" : (x > 0 && Math.round(x) ? "+" : "") + inr(x);
// 25 Dec (owner's screen): results are whole rupees everywhere, the exact figure is the tooltip. Option prices keep their paise.
const wholeRs = (x) => String(x ?? "").replace(/₹([+\-−]?)([\d,]+\.\d+)/g, (m, sign, n) => `₹${sign}${Math.round(+n.replace(/,/g, "")).toLocaleString("en-IN")}`);
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const dmy = (d) => { const m = /^(\d{4})-(\d\d)-(\d\d)/.exec(d || ""); return m ? `${+m[3]} ${MON[+m[2] - 1]}` : (d || "—"); };
const dur = (s0) => { const s = Math.round(s0); return (nil(s0) || isNaN(s) || s < 0) ? "—" : s < 60 ? `${s}s` : s < 3600 ? `${Math.floor(s / 60)}m ${String(s % 60).padStart(2, "0")}s` : `${Math.floor(s / 3600)}h ${String(Math.floor(s % 3600 / 60)).padStart(2, "0")}m`; };
const code = (r) => { const w = (r || "").split(" "); return w[0] === "COUNCIL" && w[1] ? w[1] : w[0]; };
// 23 Dec (docs/187): the engine's own reason ("CE: 173-pt impulse 25242.6 -> ...") is for the tooltip. The page says what
// the book does; an unknown book says nothing here, it is named beside this text anyway.
const PLAIN_WHY = { apex_edge: "bought a pullback after a strong move", spot_orb45: "bought a break of the first 45 minutes' range",
  ts_c20_9y: "followed the Leader's signal", noise_brk: "bought a break out of the day's usual range" };
const plainFlat = (r) => { const t = String(r || "").trim(); return !t || /^flat: no eligible trigger\.?$/.test(t) ? "Flat, no signal qualifies yet" :
  t === "flat: data blackout" ? "Flat, prices are stopped or just back" :
  t.replace(/^flat: (ts_c20_9y|spot_orb45|apex_edge|noise_brk|spot_pb45)\b/, (_, b) => `Flat, ${REF_BOOK[b]}:`).replace(/^flat: /, "Flat, "); };
const plainWhy = (r) => councilWhy(r) || ({ TRAIL: "Trailing stop", STOP: "Stop loss" }[r] || (r || "").replace(/^TRAIL \(locked ([+\d]+) % at (\d\d:\d\d):\d\d\)/, "Trailing stop · locked $1 % at $2").replace(/^STOP \(locked ([+\d]+) % at (\d\d:\d\d):\d\d\)/, "Stop · locked $1 % at $2").replace(/^LOCK \(([\d.]+) fell ([\d.]+) % from best ([\d.]+); armed ([+\d]+) % at (\d\d:\d\d):\d\d\)/, "Profit lock · $2 % off the best $3").replace(/^STOP \(futures: spot quote (\d+) s old\)/, "Stop on futures · index frozen $1 s").replace("THESIS-VOID (synchrony flipped)", "Heavyweights turned against it").replace(/TIME \((\d\d:\d\d) flatten\)/, "$1 close").replace("TIME (0DTE 15:00)", "Expiry-day 15:00 close").replace(/^BOOK at (\S+).*/, "Booked at level $1").replace(/^BOOK \(.*/, "Sellers refilled").replace(/^STOP \((?:filler )?premium -([\d.]+) %(?:, hard stop.*)?\)/, "Stop loss · $1 % under the entry").replace(/^TARGET \((?:filler )?premium \+([\d.]+) %\)/, "Target reached · $1 % over the entry").replace(/^TIME \(max hold (\d+) min\)/, "Time limit · held $1 minutes").replace(/^TIME \((\d\d:\d\d) book flatten\)/, "$1 close").replace(/^FLOOR \(\+([\d.]+) % after \+([\d.]+) %\)/, "Profit floor · fell back to $1 % after $2 %"));
const isStale = () => document.body.classList.contains("stale");
let futId = -1, receipt = null, prevHad = null, bandMode = "";
const tz = { cur: "", cand: "", since: 0 };          // P&L tone with hysteresis (D4): 3 s beyond ±0.5 pt
let LOT = null;  // engine-published lot size or the actual position ratio
const E = {};                                        // cached element refs of the open template (bindBand)
const st = { state: "", nearSince: 0, nearOff: 0, peakSeen: -1e9, bestSeen: -1e9, bestPx: -1e9, rail: null };   // band state machine (view only)
const hm = (s) => { const t = (s || "").split(":").map(Number); return t.length >= 2 ? t[0] * 3600 + t[1] * 60 + (t[2] || 0) : 0; };
const mmss = (s) => s <= 0 ? "now" : s < 3600 ? `${Math.floor(s / 60)}m ${String(Math.floor(s % 60)).padStart(2, "0")}s` : `${Math.floor(s / 3600)}h ${String(Math.floor(s % 3600 / 60)).padStart(2, "0")}m`;
const put = (el, txt) => { if (el && el.textContent !== txt) el.textContent = txt; };
const pop = (el) => { if (!el || RM.matches) return; el.classList.remove("pop"); void el.offsetWidth; el.classList.add("pop"); };
function futNow(s) {
  if (!INST[futId] || INST[futId].key !== "NIFTY|FUT") futId = idOf("NIFTY|FUT");
  return last[futId] ?? (s && s.pos && s.pos.fut_now) ?? (s && s.fut);
}
function setBand(mode, html) {
  const band = $("posband"), box = $("pos");
  if (bandMode !== mode || box.dataset.h !== html) { box.innerHTML = html; box.dataset.h = html; }
  bandMode = mode;
  band.classList.toggle("is-flat", mode === "flat");
  band.classList.toggle("is-receipt", mode === "receipt");
  band.classList.toggle("is-open", mode === "open");
  if (mode !== "open") band.classList.remove("t-up", "t-down", "near");
}
function announce(t) { $("posann").textContent = t; }
function pulseBand() {
  const band = $("posband"), cls = RM.matches ? "enter-rm" : "enter";
  band.classList.remove("enter", "enter-rm"); void band.offsetWidth; band.classList.add(cls);
  clearTimeout(band._t); band._t = setTimeout(() => band.classList.remove(cls), RM.matches ? 5000 : 1300);
}

// ── 21 Nov (100-Agent Council): Live Holding Status & Guidance ───────────────
function getClientLiveStatus(p, ltp, ret, bestRet) {
  const cv = p.conviction || {};
  const r = p.rules || {};
  const par = (typeof S !== "undefined" && S && S.params) || {};
  // docs/186 A2: on a true-fill trade these % are on the rule price, not the account's money: say so
  const tf = acctOf(p, true) !== null, rt = tf ? "RULE · " : "", og = tf ? "Rule-price gain" : "Open gain";
  const hasFl = !nil(r.floor_px);
  const flTxt = hasFl ? `₹${fmt(r.floor_px)}` : "active floor";
  const flGain = (hasFl && p.entry) ? ((r.floor_px - p.entry) / p.entry) * 100 : null;
  const flGainTxt = flGain !== null ? ` (${flGain >= 0 ? "+" : ""}${fmt(flGain, 1)}%)` : "";
  const fk = r.floor_kind || "";
  if (fk === "STALL_LOCK") {
    return { tag: "MOMENTUM STALLED", tone: "amber", msg: `Momentum stalled at peak +${fmt(bestRet, 1)}%. Gross trigger ${flTxt}${flGainTxt}. Execution can differ.` };
  }
  if (fk === "RUNNER_LOCK" || fk === "GIVEBACK") {
    return { tag: fk === "RUNNER_LOCK" ? "RUNNER TRAILING ACTIVE" : "GIVEBACK FLOOR ARMED", tone: "green", msg: `Profit retention armed! Peak gain: +${fmt(bestRet, 1)}%. Trailing bid floor ${flTxt}${flGainTxt}.` };
  }
  if (fk === "RAMP_LOCK") {
    return { tag: `RAMP FLOOR ARMED${flGainTxt}`, tone: "green", msg: `Progressive ramp floor active at ${flTxt}${flGainTxt} (peak +${fmt(bestRet, 1)}%).` };
  }
  if (fk === "BREAKEVEN" || fk === "BE_LOCK" || fk === "HALF_LOCK") {
    return { tag: `BREAKEVEN TRIGGER${flGainTxt}`, tone: "cyan", msg: `Gross trigger ${flTxt}${flGainTxt}. Fees and slippage can leave a loss.` };
  }
  if (fk === "EARLY_CUSHION") {
    return { tag: `EARLY CUSHION ARMED${flGainTxt}`, tone: "cyan", msg: `Gross trigger ${flTxt}${flGainTxt}. Fees, spread and delayed fills can leave a loss.` };
  }
  if (fk) {
    return { tag: `${String(fk).replace(/_/g, " ")} ARMED`, tone: "cyan", msg: `Strategy floor active at ${flTxt}${flGainTxt}.` };
  }
  if (ret >= 20.0) {
    return { tag: `${rt}IN PROFIT (+${fmt(ret, 1)}%)`, tone: "green", msg: `${og} +${fmt(ret, 1)}% (peak +${fmt(bestRet, 1)}%). Monitoring — no strategy floor armed.` };
  }
  if (ret >= 8.0) {
    return { tag: `${rt}GAINING (+${fmt(ret, 1)}%)`, tone: "cyan", msg: `${og} +${fmt(ret, 1)}% (peak +${fmt(bestRet, 1)}%). Monitoring — no breakeven floor armed by strategy.` };
  }
  if (ret >= 4.5) {
    return { tag: `${rt}POSITIVE (+${fmt(ret, 1)}%)`, tone: "cyan", msg: `${og} +${fmt(ret, 1)}% (peak +${fmt(bestRet, 1)}%). Monitoring — no early cushion armed by strategy.` };
  }
  const slPct = !nil(r.sl_pct) ? Number(r.sl_pct) : (!nil(par.fill_stop) ? Number(par.fill_stop) : (!nil(par.prem_hard_stop) ? Number(par.prem_hard_stop) : (!nil(par.prem_stop) ? Number(par.prem_stop) : 0)));
  const dangerThr = slPct > 0 ? -Math.max(5.0, slPct * 0.67) : -10.0;
  if (ret <= dangerThr) {
    return { tag: rt + "STOP DANGER ZONE", tone: "red", msg: slPct > 0 ? `Approaching configured stop at −${fmt(slPct, 1)}%. ${tf ? "Rule-price loss" : "Loss"} is currently ${fmt(ret, 1)}%.` : `Drawdown warning: ${tf ? "rule-price loss" : "open loss"} is currently ${fmt(ret, 1)}%.` };
  }
  return { tag: "FRESH ENTRY", tone: "neutral", msg: cv.guidance_detail || "Monitoring position." };
}

// The source explanation and the conductor defaults can describe different exits.
// 23 Dec: the opening-range book has a stop that never moves (paper.py D-141). It must not be drawn as a trail.
const fixedStop = (p) => p.src==="spot_orb45" && !!p.on_spot;
function effectivePlan(p) {
  if (p.rules?.book === "council" || !p.exit_plan) return "";
  const stop=p.premium_stop_pct, target=p.premium_target_pct;
  if (p.fill) return "Retest filler · premium bracket";
  if (p.exit_plan==="premium" || Number.isFinite(target)) {
    return "Premium plan" + (Number.isFinite(stop) ? " · stop −"+fmt(Math.abs(stop),1)+"%" : "") +
      (Number.isFinite(target) ? " · target +"+fmt(target,1)+"%" : "") + " · last price";
  }
  if (fixedStop(p)) return "Opening range" + (Number.isFinite(p.hard_stop_pct) ? " · option −"+fmt(p.hard_stop_pct,0)+"%" : "") + " · far edge of the range" +
    (Number.isFinite(p.target_spot) ? " · target Nifty "+fmt(p.target_spot,0) : "") + (p.lock_pct>0 ? " · lock from +"+fmt(p.lock_pct,0)+"%" : "") + (p.time_exit ? " · "+p.time_exit : "");
  if (p.exit_plan==="structure" || p.on_spot)
    return p.on_spot ? "Spot trail" + (Number.isFinite(p.d_star) ? " · "+fmt(p.d_star,1)+" pts" : "") : "Structure exits";
  return "";
}
function ratchetMapHtml(p, s) {
  const plan=p.exit_plan && effectivePlan(p);
  if (plan) return '<span class="map-step active">'+prEsc(plan)+'</span>';
  const r = p.rules || {};
  const par = (s && s.params) || {};
  const slPct = !nil(r.sl_pct) ? r.sl_pct : (!nil(par.fill_stop) ? par.fill_stop : (!nil(par.prem_hard_stop) ? par.prem_hard_stop : (!nil(par.prem_stop) ? par.prem_stop : null)));
  const stepSl = slPct !== null ? `Stop −${fmt(slPct, 0)}%` : (!nil(par.spot_trail) ? `Spot trail −${fmt(par.spot_trail, 0)} pts` : "Strategy Stop");
  const steps = [`<span class="map-step active" id="stepsl">${stepSl}</span>`];
  if (!nil(par.be_early_arm_pct)) {
    steps.push(`<span class="map-step" id="stepcushion">Cushion +${fmt(par.be_early_arm_pct, 1)}% (+${fmt(par.be_early_floor_pct ?? 0.5, 1)}% floor)</span>`);
  }
  const beArm = !nil(r.be_arm_pct) ? r.be_arm_pct : (!nil(par.be_arm_pct) ? par.be_arm_pct : null);
  if (beArm !== null) {
    const fl = !nil(par.be_floor_pct) ? ` (+${fmt(par.be_floor_pct, 1)}% floor)` : "";
    steps.push(`<span class="map-step" id="stepbe">Breakeven +${fmt(beArm, 1)}%${fl}</span>`);
  }
  if (!nil(r.gb_arm_pct)) {
    steps.push(`<span class="map-step" id="steprunner">Giveback +${fmt(r.gb_arm_pct, 0)}%</span>`);
  } else if (!nil(par.gt_arm_pct)) {
    steps.push(`<span class="map-step" id="steprunner">Gain trail +${fmt(par.gt_arm_pct, 0)}%</span>`);
  } else if (!nil(par.prem_tgt)) {
    steps.push(`<span class="map-step" id="steprunner">Target +${fmt(par.prem_tgt, 0)}%</span>`);
  } else if (!nil(par.fill_tgt)) {
    steps.push(`<span class="map-step" id="steprunner">Target +${fmt(par.fill_tgt, 0)}%</span>`);
  } else if (!nil(par.lock_pct) && par.lock_pct > 0) {
    steps.push(`<span class="map-step" id="steprunner">Profit lock +${fmt(par.lock_pct, 0)}%</span>`);
  } else if (beArm !== null) {
    steps.push(`<span class="map-step" id="steprunner">Runner +20%+</span>`);
  } else {
    steps.push(`<span class="map-step">No early BE floor</span>`);
  }
  return steps.join('<i class="arr">→</i>');
}

// ── template ────────────────────────────────────────────────────────────────
// The race, set at entry: [label, chance in 100] for touch, target first, stop first. Where the counted correction
// exists (chips_checked, docs/130) the corrected chance is the one shown, as before; the card's own figures go to the
// tooltip and the fold. "Neither" is what is left of 100.
function prRace(cv) {
  const raw = cv.chips, ck = cv.chips_checked && cv.chips_checked.chips;
  if (!raw || raw.length !== 3) return null;
  const c = (i) => (ck && ck[i]) ? ck[i] : raw[i];
  const touch = c(0), tgt = c(1), stop = c(2);
  if (nil(tgt[1]) || nil(stop[1])) return null;
  const s = Number(stop[1]), t = Number(tgt[1]);
  if (![s,t].every(Number.isFinite) || s < 0 || t < 0 || s + t > 100 ||
      (!nil(touch[1]) && !(Number(touch[1]) >= t && Number(touch[1]) <= 100))) return null;
  return { touch, tgt, stop, s, t, none: Math.max(0, 100 - s - t), checked: !!ck };
}
function prRaceBasis(cv, race) {
  const k = cv.chips_checked;
  if (race.checked) return `Corrected on <b>${prInt(k.n)} taped trades</b>${nil(k.days) ? "" : `, ${prInt(k.days)} days`}`;
  if (cv.probability_status === "first_passage_v3") return "Base rate from <b>two years of history</b>, not yet corrected on taped trades";
  if (cv.probability_status === "first_passage_v3_shown") return "Base rate from <b>two years of history</b>, if held to the stop or the flatten";
  return "A rough guide: this entry is outside what the history covered";
}
// Index points from entry to the target, and back to the stop: the reach card's own (delta and gamma at entry).
function prDist(cv) {
  const need = (cv.reach && cv.reach.need) || {};
  const a = !nil(need["20"]) ? need["20"] : cv.premium_plan?.required_underlying_points?.["20"]?.["0.0"];
  if (nil(a) || !(a > 0)) return null;
  const b = (!nil(need.stop) && need.stop > 0) ? Number(need.stop) : null;
  const lo = b === null ? Number(a) * 0.25 : b;                    // no stop distance: a quarter of the way shown behind entry
  return { a: Number(a), b, lo, e: lo / (lo + Number(a)) * 100, card: !nil(need["20"]) };
}
function prGaugeSvg(v) {
  const x = v === null ? 0 : clamp(v, 0, 100), arc = "M16 100 A84 84 0 0 1 184 100";
  return `<svg class="pg-svg" viewBox="0 0 200 108" aria-hidden="true" focusable="false">
          <defs><linearGradient id="pgGrad" gradientUnits="userSpaceOnUse" x1="16" y1="0" x2="184" y2="0"><stop offset="0" class="pg-s0"/><stop offset=".5" class="pg-s1"/><stop offset="1" class="pg-s2"/></linearGradient></defs>
          <path class="pg-track" d="${arc}" pathLength="100"/>
          <path class="pg-scale" d="${arc}" pathLength="100"/>
          <path class="pg-val" id="hudarc" d="${arc}" pathLength="100" style="stroke-dasharray:${x} 100"/>
          <line class="pg-even" x1="100" y1="2" x2="100" y2="7"/>
          <g class="pg-needle" id="hudneedle" style="transform:rotate(${x * 1.8}deg)"><circle cx="16" cy="100" r="5.5"/></g>
        </svg>`;
}
// Reuse the history and evidence panels while the estimate stays in one band.
function refreshNet(el, p) {
  const w = p.win_chance || {};
  if (w.method !== "summit_net_v1" || w.source !== "held estimate" || !Number.isFinite(w.p)) {
    el._held = null;
    el.hh = netMarkup(p);
    return;
  }
  const key = JSON.stringify([w.book_p, w.paid, w.band, w.trades, w.days, w.last]);
  if (el._held !== key) {
    el.hh = netMarkup(p);
    el._held = key;
    return;
  }
  put(el.querySelector(".netHeadline strong"), netPercent(w.p));
  el.querySelector(".netScale").style.setProperty("--val", w.p + "%");
  put(el.querySelector(".netChange"), netChange({...w, src: p.src}));
  put(el.querySelector(".netBid"), "₹" + fmt(w.bid, 2));
  const gain = el.querySelector(".netGain");
  gain.className = "netGain " + tone(w.gain_pct);
  put(gain, sgn(w.gain_pct, 2) + "%");
  put(el.querySelector(".netAge"), netAge(w));
}
const netPercent = x => x < 1 ? "<1%" : x > 99 ? ">99%" : fmt(x, 0) + "%";
// 23 Dec: basis "pair" = the number is a COUNT of the pair's own past trades (apex/engine/summit_odds.py chance()).
const netOwn = w => w?.basis === "pair";
const netDay = d => /^\d{4}-\d\d-\d\d$/.test(d || "") ? dmy(d) : d || "date unknown";
const netChange = w => netOwn(w) ? `Pair's own record to ${netDay(w.last)} · ${REF_BOOK[w.src] || w.src || "this book"} overall ${w.book_won ?? "—"} of ${w.book_n ?? "—"}` : `Exits + Pressure · base ${netPercent(w.book_p)} · 60s switch · ${w.last || "date unknown"}`;
const netAge = w => `Held ${dur(w.held_s)} · quote age ${fmt(w.age,1)}s${w.clipped ? " · model input capped" : ""}`;
// 24 Dec: the live account is the pair (it takes each signal of its two books as given). The old account's words must not describe it.
const pairLive = () => typeof S !== "undefined" && S?.conductor?.policy === "pair";
function netOwnMarkup(p, w) {
  const b = w.band, ok = w.method === "summit_net_v1" && Number.isFinite(w.p), held = ok && w.source === "held estimate" && !!b;
  const some = ok && (held || w.source === "entry reference"), ago = prEsc(netChange({...w, src: p.src}));
  const count = held ? `${b.won} of ${b.n} of these two books' own trades, ${b.days} days` :
    some ? `${w.book_won} of ${w.book_n} trades of this book ended in profit` : prEsc(w.reason || "Waiting for a reading");
  return `<div class="netHero" title="A count of past trades, not a forecast of this one.">
      <div class="netLabel">Trades like this that ended in profit</div>
      <div class="netHeadline"><strong>${some ? prEsc(netPercent(w.p)) : "—"}</strong><span>${held ? "Counted" : some ? "First minute" : "Unavailable"}</span></div>
      ${some ? `<div class="netScale" aria-hidden="true" style="--base:${w.book_p}%;--val:${w.p}%"><i></i></div>` : ""}
      <div class="netCount">${count}</div>${some && w.earlier?.n ? `<div class="netEarlier" title="Before this book was picked: ${prEsc(w.earlier.first)} to ${prEsc(w.earlier.last)}, rebuilt from real one-minute option prices, not live trades.">${prEsc(REF_BOOK[p.src] || "This book")}, two earlier years rebuilt: ${w.earlier.won} of ${w.earlier.n}</div>` : ""}${held ? `<div class="netChange">${ago}</div>` : ""}</div>
    <div>${held ? `<div class="netLabel">Premium movement</div><div class="netMetric">₹${fmt(w.paid, 2)} <span>→</span> <b class="netBid">₹${fmt(w.bid, 2)}</b></div>
      <div>Entry ask to current bid · <b class="netGain ${tone(w.gain_pct)}">${sgn(w.gain_pct, 2)}%</b> before fees</div><div class="netAge">${netAge(w)}</div>` :
      `<div class="netLabel">Next reading</div><div>${some ? "After the first minute, by how far the premium has moved." : /30-minute/.test(w.reason || "") ? "Trades held longer than 30 minutes were not counted." : /too few/.test(w.reason || "") ? "Needs more past trades like this." : "Needs a fresh bid for this option."}</div>`}</div>
    <div>${held ? `<div class="netLabel">Likely range</div><div class="netMetric">${fmt(b.low,0)}–${fmt(b.high,0)}%</div>
      <div class="netRange" aria-hidden="true" style="--low:${b.low}%;--high:${b.high}%;--result:${b.happened}%"><i></i></div>` :
      `<div class="netLabel">Pair's own record</div><div class="netMetric">${w.trades ?? "—"} <span>trades ·</span> ${w.days ?? "—"} <span>days</span></div>${w.last ? `<div>to ${prEsc(netDay(w.last))}</div>` : ""}`}</div>`;
}
function netMarkup(p) {
  if (netOwn(p.win_chance)) return netOwnMarkup(p, p.win_chance);
  const w = p.win_chance || {}, b = w.band;
  const available = w.method === "summit_net_v1" && Number.isFinite(w.p);
  const held = available && w.source === "held estimate";
  const kind = !available ? "Unavailable" : held ? "Top bid · size unchecked" : "Historical base";
  const note = !available ? prEsc(w.reason || "Waiting for a reading") :
    held ? prEsc(netChange(w)) : "First minute · Exits + Pressure · "+prEsc(w.last || "date unknown");
  const metrics = !available ? "No current estimate" :
    held ? `₹${fmt(w.paid, 2)} <span>→</span> <b class="netBid">₹${fmt(w.bid, 2)}</b>` : `${w.book_won} <span>of</span> ${w.book_n} <span>profitable</span>`;
  const evidence = held ? `Entry ask to current bid · <b class="netGain ${tone(w.gain_pct)}">${sgn(w.gain_pct, 2)}%</b> before fees` :
    available ? "Source results after estimated costs" : "Last traded price cannot substitute for a bid.";
  const time = held ? netAge(w) :
    available ? "At 60s the model changes. The estimate can jump without a price move." : "Estimate window · 1 to 30 minutes";
  const history = held && b ? `
      <div class="netLabel">History for ${b.lo}–${b.hi}% estimates</div>
      <div class="netMetric">${fmt(b.happened,1)}% <span>finished profitable</span></div>
      <div class="netRange" aria-hidden="true" style="--low:${b.low}%;--high:${b.high}%;--result:${b.happened}%"><i></i></div>
      <div>90% range ${fmt(b.low,0)}–${fmt(b.high,0)}% · ${b.n} trades on ${b.days} days</div>` :
      `<div class="netLabel">Reference sample</div><div class="netMetric">${w.trades ?? "—"} <span>trades ·</span> ${w.days ?? "—"} <span>days</span></div>
      <div>Exits + Pressure · paper replay</div><div>${pairLive() ? "The pair account has no record of its own yet." : "Advanced Entry still needs its own results."}</div>`;
  return `<div class="netHero" title="Experimental historical reference. The method changes at one minute.">
      <div class="netLabel">Historical net win · best bids and offers</div>
      <div class="netHeadline"><strong>${available ? prEsc(netPercent(w.p)) : "—"}</strong><span>${kind}</span></div>
      ${available ? `<div class="netScale" aria-hidden="true" style="--base:${w.book_p}%;--val:${w.p}%"><i></i></div>` : ""}
      <div class="netChange">${note}</div></div>
    <div><div class="netLabel">${held ? "Premium movement" : "Source evidence"}</div><div class="netMetric">${metrics}</div>
      <div>${evidence}</div><div class="netAge">${time}</div></div>
    <div>${history}</div>`;
}

function netHud(p, w, raceHtml, distHtml) {
  const own = netOwn(w), e = p.entry_model || {}, plain = pairLive() && !p.entry_model;
  const action = plain ? "Signal taken as given" : e.action === "fallback" ? "Entry check incomplete" : e.action === "keep" ? "Entry accepted" : "Entry check";
  const source = REF_BOOK[p.src] || p.src || "Source unknown";
  const plan = ({source:"source exits",premium:"premium exits",structure:"structure exits"})[p.exit_plan];
  const breakdown = Number.isFinite(e.reached) && Number.isFinite(e.paths) ?
    `<p>At the trigger, ${e.backing} market signals supported the trade and ${e.against} opposed it. These use available one-minute returns from Bank Nifty futures, Fin Nifty spot and the weighted cash basket. Conductor book positions are separate. In ${e.paths} completed three-minute scenarios, ${e.cleared} covered estimated costs and ${e.reached} reached +3% before −3%. A brief recovery can happen even with zero drift. These counts do not predict profit at exit.</p>` : "";
  const why = plain ? "This account has no entry check of its own." : e.action === "fallback" ? `Summit rules applied · ${e.why || "missing data"}` :
    e.protected && e.backing >= 2 ? "At least two market signals supported the move." :
    e.protected ? "The bid advanced or the opposite premium retreated as the index moved in favour." :
    e.action === "keep" ? "The conditions for declining this entry did not all occur together." :
    (e.why || "No recorded assessment");
  const proof = w.validated ? `<p>Earlier days only in each test. Across ${w.validated} held trades on ${w.tested_days} days, mean squared probability error was ${fmt(w.brier,3)} vs ${fmt(w.brier_flat,3)} for the pooled rate. Lower is better. The previous model did better at 60 seconds. This estimate uses an older exit policy and costs. At one minute the method changes even if the price is flat.</p>` : "";
  return `<div class="pb-hud netHud">
    <div class="netPause">Feed paused · waiting for fresh data</div>
    <div id="netForecast">${netMarkup(p)}</div>
    <div class="netDecision"><b>${action}</b> ${prEsc(why)}
      <span>${prEsc(source)}${plan ? " · "+plan : ""}</span></div>
    <details class="netDetail">
      <summary>How to read this estimate${own ? "" : " · based on Exits + Pressure history"}</summary>
      ${own ? `<p>It is a count of past trades, not a forecast of this one. It moves in five steps, so a small price move can change it at once. Most of those trades were already used to choose these two books, so expect it to be a little kind.</p>` : `${breakdown}
      <p>This replay estimate uses best bids and offers and modelled charges. It assumes full size at those prices. The method changes at 60 seconds, which can move the estimate even on a flat bid. The history comes from Exits + Pressure${w.last ? " through " + prEsc(w.last) : ""}. ${pairLive() ? "The pair account takes other trades" : "Advanced Entry changes which trades qualify"}, so actual outcomes may differ. This estimate never triggers a trade.</p>
      <p>For the first minute the source record (${w.book_won ?? "—"} wins from ${w.book_n ?? "—"}) is blended with 20 trades at the overall win rate. The thin tick marks this reference. After one minute the model uses the source, time held, expiry day and bid movement from the entry ask. Moves are capped at −12% and +20% for this calculation.</p>
      <p>The history bar shows the weighted share that finished profitable in a similar forecast range. The 90% range measures uncertainty in that historical rate by resampling days. It does not predict the return on this trade.</p>${proof}`}
    </details>
    <details class="netDetail">
      <summary>Entry scenarios · separate from exits</summary>
      <div class="netTargets"><div class="hud-mid">${raceHtml}</div><div class="hud-right">${distHtml}</div></div>
    </details>
    <div class="hud-ratchet-map" id="hudratchetmap">${ratchetMapHtml(p, typeof S !== "undefined" ? S : null)}</div>
  </div>`;
}

function probHud(p) {
  const cv = p.conviction || {}, rc = cv.reach || {}, w = p.win_chance || null, v = winShown(w);
  const ls = p.live_status || getClientLiveStatus(p, p.entry, 0, 0);
  const race = prRace(cv), dist = prDist(cv);
  const tgtPct = "+20 %";

  // 1. the hero
  const heroHtml = `
      <div class="hud-left">
        <div class="pr-head"><span class="hud-subhead">Ends in profit</span><span class="pr-when live">now</span></div>
        <div class="pg" id="hudgauge" data-tone="${prTone(v)}" data-n="${v === null ? "" : Math.round(v)}" title="${prEsc(winTitle(w))}">
          ${prGaugeSvg(v)}
          <div class="pg-read"><b class="pg-n" id="hudwinp">${v === null ? "—" : fmt(v, 0)}</b><span class="pg-of">in 100</span></div>
          <span class="hud-badge" id="hudbadge">${winBadge(w)}</span>
        </div>
        <div class="pg-ends" aria-hidden="true"><span>0</span><span>100</span></div>
        <div class="hud-win" id="hudwin">${v === null ? `<span class="pr-basis">Not counted for this book: the table covers the four counted books, not the filler</span>` : winLine(w)}</div>
      </div>`;

  // 2. the race
  let raceHtml;
  if (race) {
    const card = (nil(rc.p_stop_first) || !rc.p) ? "" : `The card as written at entry: stop first ${fmt(rc.p_stop_first, 0)}, target first ${fmt(rc.p["20"], 0)}, the clock ${fmt(rc.p_clock, 0)} in 100. `;
    const tip = `${card}${race.checked ? "Shown here: the same chances after the correction counted on taped trades. " : ""}The middle is what is left of 100: neither the stop nor the target comes.`;
    raceHtml = `
        <div class="tug" id="hudtug" role="img" title="${prEsc(tip)}" aria-label="${prEsc(`${prLbl(race.stop[0])} ${fmt(race.s, 0)} in 100, neither ${fmt(race.none, 0)} in 100, ${race.tgt[0]} ${fmt(race.t, 0)} in 100`)}">
          <div class="tug-seg stop" style="flex-grow:${Math.max(race.s, 1)}"><b id="hudp30">${fmt(race.s, 0)}</b></div>
          <div class="tug-seg none" style="flex-grow:${Math.max(race.none, 1)}"><b id="hudpnone">${fmt(race.none, 0)}</b></div>
          <div class="tug-seg tgt" style="flex-grow:${Math.max(race.t, 1)}"><b id="hudp20">${fmt(race.t, 0)}</b></div>
        </div>
        <div class="tug-lab" aria-hidden="true"><span class="l">${prLbl(race.stop[0])}</span><span class="m">Neither</span><span class="r">${race.tgt[0]}</span></div>
        ${nil(race.touch[1]) ? "" : `<div class="pr-line" title="${prEsc(nil(rc.go_on_after_10) ? "The premium touches this gain at some point while the trade is held." : `Of the trades that touch +10 %, about ${fmt(rc.go_on_after_10, 0)} in 100 go on to +20 % (the card at entry).`)}">
          <span>${race.touch[0].charAt(0) + race.touch[0].slice(1).toLowerCase()} on the way</span><i class="pr-mini"><i style="width:${clamp(race.touch[1], 0, 100)}%"></i></i>
          <span class="fig"><b id="hudp10">${fmt(race.touch[1], 0)}</b><small>in 100</small></span></div>`}
        <span class="pr-basis">${prRaceBasis(cv, race)}</span>`;
  } else {
    raceHtml = `<p class="pr-none">Target probabilities are unavailable. Entry readings are missing or the estimates disagree.</p>
        <b id="hudp10" hidden></b><b id="hudp20" hidden></b><b id="hudp30" hidden></b>`;
  }

  // 3. the distance
  let distHtml;
  if (dist) {
    distHtml = `
        <div class="dist-fig"><b class="hud-peak" id="hudpeak">${fmt(dist.a, 1)} pts</b><span>of Nifty, entry to the ${tgtPct} target</span></div>
        <div class="dist-wrap" style="--e:${dist.e.toFixed(2)}%" title="How far Nifty has to travel with the trade for the premium to gain 20 %, and how far against it for the stop. Worked out once, at entry.">
          <span class="dist-entry" aria-hidden="true">Entry</span>
          <div class="dist" id="huddist"><i class="d-fill with" id="huddfill"></i>${dist.b === null ? "" : `<i class="d-mk stop"></i>`}<i class="d-mk entry"></i><i class="d-mk tgt"></i><i class="d-now" id="huddnow"></i></div>
          <div class="dist-lab"><span class="l">${dist.b === null ? "" : `Stop −${fmt(dist.b, 1)}`}</span><span class="r">Target +${fmt(dist.a, 1)}</span></div>
        </div>
        <div class="dist-now" id="huddtxt" aria-live="off">Waiting for the index</div>
        ${nil(rc.minutes) ? `<span class="hud-horizon">${cv.holding_horizon || ""}</span>` : `<div class="pr-line" title="${prEsc(cv.holding_horizon || "")}">
          <span class="hud-horizon">Clock used</span><i class="pr-mini"><i id="hudclockbar" style="width:0%"></i></i>
          <span class="fig"><b id="hudclock">—</b><small>of ${fmt(rc.minutes, 0)} min</small></span></div>`}
        <span class="hud-elasticity">${prLbl(cv.trail_elasticity)}</span>
        <span class="pr-basis">${dist.card ? "An estimate from how the option moved with Nifty at entry; time decay not counted" : "An estimate at entry, option pricing held steady"}</span>`;
  } else {
    distHtml = `<p class="pr-none">The distance to the target could not be worked out at entry.</p><b id="hudpeak" hidden></b>
        <span class="hud-horizon">${cv.holding_horizon || ""}</span><span class="hud-elasticity">${prLbl(cv.trail_elasticity)}</span>`;
  }

  if (w?.method === "summit_net_v1") return netHud(p, w, raceHtml, distHtml);
  // the fold: every sentence the old block printed in the open
  const k = cv.chips_checked;
  const foldHtml = `
    <details class="hud-fold">
      <summary>How these were counted</summary>
      <div class="hud-fold-body">
        <b class="hud-directive" id="huddirective">${race ? "The card as written at entry: " : ""}${cv.directive || ""}</b>
        <p class="hud-guidance" id="hudguidance">${cv.guidance_detail || ""}</p>
        ${k && k.note ? `<p>${k.note}</p>` : ""}
        ${v === null ? "" : `<p><b>Ends in profit:</b> ${winTitle(w)}</p>`}
        ${cv.chips ? "" : `<p>Entry score ${cv.score ?? "—"} of 100 (a hand-written score, not a chance).</p>`}
      </div>
    </details>`;

  return `
  <div class="pb-hud ${cv.badge_class || "cv-trend"}">
    <div class="hud-top">${heroHtml}
      <div class="hud-mid">
        <div class="pr-head"><span class="hud-subhead">Stop or target: which comes first</span><span class="pr-when">set at entry · in 100</span></div>${raceHtml}
      </div>
      <div class="hud-right">
        <div class="pr-head"><span class="hud-subhead">How far it has to go</span><span class="pr-when">Nifty points</span></div>${distHtml}
      </div>
    </div>${foldHtml}
    <div class="hud-bot">
      <div class="hud-live-status">
        <span class="hud-live-tag ${ls.status_tone || ls.tone || "neutral"}" id="hudlivetag">${ls.status_tag || ls.tag || "FRESH ENTRY"}</span>
        <span class="hud-live-msg" id="hudlivemsg">${ls.live_msg || ls.msg || "Monitoring position."}</span>
      </div>
      <div class="hud-ratchet-map" id="hudratchetmap">${ratchetMapHtml(p, typeof S !== "undefined" ? S : null)}</div>
    </div>
  </div>`;
}
// the distance track, per state frame: where Nifty stands between the stop distance and the target distance
function probTrack(s, p) {
  if (!E.huddnow || !E.huddnow.isConnected) return;
  const d = prDist(p.conviction || {}); if (!d) return;
  const dir = p.dir || (p.rr === "CE" ? 1 : -1), onSpot = !nil(p.spot_in);
  const base = onSpot ? p.spot_in : p.fut_in, now = onSpot ? (spotNow(s) ?? p.spot_now) : futNow(s);
  let h;
  if (nil(base) || nil(now)) h = "Waiting for the index";
  else {
    const m = (now - base) * dir, x = clamp((m + d.lo) / (d.lo + d.a), 0, 1) * 100, left = d.a - m;
    E.huddnow.style.left = x + "%";
    E.huddfill.style.left = Math.min(d.e, x) + "%"; E.huddfill.style.width = Math.abs(x - d.e) + "%";
    const cls = "d-fill " + (m >= 0 ? "with" : "against"); if (E.huddfill.className !== cls) E.huddfill.className = cls;
    const go = `<b class="${m >= 0 ? "with" : "against"}">${fmt(Math.abs(m), 1)} pts</b> ${m >= 0 ? "with" : "against"} the trade`;
    h = left <= 0 ? `Nifty ${go} · the target distance is covered`
      : (d.b !== null && m <= -d.b) ? `Nifty ${go} · past the stop distance`
      : `Nifty ${go} · <b>${fmt(left, 1)}</b> to go`;
  }
  if (E.huddtxt.dataset.h !== h) { E.huddtxt.innerHTML = h; E.huddtxt.dataset.h = h; }
}

function bandTemplate(p, b) {
  // docs/184 (183 C-02): on an account's true-fill position p.entry is the RULE price; the account paid p.fill_entry
  const pa = acctOf(p, true), paidPx = pa ? p.fill_entry : p.entry;
  const qty = p.qty || p.lots * LOT, dep = pa ? accountDebit(p,qty) : paidPx * qty, cap = Number.isFinite(b.capital_exact) ? b.capital_exact : (nil(b.capital) ? 100000 : b.capital);
  const mid = (!nil(p.entry_bid) && !nil(p.entry_ask)) ? (p.entry_bid + p.entry_ask) / 2 : null;
  const fill = pa ? `paper purchase <b>${fmt(p.fill_entry)}</b> (${pa.legs}${pa.est ? " · estimated" : ""}) · signal price <b>${fmt(p.entry)}</b>${mid === null ? "" : ` vs mid ${fmt(mid)}`} · `
    : mid === null ? "" : `paid <b>${fmt(p.entry)}</b> vs mid ${fmt(mid)} (<b>${sgn(p.entry - mid)}</b> over mid, spread ${fmt(p.entry_ask - p.entry_bid)}) · `;
  const more = dep!==null && LOT && paidPx > 0 ? Math.max(0, Math.floor((cap - dep) / (paidPx * LOT))) : 0;
  const cv = p.conviction || {};
  const ex = (cv && cv.explanation) || p.explanation || {};
  const ls = p.live_status || getClientLiveStatus(p, p.entry, 0, 0);

  const hudHtml = probHud(p);

  const explHtml = `
  <details class="pb-expl">
    <summary>
      <span class="expl-title"><b>Entry evidence &amp; exit plan</b></span>
      <span class="expl-toggle">Details</span>
    </summary>
    <div class="expl-grid">
      <div class="expl-card">
        <span class="expl-lbl">1. SETUP THESIS &amp; TRIGGER</span>
        <p class="expl-txt" id="explthesis">${prEsc(String(ex.thesis || "No trigger description recorded.").replace(/\b(CE|PE)\b/g, sideWord))}</p>
      </div>
      <div class="expl-card">
        <span class="expl-lbl">2. STRUCTURAL HEADROOM</span>
        <p class="expl-txt" id="explheadroom">${prEsc(String(ex.headroom || "Distance to the next level is unknown.").replace(/\b(CE|PE)\b/g, sideWord))}</p>
      </div>
      <div class="expl-card">
        <span class="expl-lbl">3. ORDER FLOW &amp; BREADTH</span>
        <p class="expl-txt" id="explflow">${prEsc(String(ex.order_flow || "No order flow or breadth reading recorded.").replace(/\b(CE|PE)\b/g, sideWord))}</p>
      </div>
      <div class="expl-card">
        <span class="expl-lbl">4. HOLDING PLAN</span>
        <p class="expl-txt pre-wrap" id="explplan">${prEsc(effectivePlan(p) || ex.holding_plan || "No holding plan recorded.")}</p>
      </div>
    </div>
  </details>`;

  // 12 Dec (owner: "the live panel still didn't show which book took the trade"): the book is named on the card itself
  const srcBook = p.src || ((S && S.conductor) || {}).src || "";
  const plan = Number.isFinite(p.premium_target_pct) ? " · premium target +" + fmt(p.premium_target_pct,1) +
    "%" + (Number.isFinite(p.premium_stop_pct) ? " / stop −" + fmt(Math.abs(p.premium_stop_pct),1) + "%" : "") : "";
  const srcLine = `<div class="pb-book" title="${prEsc(srcBook || "")}">Trade given by <b>${prEsc(bookFull(srcBook))}</b>${plan}</div>`;
  return `<div class="pb-open" data-rr="${p.rr}">
  <div class="pb-id">
    <div class="row"><span class="side">LONG</span><span class="k">${p.strike} ${sideWord(p.rr)}</span><span class="rr">${p.rr === "CE" ? "CALLS ▲" : "PUTS ▼"}</span></div>
    ${srcLine}
    <div class="row"><span class="pb-tag" id="pbtag">FRESH ●</span><span class="exp">expiry <b>${dmy(p.expiry)}</b>${p.expiry === (S && S.now || "").slice(0, 10) ? " · <b>0DTE</b>" : ""}</span><span class="pb-frozen" id="pbfrozen"></span></div>
    <div class="pb-fill"${p.why ? ` title="${prEsc(p.why)}"` : ""}>${fill}in at <b>${p.time_in}</b>${nil(p.spot_in) ? "" : ` · spot <b>${fmt(p.spot_in, 1)}</b>`}${PLAIN_WHY[srcBook] ? ` · ${PLAIN_WHY[srcBook]}` : ""}</div>
  </div>
  <div class="pb-pnl">
    <span class="lbl">${pa ? "My money, after the buy charge" : "Unrealised P&amp;L"} · ${p.lots} lots · ${qty} units</span>
    <b class="pb-big" id="pospnl">—</b>
    <span class="pb-sec" id="pospts">—</span><span class="pb-sec" id="posret">—</span>
    <small class="pb-basis">${pa ? "At the last price · the sale charge is still to come" : "Last price · before costs"}</small>${pa ? `<small class="pb-basis" id="posacct"></small>` : ""}
  </div>
  <div class="pb-rail">
    <div class="pb-cap" id="railcap">—</div>
    <div class="rail" id="rail"><i class="seg" id="railseg"></i><i class="mk stop"></i><i class="mk mid" id="railmid"></i><i class="mk arm" id="railarm"></i><i class="now" id="railnow"></i></div>
    <div class="rail-lab"><span class="l" id="raill"></span><span class="m" id="railm"></span><span class="r" id="railr"></span></div>
    <div class="pb-lock" id="pblock" hidden></div>
    <div class="pb-chips" id="pbchips"></div>
  </div>
  <div class="pb-path">
    <div class="trip"><span>Entry<b>${fmt(p.entry)}</b></span><i>→</i><span class="now">Now<b id="poslast">—</b></span><i>→</i><span class="best">Best<b id="pospeak">—</b></span></div>
    <canvas id="posline" height="72" aria-label="Change in premium since entry, in points"></canvas>
  </div>
  ${hudHtml}
  ${explHtml}
  <div class="tiles pb-size">
    <div class="tile hi"><span class="l">Lots</span><b>${p.lots}</b><small>× ${LOT ?? "—"} per lot</small></div>
    <div class="tile hi"><span class="l">Quantity</span><b>${qty.toLocaleString("en-IN")}</b><small>${p.slices > 1 ? `${p.slices} freeze slices` : "one order"}</small></div>
    ${dep===null?'<div class="tile"><span class="l">Capital deployed</span><b>—</b><small>Fill or charge missing</small></div><div class="tile"><span class="l">Cash left</span><b>—</b></div>':`
    <div class="tile"><span class="l">Capital deployed</span><b>${inr(dep)}</b><small>${Math.round(dep / cap * 100)}% of ${inr(cap)}</small><div class="util"><i style="width:${clamp(dep / cap * 100, 0, 100)}%"></i></div></div>
    <div class="tile"><span class="l">Cash left</span><b>${inr(cap - dep)}</b><small>${more} more lot${more === 1 ? "" : "s"} affordable</small></div>`}
  </div>
  <div class="tiles pb-greeks">
    <div class="tile"><span class="l">Delta</span><b id="gdelta">—</b><small id="gdelta2">at entry ${fmt(p.delta_in, 2)}</small></div>
    <div class="tile"><span class="l">Theta / min</span><b id="gtheta">—</b><small id="gtheta2">—</small></div>
    <div class="tile"><span class="l">IV</span><b id="giv">—</b><small id="giv2">at entry ${fmt(p.iv_in, 1)}</small></div>
  </div>
  <div class="tiles pb-clock">
    <div class="tile"><span class="l">In trade</span><b id="poshold">—</b><small id="poshold2">since ${p.time_in}</small></div>
    <div class="tile" id="exittile"><span class="l">Exit clock</span><b id="posexit">—</b><small id="posexitwhy">flat at ${p.time_exit || (S && S.flatten_at) || "15:35"}</small></div>
  </div></div>`;
}
function bindBand() {
  for (const id of ["pbtag", "pbfrozen", "pospnl", "pospts", "posret", "posacct", "railcap", "rail", "railseg", "railmid", "railarm", "railnow", "raill", "railm", "railr",
                    "pblock", "pbchips", "poslast", "pospeak", "posline", "gdelta", "gdelta2", "gtheta", "gtheta2", "giv", "giv2", "poshold", "poshold2", "posexit", "exittile",
                    "huddirective", "hudguidance", "hudlivetag", "hudlivemsg", "hudpeak", "hudp10", "hudp20", "hudp30", "hudbadge", "hudwin", "hudgauge", "hudarc", "hudneedle", "hudwinp", "hudpnone", "hudclock", "hudclockbar",
                    "huddist", "huddfill", "huddnow", "huddtxt",
                    "stepsl", "stepcushion", "stepbe", "steprunner"]) E[id] = $(id);
}

function renderAccounts(s) {
  const accounts = $("liveAccounts");
  if (accounts) {
    const cd=s.conductor;
    accounts.hidden = !cd?.parallel?.length && !(s.mode==='live' && s.champion==='conductor');
    if (!accounts.hidden) {
      try { renderSummitLive(accounts,{...cd,parallel:Array.isArray(cd?.parallel)?cd.parallel:[]}); }
      catch {
        // textContent also invalidates the Element.hh HTML cache. A recovered
        // row may be identical to the last healthy publication.
        accounts._sig=accounts._hh=null;
        accounts.textContent='Paper account details unavailable · invalid update';
      }
    }
  }
}

// ── per state frame (4 Hz) ─────────────────────────────────────────────────
// the clock time of the last good price, not "n s ago": the band is not redrawn while data is stopped, so an age would freeze
function oldTag(s, key) {
  if (!E.pbtag || E.pbtag.textContent.startsWith("PRICE OLD")) return;
  const tv = window.ApexTrade?.view?.(), t = tv && tv.key === key && tv.ageMs !== null ? hms((s.now || "").slice(11, 19)) - Math.round(tv.ageMs / 1000) : NaN;
  const p2 = (n) => String(n).padStart(2, "0");
  put(E.pbtag, "PRICE OLD" + (Number.isFinite(t) ? ` · LAST AT ${p2(Math.floor(t / 3600))}:${p2(Math.floor(t / 60) % 60)}:${p2(t % 60)}` : " · LAST KNOWN"));
}
const pendingBook = (s) => { const o = s.conductor?.owner, b = (typeof o === "string" && o) || s.pos_pending?.book; return !b || b === "conductor" ? "the account" : bookFull(b); };
function renderPos(s, now) {
  const p = s.pos;
  document.body.classList.toggle("holding", !!p);
  if (!p) {
    if (prevHad && (s.trades || []).length) {
      const t = s.trades[0];
      receipt = { t, until: Date.now() + 60000 };
      const ra = acctOf(t);
      announce(ra ? `Sold ${t.lots} × ${t.strike} ${sideWord(t.rr)} at ${fmt(t.fill_exit)}. ${bookFull(t.src)}. ${plainWhy(t.reason)}. Account ${sinr(ra.net)} after charges${ra.est ? ", estimated" : ""}. Signal price ${sinr(t.pnl_rs)} before charges.`
        : `Sold ${t.lots} × ${t.strike} ${sideWord(t.rr)} at ${fmt(t.exit)}. ${bookFull(t.src)}. ${plainWhy(t.reason)}. ${sinr(t.pnl_rs)}.`);
    }
    prevHad = false; posKey = ""; pnlBuf.length = 0; tz.cur = tz.cand = ""; st.state = ""; st.rail = null; liveHoldBase = null; liveHoldSince = 0;
    if (s.pos_pending) {
      const pe = s.pos_pending;
      const parts = (pe.key || "").split("|");
      const strike = parts[3] || "", rr = parts[4] || "";
      setBand("pending", `<div class="pb-pending" style="display:flex;align-items:center;gap:12px;padding:8px 12px;background:rgba(245,158,11,0.12);border:1px solid rgba(245,158,11,0.4);border-radius:6px;">
        <span class="lbl chip" style="background:#f59e0b;color:#000;font-weight:700;padding:2px 8px;border-radius:4px;">BUYING</span>
        <span><b>${prEsc(strike)} ${prEsc(sideWord(rr))}</b> · signal at ${prEsc(pe.time || "")} for <b>${prEsc(pendingBook(s))}</b></span>
        <span class="mist" style="opacity:0.75;" title="${prEsc(pe.why || "")}">waiting for the next price</span></div>`);
      $("posband").dataset.state = "pending";
      return;
    }
    if (receipt && Date.now() < receipt.until) {
      const t = receipt.t, qty = t.qty || t.lots * LOT, hold = nil(t.hold_s) ? hm(t.time_out) - hm(t.time_in) : t.hold_s;
      // docs/184 (183 C-02): an account's receipt leads with its own money (net_rs) and names each leg's pricing;
      // the rule-price figure follows, labelled. Every other row: the receipt it always had.
      const ra = acctOf(t);
      const dep = !ra ? `${inr(t.entry * qty)} deployed` : !Number.isFinite(t.fill_entry) ? "Paid amount unavailable" :
        `${inr(t.fill_entry * qty)} paid` + (Number.isFinite(t.buy_fee) && t.buy_fee >= 0 ?
          ` for premium · ${inr(t.buy_fee)} buy charge · ${inr(t.fill_entry * qty + t.buy_fee)} debited` : "");
      const res = ra ? `<b class="rs ${tone(ra.net)}"${Number.isFinite(ra.net) ? ` title="${sinr2(ra.net)}"` : ""}>${sinr(ra.net)}</b>
        <span>${acctTag(ra)}</span><span class="mist">signal price ${sinr(t.pnl_rs)} · ${sgn(t.pnl_pts)} pts · before charges</span>`
        : `<b class="rs ${tone(t.pnl_rs)}">${sinr(t.pnl_rs)}</b>
        <span>${sgn(t.pnl_pts)} pts · ${sgn(nil(t.ret_pct) ? t.pnl_pts / t.entry * 100 : t.ret_pct, 1)}%</span>`;
      const so = soldLine(t);                          // doc 194 section 6: at most twelve words, and the book's complete name
      setBand("receipt", `<div class="pb-receipt"><span class="lbl">SOLD</span><b class="sold-rs rs ${tone(so.rs)}">${sinr(so.rs)}</b><span class="sold-line">${prEsc(so.words)}</span></div>
        <div class="sold-book">${prEsc(bookFull(t.src))}</div>
        <details class="sold-more"><summary>Prices and charges</summary><div class="pb-receipt"><span class="chip ink">${prEsc(code(t.reason))}</span>
        <span>${t.strike} ${sideWord(t.rr)} · ${t.lots} lots · ${qty} qty · ${dep}</span>${res}<span class="mist">${t.time_in} → ${t.time_out} (${dur(hold)} held)</span>
        ${t.reason !== code(t.reason) ? `<span class="mist" title="${prEsc(t.reason)}">${prEsc(plainWhy(t.reason))}</span>` : ""}</div></details>`);
      $("posband").dataset.state = "";
      return;
    }
    receipt = null;
    const b = s.book || {}, bo = s.blackout || {}, lt = (s.trades || [])[0];
    const ba = b.acct, la = acctOf(lt);          // docs/184: an account's count and last result are its cash, after charges
    setBand("flat", `<div class="pb-flat"><span class="lbl">FLAT</span><span>${inr(nil(b.capital) ? 100000 : b.capital)} ready</span>
      <span>${b.trades ? `${b.trades} trade${b.trades > 1 ? "s" : ""} today, ${ba ? `${ba.wins} won · ${ba.losses} lost after charges` : `${b.wins} won`}` : "No trades yet today"}</span>
      <span class="sp">${bo.on ? `<span class="chip">buys paused · ${bo.why || "data gap"}</span> ` : ""}${lt ? `Last: <b>${prEsc(bookFull(lt.src))}</b> · ${prEsc(soldLine(lt).words.split(" · ").slice(0, 2).join(" · "))} · ${la ? `${sinr(la.net)} after charges` : sinr(lt.pnl_rs)} at ${lt.time_out}` : ""}</span></div>`);
    $("posband").dataset.state = "";
    return;
  }
  const key = JSON.stringify([p.key,p.t_in ?? p.time_in,p.trigger_t,p.src,p.source_instance,p.exit_plan]);
  const held = heldQuote(p, Date.now());
  const ltp = !heldBlocked(s,p) && held && held.at > heldSampleAt(s,p,live.sourceSeen,held) ? held.px : p.last;
  if (key !== posKey) {
    const fresh = prevHad === false;               // we saw it flat, then saw it open: a real entry
    posKey = key; pnlBuf.length = 0; receipt = null; tz.cur = tz.cand = ""; bandMode = "";
    st.state = "fresh"; st.nearSince = 0; st.nearOff = 0; st.peakSeen = -1e9; st.bestSeen = -1e9;
    st.bestPx = -1e9; st.rail = null; st.nearMem = {};
    // Monotonic non-decreasing best: NEVER drop an established peak across frames
    st.bestPx = Math.max(
      p.best_prem || 0,
      p.entry + (p.peak_pts || 0),
      Number.isFinite(ltp) ? ltp : -1e9,
      p.entry || -1e9
    );
    st.rail = null;
    setBand("open", bandTemplate(p, s.book || {}));
    bindBand();
    $("posband").dataset.state = "fresh";
    if (fresh) {
      pulseBand();
      const pa = acctOf(p, true), q = p.qty || p.lots * LOT;
      announce(pa && Number.isFinite(p.fill_entry) ? `Bought for ${bookFull(p.src)}: ${p.lots} lots, ${q} quantity, of ${p.strike} ${sideWord(p.rr)}. Paper purchase ${fmt(p.fill_entry)}, ${pa.legs}${pa.est ? ", estimated" : ""}. Signal price ${fmt(p.entry)}. ${inr(p.fill_entry * q)} deployed.`
        : `Bought for ${bookFull(p.src)}: ${p.lots} lots, ${p.qty || p.lots * LOT} quantity, of ${p.strike} ${sideWord(p.rr)} at ${fmt(p.entry)}, ${inr(p.entry * (p.qty || p.lots * LOT))} deployed.`);
    }
  }
  prevHad = true;
  if (isStale()) { $("posband").dataset.state = "stale"; if (E.pospnl?.textContent === "—") livePos(ltp, true, true); oldTag(s, key); return; }     // frozen: keep the last good picture (D4); a page opened now shows the last known one
  if ($("netForecast")) refreshNet($("netForecast"), p);
  exitClock(s, p, now); bandChips(s, p);        // before the return below: timed sales still happen while the quote is old
  if (heldBlocked(s,p)) {                        // the figures stay where they are, with the time they were last true
    $("posband").dataset.state = "stale"; if (E.pospnl?.textContent === "—") livePos(ltp, true, true);
    oldTag(s, key); return;
  }
  if (Number.isFinite(ltp)) pushPnl(now, ltp - p.entry);
  // best premium since entry: never falls. The engine samples one print a second (peak_pts, best_prem) while the
  // tick stream shows every print, so a tick high between samples would otherwise show and then vanish.
  const bestNow = Math.max(st.bestPx, p.entry + (p.peak_pts || 0), p.best_prem || 0, Number.isFinite(ltp) ? ltp : -1e9);
  if (bestNow > st.bestPx + 1e-9) { if (st.bestPx > -1e9 && bestNow - st.bestPx >= 0.05) pop(E.pospeak); st.bestPx = bestNow; }
  put(E.pospeak, fmt(st.bestPx));
  liveHoldBase = p.hold_s; liveHoldSince = Date.now();
  put(E.poshold, dur(p.hold_s));
  // greeks now vs entry
  const g = p.g || {}, qty = p.qty || p.lots * LOT;
  put(E.gdelta, nil(g.delta) ? "—" : fmt(Math.abs(g.delta), 2));
  put(E.gdelta2, nil(g.delta) || nil(p.delta_in) ? `at entry ${(nil(p.delta_in) ? "—" : fmt(Math.abs(p.delta_in), 2))}` : `${sgn(Math.abs(g.delta) - Math.abs(p.delta_in), 2)} since entry (${fmt(Math.abs(p.delta_in), 2)})`);
  put(E.gtheta, nil(g.theta_min) ? "—" : `${sgn(g.theta_min, 3)}`);
  put(E.gtheta2, nil(g.theta_min) ? "—" : `${inr(g.theta_min * qty)}/min · ${inr(g.theta_min * qty * 60)}/hr at this size`);
  put(E.giv, nil(g.iv) ? "—" : fmt(g.iv, 1));
  put(E.giv2, nil(g.iv) || nil(p.iv_in) ? `at entry ${fmt(p.iv_in, 1)}` : `${sgn(g.iv - p.iv_in, 1)} pts since entry (${fmt(p.iv_in, 1)})`);
  E.giv.className = nil(g.iv) || nil(p.iv_in) ? "" : tone(g.iv - p.iv_in);           // IV up helps a long option
  E.gdelta.className = nil(g.delta) || nil(p.delta_in) ? "" : tone(Math.abs(g.delta) - Math.abs(p.delta_in));
  const rl = renderRail(s, p, ltp);                   // {near, locked, lock}
  probTrack(s, p);
  // the profit lock (engine lock_* fields): one gold row under the rail
  let lk = "";
  const cr = p.rules && p.rules.book === "council" ? p.rules : null;
  if (cr) {
    if (!nil(cr.floor_px)) lk = `<span class="lk">${(cr.floor_kind || "FLOOR").replace("_", " ")} ${fmt(cr.floor_px)}</span><span>exit if the bid touches it · peak bid ${fmt(cr.peak_bid)} (${sgn(cr.peak_pct, 1)} %)${nil(cr.gb_arm_pct) ? "" : ` · give-back floor at +${fmt(cr.gb_arm_pct, 0)} %`}${nil(cr.pt_arm_pct) || cr.pt_armed ? "" : ` · premium trail at +${fmt(cr.pt_arm_pct, 0)} %`}</span>`;
    else if (!nil(cr.be_arm_pct)) lk = `<span class="lk armed-not">FLOOR ARMS AT +${fmt(cr.be_arm_pct, 0)} %</span><span>peak bid ${fmt(cr.peak_bid)} (${sgn(cr.peak_pct, 1)} %) · until then only the −${fmt(cr.sl_pct, 0)} % stop, the forward trail and the clock</span>`;
  } else if (p.lock_armed) {
    lk = `<span class="lk">LOCK${lockGain(p) === null ? "" : ` ${sgn(lockGain(p), 0)} %`}${nil(p.lock_floor) ? "" : ` <small>· floor ${fmt(p.lock_floor)}</small>`}</span>` +
      `<span>${nil(p.lock_trail_pct) ? "" : `trails ${fmt(p.lock_trail_pct, 0)} % off the best`}${nil(p.best_prem) ? "" : ` ${fmt(p.best_prem)}`}${p.lock_armed_at ? ` · armed ${p.lock_armed_at}` : ""}</span>`;
  } else if (p.lock_pct > 0) {
    lk = `<span class="lk armed-not">LOCK ARMS AT ${sgn(p.lock_pct, 0)} %</span><span>${nil(p.ret_pct) ? "" : `premium ${sgn(p.ret_pct, 1)} % now`}</span>`;
  }
  if (E.pblock.dataset.h !== lk) { E.pblock.innerHTML = lk; E.pblock.dataset.h = lk; E.pblock.hidden = !lk; }
  st.rail = { near: rl.near, locked: rl.locked || !!p.lock_armed, lock: rl.lock, word: rl.word };
  livePos(ltp, true);
}

function exitClock(s, p, now) {
  // exit clock: seconds to time_exit on the engine's clock
  const tx = hm(p.time_exit || s.flatten_at || "15:35"), cap = p.max_hold_s > 0 ? p.max_hold_s - p.hold_s : Infinity;
  const left = Math.min(tx - now, cap), why = $("posexitwhy");
  if (why) put(why, p.max_hold_s > 0 && !(cap >= tx - now) ? `leaves after ${fmt(p.max_hold_s / 60, 0)} minutes` : `flat at ${p.time_exit || s.flatten_at || "15:35"}`);
  put(E.posexit, !Number.isFinite(left) ? "—" : left <= 0 ? "closing" : mmss(left));
  const ec = "tile" + (left <= 120 ? " red" : left <= 600 ? " amber" : "");
  if (E.exittile.className !== ec) E.exittile.className = ec;
}
function bandChips(s, p) {
  const bo = s.blackout || {}, chips = [];
  if (p.pending) chips.push(`<span class="chip warn">exit pending · ${code(p.pending.reason)} · waiting for a fresh quote</span>`);
  if (p.gap) chips.push(`<span class="chip">held contract had no quote for a while</span>`);
  if (bo.on) chips.push(`<span class="chip">buys paused · ${bo.why || "data gap"}${bo.exits_ok ? "" : " · stops wait for clean data"}</span>`);
  const ch = chips.join("");
  if (E.pbchips.dataset.h !== ch) { E.pbchips.innerHTML = ch; E.pbchips.dataset.h = ch; }
}
// the rail: unchanged D-124 semantics (u = (spot − stop)·dir, r = u / trail); returns the rail verdict
function renderFixedRail(s, p) {
  const stop=p.stop_spot, tgt=p.target_spot, dir=p.dir || (p.rr==="CE" ? 1 : -1), sp=spotNow(s);
  const none={near:false,locked:false,lock:null};
  if (nil(stop) || nil(sp)) { put(E.railcap,"Stop not set yet"); return none; }
  const u=(sp-stop)*dir, d=nil(p.spot_in) ? NaN : (p.spot_in-stop)*dir, far=nil(tgt) ? NaN : (tgt-stop)*dir;
  const span=far>0 ? far : Math.max(d>0 ? 2*d : 0, u, 1), x=clamp(u/span,0,1)*100, near=d>0 && u<=.25*d;
  put(E.raill,`STOP ${fmt(stop,1)}`); put(E.railr,far>0 ? `TARGET ${fmt(tgt,1)}` : "");
  E.railseg.style.width=x+"%"; E.railnow.style.left=x+"%"; E.railarm.style.display="none";
  const mid=d>0 && d<span; E.railmid.style.display=mid ? "" : "none"; put(E.railm,mid ? "ENTRY" : "");
  if (mid) E.railmid.style.left=E.railm.style.left=(100*d/span)+"%";
  E.rail.classList.toggle("warn",d>0 && u<=.5*d);
  const px=Number.isFinite(p.hard_stop_pct) && p.entry ? p.entry*(1-p.hard_stop_pct/100) : null;
  const h=`${near ? '<span class="near-w">NEAR STOP ⚠</span>' : ""}<b>${fmt(Math.max(0,u),1)}</b><span class="to">NIFTY PTS TO STOP</span><span class="lv">Nifty ${fmt(sp,1)}</span>` +
    (px===null ? "" : `<span class="lv">also sells if the option falls to ${fmt(px,2)} (−${fmt(p.hard_stop_pct,0)}%)</span>`);
  if (E.railcap.dataset.h!==h) { E.railcap.innerHTML=h; E.railcap.dataset.h=h; }
  return {...none,near};
}
function renderSpotRail(s, p) {
  const d = p.d_star ?? s.params?.spot_trail, stop = p.stop_spot, dir = p.dir || (p.rr === "CE" ? 1 : -1);
  const sp = spotNow(s), rail = E.rail;
  if (nil(stop) || nil(d) || nil(sp) || d <= 0) { E.railcap.innerHTML = `<span class="lv">Stop not set yet</span>`; return { near: false, locked: false, lock: null }; }
  const best = nil(p.best_spot) ? p.spot_in : p.best_spot, trailing = (best - p.spot_in) * dir > 0;
  const u = (sp - stop) * dir, r = u / d, span = Math.max(d, (best - stop) * dir);
  put(E.raill, `${trailing ? "TRAIL" : "STOP"} ${fmt(stop, 1)}`); put(E.railm, ""); put(E.railr, `best spot ${fmt(best, 1)}`);
  const x = clamp(u / span, 0, 1) * 100;
  E.railseg.style.width = x + "%"; E.railnow.style.left = x + "%";
  E.railmid.style.display = "none"; E.railarm.style.display = "none";
  // near with hysteresis: on at r ≤ 0.25, off only at r ≥ 0.35 held for 1 s (a 1.2-pt dead band on a 12-pt trail)
  const nowMs = Date.now();
  if (r <= 0.25) { st.nearSince = st.nearSince || nowMs; st.nearOff = 0; }
  else if (r >= 0.35) { st.nearOff = st.nearOff || nowMs; if (nowMs - st.nearOff >= 1000) st.nearSince = 0; }
  const near = !!st.nearSince, warn = r <= 0.5;
  rail.classList.toggle("warn", warn);
  const lock = trailing ? (stop - p.spot_in) * dir : null, locked = lock !== null && lock >= 1;
  if (locked && lock > st.bestSeen + 1e-9) st.bestSeen = lock;
  const h = `${near ? `<span class="near-w">NEAR ${trailing ? "TRAIL" : "STOP"} ⚠</span>` : ""}<b>${fmt(Math.max(0, u), 1)}</b><span class="to">SPOT PTS TO ${trailing ? "TRAIL" : "STOP"}</span>
    <span class="lv">spot ${fmt(sp, 1)} · stop ${fmt(stop, 1)}${r < 1 ? ` · ${Math.round(Math.max(0, r) * 100)}% of the ${fmt(d, 0)}-pt trail left` : ""}</span>${lock === null ? `<span class="lv">trail arms once spot beats ${fmt(p.spot_in, 1)}</span>` : lock >= 1 ? `<span class="lock">locks ${sgn(lock, 1)} spot pts</span>` : lock > -1 ? `<span class="lv">stop at break-even</span>` : `<span class="lv risk">risks ${fmt(-lock, 1)} spot pts below entry</span>`}`;
  if (E.railcap.dataset.h !== h) { E.railcap.innerHTML = h; E.railcap.dataset.h = h; }
  return { near, locked, lock };
}
function renderCouncilRail(s, p) {
  const r = p.rules, dir = p.dir || (p.rr === "CE" ? 1 : -1), rail = E.rail;
  const prem = r.pt_armed && !nil(r.pt_trail_px) && !nil(r.pt_peak);
  const now = prem ? (p.last ?? p.entry) : r.fwd_now, stop = prem ? r.pt_trail_px : r.trail_px, best = prem ? r.pt_peak : r.fwd_best;
  const d = prem ? (r.pt_peak - r.pt_trail_px) : r.trail_pts;
  const clock = nil(r.clock_left_s) ? "" : ` · clock ${mmss(Math.max(0, r.clock_left_s))} of ${Math.round((r.hold_s || 0) / 60)} min`;
  const stopTxt = nil(r.sl_px) ? "" : `stop ${fmt(r.sl_px)} (−${fmt(r.sl_pct, 0)} %)`;
  if (nil(stop) || nil(d) || nil(now) || d <= 0 || nil(best)) {
    const h = `<span class="lv">Forward trail not armed yet</span><span class="lv">${stopTxt}${clock}</span>`;
    if (E.railcap.dataset.h !== h) { E.railcap.innerHTML = h; E.railcap.dataset.h = h; }
    put(E.raill, ""); put(E.railm, ""); put(E.railr, "");
    return { near: false, locked: false, lock: null };
  }
  const u = prem ? (now - stop) : (now - stop) * dir, q = u / d, span = Math.max(d, prem ? best - stop : (best - stop) * dir);
  put(E.raill, `TRAIL ${fmt(stop, prem ? 2 : 1)}`); put(E.railm, ""); put(E.railr, `best ${prem ? "bid" : "fwd"} ${fmt(best, prem ? 2 : 1)}`);
  const x = clamp(u / span, 0, 1) * 100;
  E.railseg.style.width = x + "%"; E.railnow.style.left = x + "%";
  E.railmid.style.display = "none"; E.railarm.style.display = "none";
  const nowMs = Date.now();
  if (q <= 0.25) { st.nearSince = st.nearSince || nowMs; st.nearOff = 0; }
  else if (q >= 0.35) { st.nearOff = st.nearOff || nowMs; if (nowMs - st.nearOff >= 1000) st.nearSince = 0; }
  const near = !!st.nearSince;
  rail.classList.toggle("warn", q <= 0.5);
  const lock = nil(r.floor_px) ? null : r.floor_px - p.entry, locked = lock !== null && lock >= -1e-9;
  const floor = nil(r.floor_px) ? `<span class="lv">no floor yet · ${nil(r.be_arm_pct) ? "forward trail active" : `break-even floor arms at +${fmt(r.be_arm_pct, 0)} %`} (peak ${sgn(r.peak_pct, 1)} %)</span>`
    : `<span class="lock">${(r.floor_kind || "floor").replace("_", " ")} floor ${fmt(r.floor_px)} · ${Math.abs(lock) < 0.005 ? "at break-even" : `locks ${sgn(lock, 2)} pts`}</span>`;
  const h = `${near ? `<span class="near-w">NEAR TRAIL ⚠</span>` : ""}<b>${fmt(Math.max(0, u), prem ? 2 : 1)}</b><span class="to">${prem ? "PREMIUM" : "FWD PTS"} TO TRAIL</span>
    <span class="lv">${prem ? `bid trail · ${fmt(r.pt_give_pct, 0)} % off the peak bid ${fmt(best)}` : `forward ${fmt(now, 1)} · best ${fmt(best, 1)} · ${fmt(d, 0)}-pt trail`}${q < 1 ? ` · ${Math.round(Math.max(0, q) * 100)}% left` : ""}</span>${floor}<span class="lv">${stopTxt}${clock}</span>`;
  if (E.railcap.dataset.h !== h) { E.railcap.innerHTML = h; E.railcap.dataset.h = h; }
  return { near, locked, lock };
}
// 25 Dec: STOP, NOW and TARGET on the option's own price. The left end is the price it is sold at first: the option stop,
// the locked floor, or the Nifty stop turned into an option price ("about"). Returns null when there is nothing to draw.
function renderPriceRail(s, p, ltp) {
  const px = Number.isFinite(ltp) ? ltp : p.last, best = Math.max(st.bestPx, p.best_prem || 0, p.entry || 0);
  if (!Number.isFinite(px) || !(p.entry > 0)) return null;
  const lv = tradeLevels(p, px, spotNow(s), best);
  if (lv.stop === null) return null;
  const near = nearHold(st.nearMem = st.nearMem || {}, lv.stopFrac, Date.now());
  const right = Math.max(lv.target ?? Math.max(best, lv.floorArms ?? 0), px), span = Math.max(right - lv.stop, .05), at = (v) => clamp((v - lv.stop) / span, 0, 1) * 100;
  // one word with the live card: a locked floor at or above the price paid is a PROFIT LOCK, below it it is still a stop
  const inProfit = lv.stopKind === "floor" && lv.stop >= p.entry, nearWord = inProfit ? "PROFIT LOCK" : "STOP";
  const word = lv.stopKind === "nifty" ? "NIFTY STOP" : nearWord;
  E.rail.style.display = "";
  put(E.raill, `${word} ${lv.stopEst ? "≈ " : ""}${fmt(lv.stop)}`);
  put(E.railr, lv.target !== null ? `TARGET ${fmt(lv.target)}` : lv.floorArms !== null && lv.floorArms >= best ? `LOCKS AT ${fmt(lv.floorArms)}` : `BEST ${fmt(best)}`);
  const x = at(px), m = at(p.entry), mid = p.entry > lv.stop && m > 22 && m < 72;
  E.railseg.style.width = x + "%"; E.railnow.style.left = x + "%"; E.railarm.style.display = "none";
  E.railmid.style.display = p.entry > lv.stop ? "" : "none"; E.railmid.style.left = m + "%";
  put(E.railm, mid ? "ENTRY" : ""); E.railm.style.left = m + "%";
  E.rail.classList.toggle("warn", lv.stopFrac !== null && lv.stopFrac <= .5);
  const h = `${near ? `<span class="near-w">NEAR ${nearWord} ⚠</span>` : ""}<b>${lv.stopEst ? "≈ " : ""}${fmt(Math.max(0, px - lv.stop))}</b><span class="to">ABOVE THE ${word}</span>` +
    (lv.niftyToStop === null ? "" : `<span class="lv">Nifty stop ${fmt(lv.stopNifty, 0)} · ${fmt(Math.max(0, lv.niftyToStop), 0)} points away</span>`) +
    (lv.niftyToTarget === null ? "" : `<span class="lv">Nifty target ${fmt(lv.targetNifty, 0)} · ${fmt(Math.max(0, lv.niftyToTarget), 0)} points away</span>`);
  if (E.railcap.dataset.h !== h) { E.railcap.innerHTML = h; E.railcap.dataset.h = h; }
  return { near, locked: lv.stopKind === "floor", lock: null, word: nearWord };
}
function renderRail(s, p, ltp) {
  if (p.rules && p.rules.book === "council") return renderCouncilRail(s, p);
  if (p.premium_target_pct > 0 && p.premium_stop_pct > 0 || fixedStop(p) && p.hard_stop_pct > 0) if (Number.isFinite(ltp ?? p.last)) { const r = renderPriceRail(s, p, ltp); if (r) return r; }
  if (p.fill || p.exit_plan==="premium" || Number.isFinite(p.premium_target_pct)) {
    const loss=p.premium_stop_pct, gain=p.premium_target_pct, cur=p.ret_pct;
    const valid=[loss,gain,cur].every(Number.isFinite) && loss>0 && gain>0;
    E.rail.style.display=valid?"":"none";
    put(E.railcap,valid ? "Premium · last price "+sgn(cur,1)+"%" : effectivePlan(p)||"Premium levels unavailable");
    put(E.raill,valid?"STOP −"+fmt(loss,1)+"%":"");
    put(E.railm,valid?"ENTRY":"");
    put(E.railr,valid?"TARGET +"+fmt(gain,1)+"%":"");
    if (valid) {
      const x=100*clamp((cur+loss)/(gain+loss),0,1);
      E.railnow.style.left=x+"%";
      E.railseg.style.width=x+"%";
      E.railmid.style.left=E.railm.style.left=(100*loss/(gain+loss))+"%";   // the word sits under its own mark, not on STOP
      E.railarm.style.display="none";
    }
    return {near:false,locked:false,lock:null};
  }
  if (fixedStop(p)) return renderFixedRail(s, p);
  if (p.on_spot) return renderSpotRail(s, p);
  // futures-stop books: same picture, futures points
  const d = !nil(p.d_star) ? p.d_star : (s.params || {}).d_star, stop = p.stop_fut, dir = p.dir || (p.rr === "CE" ? 1 : -1);
  const fut = futNow(s);
  if (nil(stop) || nil(d) || nil(fut) || d <= 0) { E.railcap.innerHTML = `<span class="lv">Stop not set yet</span>`; return { near: false, locked: false, lock: null }; }
  const u = (fut - stop) * dir, r = u / d;
  let span, mid = null;
  if (!p.trail) { span = 2 * d; mid = (p.fut_in - stop) * dir; put(E.raill, `STOP ${fmt(stop, 1)}`); put(E.railm, `entry ${fmt(p.fut_in, 1)}`); put(E.railr, `trail arms ${fmt(p.fut_in + dir * d, 1)}`); }
  else { span = Math.max(d, (p.best - stop) * dir); put(E.raill, `TRAIL ${fmt(stop, 1)}`); put(E.railm, ""); put(E.railr, `best ${fmt(p.best, 1)}`); }
  const x = clamp(u / span, 0, 1) * 100;
  E.railseg.style.width = x + "%"; E.railnow.style.left = x + "%";
  E.railmid.style.display = mid === null ? "none" : ""; if (mid !== null) { E.railmid.style.left = clamp(mid / span, 0, 1) * 100 + "%"; E.railm.style.left = E.railmid.style.left; }
  E.railarm.style.display = p.trail ? "none" : "";
  const nowMs = Date.now();
  if (r <= 0.25) { st.nearSince = st.nearSince || nowMs; st.nearOff = 0; }
  else if (r >= 0.35) { st.nearOff = st.nearOff || nowMs; if (nowMs - st.nearOff >= 1000) st.nearSince = 0; }
  const near = !!st.nearSince, lock = p.trail ? (stop - p.fut_in) * dir : null, locked = lock !== null && lock >= 1;
  E.rail.classList.toggle("warn", r <= 0.5);
  const h = `${near ? `<span class="near-w">NEAR ${p.trail ? "TRAIL" : "STOP"} ⚠</span>` : ""}<b>${fmt(Math.max(0, u), 1)}</b><span class="to">FUT PTS TO ${p.trail ? "TRAIL" : "STOP"}</span><span class="lv">futures ${fmt(fut, 1)} · stop ${fmt(stop, 1)}${r < 1 ? ` · ${Math.round(Math.max(0, r) * 100)}% of the ${fmt(d, 0)}-pt stop left` : ""}</span>${lock === null ? "" : lock >= 1 ? `<span class="lock">locks ${sgn(lock, 1)} fut pts</span>` : lock > -1 ? `<span class="lv">stop at break-even</span>` : `<span class="lv risk">risks ${fmt(-lock, 1)} fut pts below entry</span>`}`;
  if (E.railcap.dataset.h !== h) { E.railcap.innerHTML = h; E.railcap.dataset.h = h; }
  return { near, locked, lock };
}

// ── held mark, once per frame or new state ───────────────────────────────────
// header while a trade is on: the account at the last price, and today's result with the open trade in it
function liveHeader(p, pa, own, rs, atLast) {
  // The state painter runs before ApexTrade.refresh(), so the previous view
  // can still be one tick (or an entire purchase) behind this mark.
  const b = (S && S.book) || {}, open = pa ? own : rs;
  put($("caplabel"), "Equity");
  const cash = Number.isFinite(b.capital_exact) ? b.capital_exact : b.capital;
  put($("cap"), Number.isFinite(cash) && Number.isFinite(open) ? inr(cash + open) : "—");
  const booked = b.acct ? b.acct.day_rs : b.pnl_rs || 0, day = Number.isFinite(open) && Number.isFinite(booked) ? open + booked : null;
  const tip = `Open trade ${open === null ? "unknown" : sinr(open)}${pa ? " on the price paid" + atLast : ""} · closed trades ${b.acct ? sinr2(b.acct.day_rs) + " after charges" : sinr(booked)}`;
  // K5-4: the figure is the day with the open trade in it. It said "with this trade" and was read as the trade's own result: a green
  // "+25,269 with this trade" stood over a trade at -8,880. It says "today" now; the tooltip gives both parts.
  const dp = `<span class="${tone(day)}" title="${prEsc(tip)}">${day === null ? "Open result unavailable" : sinr(day) + " today"}</span>`;
  if ($("daypnl").dataset.h !== dp) { $("daypnl").innerHTML = dp; $("daypnl").dataset.h = dp; }
  $("daypnl").className = "";
}
function livePos(ltp, stateFrame, old, observedHigh) {       // old = a price known to be old: paint the figures once, no colour, no state
  const p = S && S.pos; if (!p || !old && (p.mark_stale || isStale()) || !E.pospnl || !E.pospnl.isConnected) return;
  if (!validPrice(ltp)) return;
  const high = Math.max(ltp, observedHigh ?? 0);
  const peakChanged = high > st.bestPx;
  if (peakChanged) { st.bestPx = high; put(E.pospeak, fmt(high)); }
  const qty = p.qty || p.lots * LOT, pts = ltp - p.entry, rs = pts * qty;
  // docs/184, 25 Dec: the big figure is the ACCOUNT's own open money: the price it paid, its buy charge taken off. The
  // rule's figure (what the stops and targets act on) is written under it. A trade without the account's own fill keeps the rule figure.
  const pa = acctOf(p, true), debit = pa ? accountDebit(p,qty) : null;
  const own = debit===null ? null : ltp*qty-debit;
  const atLast = " · at last price";   // docs/186 A1: the published position carries no bid, so say how it is valued
  if (pa) {
    put(E.pospnl, own === null ? "—" : sinr(own)); put(E.pospts, own === null ? "result unknown" : `${sgn(own / qty)} a unit`); put(E.posret, own === null ? "" : `${sgn(own / debit * 100, 1)}%`);
  } else { put(E.pospnl, sinr(rs)); put(E.pospts, `${sgn(pts)} pts`); put(E.posret, p.entry ? `${sgn(pts / p.entry * 100, 1)}%` : ""); }
  if (E.posacct) {
    const ah = (own === null ? "Account mark unavailable · check purchase and fees" : `Paid ${fmt(p.fill_entry)} · ${pa.legs}${pa.est ? " · estimated" : ""}`) +
      ` · by the signal price ${fmt(p.entry)}: <span class="${tone(rs)}">${sinr(rs)}</span>`;
    if (E.posacct.dataset.h !== ah) { E.posacct.innerHTML = ah; E.posacct.dataset.h = ah; }
  }
  put(E.poslast, fmt(ltp));
  // tone with hysteresis: the band takes a colour only after 3 s beyond ±0.5 pt, or at once beyond ±1.5 pt
  // 23 Dec (docs/187): on a true-fill trade the band is coloured by the ACCOUNT's open result, in points of the option,
  // and its label says so. The rule figure keeps its own sign's colour. Without a readable debit the rule result stands.
  const onAcct = own !== null, cp = onAcct ? own / qty : pts;
  if (pa) for (const n of [E.pospnl, E.pospts]) { const c = old || own === null ? "" : own > 0 ? C.up : own < 0 ? C.down : ""; if (n && n._tone !== c) { n._tone = c; n.style.color = c; } }
  if (old) { liveHeader(p, pa, own, rs, atLast); put(E.pospeak, fmt(Math.max(st.bestPx, ltp))); return; }
  const side = cp > 0.5 ? "up" : cp < -0.5 ? "down" : "";
  const nowMs = Date.now();
  if (side !== tz.cand) { tz.cand = side; tz.since = nowMs; }
  if (tz.cand !== tz.cur && (nowMs - tz.since >= 3000 || Math.abs(cp) >= 1.5)) tz.cur = tz.cand;   // the 3 s wait only matters near breakeven
  if ((tz.cur === "up" && cp <= 0) || (tz.cur === "down" && cp >= 0)) tz.cur = "";   // never show a colour the sign contradicts
  // state of the trade, by priority: pending > near > locked > profit/loss > fresh
  const rl = st.rail || {}, fresh = (p.hold_s || 0) < 20 && tz.cur === "";
  const state = p.pending ? "pending" : rl.near ? "near" : rl.locked ? "locked" : tz.cur === "up" ? "profit" : tz.cur === "down" ? "loss" : fresh ? "fresh" : "flat";
  const band = $("posband");
  if (band.dataset.state !== state) { band.dataset.state = state; if (state === "locked" || state === "near") pop(E.pbtag); }
  band.classList.toggle("t-up", tz.cur === "up"); band.classList.toggle("t-down", tz.cur === "down"); band.classList.toggle("near", !!rl.near);
  const lockTag = p.lock_armed ? `LOCKED${lockGain(p) === null ? "" : ` ${sgn(lockGain(p), 0)} %`}${nil(p.lock_floor) ? "" : ` · FLOOR ${fmt(p.lock_floor)}`}` : `LOCKED ${sgn(rl.lock, 1)} ${p.rules && p.rules.book === "council" ? "PREMIUM" : p.on_spot === false ? "FUT" : "SPOT"} PTS`;
  put(E.pbtag, { pending: "SELLING · WAITING FOR A PRICE", near: `NEAR ${rl.word || (rl.lock !== null && rl.lock !== undefined ? "TRAIL" : "STOP")} ⚠`,
                 locked: lockTag, profit: onAcct || !pa ? "IN PROFIT ▲" : "RULE GAIN ▲", loss: onAcct || !pa ? "IN LOSS ▼" : "RULE LOSS ▼", fresh: "FRESH ●", flat: "AT ENTRY ●" }[state]);
  liveHeader(p, pa, own, rs, atLast);
  const ret = p.entry ? pts / p.entry * 100 : 0;
  const bestRet = p.entry ? (Math.max(st.bestPx, ltp, p.entry) - p.entry) / p.entry * 100 : 0;
  const fk = (p.rules && p.rules.floor_kind) || "";
  if (E.stepcushion) E.stepcushion.classList.toggle("active", fk === "EARLY_CUSHION" || fk === "BREAKEVEN" || fk === "RUNNER_LOCK" || fk === "STALL_LOCK");
  if (E.stepbe) E.stepbe.classList.toggle("active", fk === "BREAKEVEN" || fk === "BE_LOCK" || fk === "RAMP_LOCK" || fk === "GIVEBACK" || fk === "RUNNER_LOCK" || fk === "HALF_LOCK");
  if (E.steprunner) E.steprunner.classList.toggle("active", fk === "RUNNER_LOCK" || fk === "GIVEBACK" || !!p.lock_armed);

  const ls = getClientLiveStatus(p, ltp, ret, bestRet);
  if (E.hudlivetag && E.hudlivetag.textContent !== ls.tag) {
    E.hudlivetag.textContent = ls.tag;
    E.hudlivetag.className = "hud-live-tag " + ls.tone;
  }
  if (E.hudlivemsg && E.hudlivemsg.textContent !== ls.msg) {
    E.hudlivemsg.textContent = ls.msg;
  }
  // Only renderPos appends to the premium curve or changes its lock floor.
  // Between publications only a new peak can change this canvas. Skip its
  // layout read and two path traversals, never the quote or account updates.
  if ((stateFrame || peakChanged) && $("fold-trade")?.open !== false) drawPosLine(p);
}

// ── canvases ───────────────────────────────────────────────────────────────
// Night-instrument drawing kit. Every canvas is laid out in CSS pixels and backed at devicePixelRatio, so
// hairlines and numerals stay sharp on any screen. Glow is used only where it carries meaning
// (calls / puts / the trigger) and never while the feed is FROZEN.
const hex6 = (v, d) => { const x = css(v); return /^#[0-9a-f]{6}$/i.test(x) ? x : d; };
Object.assign(C, { ink2: hex6("--ink-2", "#b9cdd8"), dim: hex6("--ink-dim", "#5d7888"), gold: hex6("--gold", "#ffd166"),
                   card: hex6("--s2", "#0f2130"), strong: hex6("--line-strong", "#2a4a60") });
let DPR = 1;
// cssH: an explicit CSS height for canvases whose height is set from data (the OI map). Setting the style, not the
// backing store, keeps the drawn height equal to the laid-out height at any devicePixelRatio.
function fit(cv, cssH) {
  if (cssH && cv.style.height !== cssH + "px") cv.style.height = cssH + "px";
  const r = window.devicePixelRatio || 1, w = cv.clientWidth;
  // A hidden canvas can report zero height before the visibility observer runs.
  // Its height attribute is already in device pixels. Do not scale it twice.
  const h = cv.clientHeight || cssH || +cv.getAttribute("height") / r;
  // Each assignment resets the canvas context, even when the value is unchanged.
  const width = Math.round(w * r), height = Math.round(h * r);
  if (cv.width !== width) cv.width = width;
  if (cv.height !== height) cv.height = height;
  const g = cv.getContext("2d"); g.setTransform(r, 0, 0, r, 0, 0); DPR = r;
  g.globalAlpha = 1; g.shadowBlur = 0; g.shadowColor = "transparent"; g.setLineDash([]); g.lineCap = "butt"; g.lineJoin = "round";
  g.textAlign = "left"; g.textBaseline = "alphabetic";
  return [g, w, h];
}
function alpha(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; }
// snap a 1 px line onto the device pixel grid (no blurry half-pixel hairlines)
const cr = (v) => (Math.round(v * DPR) + (Math.round(DPR) % 2 ? .5 : 0)) / DPR;
function hline(g, x0, x1, y, col, dash, lw = 1) {
  const yy = cr(y); g.save(); g.strokeStyle = col; g.lineWidth = lw; if (dash) g.setLineDash(dash);
  g.beginPath(); g.moveTo(x0, yy); g.lineTo(x1, yy); g.stroke(); g.restore();
}
function vline(g, x, y0, y1, col, dash, lw = 1) {
  const xx = cr(x); g.save(); g.strokeStyle = col; g.lineWidth = lw; if (dash) g.setLineDash(dash);
  g.beginPath(); g.moveTo(xx, y0); g.lineTo(xx, y1); g.stroke(); g.restore();
}
function rrect(g, x, y, w, h, r) {
  r = Math.max(0, Math.min(r, w / 2, h / 2)); g.beginPath(); g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}
// meaning glow (off while FROZEN); shadowBlur is in device pixels, so scale it
function lit(g, col, b, a = .55) { if (isStale()) return; g.shadowColor = alpha(col, a); g.shadowBlur = b * DPR; }
function unlit(g) { g.shadowBlur = 0; g.shadowColor = "transparent"; }
// a quiet dark halo behind a label drawn over busy strokes (legibility, not glow)
function halo(g) { g.shadowColor = alpha(C.deep, .95); g.shadowBlur = 5 * DPR; }
// a label chip: dark glass, a 12 % tint and a 42 % hairline in the label's own colour. y = text baseline (12 px font).
function tag(g, text, x, y, col, align = "left", maxX = Infinity) {
  const pw = g.measureText(text).width + 10, ph = 16;
  let x0 = align === "right" ? x - pw : x; if (x0 + pw > maxX) x0 = maxX - pw; if (x0 < 1) x0 = 1;
  g.save(); unlit(g); g.textAlign = "left"; g.setLineDash([]);
  rrect(g, Math.round(x0) + .5, Math.round(y - 12) + .5, Math.round(pw) - 1, ph - 1, 4);
  g.fillStyle = alpha(C.deep, .92); g.fill(); g.fillStyle = alpha(col, .12); g.fill();
  g.strokeStyle = alpha(col, .42); g.lineWidth = 1; g.stroke();
  g.fillStyle = col; g.fillText(text, Math.round(x0) + 5, y); g.restore();
}
// first free label row near y (labels in a gutter never sit on top of each other)
function slot(taken, y, lo, hi, gap) {
  for (const d of [0, 1, -1, 2, -2, 3, -3]) { const yy = clamp(y + d * gap, lo, hi); if (taken.every(t => Math.abs(t - yy) >= gap)) { taken.push(yy); return yy; } }
  const yy = clamp(y, lo, hi); taken.push(yy); return yy;
}
// a lit end point: soft ring, solid dot, dark rim so it reads over any line
function dot(g, x, y, col, r = 3.5) {
  g.beginPath(); g.arc(x, y, r + 3.5, 0, 7); g.fillStyle = alpha(col, .16); g.fill();
  g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = col; g.fill(); g.strokeStyle = alpha(C.deep, .9); g.lineWidth = 1.25; g.stroke();
}

// premium path since entry: dashed zero line = entry, best marked gold, lock floor (if armed) dashed gold, last point lit
function drawPosLine(p) {
  const cv = E.posline; if (!cv || !cv.isConnected) return; const [g, w, h] = fit(cv); g.clearRect(0, 0, w, h);
  if (pnlBuf.length < 2) return;
  const t0 = pnlBuf[0][0], t1 = pnlBuf[pnlBuf.length - 1][0] || t0 + 1;
  let mx = 1, bi = 0; pnlBuf.forEach((x, i) => { if (Math.abs(x[1]) > mx) mx = Math.abs(x[1]); if (x[1] > pnlBuf[bi][1]) bi = i; });
  const floor = p && p.lock_armed && !nil(p.lock_floor) ? p.lock_floor - p.entry : null;
  if (floor !== null && Math.abs(floor) > mx) mx = Math.abs(floor);
  // the best label reads the same never-falling best as the tile (the buffer misses ticks between frames, and
  // starts empty after a page reload)
  const bt = pnlBuf[bi][0], bv = Math.max(pnlBuf[bi][1], p && st.bestPx > -1e9 ? st.bestPx - p.entry : -1e9);
  if (bv > mx) mx = bv;
  const X = (t) => (t - t0) / Math.max(t1 - t0, 1) * (w - 70) + 2, Y = (v) => h / 2 - v / mx * (h / 2 - 8);
  const lastV = pnlBuf[pnlBuf.length - 1][1], col = lastV >= 0 ? C.up : C.down, PW = w - 66, z = h / 2;
  // quiet half-range guides, then the entry (zero) line
  hline(g, 0, PW, Y(mx / 2), alpha(C.line, .5)); hline(g, 0, PW, Y(-mx / 2), alpha(C.line, .5));
  hline(g, 0, PW, z, C.strong, [3, 4]);
  // the path: a soft fill back to the entry line, then the line itself (direction glow, subtle)
  const path = () => { g.beginPath(); pnlBuf.forEach(([t, v], i) => i ? g.lineTo(X(t), Y(v)) : g.moveTo(X(t), Y(v))); };
  path(); g.lineTo(X(t1), z); g.lineTo(X(t0), z); g.closePath();
  const grad = g.createLinearGradient(0, 8, 0, h - 8);
  grad.addColorStop(0, alpha(col, .30)); grad.addColorStop(.5, alpha(col, .02)); grad.addColorStop(1, alpha(col, .30)); g.fillStyle = grad; g.fill();
  path(); g.strokeStyle = col; g.lineWidth = 2.25; g.lineCap = "round"; lit(g, col, 8, .45); g.stroke(); unlit(g);
  if (floor !== null) {                             // the locked floor: a gold dashed line at lock_floor − entry
    hline(g, 0, PW, Y(floor), C.gold, [5, 4], 1.5);
    g.fillStyle = C.gold; g.font = `600 13px ${NUMF}`; g.fillText(`floor ${sgn(floor, 2)}`, w - 62, Y(floor) + 5);
  }
  if (bv > 0.5) {
    g.beginPath(); g.arc(X(bt), Y(bv), 3.5, 0, 7); g.fillStyle = C.gold; g.fill(); g.strokeStyle = alpha(C.deep, .9); g.lineWidth = 1.25; g.stroke();
    g.font = `600 13px ${NUMF}`; const lx = X(bt) > w - 150; g.textAlign = lx ? "right" : "left";
    halo(g); g.fillStyle = C.gold; g.fillText(`best ${sgn(bv, 2)}`, X(bt) + (lx ? -7 : 7), Math.max(12, Y(bv) - 6)); unlit(g); g.textAlign = "left";
  }
  dot(g, X(t1), Y(lastV), col);
  let ly = clamp(Y(lastV) + 5, 13, h - 4);
  if (floor !== null && Math.abs(Y(floor) + 5 - ly) < 14) ly = Y(floor) + 5 + (Y(lastV) <= Y(floor) ? -14 : 14);   // never on top of the floor label
  ly = clamp(ly, 13, h - 4);
  g.fillStyle = col; g.font = `700 14px ${NUMF}`; g.fillText(sgn(lastV, 2), w - 62, ly);
  const ey = Math.abs(ly - (h / 2 + 16)) < 14 ? h / 2 - 5 : h / 2 + 16;   // the "entry" tag never sits on the value label
  if (Math.abs(ly - ey) >= 13) { g.fillStyle = C.mist; g.font = `500 13px ${NUMF}`; g.fillText("entry", w - 62, ey); }
}

// Keep collecting data while a chart is off screen. Repaint from the latest state
// as it approaches the viewport, even if the feed has stopped since scrolling.
const bar = document.querySelector("header.bar");
if (bar && typeof ResizeObserver !== "undefined") {
  new ResizeObserver(() => {
    document.documentElement.style.setProperty("--bar-height", bar.offsetHeight + "px");
    const strip = document.getElementById("strip");          // 29 Dec: the strip is 0 high while it has nothing to say
    document.documentElement.style.setProperty("--strip-height", (strip ? strip.offsetHeight : 32) + "px");
  }).observe(bar);
}
// 29 Dec: the strip of warnings stood under the prices as an empty dark band most of the day. It takes no room now while all of its
// boxes are hidden, and opens (in the normal flow, under the prices, over nothing) the moment one of them shows. A class set here,
// not a ":has()" rule: those made the browser search the page after every number written (23 Dec). Without this script the strip
// simply stays open, as before.
const alertStrip = document.getElementById("strip");
function stripEmpty() {
  const empty = ![...alertStrip.children].some(c => !c.hidden);
  if (alertStrip.classList.contains("is-empty") !== empty) alertStrip.classList.toggle("is-empty", empty);
}
if (alertStrip?.children && alertStrip.classList && typeof MutationObserver !== "undefined") {
  stripEmpty();
  new MutationObserver(stripEmpty).observe(alertStrip, { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden"] });
}
// The links at the top: a link to a hidden panel hides, and the link last followed is lit. Done here once per change;
// the same thing as `body:has(...)` rules made the browser search the whole page after every number written (23 Dec).
const jumpLinks = document.querySelectorAll ? [...document.querySelectorAll('.jumps a[href^="#"]:not(#jumpScores)')] : [];
function markJumps() {
  for (const a of jumpLinks) {
    const href = a.getAttribute("href"), gone = !!$(href.slice(1))?.hidden, here = location.hash === href;
    if (a.hidden !== gone) a.hidden = gone;
    if (a.hasAttribute("aria-current") !== here) here ? a.setAttribute("aria-current", "location") : a.removeAttribute("aria-current");
  }
}
if (jumpLinks.length) {
  const seen = new MutationObserver(markJumps);
  for (const a of jumpLinks) { const n = $(a.getAttribute("href").slice(1)); if (n) seen.observe(n, {attributes:true, attributeFilter:["hidden"]}); }
  window.addEventListener("hashchange", markJumps);
  markJumps();
}
const away = new Set();
if (typeof IntersectionObserver !== "undefined") {
  const visible = new IntersectionObserver(entries => {
    for (const {target, isIntersecting} of entries) {
      const id = target.id;
      if (!isIntersecting) { away.add(id); continue; }
      if (!away.delete(id) || !S) continue;
      if (id === "tri") spin();
      if (id === "futline") drawTrace(S);
      if (id === "oi") drawOI(S);
      if (id === "swline") drawStraddle(S.straddle_watch, clockSecs(S.now));
    }
  }, {rootMargin:"200px"});
  for (const id of ["tri", "futline", "oi", "swline"]) if ($(id)) visible.observe($(id));
}

function drawTrace(s) {
  if (away.has("futline")) return;
  const cv = $("futline"); if (!cv) return; const [g, w, h] = fit(cv); g.clearRect(0, 0, w, h);
  if (futBuf.length < 2) { put($("tracehint"), "waiting for prices"); return; }
  const t1 = futBuf[futBuf.length - 1][0], t0 = t1 - 300;
  const lv = [];
  if (s.episode) lv.push([s.episode.fut0, C.beacon, "move began"]);
  if (s.pos) {
    lv.push([s.pos.fut_in, C.ink, "entry"]);
    if (!s.pos.on_spot && !s.pos.fill && s.pos.exit_plan!=="premium" && !Number.isFinite(s.pos.premium_target_pct) && !nil(s.pos.stop_fut)) lv.push([s.pos.stop_fut, C.down, "stop"]);
    // D-124: a spot book's stop is on spot; draw it on the futures trace at the same distance from the entry
    else if (s.pos.on_spot && !s.pos.fill && s.pos.exit_plan!=="premium" && !Number.isFinite(s.pos.premium_target_pct) && !nil(s.pos.stop_spot) && !nil(s.pos.spot_in)) lv.push([s.pos.fut_in + (s.pos.stop_spot - s.pos.spot_in), C.down, "stop (spot)"]);
  }
  const ys = futBuf.map(x => x[1]).concat(lv.map(x => x[0]));
  let lo = Math.min(...ys), hi = Math.max(...ys); const pad = Math.max(2, (hi - lo) * .12); lo -= pad; hi += pad;
  const X = (t) => (t - t0) / 300 * (w - 84), Y = (v) => h - 14 - (v - lo) / (hi - lo) * (h - 24);
  const PW = w - 84, B = h - 14;
  // instrument grid: four quiet bands, a minute tick every 60 s, a hairline fencing off the label gutter
  for (let i = 0; i <= 4; i++) hline(g, 0, PW, 10 + i * (B - 10) / 4, alpha(C.line, i === 4 ? .9 : .42));
  g.font = `500 10px ${NUMF}`; g.fillStyle = C.dim;
  for (let m = 1; m <= 4; m++) { const x = X(t1 - m * 60); vline(g, x, 10, B, alpha(C.line, .32)); g.textAlign = "center"; g.fillText(`−${m}m`, x, h - 2); }
  g.textAlign = "left"; vline(g, PW + 2, 6, B, alpha(C.line, .7));
  if (s.episode) {                                  // the live move: a band that brightens toward now, edged where it began
    const ta = t1 - s.episode.age, ec = s.episode.dir > 0 ? C.up : C.down, xa = X(ta), xb = X(t1);
    const eg = g.createLinearGradient(xa, 0, Math.max(xa + 1, xb), 0); eg.addColorStop(0, alpha(ec, .03)); eg.addColorStop(1, alpha(ec, .13));
    g.fillStyle = eg; g.fillRect(xa, 0, xb - xa, h - 12); if (xa > 0) vline(g, xa, 0, B, alpha(ec, .45));
  }
  g.font = `600 12px ${NUMF}`;
  const taken = [12, h - 16];                       // the hi / lo scale labels own these rows
  for (const [v, col, name] of lv) {
    hline(g, 0, PW, Y(v), alpha(col, .85), [4, 4]);
    tag(g, name, w - 80, slot(taken, Y(v) + 4, 26, h - 30, 17), col, "left", w - 1);
  }
  // the futures line: ink, with a faint wash beneath it (neutral: no glow)
  const path = () => { g.beginPath(); futBuf.forEach(([t, v], i) => i && t - futBuf[i - 1][0] <= 90 ? g.lineTo(X(t), Y(v)) : g.moveTo(X(t), Y(v))); };   // a hole stays a hole
  path(); if (!futBuf.some(([t], i) => i && t - futBuf[i - 1][0] > 90)) { g.lineTo(X(futBuf[futBuf.length - 1][0]), B); g.lineTo(X(futBuf[0][0]), B); g.closePath();
  const fg = g.createLinearGradient(0, 10, 0, B); fg.addColorStop(0, alpha(C.ink, .10)); fg.addColorStop(1, alpha(C.ink, 0)); g.fillStyle = fg; g.fill(); }
  path(); g.strokeStyle = C.ink; g.lineWidth = 1.75; g.lineCap = "round"; g.stroke();
  const [tl, vl] = futBuf[futBuf.length - 1];
  dot(g, X(tl), Y(vl), C.ink, 3);
  g.font = `500 12px ${NUMF}`; g.fillStyle = C.mist; g.fillText(fmt(hi, 0), w - 80, 12); g.fillText(fmt(lo, 0), w - 80, h - 16);
  const d = s.domino || {}, fb = s.fut_book || {}, lg = s.lag || {}, bk = s.bank || {};
  const rg = s.regime || {}, ld = s.ledger || {};
  const RW = { DIRECTIONAL: "a clean move the basket confirms", BREAKOUT: "escaping the recent range", EXHAUSTION: "stretched from VWAP and stalling — don't chase",
               RANGE: "back-and-forth, no progress", COMPRESSION: "quiet and contracting", UNCERTAIN: "progress without breadth, or mixed", WARMING: "learning today's scale" };
  $("regime").hh = rg.state ? `Market: <b class="rg-${rg.state}">${rg.text}</b> — ${RW[rg.state] || ""}.${ld.today ? ` Candidates today ${ld.today} (${ld.followed} being followed).` : ""}` : "";
  put($("tracehint"), nil(d.r15) ? "" : `moved ${sgn(d.r15, 1)} points in 15 s · normal ${fmt(d.sigma15, 1)}`);
  $("futbook").hh = `Futures book: <b>${fmt(fb.sbo, 0)}</b> buy orders v <b>${fmt(fb.sso, 0)}</b> sell, order imbalance <b class="${tone(fb.imb_o)}">${sgn(fb.imb_o, 2)}</b>, whole book <b class="${tone(fb.imb_t)}">${sgn(fb.imb_t, 2)}</b> (${sgn(fb.imb_t_chg, 2)} in 30 s). Bid orders <span class="c-${fb.bid_ord_cls}">${SH[fb.bid_ord_cls] || "—"}</span>, ask orders <span class="c-${fb.ask_ord_cls}">${SH[fb.ask_ord_cls] || "—"}</span>. Book→price <b>${sgn(fb.lead, 2)}</b>.`;
}

// 5 Nov: the reviews' quant evidence (apex/engine/quantview.py). Display only; nothing here feeds a decision.
const pc = (x) => nil(x) ? "—" : `${Math.round(x * 100)}%`;
function renderQuant(s) {
  const q = s.quant || {};
  const po = q.po || {}, fl = q.flow || {}, rg = q.regime, gk = q.greeks || {};
  const race = (rr) => { const o = po[rr]; if (!o) return `${sideWord(rr)} —`;
    const u = o.up_by || [];
    const dk = nil(o.decay30) || Math.abs(o.decay30) < 0.005 ? "" : ` <span class="${o.decay30 > 0.02 ? "down" : o.decay30 < -0.02 ? "up" : ""}">${o.decay30 > 0 ? "fading" : "building"} ${fmt(Math.abs(o.decay30) * 100, 0)} pts in 30 s</span>`;
    return `<b class="${rr === "CE" ? "up" : "down"}">${sideWord(rr)}</b> +10% before −10%: 1m <b>${pc(u[0])}</b> 3m <b>${pc(u[1])}</b> 5m <b>${pc(u[2])}</b> 15m <b>${pc(u[4])}</b>, ever <b>${pc(o.ever)}</b>${dk}`; };
  setHTML($("qpo"), q.atm ? `Premium race at ${q.atm}: ${race("CE")} · ${race("PE")}` +
    `<span class="c-0">Full Black-76 repricing of target and stop, forward drift ${sgn(q.kv, 3)} pts/s (t ${sgn(q.kvt, 1)}), noise ${fmt(q.sig, 2)} pts/√s, theta as a headwind.</span>` : "Premium race: warming.");
  const fx = (rr) => { const f = fl[rr]; return f ? `${sideWord(rr)} buy/sell excitation <b class="${f.ratio > 1.25 ? "up" : f.ratio < 0.8 ? "down" : ""}">${fmt(f.ratio, 2)}</b>` : `${sideWord(rr)} —`; };
  const jz = q.jz, cs = q.cusum;
  setHTML($("qflow"), `Order flow (Hawkes): ${fx("CE")} · ${fx("PE")} · jump z <b class="${jz > 3 ? "down" : ""}">${fmt(jz, 1)}</b>${jz > 3 ? " (a jump in the last 5 min)" : ""} · drift change <b>${cs === 1 ? "up" : cs === -1 ? "down" : "none"}</b>`);
  if (rg && rg.post) {
    const names = rg.drift.map((d, k) => `${sgn(d, 0)} pts/min`);
    const st = rg.state;
    setHTML($("qstate"), `Regime (hidden Markov): state <b>${st + 1}</b> of ${rg.post.length} (drift ${names[st]}), ${pc(rg.post[st])} sure, running ${rg.run_min} min, about <b>${fmt(rg.left_min, 0)} min</b> left` +
      `<span class="c-0">${rg.post.map((p, k) => `S${k + 1} ${pc(p)}`).join(" · ")}</span>`);
  } else setHTML($("qstate"), "Regime (hidden Markov): warming (one 60-s bar at a time).");
  const gl = Object.entries(gk).map(([k, g]) => `<b>${prEsc(String(k).replace(/(\d)(CE|PE)$/,(_,n,r)=>n+" "+sideWord(r)))}</b> Δ ${fmt(g.delta, 2)} · Γ ${fmt(g.gamma * 1e3, 2)}e-3 · θ ${fmt(g.theta_min * 60, 1)}/hr · vega ${fmt(g.vega, 2)}/vol · vanna ${sgn(g.vanna * 100, 2)} Δ%/vol · charm ${sgn(g.charm_min * 6000, 2)} Δ%/hr · vomma ${fmt(g.vomma, 3)} · speed ${sgn(g.speed * 1e6, 2)}e-6`).join("<br>");
  const seen = new Set();
  const sm = q.smile ? q.smile.K.map((k, i) => [k, q.smile.res[i]]).filter(([k, r]) => !nil(r) && Math.abs(k - q.atm) <= 150 && !seen.has(k) && seen.add(k)).sort((a, b) => a[0] - b[0]) : [];
  setHTML($("qgreeks"), (gl || "Greeks: —") + (sm.length ? `<span class="c-0">Smile residual (vol pts, + rich): ${sm.map(([k, r]) => `${k} ${sgn(r, 1)}`).join(" · ")}</span>` : ""));
}

function drawOI(s) {
  const cv = $("oi"), height = Math.max(220, (s.chain || []).length * 22 + 20);
  const pr = s.pressure || {};
  put($("pcr"), nil(pr.pcr) ? "" : `put/call ${fmt(pr.pcr, 2)}, chain ${fmt(pr.chain_age, 0)} s old`);
  if (away.has("oi")) {
    if (cv.style.height !== height + "px") cv.style.height = height + "px";
    return;
  }
  const rows = (s.chain || []).slice().sort((a, b) => b[0] - a[0]);
  const [g, w, h] = fit(cv, height); g.clearRect(0, 0, w, h);
  if (!rows.length) { g.fillStyle = C.mist; g.font = `500 14px ${NUMF}`; g.fillText("Waiting for the option chain", 10, 24); return; }
  const mid = w / 2, half = mid - 34, mx = Math.max(...rows.map(r => Math.max(r[1], r[2])), 1);
  const rowH = (h - 20) / rows.length, top = 10;
  const wUp = new Set((pr.walls_up || []).map(x => x[0])), wDn = new Set((pr.walls_dn || []).map(x => x[0]));
  const Y = (k) => { // strike -> y by interpolation over the rows (rows are descending)
    if (k >= rows[0][0]) return top + rowH / 2; if (k <= rows[rows.length - 1][0]) return top + rowH * (rows.length - .5);
    for (let i = 0; i < rows.length - 1; i++) if (k <= rows[i][0] && k >= rows[i + 1][0]) return top + rowH * (i + .5 + (rows[i][0] - k) / (rows[i][0] - rows[i + 1][0]));
    return top; };
  // the strike spine: a quiet well down the middle the bars grow out of, and faint full-length tracks per row
  rrect(g, mid - 27, top, 54, rowH * rows.length, 6); g.fillStyle = alpha(C.card, .95); g.fill(); g.strokeStyle = alpha(C.line, .8); g.lineWidth = 1; g.stroke();
  g.textAlign = "center";
  rows.forEach(([k, ce, pe, cec, pec], i) => {
    const y = top + i * rowH, bh = Math.max(4, rowH - 7), isWc = wUp.has(k), isWp = wDn.has(k), isW = isWc || isWp, rr = Math.min(3, bh / 2);
    g.fillStyle = alpha(C.shelf, .28);
    rrect(g, mid - 30 - half, y + 3, half, bh, rr); g.fill(); rrect(g, mid + 30, y + 3, half, bh, rr); g.fill();
    const pEnd = alpha(C.down, isWp ? 1 : .62); const pw = pe / mx * half;      // puts: PE colour
    const cEnd = alpha(C.up, isWc ? 1 : .62); const cw = ce / mx * half;        // calls: CE colour
    if (pw >= .5) {                                 // puts: PE colour, brightening toward the bar's end; walls solid and lit
      const pg = g.createLinearGradient(mid - 30, 0, mid - 30 - pw, 0);
      pg.addColorStop(0, alpha(C.down, isWp ? .78 : .28)); pg.addColorStop(1, pEnd);
      g.fillStyle = pg; if (isWp) lit(g, C.down, 8, .5); rrect(g, mid - 30 - pw, y + 3, pw, bh, rr); g.fill(); unlit(g);
    }
    if (cw >= .5) {                                 // calls: CE colour
      const cg = g.createLinearGradient(mid + 30, 0, mid + 30 + cw, 0);
      cg.addColorStop(0, alpha(C.up, isWc ? .78 : .28)); cg.addColorStop(1, cEnd);
      g.fillStyle = cg; if (isWc) lit(g, C.up, 8, .5); rrect(g, mid + 30, y + 3, cw, bh, rr); g.fill(); unlit(g);
    }
    if (pec) { g.fillStyle = alpha(pec > 0 ? C.ink : C.mist, .9); g.fillRect(mid - 30 - Math.abs(pec) / mx * half, y + rowH - 4, Math.abs(pec) / mx * half, 2); }
    if (cec) { g.fillStyle = alpha(cec > 0 ? C.ink : C.mist, .9); g.fillRect(mid + 30, y + rowH - 4, Math.abs(cec) / mx * half, 2); }
    g.font = `${isW ? 700 : 500} 12px ${NUMF}`; g.fillStyle = isW ? C.ink : C.mist; g.fillText(k, mid, y + rowH / 2 + 4);
  });
  g.font = `600 12px ${NUMF}`;
  const spot = s.spot || s.fut;
  if (!nil(spot)) {
    const y = Y(spot); hline(g, 4, w - 4, y, C.beacon, null, 1.5);
    tag(g, `spot ${fmt(spot, 1)}`, 6, Math.max(14, y - 5), C.beacon, "left", w - 2);
  }
  const gx = s.gex || {};
  if (gx.ok) {                                   // dealer-gamma markers: flip (dashed) and max pain (dotted)
    const mark = (k, dash, label, al) => { if (nil(k) || !rows.length) return; const y = Y(k);
      hline(g, 4, w - 4, y, alpha(C.ink, .8), dash);
      tag(g, label, al === "right" ? w - 6 : 6, Math.max(14, y - 4), C.ink2, al, w - 2); };
    mark(gx.flip, [6, 4], `gamma flip ${fmt(gx.flip, 0)}`, "right"); mark(gx.max_pain, [2, 3], `max pain ${fmt(gx.max_pain, 0)}`, "left");
  }
  g.font = `500 12px ${NUMF}`;                    // the key: a side swatch beside each caption
  g.textAlign = "left"; g.fillStyle = C.down; rrect(g, 4, h - 10, 8, 8, 2); g.fill(); g.fillStyle = C.mist; g.fillText("put OI: support", 17, h - 2);
  g.textAlign = "right"; g.fillStyle = C.up; rrect(g, w - 12, h - 10, 8, 8, 2); g.fill(); g.fillStyle = C.mist; g.fillText("call OI: resistance", w - 17, h - 2);
  g.textAlign = "left";
  const gw = { DAMPEN: "dealer hedging leans against moves, so spikes tend to fade", AMPLIFY: "dealer hedging leans with moves, so spikes can run", MIXED: "dealer hedging is balanced" };
  $("gex").hh = gx.ok
    ? `Dealer gamma: <b class="${gx.regime === "AMPLIFY" ? "up" : gx.regime === "DAMPEN" ? "down" : ""}">${gx.regime.toLowerCase()}</b> (balance ${sgn(gx.balance, 2)}), ${gw[gx.regime]}. Flip ${nil(gx.flip) ? "none within 3%" : fmt(gx.flip, 0)}, call gamma wall ${nil(gx.call_wall) ? "—" : fmt(gx.call_wall, 0)}, put gamma wall ${nil(gx.put_wall) ? "—" : fmt(gx.put_wall, 0)}, max pain ${fmt(gx.max_pain, 0)}. <span class="c-0">Assumes dealers are long calls and short puts; shown as evidence only.</span>`
    : `Dealer gamma: ${gx.why || "warming"}.`;
  const f = s.force || {}, words = { "VACUUM": "estimated queue depletion beyond the level", "BREAK-IMMINENT": "thin queue near the level", "WEAKENING": "weakening", "HOLD-STRONG": "holding firm", "TESTING": "being tested", "IDLE": "no level within 5 points", "BROKE": "broke", "REJECTED": "rejected the attack", "LEFT": "price left the level" };
  // colour = which way price should go: the attack wins (dir) or the level holds (−dir); dir +1 = resistance above
  const fwin = ["VACUUM", "BREAK-IMMINENT", "BROKE"].includes(f.verdict) ? 1 : ["HOLD-STRONG", "REJECTED"].includes(f.verdict) ? -1 : 0;
  const fcls = nil(f.dir) ? "" : tone(f.dir * fwin);
  $("force").hh = f.name ? `Futures at <b>${f.name}</b> (${fmt(f.level, 0)}): <b class="${fcls}">${words[f.verdict] || f.verdict}</b>. Estimated refill ${fmt(f.rho, 2)}, depletion ${fmt(f.pi, 2)}.`
    : `Level check: ${words[f.verdict] || f.verdict || "—"}.${f.last ? ` Last: ${f.last.name} ${words[f.last.outcome] || f.last.outcome} after ${fmt(f.last.dur, 0)} s.` : ""} Room up ${pr.dest_up ? fmt(pr.dest_up.room, 0) + " pts" : "open"}, down ${pr.dest_dn ? fmt(pr.dest_dn.room, 0) + " pts" : "open"}.`;
}

// ── the Triangle ───────────────────────────────────────────────────────────
const anim = { push: 0, crowd: 0, fresh: .35, rot: 0, glow: 0, t: performance.now(), beads: {} };
// Only the shape is fixed. Apply the current rotation, centre and radius on each draw.
const spiralDecay = Array.from({length: 71}, (_, i) => Math.exp(-i * .035));
const bezelTicks = Array.from({length: 48}, (_, i) => {
  const a = i * Math.PI / 24;
  return {x: Math.cos(a), y: Math.sin(a), len: i % 12 === 0 ? 7 : i % 4 === 0 ? 4.5 : 2.5};
});

// A single state feeds both the list and multiple animation frames. Keep live
// tile references, checking the original order and weights before reusing the sort.
let tileOrder;
function rankedTiles(tiles) {
  if (!tiles || !tiles.length) return [];
  if (tileOrder && tileOrder.input.length === tiles.length &&
      tiles.every((t, i) => t === tileOrder.input[i] && Number.isFinite(t.w) && t.w === tileOrder.weights[i])) {
    return tileOrder.sorted;
  }
  const sorted = tiles.slice().sort((a, b) => b.w - a.w);
  tileOrder = {input: tiles.slice(), weights: tiles.map(t => t.w), sorted};
  return sorted;
}

// The next publication always has its own state object. Between publications
// a spot tick (or its expiry), fonts and the display can still change.
let stillTriangle;
function invalidateTriangle() { stillTriangle = null; }
document.fonts?.addEventListener?.("loadingdone", invalidateTriangle);
$("tri")?.addEventListener?.("contextrestored", invalidateTriangle);

// 23 Dec: the loop runs only while the triangle is on or near the screen. Out of view it stops asking for frames;
// the next state (render) or its return to view starts it again.
let spinning = false;
function spin() { if (!spinning && !away.has("tri")) { spinning = true; requestAnimationFrame(frame); } }
function frame(tms) {
  spinning = false;
  spin();
  if (tms - anim.t < 30) return;                     // 10 Dec: 30 frames a second, not 60 (half the canvas work)
  const dt = Math.min(.1, (tms - anim.t) / 1000); anim.t = tms;
  if (S && !away.has("tri") && !document.hidden) drawTriangle(dt, tms);
}

function drawTriangle(dt, tms) {
  const cv = $("tri"); const [g, w, h] = fit(cv);
  const still = RM.matches;                          // reduced motion: values snap, nothing turns
  const c = corners(S), k = still ? 1 : 1 - Math.exp(-dt * 6);
  if (still && stillTriangle?.state === S && stillTriangle.sp === c.sp && stillTriangle.stale === isStale() &&
      stillTriangle.cv === cv && stillTriangle.w === w && stillTriangle.h === h && stillTriangle.dpr === DPR) return;
  stillTriangle = null;
  g.clearRect(0, 0, w, h);
  for (const n of ["push", "crowd", "fresh"]) anim[n] += (clamp(c[n], 0, 1.35) - anim[n]) * k;
  const near = clamp(Math.min(anim.push, anim.crowd, c.ep ? anim.fresh : 0), 0, 1.2);
  anim.glow += ((S.pos ? 0.1 : c.closed ? 1 : near * near) - anim.glow) * k;   // holding: the triangle is background
  if (!still) anim.rot += dt * (0.04 + 0.9 * near * near);
  const col = c.dir > 0 ? C.up : C.down;
  const cx = w / 2, cy = h * .52, R = Math.min(w, h) * .21;
  const ang = [-Math.PI / 2, Math.PI * 5 / 6, Math.PI / 6];
  const P = (a, r) => [cx + Math.cos(a) * r, cy + Math.sin(a) * r];
  const fr = [anim.push, anim.crowd, anim.fresh];
  const ok = fr.map((v, i) => v >= 1 && (i < 2 || c.ep));

  // the current: spiral arms that turn faster as the corners converge (one radial wash: bright mid-field, fading out)
  const armCol = anim.glow > .6 ? C.beacon : C.refill, aA = .05 + .1 * near;
  const sg = g.createRadialGradient(cx, cy, R * .12, cx, cy, R * 2.3);
  sg.addColorStop(0, alpha(armCol, 0)); sg.addColorStop(.3, alpha(armCol, Math.min(1, aA * 1.7))); sg.addColorStop(1, alpha(armCol, aA * .3));
  g.lineWidth = 1; g.lineCap = "round"; g.strokeStyle = sg;
  for (let arm = 0; arm < 5; arm++) {
    g.beginPath();
    const start = anim.rot + arm * Math.PI * 2 / 5;
    for (let i = 0; i < spiralDecay.length; i++) {
      const r = R * 2.3 * spiralDecay[i], a = start + i * .085;
      const x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r;
      i ? g.lineTo(x, y) : g.moveTo(x, y);
    }
    g.stroke();
  }
  // sonar rings and a fixed bezel of ticks: the instrument's face
  for (let i = 1; i <= 3; i++) { g.beginPath(); g.arc(cx, cy, R * (.55 * i), 0, 7); g.strokeStyle = alpha(i === 3 ? C.strong : C.line, i === 3 ? .7 : .5); g.lineWidth = 1; g.stroke(); }
  g.strokeStyle = alpha(C.line, .9); g.lineWidth = 1;
  g.beginPath();
  const r0 = R * 1.65;
  for (const {x, y, len} of bezelTicks) {
    g.moveTo(cx + x * r0, cy + y * r0);
    g.lineTo(cx + x * (r0 + len), cy + y * (r0 + len));
  }
  g.stroke();

  // the threshold triangle (dashed, with its three set-points) and the market's triangle (filled)
  g.setLineDash([6, 6]); g.beginPath(); ang.forEach((a, i) => { const [x, y] = P(a, R); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath();
  g.strokeStyle = alpha(C.ink, .45); g.lineWidth = 1.2; g.stroke(); g.setLineDash([]);
  ang.forEach((a, i) => { const [x, y] = P(a, R); g.beginPath(); g.arc(x, y, 3, 0, 7); g.fillStyle = C.deep; g.fill(); g.strokeStyle = ok[i] ? C.beacon : alpha(C.ink, .55); g.lineWidth = 1.2; g.stroke(); });
  g.beginPath(); ang.forEach((a, i) => { const [x, y] = P(a, R * Math.max(.04, fr[i])); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath();
  const fillCol = anim.glow > .85 ? C.beacon : col, fa = .14 + .22 * near;
  const tg = g.createRadialGradient(cx, cy, 0, cx, cy, R * 1.2);
  tg.addColorStop(0, alpha(fillCol, fa * .45)); tg.addColorStop(1, alpha(fillCol, Math.min(1, fa * 1.25)));
  g.fillStyle = tg; g.fill();
  if (near > .5) lit(g, fillCol, 6 + 12 * clamp((near - .5) / .5, 0, 1), .6);    // glow only as the trigger nears
  g.strokeStyle = alpha(fillCol, .9); g.lineWidth = 2; g.lineJoin = "round"; g.stroke(); unlit(g);
  ang.forEach((a, i) => { const [x, y] = P(a, R * Math.max(.04, fr[i])); g.beginPath(); g.arc(x, y, 2.6, 0, 7); g.fillStyle = ok[i] ? C.beacon : fillCol; g.fill(); });

  // the eye
  const er = R * (.12 + .32 * anim.glow);
  const grd = g.createRadialGradient(cx, cy, 0, cx, cy, er * 2.2);
  grd.addColorStop(0, alpha(C.beacon, .2 + .75 * anim.glow)); grd.addColorStop(.45, alpha(C.beacon, .12 * anim.glow + .03)); grd.addColorStop(1, alpha(C.beacon, 0));
  g.fillStyle = grd; g.beginPath(); g.arc(cx, cy, er * 2.2, 0, 7); g.fill();

  // one orchestrated moment: the entry shock-wave
  const since = (tms - flashAt) / 1000;
  if (since < 1.6 && !RM.matches && !S.pos) { g.beginPath(); g.arc(cx, cy, R * (.3 + since * 1.4), 0, 7); g.strokeStyle = alpha(C.beacon, .8 * (1 - since / 1.6)); g.lineWidth = 3; g.stroke(); }

  // corner labels
  const d0 = S.domino || {}, p = S.params || { m_star: 2, s_star: .5 };
  const lab = c.spot ? [
    ["Break", c.warming ? "range warming" : `Nifty ${fmt(c.sp, 1)} vs ${c.dir > 0 ? "high " + fmt(c.hi, 1) : "low " + fmt(c.lo, 1)}`],
    ["Swing", c.warming ? "—" : c.free ? "free to trade" : "same swing as last trade"],
    ["Data", nil(c.age) ? "—" : c.age <= 5 ? `spot ${fmt(c.age, 1)} s fresh` : `spot ${fmt(c.age, 0)} s old`],
  ] : [
    ["Push", `futures ${sgn((d0.z || 0) * c.dir, 1)} of ${p.m_star}`],
    ["Together", `${pct(c.dir > 0 ? d0.S_up : d0.S_dn)} of ${Math.round(p.s_star * 100)}% weight`],
    ["Fresh", c.ep ? (nil(S.late) ? "—" : S.late < 1 ? `${Math.round((1 - S.late) * 100)}% of room left` : "too late") : "no move yet"],
  ];
  g.textAlign = "center";
  ang.forEach((a, i) => {
    const [x, y] = P(a, R + 30);
    if (ok[i]) lit(g, C.beacon, 10, .5); else halo(g);       // a met corner glows gold; the rest get a dark legibility halo
    g.font = `700 ${Math.max(14, R * .085)}px ${NUMF}`; g.fillStyle = ok[i] ? C.beacon : C.ink; g.fillText(lab[i][0], x, y + (i === 0 ? -10 : 6));
    if (!ok[i]) halo(g);
    g.font = `500 ${Math.max(12, R * .06)}px ${NUMF}`; g.fillStyle = ok[i] ? C.beacon : C.mist; g.fillText(lab[i][1], x, y + (i === 0 ? 8 : 24));
    unlit(g);
  });

  // the heavyweights orbit and are pulled in when they join the move
  const tiles = rankedTiles(S.tiles), n = tiles.length;
  const first = S.episode && S.episode.first;
  tiles.forEach((t, j) => {
    const pull = clamp(((t.z || 0) * c.dir) / 2, 0, 1);
    const b = anim.beads[t.sym] || (anim.beads[t.sym] = { pull: 0 });
    b.pull += (pull - b.pull) * k;
    const a = anim.rot * .35 + j * Math.PI * 2 / n - Math.PI / 2;
    const [x, y] = P(a, R * (2.02 - .52 * b.pull));
    const rad = Math.max(3, Math.sqrt(t.w) * R * .032);
    const mv = t.m || 0, bc = mv > 0 ? C.up : mv < 0 ? C.down : C.mist;
    const strength = clamp(Math.abs(t.z || 0) / 2, .2, 1);
    if (b.pull > .3) { g.beginPath(); g.moveTo(x, y); const [x2, y2] = P(a, R * (2.02 - .52 * b.pull) + rad * 3); g.lineTo(x2, y2); g.strokeStyle = alpha(bc, .4 * b.pull); g.lineWidth = rad * .9; g.lineCap = "round"; g.stroke(); }
    g.beginPath(); g.arc(x, y, rad, 0, 7); g.fillStyle = alpha(bc, .25 + .7 * strength); g.fill();
    g.strokeStyle = alpha(bc, .35 + .6 * strength); g.lineWidth = 1; g.stroke();
    if (t.sym === first) { g.beginPath(); g.arc(x, y, rad + 2.5, 0, 7); lit(g, C.beacon, 8, .5); g.strokeStyle = C.beacon; g.lineWidth = 1.75; g.stroke(); unlit(g); }
    if (t.w >= 3.3 || t.sym === first) { g.font = `600 ${Math.max(11, R * .05)}px ${NUMF}`; halo(g); g.fillStyle = t.sym === first ? C.beacon : C.ink; g.fillText(t.sym, x, y - rad - 5); unlit(g); }
  });
  g.textAlign = "left";
  if (still) stillTriangle = {state: S, sp: c.sp, stale: isStale(), cv, w, h, dpr: DPR};
}

// ── straddle watch ─────────────────────────────────────────────────────────
// A FIXED strike's CE+PE (the live ATM re-centres and makes the usual straddle chart jump).
// The chart: the straddle (ink), what theta alone would have done to it since the anchor
// (dashed), its VWAP, every spike (gold) and every ATM roll (blue). The leg that carries a
// spike — rising delta, price moving faster than theta — is the gamma leg.
let swSig = null;      // not "": that is also the mark of a day without a spike, so its sentence was never written (docs/194 panel 222)
function renderStraddle(s, now) {
  const w = s.straddle_watch;
  const hint = $("swhint"), stateEl = $("swstate"), legsEl = $("swlegs"), tb = $("swt").querySelector("tbody");
  if (!w || nil(w.K)) {
    hint.hh = ""; stateEl.hh = "Waiting for the ATM straddle"; legsEl.hh = ""; tb.hh = ""; swSig = null;
    drawStraddle(null); return;
  }
  hint.hh = `strike <b>${w.K}</b> since ${w.since || "—"}${s.atm !== w.K ? ` · model ATM ${s.atm}` : ""} · straddle <b>${fmt(w.px, 1)}</b> from ${fmt(w.open_px, 1)}${nil(w.vwap) ? "" : `, VWAP ${fmt(w.vwap, 1)}`}`;
  const L = w.legs || {}, sp = w.spike;
  legsEl.hh = ["CE", "PE"].map(rr => {
    const l = L[rr] || {};
    const dd = l.ddelta, rising = !nil(dd) && dd >= 0.03;
    return `<div class="sw-leg ${rr.toLowerCase()}${w.leg === rr ? " gamma" : ""}">
      <div class="h"><b>${w.K} ${rr === "CE" ? "CALL" : "PUT"}</b><span class="px ${tone(l.chg5)}">${fmt(l.px ?? (rr === "CE" ? w.ce : w.pe), 2)}</span></div>
      <span>5 min <b class="${tone(l.chg5)}">${sgn(l.chg5, 1)}</b></span><span>1 min <b class="${tone(l.chg1)}">${sgn(l.chg1, 2)}</b>${nil(l.acc) ? "" : ` <small class="${tone(l.acc)}">${l.acc > 0 ? "faster" : l.acc < 0 ? "slower" : ""}</small>`}</span>
      <span>delta <b>${fmt(l.delta5, 2)}</b> → <b class="${rising ? "beacon" : ""}">${fmt(l.delta, 2)}</b></span><span>gamma <b>${nil(l.gamma) ? "—" : (l.gamma * 1000).toFixed(2) + "‰"}</b></span>
      <span>theta <b>${nil(l.theta) ? "—" : fmt(l.theta, 3)}</b>/min</span><span>${nil(l.theta) || nil(l.chg5) ? "" : `vs <b class="${tone(l.chg5 - l.theta * 5)}">${sgn(l.chg5 - l.theta * 5, 1)}</b> over theta`}</span>
    </div>`;
  }).join("");
  let txt, cls = "sw-state";
  if (sp) {
    cls += " spike";
    txt = `<b>SPIKE</b> on the ${sp.leg} leg, ${fmt(sp.age, 0)} s in: straddle ran <b>${sgn(sp.peak_excess, 1)}</b> over theta, the ${sp.leg} is <b>${sgn(sp.leg_move, 1)}</b> since it started (delta ${fmt(sp.delta0, 2)} → ${fmt(sp.delta_now, 2)}), futures <b>${sgn(sp.fut_move, 1)}</b> its way.`;
  } else if (w.state === "VOL-SPIKE") {
    txt = `Premium rising on <b>both</b> legs (${sgn(w.excess, 1)} over theta in 5 min): IV, not direction — no leg favoured.`;
  } else if (w.state === "WARMING") {
    txt = `Warming up: five minutes of this strike's prices needed before a spike can be measured.`;
  } else {
    txt = `${w.state === "DECAYING" ? "Decaying as a straddle should" : "Flat"}: <b>${sgn(w.drift_min, 2)}</b>/min over 10 min vs theta <b>${sgn(w.theta_min, 2)}</b>; 5-min change ${sgn(w.chg5, 1)} (${sgn(w.excess, 1)} over theta, spike at +${fmt(w.thr, 1)}).`;
  }
  stateEl.className = cls; stateEl.hh = txt;
  const rows = (w.spikes || []).map(x => `<tr><td>${x.t0}</td><td class="${x.leg === "CE" ? "up" : "down"}">${x.K} ${x.leg}</td><td class="r">+${fmt(x.peak_excess, 1)}</td><td class="r ${tone(x.leg_move)}">${sgn(x.leg_move, 1)}</td><td class="r ${tone(x.fut_move)}">${sgn(x.fut_move, 1)}</td><td>${x.ended ? `${x.ended} · ${x.end_why}` : "<b class=\"beacon\">live</b>"}</td></tr>`)
    .concat((w.shifts || []).slice().reverse().map(x => `<tr class="mist"><td>${x.t}</td><td colspan="5">ATM rolled ${x.from} → ${x.to}: straddle ${fmt(x.s_before, 1)} → ${fmt(x.s_after, 1)}</td></tr>`));
  const sig = rows.join("|");
  if (sig !== swSig) { swSig = sig; tb.hh = rows.length ? rows.join("") : `<tr><td colspan="6" class="empty">No spike yet today. A spike is the straddle gaining more than theta should let it in 5 minutes.</td></tr>`; }
  drawStraddle(w, now);
}

function drawStraddle(w, now) {
  if (away.has("swline")) return;
  const cv = $("swline"); const [g, wd, h] = fit(cv); g.clearRect(0, 0, wd, h);
  const ser = (w && w.series) || [];
  if (ser.length < 2) { g.fillStyle = C.mist; g.font = `500 13px ${NUMF}`; g.fillText("Collecting the straddle's path", 10, 24); return; }
  const t1 = ser[ser.length - 1][0], span = Math.max(900, Math.min(7200, t1 - ser[0][0])), t0 = t1 - span;
  const pts = ser.filter(p => p[0] >= t0);
  const ys = [];
  for (const p of pts) { if (!nil(p[1])) ys.push(p[1]); if (!nil(p[4])) ys.push(p[4]); }
  if (w.vwap) ys.push(w.vwap);
  let lo = Math.min(...ys), hi = Math.max(...ys); const pad = Math.max(1, (hi - lo) * .15); lo -= pad; hi += pad;
  const RW = 56, X = (t) => (t - t0) / span * (wd - RW), Y = (v) => h - 16 - (v - lo) / (hi - lo) * (h - 28);
  const PW = wd - RW, B = h - 16;
  // instrument grid: four quiet bands and the gutter hairline
  for (let i = 0; i <= 4; i++) hline(g, 0, PW, 12 + i * (B - 12) / 4, alpha(C.line, i === 4 ? .9 : .42));
  vline(g, PW + 1, 4, B, alpha(C.line, .7));
  g.font = `600 12px ${NUMF}`;
  // spike windows (engine clock, seconds — same clock as the series): a gold wash, capped with a gold rule
  for (const x of w.spikes || []) {
    if (nil(x.t_s)) continue;
    const xa = X(x.t_s), xb = X(nil(x.end_s) ? t1 : x.end_s);
    if (xb > 0 && xa < PW) {
      const x0 = Math.max(0, xa), x1 = Math.min(PW, xb);
      const bg = g.createLinearGradient(0, 0, 0, h - 14); bg.addColorStop(0, alpha(C.beacon, .16)); bg.addColorStop(1, alpha(C.beacon, .04));
      g.fillStyle = bg; g.fillRect(x0, 0, x1 - x0, h - 14); g.fillStyle = alpha(C.beacon, .7); g.fillRect(x0, 0, x1 - x0, 2);
    }
  }
  // ATM rolls
  for (const x of w.shifts || []) {
    if (nil(x.t_s) || x.t_s < t0) continue;
    vline(g, X(x.t_s), 0, h - 14, alpha(C.refill, .7), [3, 4]);
    tag(g, `${x.from}→${x.to}`, X(x.t_s) + 4, 14, C.refill, "left", PW);
  }
  // theta-only path
  g.strokeStyle = alpha(C.mist, .8); g.setLineDash([4, 5]); g.lineWidth = 1.2; g.beginPath();
  let started = false;
  for (const p of pts) { if (nil(p[4])) continue; started ? g.lineTo(X(p[0]), Y(p[4])) : g.moveTo(X(p[0]), Y(p[4])); started = true; }
  g.stroke(); g.setLineDash([]);
  // VWAP
  if (w.vwap) hline(g, 0, PW, Y(w.vwap), alpha(C.refill, .55));
  // the straddle: a faint wash beneath, then the line (gold and lit only during a spike)
  const sc = w.spike ? C.beacon : C.ink;
  const trace = () => { g.beginPath(); let st = false, xf = 0, xl = 0;
    for (const p of pts) { if (nil(p[1])) continue; const x = X(p[0]); st ? g.lineTo(x, Y(p[1])) : (g.moveTo(x, Y(p[1])), xf = x); st = true; xl = x; }
    return [st, xf, xl]; };
  const [any, xf, xl] = trace();
  if (any) {
    g.lineTo(xl, B); g.lineTo(xf, B); g.closePath();
    const fg = g.createLinearGradient(0, 12, 0, B); fg.addColorStop(0, alpha(sc, w.spike ? .16 : .10)); fg.addColorStop(1, alpha(sc, 0)); g.fillStyle = fg; g.fill();
    trace(); g.strokeStyle = sc; g.lineWidth = 1.8; g.lineCap = "round"; if (w.spike) lit(g, C.beacon, 8, .5); g.stroke(); unlit(g);
  }
  const lp = pts[pts.length - 1];
  const taken = [];                                   // label rows already used on the right margin
  const place = (y) => slot(taken, y, 14, h - 20, 17);
  if (w.vwap) tag(g, "vwap " + fmt(w.vwap, 1), wd - 1, place(Y(w.vwap) + 4), C.refill, "right", wd - 1);
  if (!nil(lp[1])) { dot(g, X(lp[0]), Y(lp[1]), sc, 3); g.font = `700 12px ${NUMF}`; tag(g, fmt(lp[1], 1), wd - 1, place(Y(lp[1]) + 4), sc, "right", wd - 1); g.font = `600 12px ${NUMF}`; }
  if (!nil(lp[4])) tag(g, "theta " + fmt(lp[4], 1), wd - 1, place(Y(lp[4]) + 4), C.mist, "right", wd - 1);
  g.font = `500 11px ${NUMF}`; g.fillStyle = C.mist; g.fillText(`${Math.round(span / 60)} min`, 4, h - 3);
}

// ── lower panels ───────────────────────────────────────────────────────────
function renderHeavy(s) {
  const d = (s.episode && s.episode.dir) || (s.domino && s.domino.dir) || 1, first = s.episode && s.episode.first;
  const tiles = rankedTiles(s.tiles);
  const fo = {}; for (const e of s.eq || []) fo[e.sym] = nil(e.fut_oi_chg) ? "—" : sgn(e.fut_oi_chg, 0);
  const mx = Math.max(3, ...tiles.map(t => Math.abs(t.m || 0)));
  $("hw").hh = tiles.map(t => {
    const m = t.m || 0, wd = Math.abs(m) / mx * 50, join = (t.z || 0) * d >= 1;
    return `<div class="hrow"><span class="s ${t.sym === first ? "first" : ""}" title="z ${fmt(t.z, 1)}, volume ${fmt(t.act, 1)}× its normal, futures OI ${fo[t.sym] ?? "—"} over up to 31 min">${t.sym}</span><span class="w">${fmt(t.w, 1)}%</span>
      <span class="track"><i class="${join ? "join" : ""}" style="left:${m >= 0 ? 50 : 50 - wd}%;width:${wd}%;background:${m >= 0 ? C.up : C.down};color:${m >= 0 ? C.up : C.down}"></i></span>
      <span class="v ${tone(m)}">${nil(t.m) ? "—" : sgn(m, 2)}</span></div>`;
  }).join("");
  const dm = s.domino || {};
  put($("hwhint"), nil(dm.Mb) ? "in Nifty points" : `basket implies ${sgn(dm.Mb, 1)} pts, futures moved ${sgn(dm.Mf, 1)}, lag ${sgn(dm.gap, 1)}`);
  // K4-10: these chips had no label. They are the other watched stocks (banks, finance, insurance), outside the fourteen above.
  const hw2 = (s.eq || []).filter(e => !e.wn).map(e => `<span>${e.sym} <b class="${tone(e.chg)}">${sgn(e.chg)}%</b></span>`).join("");
  $("hw2").hh = hw2 ? `<small>Other bank and finance stocks · since the close</small>${hw2}` : "";
}

// Closed trades. The account owns the cash result. Rule prices, last trades
// and this tab's observed scores are separate evidence, with different coverage.
let tradesSig = "";
const ttClock = (s) => /^\d\d:\d\d(?::\d\d)?$/.test(s || "") ? s : "—";
const ttIST = (epoch) => Number.isFinite(epoch) && epoch >= 1e9 && epoch < 1e10
  ? new Date((epoch + 19800) * 1000).toISOString().slice(11, 19) : "—";
const ttPositive = (x) => Number.isFinite(x) && x > 0;
const ttPct = (x) => Number.isFinite(x) ? `${sgn(x, 1)}%` : "—";

function ttScenario(cv) {
  const rc = cv?.reach, p20 = rc?.p?.["20"], guide = rc?.status === "first_passage_v3_guide";
  const chips = cv?.chips_checked?.chips;
  const race = Array.isArray(chips) && chips.length === 3 &&
    chips.every(c => Array.isArray(c) && Number.isFinite(c[1])) ? prRace(cv) : null;
  const limit = ttPositive(rc?.minutes) ? ` within ${fmt(rc.minutes, 0)} min` : "";
  if (race?.checked) return {
    label: `+20% before stop · ${fmt(race.t, 1)}%${guide ? " guide" : " adjusted"}`,
    note: `Stop before +20% · ${fmt(race.s, 1)}% · neither ${fmt(race.none, 1)}%${limit}. Adjusted on recorded trades.${guide ? " Outside the model’s historical coverage." : ""}`
  };
  if ((guide || ["first_passage_v3", "first_passage_v3_shown"].includes(rc?.status)) &&
      Number.isFinite(p20) && p20 >= 0 && p20 <= 100) return {
    label: `+20% before stop · ${fmt(p20, 1)}%${guide ? " guide" : ""}`,
    note: `Entry estimate of reaching +20% before the stop${limit}.${guide ? " Outside the model’s historical coverage." : ""}`
  };
  const tier = String(cv?.tier || "");
  return { label: "", note: (tier && !/^(HIGHER|LOWER)[ -]ODDS$/.test(tier)
    ? `Entry class · ${tier === "SUPER-RUNNER" ? "Legacy high score" : tier.replace("-", " ")}. ` : "") +
    "No verified target estimate recorded." };
}

// In the receipt keep the observed quote, the rule price and the account's
// paper price distinct. A best quote need not be executable for every unit.
const ttDelta = (d) => Math.abs(d) < .005 ? "under 0.01" : fmt(Math.abs(d));
function ttOutcome(t, account, gross, charge) {
  if (t.adjustment) return "Account correction. Excluded from wins and losses.";
  if (!account) return "Only the rule’s prices are recorded. Fees are excluded.";
  if (!Number.isFinite(account.net)) return "The final result is unavailable.";
  if (account.unpriced) return "A quote was missing. The account used the rule price for that side.";
  if (!Number.isFinite(gross)) return "The account result is recorded, but a price or quantity is missing.";
  if (charge === null) return "The account result is recorded. The fee breakdown is missing.";
  if (Math.abs(gross - charge - account.net) > .011) return "The published prices and fees do not explain the account result.";
  if (gross > 0 && account.net < 0) return `Fees of ${inr2(charge)} exceeded the ${inr2(gross)} gain.`;
  if (gross > 0 && account.net === 0) return "Fees used up the entire gain.";
  if (gross === 0) return account.net < 0 ? "Bought and sold at the same price. The loss was fees." : "Bought and sold at the same price.";
  if (gross < 0 && t.pnl_rs > 0) return `The rule showed a gain. The account lost ${inr2(-gross)} before fees.`;
  if (account.net > 0 && t.pnl_rs < 0) return "Better paper prices turned the rule’s loss into a gain.";
  const delta = t.fill_exit - t.fill_entry;
  return `Sold ${ttDelta(delta)} pts ${delta > 0 ? "above" : "below"} the buy price.`;
}

function ttFillComparison(t, qty, account) {
  if (!account || t.adjustment || !qty || ![t.entry, t.exit, t.fill_entry, t.fill_exit].every(ttPositive)) return "";
  const buy = t.fill_entry - t.entry, sale = t.fill_exit - t.exit;
  const leg = (label, d) => d === 0 ? `${label} at the rule price` :
    `${label} ${ttDelta(d)} pts ${d > 0 ? "above" : "below"} the rule price`;
  const effect = (sale - buy) * qty;
  const kind = account.unpriced ? "A rule price replaced a missing quote." :
    account.legs.includes("unknown") ? "The pricing method is incomplete." :
    account.est ? "At least one price is an estimate at the best quote." : "Both prices use the order book for the full quantity.";
  return `<p>${leg("Bought", buy)}. ${leg("Sold", sale)}. ${kind}<br>Effect on ${qty} units before fees · ${sinr2(Math.abs(effect) < .005 ? 0 : effect)}</p>`;
}

function ttPath(t, range, qty, buy, sell) {
  const entry = ttPositive(t.entry) ? t.entry : null;
  const peak = entry && Number.isFinite(t.peak_pts) && t.peak_pts >= 0 ? entry + t.peak_pts : null;
  const trough = entry && Number.isFinite(t.worst_pts) && t.worst_pts <= 0 && entry + t.worst_pts > 0
    ? entry + t.worst_pts : null;
  const browserHigh = ttPositive(range?.priceHigh) ? range.priceHigh : null;
  const browserLow = ttPositive(range?.priceLow) ? range.priceLow : null;
  const seen = (browserHigh || browserLow) && !(browserHigh && browserLow && browserHigh < browserLow);
  const hi = seen && browserHigh ? Math.max(browserHigh, peak ?? 0) : peak;
  const lo = seen && browserLow ? Math.min(browserLow, trough ?? Infinity) : trough;
  // The source may have closed on a different mark, or above the last
  // observation. Never call the difference an obtainable account profit.
  const diff = hi && ttPositive(t.exit) ? Math.round((hi - t.exit) * 100) / 100 : null;
  const gap = diff === null ? "Sale gap unavailable" : diff === 0 ? "Signal sold at high"
    : `Signal sale ${fmt(Math.abs(diff))} pts ${diff < 0 ? "above" : "below"} high`;
  const back = diff > 0 && entry && hi > entry && qty ? ` · ${inr((hi - t.exit) * qty)} off high at signal prices before fees` : "";
  const source = seen ? "Engine and browser samples" : "Engine samples";
  const premium = `High ${fmt(hi)} · Low ${fmt(lo)}`;
  const peakTime = peak != null && hi === peak && t.peak_t >= t.t_in && t.peak_t <= t.t_out && ttIST(t.peak_t) !== "—"
    ? " · high at " + ttIST(t.peak_t) : "";
  const score = Number.isFinite(range?.high) && Number.isFinite(range?.low) && range.high >= range.low
    ? `High ${sgn(range.high, 0)} at ${ttClock(range.highAt)} · Low ${sgn(range.low, 0)} at ${ttClock(range.lowAt)}<br>Browser observations from ${ttClock(range.from)} IST`
    : "No scores saved in this browser for this trade.";
  const toBuy = hi && ttPositive(buy) ? hi - buy : null;
  const toSell = hi && ttPositive(sell) ? sell - hi : null;
  const vsBuy = toBuy === null ? (hi ? "Buy price unavailable" : "No high recorded")
    : toBuy === 0 ? "High matched the buy price" : `High ${ttDelta(toBuy)} pts ${toBuy < 0 ? "below" : "above"} buy`;
  const vsSell = toSell === null ? "" : toSell === 0 ? "Sold at the recorded high"
    : `Sold ${ttDelta(toSell)} pts ${toSell < 0 ? "below" : "above"} high`;
  return {
    cell: `<span class="tt-range">${premium}</span><small class="${toBuy < 0 ? "tt-short" : ""}">${vsBuy}</small>${vsSell ? `<small>${vsSell}</small>` : ""}${peakTime ? `<small>High at ${ttIST(t.peak_t)} IST</small>` : ""}`,
    detail: `<div><b>Observed premium</b>${premium}${peakTime}<br>${source}${!lo ? " · low unavailable" : ""}. The engine starts its peak at the rule entry.<p>${gap}${back}. Samples can miss ticks. A high does not guarantee a sale at that price.</p></div>
      <div><b>Trade score · −100 to +100</b>${score}</div>`
  };
}

// Insert a full-width detail row only on demand. Keep the keyboard target
// in its original cell, and use the trade identity rather than its row index
// to restore open details when a new sale arrives.
function ttOpen(button, open) {
  const row = button.closest("tr");
  let extra = row.nextElementSibling;
  if (!extra?.classList.contains("tt-extra")) {
    if (!open) return;
    extra = document.createElement("tr");
    extra.className = "tt-extra";
    const cell = extra.insertCell(), panel = button.nextElementSibling;
    cell.colSpan = 7;
    panel.hidden = false;
    cell.appendChild(panel);
    row.after(extra);
  }
  extra.hidden = !open;
  button.setAttribute("aria-expanded", String(open));
}

function ttPaint(body, html) {
  if (!body._ttBound && body.addEventListener) {
    body.addEventListener("click", e => {
      const button = e.target.closest(".tt-toggle");
      if (button) ttOpen(button, button.getAttribute("aria-expanded") !== "true");
    });
    body._ttBound = true;
  }
  const opened = new Set(Array.from(body.querySelectorAll?.('.tt-toggle[aria-expanded="true"]') || [], b => b.dataset.trade));
  const focus = body.contains?.(document.activeElement) ? document.activeElement.dataset?.trade : null;
  body.innerHTML = html;
  if (opened.size || focus) for (const b of body.querySelectorAll(".tt-toggle")) {
    if (opened.has(b.dataset.trade)) ttOpen(b, true);
    if (b.dataset.trade === focus) b.focus({ preventScroll: true });
  }
}

function ttReceipt(t, range, session, i, fallbackLot) {
  const { time_in, time_out } = t, start = ttClock(time_in), end = ttClock(time_out);
  const hold = dur(Number.isFinite(t.hold_s) ? t.hold_s :
    start.length === 8 && end.length === 8 ? hm(end) - hm(start) : null);
  const lots = Number.isSafeInteger(t.lots) && t.lots > 0 ? t.lots : null;
  const units = t.qty ?? (lots && fallbackLot ? lots * fallbackLot : null);
  const qty = Number.isSafeInteger(units) && units > 0 ? units : null;
  const size = `${lots ?? "—"} lot${lots === 1 ? "" : "s"}, ${qty ?? "—"} units`;
  const contract = `${ttPositive(t.strike) ? Math.round(t.strike) : "—"} ${sideWord(t.rr)}`;
  const expiry = t.expiry || String(t.key || "").split("|")[2];
  const exp = /^\d{4}-(0[1-9]|1[012])-(0[1-9]|[12]\d|3[01])$/.test(expiry || "") ? dmy(expiry) : "—";
  const ta = acctOf(t), basis = soldLine(t).words.split(" · ").pop();
  const buy = ta ? t.fill_entry : t.entry, sell = ta ? t.fill_exit : t.exit;
  const paid = qty && ttPositive(buy) ? qty * buy : null, amount = ta ? ta.net : t.pnl_rs;
  const result = t.adjustment || !Number.isFinite(amount) ? null : amount;
  const netRet = paid && Number.isFinite(result) ? 100 * result / paid : null;
  const ruleRet = Number.isFinite(t.ret_pct) ? t.ret_pct :
    ttPositive(t.entry) && Number.isFinite(t.pnl_pts) ? 100 * t.pnl_pts / t.entry : null;
  const charge = Number.isFinite(t.fees_rs) && t.fees_rs >= 0 ? t.fees_rs : null;
  const gross = paid && ttPositive(sell) ? (sell - buy) * qty : null;
  const prices = `${fmt(ttPositive(buy) ? buy : null)} → ${fmt(ttPositive(sell) ? sell : null)}`;
  const move = ta ? `${t.adjustment ? "Adjustment" : "Net " + ttPct(netRet)} · fees ${inr(charge)}` : `Signal · ${ttPct(ruleRet)} before fees`;
  const why = SOLD_WHY[code(t.reason)] || plainWhy(t.reason) || "—";
  const desc = plainWhy(t.reason), scenario = ttScenario(t.conviction), path = ttPath(t, range, qty, buy, sell);
  const outcome = ttOutcome(t, ta, gross, charge);
  const key = JSON.stringify([session, t.key, t.src, t.strike, t.rr, t.t_in ?? start, t.t_out ?? end]);
  const id = `tt-breakdown-${i}`;
  const buyDelay = Number.isFinite(t.fill_delay_s) ? ` · delay ${fmt(t.fill_delay_s)} s` : "";
  const slip = Number.isFinite(t.fill_slip) ? ` · signal fill vs trigger ${sgn(t.fill_slip)} pts` : "";
  const rule = `signal ${fmt(t.entry)} → ${fmt(t.exit)} · signal price ${sinr(t.pnl_rs)} · ${sgn(t.pnl_pts)} pts · ${ttPct(ruleRet)} · before charges`;
  const details = `<div class="tt-breakdown" id="${id}" hidden>
    <div><b>${ta ? "Paper account" : "Signal prices"}</b>${size} · ${inr(paid)} ${ta ? "paid" : "deployed"} · ${prices}<br>
      ${ta ? `Gross ${sinr2(gross)} · fees ${inr2(charge)} · net ${sinr2(amount)}<br>${acctTag(ta)}<br>${ta.why ? prEsc(ta.why) + "<br>" : ""}` : ""}
      Capital after ${inr(nil(t.capital_after) ? null : Math.floor(t.capital_after + 0.4999))}${ta && !t.adjustment ? "<br>Net % uses premium paid before fees." : ""}</div>
    <div><b>Rule prices · ${prEsc(t.src ? bookFull(t.src) : "source unknown")}</b>${rule}
      ${ttFillComparison(t, qty, ta)}</div>
    <div><b>What triggered the sale · IST</b>Buy ${ttIST(t.trigger_t)}${buyDelay}${slip}<br>Sell ${ttIST(t.exit_trigger_t)} · sold ${end}<br>
      Entry bid / ask ${fmt(t.entry_bid)} / ${fmt(t.entry_ask)}<br>Spot at entry ${fmt(t.spot_in)} · best for this side ${fmt(t.best_spot)}<br>
      ${prEsc(desc || "Exit reason unavailable")}${desc !== t.reason && t.reason ? "<br>" + prEsc(t.reason) : ""}</div>
    ${path.detail}
    <div><b>Entry scenario</b>${scenario.label ? prEsc(scenario.label) + "<br>" : ""}${prEsc(scenario.note)} The exit can differ. This does not estimate the chance of a profitable sale.</div>
  </div>`;
  return `<tr class="t r-${code(t.reason).replace(/[^A-Z-]/g, "")} ${result > 0 ? "win" : result < 0 ? "loss" : ""} ${String(t.rr || "").toLowerCase().replace(/[^a-z]/g, "")}">
    <td class="when"><span class="tt-times">${start} → ${end}</span><small>Held ${hold}</small></td>
    <td class="bk">${prEsc(bookFull(t.src))}<small class="tt-outcome">${prEsc(outcome)}</small>${scenario.label ? `<small>${prEsc(scenario.label)}</small>` : ""}</td>
    <td class="ct">${prEsc(contract)}<small>Expires ${exp}</small><small>${size}</small></td>
    <td class="tt-prices">${prices}<small class="tt-return">${move}</small><small>${ta ? "Account" : "Signal"} · ${inr(paid)} ${ta ? "paid" : "deployed"}</small></td>
    <td class="tt-path">${path.cell}</td>
    ${ta ? `<td class="r rs ${tone(ta.net)}"${Number.isFinite(ta.net) ? ` title="${sinr2(ta.net)} · ${prEsc(basis)}"` : ` title="${prEsc(basis)}"`}>${sinr(ta.net)}${basis === "full-size prices" ? "" : `<small>${prEsc(basis)}</small>`}</td>` : `<td class="r rs ${tone(t.pnl_rs)}">${sinr(t.pnl_rs)}<small>before charges</small></td>`}
    <td class="why">${prEsc(why.charAt(0).toUpperCase() + why.slice(1))}
      <button type="button" class="tt-toggle" aria-controls="${id}" aria-expanded="false" data-trade="${prEsc(key)}"
        aria-label="Details for ${prEsc(contract)} bought at ${start}">Details</button>${details}</td></tr>`;
}

// The feed can contain just the latest 25 sales. Only total a full, priced
// account day, and reconcile in paise before showing the extra breakdown.
function ttDay(rows, b) {
  const a = b.acct;
  if (!rows.length || a?.reconciled !== true || a.unknown || a.adj_n || a.legacy_n || a.incomplete ||
      rows.length !== b.trades || rows.length !== a.trades || ![a.net_rs, a.day_rs, a.fees_rs].every(Number.isFinite)) return "";
  let won = 0, lost = 0, fees = 0, wins = 0, losses = 0, estimated = 0;
  const paise = x => Math.round(x * 100);
  for (const t of rows) {
    const ac = acctOf(t);
    if (!ac || ac.adj || ac.unpriced || t.unpriced || ac.legs.includes("unknown") || !Number.isFinite(ac.net) ||
        !Number.isFinite(t.fees_rs) || t.fees_rs < 0 || !Number.isSafeInteger(t.qty) || t.qty < 1 ||
        !ttPositive(t.fill_entry) || !ttPositive(t.fill_exit) ||
        Math.abs((t.fill_exit - t.fill_entry) * t.qty - t.fees_rs - ac.net) > .011) return "";
    if (ac.net > 0) { won += paise(ac.net); wins++; }
    if (ac.net < 0) { lost += paise(ac.net); losses++; }
    fees += paise(t.fees_rs);
    if (ac.est) estimated++;
  }
  if (wins !== a.wins || losses !== a.losses || won + lost !== paise(a.net_rs) ||
      won + lost !== paise(a.day_rs) || fees !== paise(a.fees_rs)) return "";
  const note = estimated ? `${estimated} of ${rows.length} trade${rows.length === 1 ? "" : "s"} used a best-price estimate` : "Full quantity priced from the order book";
  return `<div class="tt-summary">
    <span>Won after fees <b class="${tone(won)}">${sinr2(won / 100)}</b></span>
    <span>Lost after fees <b class="${tone(lost)}">${sinr2(lost / 100)}</b></span>
    <span>Fees already deducted <b>${inr2(fees / 100)}</b></span>
    <span>Average net per trade <b>${sinr2((won + lost) / (100 * rows.length))}</b></span>
    <small>${note}</small>
  </div>`;
}

function renderTrades(s) {
  const b = s.book || {};
  // docs/184 (183 C-02): an account's summary counts wins and losses on its cash (net_rs) and checks the cash bridge;
  // the rule-price total follows, labelled. Any other book keeps the summary it always had.
  const ba = b.acct, weak = ba ? ((ba.legs || {}).touch || 0) + ((ba.legs || {}).ltp || 0) : 0;
  const more = b.trades > (s.trades || []).length ? ` · newest ${(s.trades || []).length} shown` : "";
  // in sight: the count and the money, and only what is wrong or odd; how it was priced is the tooltip
  const n = `${b.trades} trade${b.trades === 1 ? "" : "s"}`;
  // paper.py (docs/186 A10): a sold trade whose rule-price result is missing or not a number is left out of the won and the money by
  // the rules' prices, and nothing said so (docs/194 rows 60/96). A book's line now says how many; an account's own sums (its cash)
  // are counted apart and already say "unknown", so there the word goes to the rule-price figure in the tooltip.
  const un = b.unreadable > 0 ? b.unreadable : 0;
  const how = ba ? `${weak ? `${weak} leg${weak === 1 ? "" : "s"} at a best-price estimate. ` : ""}${ba.reconciled === true ? "Cash checked: opening cash and closes add up. " : ""}By the rules' prices, before charges: ${sinr(b.pnl_rs)}${un ? `, ${un} trade${un === 1 ? "" : "s"} not counted (no readable result)` : ""}.` : "";
  const ts = !b.trades ? "" : ba ? `<span class="tsum" title="${prEsc(how)}">${n} · ${ba.wins} won · ${ba.losses} lost · <span class="${tone(ba.day_rs)}"${Number.isFinite(ba.day_rs) ? ` title="${sinr2(ba.day_rs)}"` : ""}>${sinr(ba.day_rs)}</span> after charges${ba.adj_n ? ` · ${ba.adj_n} adjustment` : ""}${ba.unknown ? ` · ${ba.unknown} unknown` : ""}${ba.reconciled === true ? "" : ba.reconciled === false ? ` · <span title="${inr2(ba.residual_rs)}">cash off ${Math.abs(ba.residual_rs) < 1 ? "by under ₹1" : inr(ba.residual_rs)}</span>` : " · cash not checked"}${more}</span>`
    : `<span class="tsum">${n}${un ? ` · <span class="down" title="The result of a sold trade is missing or not a number: it is in the count of trades, not in the won or the money.">${un} not counted</span>` : ""} · ${b.wins} won · <span class="${tone(b.pnl_rs)}">${sinr(b.pnl_rs)}</span> · ${sgn(b.pnl_pts)} pts${more}</span>`;
  if ($("tstats").dataset.h !== ts) { $("tstats").innerHTML = ts; $("tstats").dataset.h = ts; }
  const rows = s.trades || [], session = [s.mode, (s.now || "").slice(0, 10), s.champion];
  const lot = s.lot_size || (typeof LOT === "number" ? LOT : null);
  const ranges = rows.map(t => {
    try { return window.ApexLiveCard?.tradeRange?.(t) || null; }
    catch { return null; } // A missing local observation must never hide the ledger.
  });
  // The stream repeats completed trades. Skip number formatting and DOM work
  // until a field actually changes, including a correction to an older row.
  const sig = JSON.stringify([session, lot, b.trades, ba, ranges, rows.map(({ conviction: c, ...row }) =>
    [row, c?.tier, c?.chips, c?.chips_checked?.chips, c?.reach?.status, c?.reach?.p?.["20"], c?.reach?.minutes])]);
  if (tradesSig === sig) return;
  const table = $("tt"), head = table.tHead || table.querySelector("thead");
  const net = rows.length && rows.every(t => t.true_fill === true);
  if (table.dataset) table.dataset.net = String(Boolean(net));
  if (head) head.hh = `<tr><th scope="col">Bought → sold · IST</th><th scope="col">Book &amp; outcome</th><th scope="col">Contract</th><th scope="col">Buy → sell</th><th scope="col">Observed premium</th><th scope="col" class="r">${net ? "Net result" : "Result"}</th><th scope="col">Exit &amp; details</th></tr>`;
  const day = ttDay(rows, b);
  if (day && table.createCaption) {
    const caption = table.caption || table.createCaption();
    caption.className = "tt-day";
    caption.innerHTML = day;
  } else if (table.caption?.className === "tt-day") table.deleteCaption();
  const html = rows.length ? rows.map((t, i) => ttReceipt(t, ranges[i], session, i, lot)).join("")
    : `<tr><td colspan="7" class="empty">${b.trades ? "Closed trades counted above. Details unavailable." : "No trades closed today. Each trade appears here as soon as it is sold."}</td></tr>`;
  ttPaint(table.querySelector("tbody"), html);
  tradesSig = sig;
}

function renderBookRows(s) {
  // The comparison rows depend only on these fields, including their order.
  // Snapshot scalars so even in-place changes force a fresh scale and markup.
  const host = $("books"), vs = s.variants || [], prev = host._bookRows;
  // docs/184 (183 C-02): an account's bar is its cash change after charges (acct.day_rs); every other book's is pnl_rs
  const rsOf = (v) => v.acct && Number.isFinite(v.acct.day_rs) ? v.acct.day_rs : v.pnl_rs;
  const tagOf = (v) => !v.acct ? "" : Number.isFinite(v.acct.day_rs) ? " · after charges" : " · signal prices · cash unknown";
  const lost = (v) => Number.isFinite(v.unreadable) && v.unreadable > 0 ? v.unreadable : 0;   // closed rows left out of the sum
  const unk = (v) => !!v.acct && !Number.isFinite(v.acct.day_rs);   // docs/186 A7: cash unknown shows "—", no colour, no bar
  const same = (old, v) => old.name === v.name && old.open === !!v.open &&
    Number.isFinite(rsOf(v)) && Object.is(old.pnl, rsOf(v)) && old.tag === tagOf(v) && old.lost === lost(v);
  if (prev && prev.champion === s.champion && prev.rows.length === vs.length && vs.every((v, i) => {
    return same(prev.rows[i], v);
  })) return;
  const mx = Math.max(1, ...vs.map(v => unk(v) ? 0 : Math.abs(rsOf(v))));
  const CTRL = { futures_only: "control: futures only", random_entry: "control: random entry", premium_momentum: "control: premium momentum" };
  const name = (n) => CTRL[n] ? CTRL[n] : n.startsWith("gate:") ? `champion + gate ${ADV[n.slice(5)] || n.slice(5)}` : n === "RAW" ? "No rules" : n === "conductor" ? "Conductor (pool account)" : n === "straddle_spike" ? "straddle spike leg" : n === "spot_dual_lvl" ? "dual + range mode + level booking" : n === "spot_dual_rg" ? "dual + range mode" : n === "spot_orb45" ? "opening-range breakout, level booking" : n === "spot_ft_prem10" ? "first touch, ±10 % premium" : n === "spot_dual" ? "dual: retest on expiry day, pullback otherwise" : n === "spot_pb45" ? "pullback of a 45-min impulse" : n === "spot_dc12_t12" ? "spot breakout, retest entry" : n === "spot_dc12_t12_first" ? "spot breakout, first touch (old entry)" : n === "spot_dc12_t12_1130" ? "spot breakout, expiry entries to 11:30" : n === "fade_switch" ? "follow / fade switch" : n.startsWith("gap") ? n.replace(/^gap([\d.]+)_s([\d.]+)$/, (_, g, x) => `basket gap ${g}, ${Math.round(x * 100)}%`)
    : n.endsWith("_bookexit") ? "push 2.0, 50% + book exit" : n.replace(/^m([\d.]+)_s([\d.]+)$/, (_, m, x) => `push ${m}, ${Math.round(x * 100)}%`);
  // One P&L often changes while the scale remains fixed. Keep just the last
  // frame, and rebuild all widths together if its denominator changes.
  const reuse = prev && prev.champion === s.champion && prev.mx === mx;
  const rows = vs.map((v, i) => {
    const old = reuse && prev.rows[i];
    if (old && same(old, v)) return old;
    const rs = rsOf(v), tag = tagOf(v), miss = lost(v);
    const wd = Math.abs(rs) / mx * 50;
    const html = `<div class="book ${v.name === s.champion ? "champ" : ""} ${CTRL[v.name] || v.name.startsWith("gate:") ? "ctl" : ""}"${tag ? ` title="Signal prices ${inr(v.pnl_rs)} before charges"` : ""}><span class="n">${typeof window !== "undefined" && window.ApexBooks?.table?.[v.name] ? window.ApexBooks.name(v.name) : name(v.name)}${v.open ? " ●" : ""}${tag}${miss && rs ? ` · ${miss} unreadable` : ""}</span>
      <span class="track">${unk(v) ? "" : `<i style="left:${rs >= 0 ? 50 : 50 - wd}%;width:${wd}%;background:${rs >= 0 ? C.up : C.down}"></i>`}</span>
      <span class="v ${unk(v) ? "" : tone(rs)}">${miss && (unk(v) || !rs) ? "unreadable" : unk(v) ? "—" : inr(rs)}</span></div>`;
    return {name: v.name, open: !!v.open, pnl: rs, tag, lost: miss, html};
  });
  host.hh = rows.map(row => row.html).join("");
  host._bookRows = {champion: s.champion, mx, rows};
}
function renderBooks(s) {
  renderBookRows(s);
  const l = s.learning || {}, sb = l.scoreboard || {};
  put($("lstat"), { COLLECTING: "collecting evidence", GO: "historical threshold reached", KILL: "historical test limit reached", "NO-EDGE": "no edge found" }[l.status] || "collecting evidence");
  put($("sprt"), `Historical rules since ${l.champion_since || "—"} · ${sb.n ?? "—"} trades · sum of rule returns ${sgn(sb.sum, 1)} percentage points before costs. See Progress for the current comparison after charges.`);
}

function renderTape(s) {
  const ev = s.events || [];
  const names = { ENTRY: "Bought", EXIT: "Sold", "RAW-ENTRY": "No rules buy", "RAW-EXIT": "No rules sell", SYSTEM: "System", DATA: "Prices", LEARN: "Learned", ARMED: "Armed",
                  SPIKE: "Straddle spike", SHIFT: "ATM rolled", GAP: "Data gap", PREMIUM: "Holding up" };      // K5-17: "Premium growing" was cut off; "Holding up" is the name of its tile
  const said = (x) => { const t = window.ApexBooks ? window.ApexBooks.text(x) : x; return typeof t === "string" ? t.replace(/\bRAW\b/g,"No rules").replace(/\b(CE|PE)\b/g, sideWord).replace(/rule price/gi, "signal price").replace(/account paid/gi, "paper purchase").replace(/top quote/gi, "best price") : t; };      // K5-15: CALL and PUT, not CE and PE
  $("ev").hh = ev.map(e => `<li class="${prEsc(e.k)}"><span class="t">${prEsc(e.t)}</span><span class="k">${prEsc(names[e.k] || e.k)}</span><span title="${prEsc(said(e.x))}">${prEsc(wholeRs(said(e.x)))}</span></li>`).join("");
}

// 16 Dec (owner: "I don't see any leader getting fired"): the signals the account REFUSED today, newest first: time,
// book, side and strike, and the reason in a few words. A refused signal makes no sound and no banner, so without
// this a day of refusals looked like a day of no signals.
const REF_BOOK = { ts_c20_9y: "Leader", spot_orb45: "Opening range", apex_edge: "Pullback", noise_brk: "Breakout", spot_pb45: "Filler" };
// The position snapshot owns this comparison. A missing score module or
// a stale ancillary JSON file cannot create, suppress or reverse a peer vote.
window.ApexPeers = (() => {
  const target=document.getElementById('peerBooks');
  const name=k=>Object.hasOwn(REF_BOOK,k)?REF_BOOK[k]:k;
  const esc=prEsc;
  let shown=null, verified='', normalized='';
  const identity=s=>JSON.stringify([s.published_s,s.pos?.key,s.pos?.src,s.pos?.source_instance,
    s.pos?.t_in,s.pos?.trigger_t,s.pos?.rr,s.pos?.strike]);
  function render(html,status,s) {
    if(!target)return;
    target.hidden=!html;
    if(target._html!==html){
      target.innerHTML=html;target._html=html;
      normalized=target.innerHTML;
    }
    target.dataset.state=status;
    shown=status==='complete'?s:null;
    verified=shown?identity(s):'';
  }
  function matches(s){
    if(!shown || shown!==s || verified!==identity(s))return false;
    if(target.hidden || target.dataset.state!=='complete' || target.innerHTML!==normalized){
      target._html=null;shown=null;return false;
    }
    return true;
  }
  // docs/194 rows 35, 105, 177: the strip keeps its place. With nothing to compare it says so in one line; it used to empty and vanish
  // with every sale, pause and flat stretch. Row 62: an unavailable comparison says why (insight-model.js peerView carries the reason).
  function unavailable(why){ render('<span>Live books · '+(why?'unavailable: '+esc(why):'Current positions unavailable')+'</span>','unavailable'); }
  function hide(s){
    const cur=s||(typeof S!=='undefined'?S:null);
    render('<span>Live books · '+(!cur?'waiting for data':!cur.pos?'no trade on':'not compared now')+'</span>','inactive');
  }
  function pause(s){                                  // frozen picture for the same fill only; `shown` is dropped so it can never pass as verified
    if(target&&!target.hidden&&target._html&&target.dataset.state!=='inactive'&&target._fill&&target._fill===fillOf(s)){target.dataset.state='paused';shown=null;verified='';}
    else hide(s);
  }
  const fillOf=s=>s?.pos?JSON.stringify([s.pos.key,s.pos.t_in,s.pos.src,s.pos.source_instance]):'';
  // Older publishers declare membership separately, even without a position.
  // Only a complete, distinct Summit list can supply a legacy denominator.
  function roster(s){
    const c=s?.conductor;
    if(s?.champion!=='conductor'||!['summit','pair'].includes(c?.policy)||!Array.isArray(c.members))return null;
    const names=c.members.map(m=>m?.book);
    return names.length===(c.policy==='pair'?2:Object.keys(REF_BOOK).length) && new Set(names).size===names.length &&
      names.every(b=>typeof b==='string' && Object.hasOwn(REF_BOOK,b))?names:null;
  }
  function flatStatus(s){
    if(s?.pos||s?.champion!=='conductor')return null;
    const members=roster(s), waiting=s.pos_pending||s.conductor?.owner;
    return {status:(waiting?'Entry pending':'Flat')+(members?' · '+members.length+' books listed':' · roster unverified'),
      detail:(members?members.map(name).join(' / '):'Member list unavailable')+' · peer votes require a filled trade'};
  }
  function show(s) {
    // One classifier for both LIVE surfaces. Failure of the calculator
    // itself does not affect this pure, independently callable view.
    const v=window.ApexEvidence?.peerView?.(s);
    if(!v)return s?.pos && s.champion==='conductor'?unavailable():hide(s);
    if(v.state==='inactive')return hide(s);
    if(v.state==='unavailable')return unavailable(v.why);
    const p=s.pos, a=s.conductor.alignment, {declared,known,expected}=v;
    const groups={for:[],against:[],neutral:[],unavailable:[]};
    const legName=rr=>rr==='CE'?'CALL':rr==='PE'?'PUT':rr;
    for(const r of v.rows){
      const note=r.state==='unavailable'?'':r.state==='neutral'?r.pending?' · pending':'':' · '+r.strike+' '+legName(r.rr);
      // docs/186 C8: the tooltip names the instance the book actually reported, when the classifier carries it
      const alias=typeof r.instance==='string' && r.instance?r.instance:r.book==='apex_edge' && s.conductor.features?.includes('clock')?'edge_clock':r.book;
      groups[r.state].push('<span title="'+esc(alias)+'">'+esc(name(r.book))+esc(note)+'</span>');
    }
    const group=(key,label,t)=>'<div><small class="ins-'+t+'">'+label+' · '+groups[key].length+'</small><div>'+
      (groups[key].join('<i> / </i>')||'—')+'</div></div>';
    render('<div class="ins-source"><small>Live books · '+known+' of '+expected+' other '+(expected===1?'book':'books')+' read'+
      (declared?'':' · list not confirmed')+'</small><strong title="'+esc(a.source_instance)+'">Source · '+
      esc(name(p.src))+' '+p.strike+' '+esc(legName(p.rr))+'</strong></div>'+
      group('for','In favour','plus')+group('against','Against','minus')+group('neutral','Neutral','quiet')+
      (groups.unavailable.length?group('unavailable','Unavailable','quiet'):''),
      v.state,s);
  }
  return {hide,pause,flatStatus,matches,show(s){try{show(s);if(target)target._fill=fillOf(s);}catch{unavailable();}}};
})();
function refWhy(w) {
  w = String(w || "").replace(/^summit:\s*/, "").replace(/^regime:\s*/, "").replace(/^account rule:\s*/, "");
  const m = /^quant veto \((.*)\)$/.exec(w); if (m) w = m[1];
  w = w.replace(/\((via|of) ([a-z0-9_]+)\)/, (x, a, b) => `(${a === "via" ? "the " : "of the "}${REF_BOOK[b] || b} book)`);   // 17 Dec: a signal that came while the account was in a trade
  return w.charAt(0).toUpperCase() + w.slice(1);
}
const accountINR = new Intl.NumberFormat("en-IN", {style:"currency", currency:"INR", maximumFractionDigits:0});
const accountExact = new Intl.NumberFormat("en-IN", {style:"currency", currency:"INR"});      // the tooltip
function summitLabel(cd) {
  if(cd.fault) return "Fallback conductor · chosen account unavailable";
  if(cd.policy==="pair") return "Pair · Pullback first, Opening range second";
  if(!Array.isArray(cd.features)) return "Conductor · policy unavailable";
  const features = [["entry","Advanced Entry"],["clock","Clock"],["plan","Exits"],["pressure","Pressure"]];
  return features.filter(([key])=>cd.features.includes(key)).map(([,name])=>name).join(" + ") ||
    (cd.policy==="summit" ? "Original Summit" : "Conductor");
}
function renderSummitLive(host, cd) {
  // 23 Dec: the engine names each account row itself (`label`). An older engine sends none: the old four names stand.
  // Any number of rows draws; the live account is always first.
  const old = cd.policy === "pair" ? {conductor:summitLabel(cd)} : {conductor:summitLabel(cd), trial_summit:"Original Summit",
    trial_plan_pressure:"Exits + Pressure", trial_entry:"Advanced Entry"};
  const named = cd.parallel.filter(r=>r && typeof r.book==="string" && r.book && typeof r.label==="string" && r.label.trim());
  // 25 Dec: the shared table names an account ("Yesterday's account" was true for one day only)
  const own = (k, label) => cd.policy === "pair" && typeof window !== "undefined" && window.ApexBooks?.table?.[k] ? window.ApexBooks.name(k) : label;
  const labels = !named.length ? old : Object.fromEntries(["conductor",...cd.parallel.map(r=>r?.book)]
    .filter((k,i,a)=>typeof k==="string" && k && a.indexOf(k)===i).slice(0,8)
    .map(k=>[k,own(k,(named.find(r=>r.book===k)?.label.trim().slice(0,80)) || old[k] || k)]));
  const total = Object.keys(labels).length;
  const sig = JSON.stringify([labels,cd.parallel,cd.inputs]);
  if (host._sig === sig) return;
  host._sig = sig;
  let count=0;
  let trueFills = false, weakLegs = 0, unknownBasis = false;
  const more = (html) => html ? `<details class="summitMore"><summary>How it was priced</summary>${html}</details>` : "";
  const cards = Object.entries(labels).map(([key, label]) => {
    const matches = cd.parallel.filter(r=>r?.book===key);
    const candidate=matches.length===1?matches[0]:null;
    // A partial active row is never evidence of a flat account.
    const complete=candidate?.active===true && typeof candidate.holding==='boolean' &&
      typeof candidate.pending==='boolean' && !(candidate.holding && candidate.pending) &&
      Number.isSafeInteger(candidate.trades) && candidate.trades>=0 && Number.isFinite(candidate.gross);
    const unavailable=candidate?.unavailable || candidate?.error || (matches.length>1?'Duplicate account':
      candidate?.active&&!complete?'Incomplete account update':null);
    const row=complete&&!unavailable?candidate:null;
    if(row)count++;
    const state = !row?.active ? "Unavailable" : row.holding ? "Holding" : row.pending ? "Pending" : "Flat";
    // From the true-fill day the headline already is the order-book money after charges: no second and third estimate of it.
    const depth = row?.active && !row.true_fills && row.trades && Number.isInteger(row.depth_priced) ?
      (Number.isFinite(row.depth_net) ? "Depth net est. " + accountINR.format(row.depth_net) :
        "Depth net unavailable · " + row.depth_priced + "/" + row.trades + " priced") : "";
    const carried = row?.active && !row.true_fills && row.trades && Object.hasOwn(row, "funded_net") ?
      (Number.isFinite(row.funded_net) ? "All-in net est. " + accountINR.format(row.funded_net) :
        "All-in net unavailable") : "";
    const ledgerNote = row?.funded_missing ? "Missing " + prEsc(row.funded_missing) :
      (row?.holding && Number.isFinite(row.funded_qty) ? "Est. " + row.funded_qty + " units open" : "");
    const a = row?.accounting;
    const priced = a && Number.isFinite(a.depth_subtotal) && a.depth_count<row.trades ?
      " · priced subset "+accountINR.format(a.depth_subtotal) : "";
    const cash = a && Number.isFinite(a.paper_net) ? '<small title="Recorded paper quantities and prices less modelled charges. No adjustment for market impact.">Paper less fees '+accountINR.format(a.paper_net)+'</small>' : "";
    const money = row?.active && Number.isFinite(row.gross) ?
      (Math.round(row.gross) > 0 ? "+" : "") + accountINR.format(Math.round(row.gross) ? row.gross : 0) : "—";
    // 23 Dec: from this day the headline is after charges at order-book prices; say how each leg was priced
    const f = row?.fills;
    if (row?.true_fills) trueFills = true;
    if (f) weakLegs += (f.touch || 0) + (f.ltp || 0);
    // docs/184 (183 C-02): the account's own wins and losses, the rule-price total beside its cash, and the cash bridge
    const ac = row?.acct;
    const uncertain = row?.active && (row.basis === "net_unverified" || ac?.incomplete > 0);
    if (uncertain) unknownBasis = true;
    const record = ac ? ` · ${ac.losses} lost · ${ac.wins} won` : "";       // losers first (owner's rule for every count)
    const bridge = ac ? `<small title="Opening cash + closes after charges + recovery adjustments = closing cash. Signal prices are the source book's prices before charges; the trading rules read those.">Signal prices ${Number.isFinite(ac.ref_rs) ? accountINR.format(ac.ref_rs) : "—"} before charges · ${ac.reconciled === true ? "cash reconciles" : ac.reconciled === false ? "cash off by " + accountINR.format(ac.residual_rs) : "cash check unknown"}${ac.adj_n ? " · " + ac.adj_n + " adjustment" : ""}</small>` : "";
    const differences = [];
    if (Number.isSafeInteger(ac?.rule_gain_cash_loss) && ac.rule_gain_cash_loss>0)
      differences.push(ac.rule_gain_cash_loss+" rule gain → cash loss");
    if (Number.isSafeInteger(ac?.rule_loss_cash_gain) && ac.rule_loss_cash_gain>0)
      differences.push(ac.rule_loss_cash_gain+" rule loss → cash gain");
    const divergence = differences.length ? '<small title="Trading rules read the rule result. Cash includes the account’s fills and charges.">'+differences.join(" · ")+'</small>' : "";
    const openLeg = uncertain ? '<small class="down">Fill evidence incomplete · pricing unverified</small>' :
      row?.holding && row.open_fill_in && row.open_fill_in !== "sweep" ?
      `<small class="down">Open position bought at ${row.open_fill_in === "touch" ? "the best offer" : "no quote (signal price)"} · estimated</small>` : "";
    const legs = f ? `<small class="${f.ltp ? "down" : ""}" title="How each buy and each sell of the closed trades was priced. Order book: the whole quantity through the visible levels. Best price: best ask or bid only; the full order may cost a little more. Unpriced: no fresh quote, the source book's print was used.">Legs · ${f.sweep} order book · ${f.touch} best price · ${f.ltp} unpriced</small>` : "";
    return `<div class="summitAccount${key === "conductor" ? " summitPrimary" : ""}">
      <b>${prEsc(label)}</b>
      <div><span data-state="${state}" title="${ledgerNote}">${state}</span>${row?.active ? ` · ${Number(row.trades)} closed${record}` : ""}
      <strong class="${row?.active ? tone(row.gross) : ""}"${row?.active && Number.isFinite(row.gross) ? ` title="${accountExact.format(row.gross)}"` : ""}>${money}${ac?.estimated === true ? " · est." : ""}</strong></div>${openLeg}${unavailable ? '<small class="down">'+prEsc(unavailable)+'</small>' : row?.fault_at ? `<small class="down">Account error this session · check log</small>` : ""}${more(legs+bridge+divergence+(row?.true_fills ? "" : cash)+(carried ? `<small title="Closed trades only. Same signal times. Visible asks and bids, maximum affordable lots, estimated fees carried forward. A missing leg breaks coverage.">${[carried,ledgerNote].filter(Boolean).join(" · ")}</small>` : "")+(depth ? `<small title="Same paper quantity at visible depth, less estimated charges. No resizing or capital adjustment.">${depth}${priced}</small>` : ""))}</div>`;
  });
  const x = cd.inputs, n = x?.peers?.length || 0;
  const history = x && x.history_s < x.required_s ?
    ` · building history ${Math.floor(x.history_s / 60)}/${x.required_s / 60} min` : "";
  // The pair reads no index data and checks no entry: those readings belong to the old account.
  const pair = cd.policy === "pair";
  const status = !x ? "" : pair ? (x.paused ? "Data gap · no new entries" : "Takes every signal of its two books") : x.paused ? "Conductor inputs paused" : !x.tape ? "Entry history unavailable" :
    `Index data ${n}/3${n < 2 ? " · entry check needs 2" : ""}${history}${x.turn_busy ? " · Pressure source occupied" + (Number.isFinite(x.turn_held_s) ? " " + Math.floor(x.turn_held_s/60) + "m" : "") : ""}`;
  const counts=x?.activity;
  const activity=counts ? ` · Since start · Entry ${counts.entry_eligible||0} eligible / ${counts.entry_declined||0} declined · ${counts.entry_eligible_fallback||0} eligible fallback · Plan ${counts.plan_owned||0} assigned · Pressure ${counts.opposing_turn||0} signals / ${counts.pressure_filled||0} fills` : "";
  host.hh = `<div class="summitLabel"><b>Paper accounts · ${count}/${total} loaded</b>
    <span class="summitHealth${x && (x.paused || !pair && (!x.tape || n<2 || history || x.turn_busy)) ? " limited" : ""}" title="${pair ? "While it holds nothing, the live account takes the first signal of Pullback or Opening range. It sells when that book sells." : `${prEsc(x?.peers?.join(", ") || "Waiting for one minute of fresh prices")}. Advanced Entry needs six complete three-minute paths and a one-minute gap. Incomplete data leaves Summit rules in effect. The Pressure source cannot signal again while it holds a position.${prEsc(activity)}`}">${status}</span>
    <span>${trueFills ? (unknownBasis ? "All-in · closed cash change · pricing incomplete on flagged accounts" : weakLegs ? `All-in · P&amp;L after charges, closed trades · ${weakLegs} leg${weakLegs === 1 ? "" : "s"} not through the order book (see each card)` : "All-in · P&amp;L after charges at order-book prices, closed trades") : "All-in · gross P&amp;L on closed trades"}</span></div>
    <div class="summitGrid" data-n="${total}">${cards.join("")}</div>`;
}

function renderRefused(cd) {
  const el = $("refused"); if (!el) return;
  const rows = (cd && cd.refused) || [], n = (cd && cd.refused_n) || rows.length;
  if (!n) { el.hidden = true; return; }
  const esc = (x) => String(x == null ? "" : x).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const sig = rows.map(r => r.time + r.book + r.side + r.why).join("|") + n;
  if (el._sig === sig) { el.hidden = false; return; }
  el._sig = sig;
  el.innerHTML = `<b class="ref-n">${n}</b><span class="ref-h">signal${n === 1 ? "" : "s"} not taken today</span><ul>` +
    rows.slice().reverse().map(r => `<li><span class="ref-t">${esc((r.time || "").slice(0, 5))}</span>` +
      `<span class="ref-b">${esc(bookFull(r.book))}</span>` +
      `<span class="ref-s ${r.side === "CE" ? "ce" : "pe"}">${r.side === "CE" ? "CALL" : r.side === "PE" ? "PUT" : ""} ${esc(r.strike || "")}</span>` +
      `<span class="ref-w">${esc(refWhy(r.why))}</span></li>`).join("") + `</ul>`;
  el.hidden = false;
}

// ── 25 Dec (docs/194): the one view of the account's trade. ApexTrade.view() returns a frozen object, and `document`
// gets the event "apex:trade" after every change. live-card.js draws it. Display only: every level below is the rule's
// own published level, read and never decided here. Shape: research/ui30/build/trade_example.json.
const PAIR_BOOKS = ["apex_edge", "spot_orb45"];             // the two books the live account follows, in their order
const PAIR_BUYS_UNTIL = "14:45";                            // both books' pb_entry_end; a published `buys_until` wins
const bookFull = (c) => (typeof window !== "undefined" && window.ApexBooks ? window.ApexBooks.name(c) : null) || REF_BOOK[c] || c || "book not recorded";
const bookShort = (c) => REF_BOOK[c] || (typeof window !== "undefined" && window.ApexBooks ? window.ApexBooks.short(c) : null) || c || "book not recorded";
const sideWord = (rr) => rr === "CE" ? "CALL" : rr === "PE" ? "PUT" : rr || "";
const buysUntil = (s) => { const c = s?.conductor || {}, t = c.buys_until || s?.voice?.buys_until;
  return /^\d\d:\d\d$/.test(t || "") ? t : s?.champion === "conductor" && c.policy === "pair" ? PAIR_BUYS_UNTIL : null; };

// Every price at which the trade can be sold, on the option's own price: the option stop, the locked floor, and the
// Nifty stop turned into an option price with the option's delta (est = that conversion, marked "about" on the page).
// The nearest one leads. `frac` = share of its starting distance that is left; `near` is judged on it.
function tradeLevels(p, now, spot, best) {
  const e = p?.entry, L = [], fin = Number.isFinite;
  const out = { stop: null, stopKind: null, stopEst: false, floor: null, floorArms: null, target: null, targetNifty: null, stopNifty: null, niftyToStop: null, niftyToTarget: null, stopFrac: null, targetFrac: null, all: L };
  if (!(e > 0)) return out;
  const r = p.rules?.book === "council" ? p.rules : null, dir = p.dir || (p.rr === "PE" ? -1 : 1), px = fin(now) ? now : null;
  const add = (kind, at, span, est) => { if (fin(at)) L.push({ kind, at, span, est: !!est, left: px === null ? null : px - at, frac: px === null || !(span > 0) ? null : (px - at) / span }); };
  const loss = r ? r.sl_pct : fin(p.premium_stop_pct) ? Math.abs(p.premium_stop_pct) : p.hard_stop_pct;
  if (fin(r?.sl_px) || loss > 0) { const at = fin(r?.sl_px) ? r.sl_px : e * (1 - loss / 100); add("option", at, e - at); }
  const fl = r ? r.floor_px : p.lock_armed ? p.lock_floor : null;
  if (fin(fl)) { out.floor = fl; add("floor", fl, Math.max(fin(best) ? best : 0, fin(p.best_prem) ? p.best_prem : 0, e) - fl); }
  else if (!r && p.lock_pct > 0) out.floorArms = e * (1 + p.lock_pct / 100);
  const onNifty = p.on_spot && !(p.premium_target_pct > 0) && !p.fill, delta = Math.abs(p.g?.delta ?? NaN);
  if (onNifty && fin(p.stop_spot) && fin(spot)) {
    out.stopNifty = p.stop_spot; out.niftyToStop = (spot - p.stop_spot) * dir;
    const span = fixedStop(p) ? (p.spot_in - p.stop_spot) * dir : p.d_star;
    if (px !== null && delta > 0) add("nifty", px - out.niftyToStop * delta, span * delta, true);
  }
  if (p.premium_target_pct > 0) { out.target = e * (1 + p.premium_target_pct / 100); if (px !== null) out.targetFrac = (out.target - px) / (out.target - e); }
  else if (onNifty && fin(p.target_spot)) {
    out.targetNifty = p.target_spot;
    if (fin(spot)) { out.niftyToTarget = (p.target_spot - spot) * dir; const span = (p.target_spot - p.spot_in) * dir; if (span > 0) out.targetFrac = out.niftyToTarget / span; }
  }
  L.sort((a, b) => b.at - a.at);                            // the highest sale price is met first
  if (L.length) { out.stop = L[0].at; out.stopKind = L[0].kind; out.stopEst = L[0].est; }
  const fr = L.map(x => x.frac).filter(fin);
  if (fr.length) out.stopFrac = Math.min(...fr);
  return out;
}
// "near" comes on with a quarter of the distance left and goes off at 35 % held for a second, so it cannot blink
function nearHold(mem, frac, nowMs) {
  if (Number.isFinite(frac) && frac <= .25) { mem.since = mem.since || nowMs; mem.off = 0; }
  else if (!Number.isFinite(frac) || frac >= .35) { mem.off = mem.off || nowMs; if (nowMs - mem.off >= 1000) mem.since = 0; }
  else mem.off = 0;
  return !!mem.since;
}

const SOLD_WHY = { TARGET: "target reached", LOCK: "profit lock", STOP: "stop", TIME: "time limit", "HOLD-LIMIT": "time limit", BOOK: "level reached", TRAIL: "trailing stop", FWD_TRAIL: "trailing stop", FLOOR: "profit floor" };
// doc 194 section 6: the sold line. `text` has at most twelve words; the book's complete name stands beside it.
function soldLine(t) {
  const a = acctOf(t), rs = a ? a.net : t.pnl_rs, hold = nil(t.hold_s) ? hm(t.time_out) - hm(t.time_in) : t.hold_s;
  const basis = !a ? "before charges" : a.adj ? "recovery adjustment" : a.unpriced ? "unpriced" : a.legs.includes("unknown") ? "basis unknown" : a.est ? "best-price estimate" : "full-size prices";
  const words = `${Math.round(t.strike)} ${sideWord(t.rr)} · ${SOLD_WHY[code(t.reason)] || "exit rule"} · ${Math.max(0, Math.round(hold / 60))} min · ${basis}`;
  return { rs, words, text: `SOLD ${sinr(rs)} · ${words}` };
}

// doc 195: THE DAY's own giveback, from its highest closed total to its total now. Closed trades only: the open one is not in it.
// Nothing until a sale has stood above zero, and nothing when the rows do not add up to the day's own figure.
function dayBest(rows, total) {
  let sum = 0, top = 0, at = null;
  for (const t of (rows || []).slice().reverse()) {          // sent newest first
    const x = t.true_fill ? t.net_rs : t.pnl_rs;
    if (!Number.isFinite(x)) return {};
    sum += x; if (sum > top) { top = sum; at = t.time_out || null; }
  }
  return top > 0 && Number.isFinite(total) && Math.abs(sum - total) < 1 ? { dayBestRs: top, dayBestAt: at, dayBackRs: Math.max(0, top - sum) } : {};
}

window.ApexTrade = (() => {
  const mem = { fill: "", leg: "", stop: {}, target: {}, best: null, now: null, at: 0, held: false, soldAt: 0 };
  let cur = null, sent = "";
  const SOLD_MS = 60000;
  // Display-only extrema for this exact purchase. Keep a brief high or low
  // even between screen repaints. Never use a cached
  // pre-entry last price or the account's estimated ask as a trade print.
  function markPremium(px, at = null) {
    if (!Number.isFinite(px) || px <= 0) return;
    if (mem.high == null || px > mem.high) { mem.high = px; mem.highAt = at; }
    if (mem.low == null || px < mem.low) { mem.low = px; mem.lowAt = at; }
  }
  function observe(p, px, at, q) {
    if (!mem.held || mem.current !== p || !validPrice(px) || isStale() || heldBlocked(S,p)) return false;
    // A registry fetch can finish after the purchase and deliver earlier rows.
    if (Number.isFinite(at) && S?.mode === "live" && Number.isFinite(p.t_in) &&
        Number.isFinite(S.published_s) && at < live.sourceSeen - (S.published_s - p.t_in) * 1000) return false;
    markPremium(px, Number.isFinite(at) ? at / 1000 : null);
    mem.best = Math.max(mem.best ?? 0, px);
    if (q && at > mem.sampled) {
      q.beatMark = mem.sampled;
      mem.now = px; mem.at = at; mem.pendingQuote = true;
    }
    return true;
  }
  // Called only after the current size and any bid revision are installed.
  // The sale uses its own quote and depth clocks, even on a depth-only update.
  function paintQuote(p,q,received) {
    const price=q.at>mem.sampled, both=twoSided(q);
    let sale=null;
    if (q.book) {
      try { sale=window.ApexInsights?.tickSale?.(S,bidSample(p),q.book,q.sample/1000); }
      catch (e) { console.log(e); }
    }
    try {
      const card=window.ApexLiveCard;
      if (price) card?.quote?.(mem.fill,q.px,both?q.bid:null,both?q.ask:null,q.at);
      if ((price||sale) && card?.mark && cur?.key===mem.fill) {
        const qty=p.qty, paid=p.fill_entry, debit=p.true_fill===true?accountDebit(p,qty):null;
        const px=price?q.px:cur.now, net=debit!==null&&validPrice(px)?px*qty-debit:null;
        const peak=debit!==null&&mem.best>0?mem.best*qty-debit:null;
        const t={key:mem.fill,units:qty,paid,netRs:net,netPct:net!==null?100*net/(paid*qty):null,
          bestRs:peak,tradeBackRs:net!==null&&peak>.005*debit?Math.max(0,peak-net):null};
        if (net!==null) {
          const shown=card.mark(t,sale,price?q.at:null);
          if(shown!==undefined && Number.isFinite(q.sample))
            window.DashboardHealth?.quoteMark?.(S,shown?{...shown,ageMs:sale.ageMs}:null,Date.now()-received);
        }
      }
    } catch(e) { console.log(e); }
  }
  function waits(s) {
    const rows = Array.isArray(s?.voice?.books) ? s.voice.books : [];
    if (s?.conductor?.policy !== "pair") return [];
    return PAIR_BOOKS.map((src) => {
      // The engine names the nearest side not yet bought today on the book's own row (points only where they lead to a
      // signal); `used` is the side already bought today, or true when every side it lists is.
      const b = rows.find((x) => x?.book === src) || {}, all = (Array.isArray(s.voice?.waits) ? s.voice.waits : []).filter((x) => x?.src === src);
      return Object.freeze({ src, name: bookFull(src), short: bookShort(src), side: b.side || null, points: Number.isFinite(b.points) ? b.points : null,
        used: all.length && all.every((x) => x.used === true) ? true : b.used ?? null,
        state: b.state || null, text: String(b.text || "").replace(/^(Pullback|Opening range): /, "") || null });
    });
  }
  function skipped(s) {
    return (s?.conductor?.refused || []).slice().reverse().map((r) => Object.freeze({ at: (r.time || "").slice(0, 5), src: r.book, name: bookFull(r.book), side: r.side || null, strike: r.strike ?? null, why: refWhy(r.why) }));
  }
  // K2-22: the engine's reasons for a pause, in words for the card. "Not buying now · feed stale: futures quote 346 s old" stood there
  // from 09:15:00 to 09:15:20 on 10 of 13 days.
  const whyPaused = (w) => !w ? "data gap" : /^feed stale: futures quote/.test(w) ? "waiting for fresh futures prices" : /^feed /.test(w) ? "prices are stopped or just back" :
    /^engine paused/.test(w) ? "the engine stood still for a moment" : /^implausible/.test(w) ? "a price that cannot be right" : w;
  function compute(s, tick, priceFrame = false) {
    const nowMs = Date.now(), v = { status: "flat", src: null, name: null, strike: null, side: null, expiry: null, lots: null, units: null, paid: null, entry: null, now: null, netRs: null, netPct: null,
      bestRs: null, best: null, stop: null, stopKind: null, stopEst: false, stopNifty: null, niftyToStop: null, target: null, targetNifty: null, niftyToTarget: null, floor: null, floorArms: null, near: null,
      heldS: null, leavesInS: null, leavesAt: null, fill: null, at: null, ageMs: null, state: "waiting", why: "", key: null, waits: [], skipped: [], skippedN: 0, buysUntil: null, buysOpen: null, receipt: null, today: { rs: null, won: null, lost: null },
      tradeBackRs: null, dayBestRs: null, dayBestAt: null, dayBackRs: null };      // two different facts: this trade's giveback, the day's
    if (!s) return v;
    const p = s.pos, frozen = isStale(), bo = s.blackout || {}, seen = Number.isFinite(live.sourceSeen) ? live.sourceSeen : live.at;
    // A price-only frame between publications cannot change closed trades,
    // refused signals or entry probabilities. Reuse those frozen values only
    // for this exact state and purchase. Recompute all quote-sensitive fields.
    const cached = priceFrame && mem.source === s && mem.current === p && cur?.status === "held" && cur.state === "live" ? cur : null;
    mem.source = s;
    v.waits = cached ? cached.waits : waits(s);
    v.skipped = cached ? cached.skipped : skipped(s);
    v.skippedN = s.conductor?.refused_n || v.skipped.length;
    v.buysUntil = cached ? cached.buysUntil : buysUntil(s);
    const clock = clockSecs(s.now), from = hms((s.entry_window || ENTRY_WINDOW).split("-")[0]);
    v.buysOpen = v.buysUntil ? clock >= from && clock < hms(v.buysUntil) && !bo.on && !frozen : null;
    v.buysFrom = v.buysUntil && clock < from ? (s.entry_window || ENTRY_WINDOW).split("-")[0] : null;
    if (cached) {
      v.today = cached.today; v.dayBestRs = cached.dayBestRs;
      v.dayBestAt = cached.dayBestAt; v.dayBackRs = cached.dayBackRs;
    } else {
      const b = s.book || {}, a = b.acct;
      v.today = b.trades ? { rs: a ? a.day_rs ?? null : b.pnl_rs ?? null, won: a ? a.wins ?? null : b.wins ?? null, lost: a ? a.losses ?? null : Number.isFinite(b.wins) ? b.trades - b.wins : null } : { rs: 0, won: 0, lost: 0 };
      Object.assign(v, dayBest(s.trades, v.today.rs));
    }
    const closed = s.phase === "CLOSED" || clock >= hms(s.fo_close || "15:45"), pre = s.phase === "PRE";
    if (p) {
      const fill = JSON.stringify([p.key, p.t_in ?? p.time_in, p.trigger_t, p.src, p.source_instance, p.exit_plan]);
      if (mem.fill !== fill) Object.assign(mem, { fill, stop: {}, target: {}, best: null, now: null, at: 0, high: null, low: null, highAt: null, lowAt: null });
      mem.current = p;
      if (Number.isFinite(p.entry)) {
        markPremium(p.entry);
        if (Number.isFinite(p.peak_pts)) markPremium(p.entry + p.peak_pts);
        if (Number.isFinite(p.worst_pts)) markPremium(p.entry + p.worst_pts);
      }
      markPremium(p.best_prem);
      const old = frozen || heldBlocked(s,p);
      if (!old) {
        markPremium(p.last);
        markPremium(tick);
      }
      v.premiumHigh = mem.high;
      v.premiumLow = mem.low;
      v.premiumHighAt = mem.highAt;
      v.premiumLowAt = mem.lowAt;
      v.rangeSampled = !Number.isFinite(p.worst_pts);
      // A quote refresh must not give an old probability a new observation time.
      v.instrument = p.key;
      const wc = p.win_chance;
      if (cached?.chance) v.chance = cached.chance;
      else if (wc && typeof wc === "object") {
        const {source, method, basis, reason, p: estimate, p_show, book_n, book_won, book_p, band, age, clipped} = wc;
        v.chance = Object.freeze({source, method, basis, reason, p: estimate, p_show, book_n, book_won, book_p, age, clipped, days: wc.days, last: wc.last,
          band: band && Object.freeze({n: band.n, won: band.won, days: band.days, low: band.low, high: band.high}),
          at: Number.isFinite(seen) ? seen / 1000 : null});
      }
      const chips = p.conviction?.chips_checked;
      if (cached?.entryRace) v.entryRace = cached.entryRace;
      else if (Array.isArray(chips?.chips) && chips.chips.length === 3 && chips.chips.every(q => Array.isArray(q) && Number.isFinite(q[1]) && q[1] >= 0 && q[1] <= 100)) {
        const [touch, target, stop] = chips.chips.map(q => q[1]);
        if (touch >= target && target + stop <= 100) v.entryRace = Object.freeze({touch, target, stop, n: chips.n, ...(Number.isFinite(p.conviction?.reach?.minutes) ? {minutes: p.conviction.reach.minutes} : {}), guide: p.conviction?.reach?.status === 'first_passage_v3_guide'});
      }
      const q = !old && heldQuote(p, nowMs);
      const sampled = mem.sampled = heldSampleAt(s,p,seen,q);
      const newer = q && q.at > sampled;
      if (q) q.beatMark = newer ? sampled : null;
      const px = old ? mem.now ?? p.last : validPrice(tick) ? tick : newer ? q.px : p.last;
      // A newer engine mark can replace the last price before a matching
      // quote arrives. Do not attach the displaced packet's spread to it.
      const spread = q && q.px === px && twoSided(q);
      v.bid = spread ? q.bid : null;
      v.ask = spread ? q.ask : null;
      if (q) v.bidCheck = { at:q.book?.quote_s??marketTime(s,q.at), bid:q.bid, ask:q.ask, qty:q.bq,
        revised:q.revised_s??(Number.isFinite(q.bidRevision) ? marketTime(s,q.bidRevision) : null) };
      if ((!old || !mem.at) && validPrice(px)) {
        mem.now = px;
        mem.at = !old && validPrice(tick) ? nowMs : newer ? q.at : Math.min(sampled, live.at - (live.feedAge ?? 0));
      }
      const paid = acctOf(p, true) ? p.fill_entry : p.entry, qty = p.qty || p.lots * LOT, debit = acctOf(p, true) ? accountDebit(p, qty) : p.entry * qty;
      if (!old || mem.best == null) mem.best = Math.max(mem.best ?? -1e9, p.best_prem || 0, p.entry + (p.peak_pts || 0), Number.isFinite(px) ? px : -1e9);
      const lv = tradeLevels(p, px, spotNow(s), mem.best);
      const span4 = .16 * p.entry, f4 = lv.all.map((x) => x.est || x.left === null || !(span4 > 0) ? x.frac : x.left / span4).filter(Number.isFinite);
      const nearS = nearHold(mem.stop, f4.length ? Math.min(...f4) : lv.stopFrac, nowMs), nearT = nearHold(mem.target, lv.target > 0 && Number.isFinite(px) && span4 > 0 ? (lv.target - px) / span4 : lv.targetFrac, nowMs);
      const clockAt = p.time_exit || s.flatten_at || "15:35", cap = p.max_hold_s > 0 ? p.max_hold_s - p.hold_s : Infinity, left = Math.min(hm(clockAt) - clock, cap);
      // The displayed clock follows the engine's session, even if this publication is painted again later.
      const flatten = Date.parse((s.now || "").slice(0, 10) + "T00:00:00+05:30") / 1000 + hm(clockAt);
      const deadline = p.max_hold_s > 0 && Number.isFinite(p.t_in) ? Math.min(flatten, p.t_in + p.max_hold_s) : flatten;
      Object.assign(v, { status: "held", src: p.src || s.conductor?.src || null, strike: p.strike, side: p.rr, expiry: p.expiry, lots: p.lots, units: Number.isFinite(qty) ? qty : null,
        delta: Number.isFinite(p.g?.delta) ? p.g.delta : null, deadline: Number.isFinite(deadline) ? deadline : null,
        paid: Number.isFinite(paid) ? paid : null, entry: p.entry, now: Number.isFinite(px) ? px : null, best: mem.best > 0 ? mem.best : null, fill: p.t_in ?? null, key: fill,
        netRs: debit === null || !Number.isFinite(px) ? null : px * qty - debit, bestRs: debit === null || !(mem.best > 0) || mem.best * qty <= debit ? null : mem.best * qty - debit,
        stop: lv.stop, stopKind: lv.stopKind, stopEst: lv.stopEst, stopNifty: lv.stopNifty, niftyToStop: lv.niftyToStop, target: lv.target, targetNifty: lv.targetNifty, niftyToTarget: lv.niftyToTarget,
        floor: lv.floor, floorArms: lv.floorArms, near: old ? null : nearS ? "stop" : nearT ? "target" : null, heldS: p.hold_s ?? null, leavesInS: Number.isFinite(left) ? Math.max(0, left) : null, leavesAt: clockAt });
      v.netPct = v.netRs === null || !(paid * qty > 0) ? null : 100 * v.netRs / (paid * qty);
      // a best under half a per cent never paid for buying and selling: that is a loser, not a gain given back
      v.tradeBackRs = v.netRs !== null && v.bestRs > .005 * debit ? Math.max(0, v.bestRs - v.netRs) : null; mem.leg = `${p.key}|${p.t_in}`;
      v.name = bookFull(v.src);
      v.at = mem.at ? mem.at / 1000 : null; v.ageMs = mem.at ? Math.max(0, nowMs - mem.at) : null;
      v.state = !old ? "live" : v.ageMs !== null && v.ageMs <= 60000 ? "paused" : "old";
      v.why = p.pending ? "selling, waiting for a price" : bo.on ? whyPaused(bo.why) : old ? "no new price" : "";
      mem.held = true; mem.soldAt = 0;
      return v;
    }
    if (mem.held) { mem.held = false; mem.soldAt = nowMs; }
    mem.fill = "";
    const t = (s.trades || [])[0];
    if (t) {
      const l = soldLine(t), ac = acctOf(t);
      // A print does not establish the size or fees of an exit at that price.
      // Keep the legacy final-cost projection for readers of the view API
      // only. The receipt displays the observed premium and actual paper exit.
      const top = Math.max(mem.leg === `${t.key}|${t.t_in}` && Number.isFinite(mem.best) ? mem.best : 0,
        Number.isFinite(t.peak_pts) && Number.isFinite(t.entry) ? t.entry + t.peak_pts : 0,
        Number.isFinite(t.best_prem) ? t.best_prem : 0);
      const top1 = !(top > 0) ? NaN : ac ? (top - t.fill_entry) * t.qty - t.fees_rs : (top - t.entry) * t.qty, bestRs = top1 > 0 ? top1 : null;
      v.receipt = Object.freeze({ key: t.key, t_in: t.t_in, t_out: t.t_out, rr: t.rr, bestRs, backRs: bestRs > 0 && Number.isFinite(l.rs) ? Math.max(0, bestRs - l.rs) : null, text: l.text, src: t.src || null, name: bookFull(t.src), strike: t.strike, side: t.rr, rs: l.rs, pct: Number.isFinite(l.rs) && (ac ? t.fill_entry : t.entry) * t.qty > 0 ? 100 * l.rs / ((ac ? t.fill_entry : t.entry) * t.qty) : null, words: l.words, at: t.time_out, in: t.time_in,
        printHigh: top > 0 ? top : null, paperExit: ac && Number.isFinite(t.fill_exit) && t.fill_exit > 0 ? t.fill_exit : null,
        bestBasis: ac ? "hypothetical print at final fees" : "hypothetical print before fees",
        detail: `${t.lots} lots · in ${t.time_in} at ${fmt(ac ? t.fill_entry : t.entry)} · out ${t.time_out} at ${fmt(ac ? t.fill_exit : t.exit)} · ${plainWhy(t.reason)}${ac ? ` · charges ${Number.isFinite(t.fees_rs) ? inr(t.fees_rs) : "—"} · ${ac.legs} · signal price ${sinr(t.pnl_rs)} before charges` : ""}` });
    }
    const pe = s.pos_pending;
    if (pe) {
      const k = String(pe.key || "").split("|"), src = s.conductor?.owner || pe.book || null;
      Object.assign(v, { status: "pending", src: typeof src === "object" ? src?.book || null : src, expiry: k[2] || null, strike: +k[3] || null, side: k[4] || null });
      v.name = v.src === "conductor" ? "the account" : bookFull(v.src);
    } else if (closed) v.status = "closed";
    else if (mem.soldAt && nowMs - mem.soldAt < SOLD_MS && t) Object.assign(v, { status: "sold", src: t.src || null, name: bookFull(t.src), strike: t.strike, side: t.rr, lots: t.lots, units: t.qty ?? null, netRs: v.receipt.rs, netPct: v.receipt.pct, bestRs: v.receipt.bestRs, tradeBackRs: v.receipt.backRs });
    v.at = seen ? seen / 1000 : null; v.ageMs = seen ? Math.max(0, nowMs - seen) : null;
    v.state = closed || pre ? "none" : frozen && v.ageMs > 60000 ? "old" : frozen || bo.on ? "paused" : "live";
    v.why = pre ? "the market is not open yet" : closed ? "the market is closed" : bo.on ? whyPaused(bo.why) : frozen ? "no new data" : "";
    return v;
  }
  function refresh(tick, priceFrame = false) {
    mem.pendingQuote = false;
    let v;
    try { v = compute(S, tick, priceFrame); }
    catch (e) { console.log(e); v = { ...(cur || compute(null)), state: "failed", near: null, why: "the trade could not be read" }; }
    for (const k of ["waits", "skipped", "today"]) Object.freeze(v[k]);
    cur = Object.freeze(v);
    const sig = JSON.stringify({ ...v, at: 0, ageMs: v.state === "live" ? 0 : Math.round((v.ageMs || 0) / 1000) });
    if (sig !== sent) {
      sent = sig;
      try {
        const event = new CustomEvent("apex:trade", { detail: cur });
        event.priceFrame = priceFrame;
        document.dispatchEvent(event);
      } catch (e) { console.log(e); }
    }
    return cur;
  }
  // the age ticks on between publications: it is worked out when view() is called
  const view = () => { if (!cur) refresh(); return cur.at === null ? cur : Object.freeze({ ...cur, ageMs: Math.max(0, Date.now() - 1000 * cur.at) }); };
  // The previous publication's age can change without emitting an event.
  // Ask the actual owner if an interim direct paint is still outstanding.
  const quotePending = (key, at) => {
    const p = S?.pos;
    if (!mem.pendingQuote || mem.fill !== key || mem.at !== at || !p || isStale() || heldBlocked(S, p)) return false;
    const q = heldQuote(p, Date.now());
    return q?.at === at && at > heldSampleAt(S, p, live.sourceSeen, q);
  };
  // installState can synchronously emit an insight update after accepting
  // the new publication but before computing its trade. The prior model
  // cannot settle a pending quote for that new publication.
  const publicationPending = () => mem.pendingQuote && mem.source !== S;
  // A newer top can contradict an older sweep. It cannot price missing levels.
  // sourceSeen is the publication on this browser's wall clock after
  // transport correction. Keep bid, depth and expiry on one market clock.
  const marketTime = (s, ms) => s && s===S && Number.isFinite(s.published_s) && Number.isFinite(live.sourceSeen)
    ? s.published_s + (ms - live.sourceSeen)/1000 : null;
  const bidSample = p => {
    const q = p && S?.pos === p && heldQuote(p, Date.now());
    return q ? {time:q.book?.quote_s??marketTime(S,q.at),bid:q.bid,ask:q.ask,bq:q.bq,
      revised:q.revised_s??(Number.isFinite(q.bidRevision) ? marketTime(S,q.bidRevision) : null)} : null;
  };
  const currentSale = key => mem.held && key===mem.fill && S?.pos===mem.current &&
    !isStale() && !heldBlocked(S,S.pos) ? window.ApexInsights?.currentSale?.(S) : null;
  return Object.freeze({ view, refresh, observe, paintQuote, quotePending, publicationPending, bidSample, marketTime, currentSale });
})();

// The source waits only change with the state. Skip their DOM work on price frames.
document.addEventListener("apex:trade", e => { if (!e.priceFrame) renderWaits(S); });

// Sound and the on-screen flash for a trade of the account (ENTRY, EXIT) and the day's learning: never for ARMED,
// SPIKE or anything the commentary says (2 Nov, owner: "no unnecessary sound if there was no event like an entry").
// 6 Dec (owner: "the sounds do not come at the correct time"; "the UI should immediately display entry/exit along
// with the sound"): this runs FIRST in render() and on its own, so a fault in any panel can no longer swallow the
// cue. The latest trade in the publication takes the banner immediately, independently of clip lengths.
const seenEv = new Set();
// docs/184 (183 C-02): "win" or "loss" for an EXIT line. An account's line carries its own result after charges
// ("account after charges ₹-1,576.25"); the cue and the banner follow THAT, as the engine's own speaker does. A line
// without it (a source book, an earlier session) is judged on its points, as before.
function exitCue(x) {
  if (/· RECOVERY /.test(x || "")) return "unknown";   // docs/186 A9: an adjustment is neither a win nor a loss
  const am = /account after charges ₹([+-])([\d,]+(?:\.\d+)?)/.exec(x || "");
  if (am) return +am[2].replace(/,/g, "") === 0 ? "flat" : am[1] === "+" ? "win" : "loss";
  if (/account after charges|rule price, before charges/.test(x || "")) return "unknown";
  const m = /= ([+-])([\d.]+) pts/.exec(x || "");
  return m && m[1] === "+" && +m[2] > 0 ? "win" : "loss";
}
// 29 Dec (owner): a call bought says "Call utha", a put bought says "Put utha". The side is read from the entry line
// itself ("BUY 2 lots NIFTY 25300 CE (...)"); a line with no side keeps the plain entry sound.
function entryCue(text) {
  const m = /\bNIFTY\s+\d+(?:\.\d+)?\s+(CE|PE)\b/.exec(String(text || ""));
  return m ? (m[1] === "CE" ? "entryCE" : "entryPE") : "entry";
}
// 29 Dec (owner): a loss taken by the stop-loss itself plays the owner's chosen line (stoploss_line). The reason is read
// from the exit line ("... · STOP (premium -10.3 %) · via ...", "... · COUNCIL SL · ..."); a trail, a lock, a stall or a
// time exit that loses keeps the plain loss cue (apex/audio.py is_stop_loss is the same rule for the speaker).
function stopLossExit(text) { return /· (?:STOP|COUNCIL SL)(?![A-Za-z_])/.test(String(text || "")); }
// 29 Dec (owner): a profit taken by a trailing stop or a lock plays the owner's chosen clip (trail_win). Same rule as
// apex/audio.py is_trailing_exit: "TRAIL ...", "LOCK ...", "STALL_LOCK ...", "COUNCIL FWD_TRAIL", "COUNCIL BE_LOCK".
function trailingExit(text) { return /· (?:COUNCIL )?(?:[A-Z]+_)*(?:TRAIL|LOCK)(?![A-Za-z_])/.test(String(text || "")); }
function tapeSound(s) {
  const ev = (s.events || []).filter(e => e.k === "ENTRY" || e.k === "EXIT" || e.k === "LEARN" || e.k === "PREMIUM");
  const fresh = [];
  for (let i = ev.length - 1; i >= 0; i--) {     // oldest first
    const key = ev[i].t + ev[i].k + ev[i].x;
    if (!seenEv.has(key)) { seenEv.add(key); if (tapePrimed) fresh.push(ev[i]); }
  }
  tapePrimed = true;                             // the tape as first seen is history, not news
  const batch = fresh.slice(-3), trade = batch.findLast(e => e.k === "ENTRY" || e.k === "EXIT");
  if (trade) stopOldAlarms();
  let at = 0;
  for (const e of batch) {
    const kind = e.k === "PREMIUM" ? "premium" : e.k === "ENTRY" ? "entry" : e.k === "LEARN" ? "learn" : exitCue(e.x);
    // 15 Dec (owner: "the sound does not play sometimes when another tab of browser is open ... played with priority"):
    // a browser holds back the timers of a tab that is not in front (by a second, and by up to a minute once it has
    // been hidden for a while), so a cue started by a timer came late or not at all. The cue is now handed to the audio
    // clock at once. A timer for the banner could put an old entry on screen after a newer sale.
    const cue = kind === "flat" || kind === "unknown" ? "ui" : kind === "entry" ? entryCue(e.x) : kind === "loss" && stopLossExit(e.x) ? "stoploss" : kind === "win" && trailingExit(e.x) ? "trailwin" : kind;
    sfx(cue, at);
    if (e === (trade || batch[batch.length - 1])) tradeFlash(e, kind);
    at += kind === "premium" ? 4400 : kind === "entry" ? 5100 : cue === "stoploss" ? 5700 : cue === "trailwin" ? 6900 : cue === "win" ? 9800 : 1700;      // room for the recorded alarms (29 Dec: the entry lines are 4.9 s)
  }
}
function flashText(e, kind) {
  // The state that brought the event also holds the trade: contract, complete book name and money come from there.
  const p = S?.pos, t = (S?.trades || [])[0], via = /\bvia ([\w.]+)/.exec(e.x || "")?.[1], m = /\b(\d{5}) (CE|PE)\b|\b(CE|PE) (\d{5})\b/.exec(e.x || "");
  const leg = m ? `${m[1] || m[4]} ${sideWord(m[2] || m[3])}` : "", who = via ? bookFull(via.replace(/\.$/, "")) : "";
  if (kind === "entry") return { head: "BOUGHT", main: [leg, who].filter(Boolean).join(" · "), more: p && p.time_in === e.t ? `${p.lots} lots at ${fmt(acctOf(p, true) ? p.fill_entry : p.entry)}` : "" };
  const a = /account after charges ₹([+-])([\d,]+(?:\.\d+)?)/.exec(e.x || ""), rs = a ? (a[1] === "-" ? -1 : 1) * +a[2].replace(/,/g, "") : null;
  const mine = t && t.time_out === e.t ? soldLine(t) : null, sum = Number.isFinite(rs) ? rs : mine ? mine.rs : null;
  return { head: Number.isFinite(sum) && kind !== "unknown" ? `SOLD ${sinr(sum)}` : kind === "win" ? "SOLD IN PROFIT" : kind === "loss" ? "SOLD AT A LOSS" : "SOLD · RESULT UNAVAILABLE",
    main: [leg, who].filter(Boolean).join(" · "), more: mine ? mine.words.split(" · ").slice(1, 3).join(" · ") : "" };
}
function tradeFlash(e, kind) {
  const el = $("tradeflash");
  if (!el) return;
  // K5-11: an option that holds up, in words, and whether it is the held one. The engine's line ("25300 PE costs 98.1 at index 25334;
  // it cost 90.3 here at 10:16 ...") stood in the strip as it came, also while another option was held.
  const up = kind === "premium" && /^(\d+) (CE|PE) costs ([\d.]+) at index (\d+); it cost ([\d.]+) here at ([\d:]+)( and the index has sat here since)?/.exec(e.x || ""), own = S?.pos;
  const f = up ? { head: "OPTION HOLDING UP", main: `${up[1]} ${sideWord(up[2])} costs ${up[3]} now, ${up[5]} at ${up[6]}, with Nifty at the same ${up[4]}${up[7] ? " since then" : ""}`,
      more: own ? (String(own.strike) === up[1] && own.rr === up[2] ? "your option" : "not your option") : "" }
    : kind === "learn" || kind === "premium" ? { head: { learn: "DAY LEARNED", premium: "OPTION HOLDING UP" }[kind], main: window.ApexBooks ? window.ApexBooks.text(e.x) : String(e.x), more: "" } : flashText(e, kind);
  const mute = !sound ? "tab sound off" : actx && actx.state === "running" ? "" : "sound blocked: click the page once";     // the engine's own speaker plays either way
  el.className = "tradeflash tf-" + kind;
  el.innerHTML = `<b>${prEsc(f.head)}</b><span>${prEsc(f.main || e.x)}</span><small>${prEsc([f.more, e.t, mute].filter(Boolean).join(" · "))}</small>`;
  el.hidden = false;
  clearTimeout(tradeFlash.t);
  tradeFlash.t = setTimeout(() => { el.hidden = true; }, 12000);
  el.onclick = () => { el.hidden = true; };
}

// ---- Sound: four chiptune-style cues, the same recipes the engine plays on the speaker (apex/audio.py) ----
const NOTE = { C: -9, "C#": -8, D: -7, "D#": -6, E: -5, F: -4, "F#": -3, G: -2, "G#": -1, A: 0, "A#": 1, B: 2 };
const hz = (n) => 440 * 2 ** ((NOTE[n.slice(0, -1)] + 12 * (+n.slice(-1) - 4)) / 12);
function audioCtx() {
  if (!actx) {
    actx = new AudioContext();
    const lp = actx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 7000;     // takes the edge off square waves
    const comp = actx.createDynamicsCompressor(); comp.threshold.value = -6; comp.knee.value = 4; comp.ratio.value = 16; comp.attack.value = 0.002;
    master = actx.createGain(); master.gain.value = 2.6;        // 6 Dec (owner: louder): was 1.0; the compressor below is the limiter
    master.connect(lp); lp.connect(comp); comp.connect(actx.destination);
  }
  if (actx.state === "suspended") actx.resume();
  return actx;
}
// One note: t0 ms from now, freq Hz (gliding to freq*(1+slide)), ms long; decay 0 = sustain, 1 = fades out by the end.
function voice(t0, freq, ms, type = "square", gain = .5, { decay = 1, slide = 0, vibHz = 0, vib = 0 } = {}) {
  const c = audioCtx(), o = c.createOscillator(), g = c.createGain(), T = ms / 1000, t = c.currentTime + (t0 + sfxDelay) / 1000;
  o.type = type; o.frequency.setValueAtTime(freq, t);
  if (slide) o.frequency.linearRampToValueAtTime(freq * (1 + slide), t + T);
  if (vib && vibHz) {
    const l = c.createOscillator(), lg = c.createGain(); l.frequency.value = vibHz; lg.gain.value = freq * vib;
    l.connect(lg); lg.connect(o.frequency); l.start(t); l.stop(t + T + .01);
  }
  g.gain.setValueAtTime(1e-4, t); g.gain.exponentialRampToValueAtTime(gain, t + .004);
  g.gain.exponentialRampToValueAtTime(Math.max(1e-4, gain * Math.exp(-5 * decay)), t + T);
  g.gain.linearRampToValueAtTime(0, t + T + .004);
  o.connect(g); g.connect(master); o.start(t); o.stop(t + T + .01); trackAlarm(o);
}
const SFX = {
  entry() {                                     // power-up: rising major arpeggio landing on a held top note
    let t = 0;
    for (const n of ["C5", "E5", "G5", "C6", "E6", "G6"]) { voice(t, hz(n), 60, "square", .55, { decay: .4 }); voice(t, hz(n) / 2, 60, "triangle", .25, { decay: .4 }); t += 48; }
    voice(t, hz("C7"), 320, "square", .6, { vibHz: 18, vib: .006 }); voice(t, hz("C6"), 320, "triangle", .3);
  },
  win() {                                       // fanfare: three hits, a long fifth, a sustained major chord
    for (const s of [0, 130, 260]) { voice(s, hz("C5"), 110, "square", .5, { decay: .6 }); voice(s, hz("C4"), 110, "triangle", .3, { decay: .6 }); }
    voice(420, hz("G5"), 380, "square", .55, { decay: .35 }); voice(420, hz("G4"), 380, "triangle", .3, { decay: .35 });
    for (const [n, g] of [["C5", .32], ["E5", .28], ["G5", .28], ["C6", .34]]) voice(800, hz(n), 700, "square", g, { decay: .9, vibHz: 6, vib: .004 });
    voice(800, hz("C4"), 700, "triangle", .35, { decay: .9 }); voice(860, hz("E6"), 500, "sine", .22);
  },
  loss() {                                      // game over: descending notes, the last one sagging and wobbling
    let t = 0;
    for (const n of ["E5", "C5", "A4"]) { voice(t, hz(n), 200, "sawtooth", .5, { decay: .5 }); voice(t, hz(n) / 2, 200, "square", .3, { decay: .5 }); t += 210; }
    voice(t, hz("F#4"), 560, "sawtooth", .55, { decay: .8, slide: -.18, vibHz: 7, vib: .02 });
    voice(t, hz("F#3"), 560, "square", .35, { decay: .8, slide: -.18 }); voice(t, hz("F#2"), 560, "sine", .4, { decay: .8, slide: -.18 });
  },
  learn() {                                     // stage clear: two bells with a sparkle on top
    for (const [s, n, g] of [[0, "A5", .5], [160, "D6", .5], [320, "E6", .3], [400, "A6", .3]]) { voice(s, hz(n), 520, "sine", g); voice(s, hz(n) * 2, 260, "sine", g * .35); voice(s, hz(n) * 3, 160, "sine", g * .15); }
  },
  ui() { voice(0, hz("E6"), 45, "square", .3, { decay: .8 }); },   // the toggle's own click
};
// 7 Dec (owner: "very loud" entry sound, and a different very loud one for a growth event): two recorded alarms
// (apex/static/sounds, see apex/audio.py). They are already at full scale, so they go straight to the speaker at gain 1:
// through the master chain the limiter would only squash them. Until a file has loaded the synth cue plays instead.
const ALARM = { entry: "/static/sounds/trade_bell_voice.mp3", premium: "/static/sounds/premium_chime.mp3",   // 10 Dec: new files (apex/audio.py)
  entryCE: "/static/sounds/call_utha.mp3", entryPE: "/static/sounds/put_utha.mp3",                            // 29 Dec: a call bought, a put bought
  stoploss: "/static/sounds/stoploss_line.mp3", trailwin: "/static/sounds/trail_win.mp3",
  win: "/static/sounds/profit_booked.mp3" };                                                             // 29 Dec: sold by the stop-loss at a loss
const alarmBuf = {};
// A new trade supersedes pending sounds from an earlier publication, including fallback notes.
const alarms = new Set();
function trackAlarm(source) {
  alarms.add(source);
  source.onended = () => alarms.delete(source);
}
function stopOldAlarms() {
  for (const src of alarms) { try { src.stop(); } catch (e) { } }
  alarms.clear();
}
function loadAlarms() {
  for (const [k, url] of Object.entries(ALARM)) {
    if (alarmBuf[k]) continue;
    alarmBuf[k] = "loading";
    fetch(url).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); })
      .then(b => audioCtx().decodeAudioData(b)).then(buf => { alarmBuf[k] = buf; }).catch(() => { alarmBuf[k] = null; });
  }
}
function playAlarm(kind, delay = 0) {
  const ready = k => (alarmBuf[k] && alarmBuf[k] !== "loading" ? alarmBuf[k] : null);
  const buf = ready(kind) || ((kind === "entryCE" || kind === "entryPE") ? ready("entry") : null);   // side file not in yet: the plain entry alarm
  if (!buf) return false;
  const c = audioCtx(), src = c.createBufferSource(), g = c.createGain();
  src.buffer = buf; g.gain.value = 1.0; src.connect(g); g.connect(c.destination); src.start(c.currentTime + delay / 1000);
  trackAlarm(src);
  window.__lastAlarm = { kind, at: Date.now(), seconds: buf.duration };
  return true;
}
SFX.entryCE = SFX.entryPE = () => SFX.entry();          // only if no recorded file has loaded at all
SFX.trailwin = () => SFX.win();                         // the fanfare until the recorded clip has loaded
SFX.stoploss = () => SFX.loss();                        // the plain loss cue until the recorded line has loaded
SFX.premium = () => { for (let i = 0; i < 4; i++) { voice(i * 380, hz("A5"), 190, "square", .6, { decay: .1 }); voice(i * 380 + 190, hz("E6"), 190, "square", .6, { decay: .1 }); } };
let sfxDelay = 0;          // ms from now at which the cue being built starts (read by voice())
function sfx(kind, delay = 0) {
  if (!sound || !SFX[kind]) return;
  try {
    if (kind !== "ui" && audioCtx().state !== "running") return;   // never replay a blocked trade on the next click
    if (!playAlarm(kind, delay)) { sfxDelay = delay; try { SFX[kind](); } finally { sfxDelay = 0; } }
  } catch (e) { }
}
// 15 Dec: keep the page able to sound while it is not in front. (1) A browser may suspend the audio of a hidden tab:
// wake it whenever the tab is hidden or shown and every 20 s. (2) A browser may freeze a background tab to save memory,
// which stops the data and the sound together; it does not freeze a page that holds a lock, so the page holds one for
// as long as it is open. Neither can beat a muted tab or a closed browser: the engine's own speaker cue (apex/audio.py)
// is the one that does not depend on the browser at all.
function keepAudioAwake() { try { if (sound && actx && actx.state !== "running") { const p = actx.resume(); if (p && p.catch) p.catch(() => { }); } } catch (e) { } }
document.addEventListener("visibilitychange", keepAudioAwake);
setInterval(keepAudioAwake, 20000);
try { if (navigator.locks && navigator.locks.request) navigator.locks.request("apex-dashboard-awake", { mode: "shared" }, () => new Promise(() => { })); } catch (e) { }

// 6 Dec: a browser will not play any sound after a reload until the page has had one click or key press. The button
// used to read "Sound on" all the same and the cues were silently dropped; now it says so until the page is unlocked.
function soundLabel() {
  const b = $("snd"); if (!b) return;
  const blocked = sound && !(actx && actx.state === "running");
  b.textContent = !sound ? "Sound off" : blocked ? "Click once for sound" : "Sound on";
  b.title = !sound ? "Browser sound off" : blocked ? "Click to enable browser audio" : "Browser sound on";
  b.setAttribute("aria-label", b.title);
  b.classList.toggle("snd-blocked", blocked);
}
function unlockSound() {
  if (!sound) return;
  try { const c = audioCtx(); const p = c.resume && c.resume(); if (p && p.then) p.then(soundLabel, soundLabel); loadAlarms(); } catch (e) { }
  soundLabel();
}
function setSound(on, click) {
  sound = on; const b = $("snd");
  if (!on) stopOldAlarms();
  b.setAttribute("aria-pressed", on); if (on && click) unlockSound(); soundLabel();
  try { localStorage.setItem(SOUND_KEY, on ? "1" : "0"); } catch (e) { }
  if (on && click) sfx("ui");
}
$("snd").onclick = () => setSound(!sound || actx?.state !== "running", true);
// 29 Dec (owner): sound is ON at every page load. Muting lasts only until the page is next opened.
try { setSound(true, false); } catch (e) { }
// a restored "on" needs one gesture anywhere before the browser lets audio play
for (const evn of ["pointerdown", "keydown", "touchstart"]) window.addEventListener(evn, e => {
  if (!$("snd").contains(e.target)) unlockSound();   // let the button handle its own gesture once
}, { passive: true });
setInterval(soundLabel, 2000);
window.addEventListener("resize", () => S && render(S));
// The curve continues collecting points behind the closed Trade details fold.
// Restore it on expansion even if there is no new quote or publication.
$("fold-trade")?.addEventListener?.("toggle", function () {
  if (this.open && S?.pos && !isStale() && !heldBlocked(S, S.pos)) drawPosLine(S.pos);
});

// One-time snapshot from /api/state so the page is painted before the first /ws/state frame lands
// (and still paints something useful if the socket is slow to come up). A ws frame always wins.
async function primeState() {
  try {
    const r = await fetch("/api/state", { cache: "no-store" }); if (!r.ok) return;
    const d = await r.json();
    if (S || !d || !d.now || waited(d)) return;
    noteAges(d); installState(d, live.at);
  } catch (e) { /* the socket will bring the state */ }
}
loadInstruments().then(() => { connectTicks(); connectState(); primeState(); spin(); });


// ── Ideas board (29 Oct): the owner's ideas and the rejected ones, live. Observers only: nothing here trades. ──
const idEsc = (x) => String(x ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
// ── 11 Nov: the forecast panel. Display only. One card per contract the engine would buy now (call, put) and per
// held contract: what the model says its PREMIUM will do in the next 5 minutes. ─────────────────────────────────
// The panel's one-sentence headline, as a pure function so it can be tested (11 Nov, review of the first version).
// It compares ONE thing between the two contracts the engine could buy: the chance that the premium gains the
// barrier before it loses it. It never says "more likely to rise", and it never speaks for the books.
function forecastHeadline(rows, mins, bar) {
  const buy = (rows || []).filter((r) => r.tag === "exe");
  const ce = buy.find((r) => r.side === "CE"), pe = buy.find((r) => r.side === "PE");
  const pp = (x) => `${Math.round(x * 100)}%`;
  const ev = `gaining ${bar}% before losing ${bar}% within ${mins} minutes`;
  if (!ce && !pe) return (rows || []).length
    ? "No contract the engine could buy has a forecast right now. The cards below are held contracts only."
    : "";
  if (!ce || !pe) {
    const r = ce || pe;
    return `Only the ${r.side === "CE" ? "call" : "put"} side has a buyable contract with a forecast. Its chance of ${ev}: ${pp(r.up)}.`;
  }
  const d = ce.up - pe.up;
  const lead = Math.abs(d) < 0.02
    ? `Call and put have about the same chance of ${ev}: ${pp(ce.up)} and ${pp(pe.up)}.`
    : `The ${d > 0 ? "call" : "put"} has the higher chance of ${ev}: ${pp(d > 0 ? ce.up : pe.up)} against ${pp(d > 0 ? pe.up : ce.up)}.`;
  const hit = buy.filter((r) => r.above_line).map((r) => (r.side === "CE" ? "call" : "put"));
  return lead + (hit.length ? ` Unfiltered entry level reached on the ${hit.join(" and the ")}.` : " Unfiltered entry level not reached.");
}

// ── 11 Nov: the forecast panel. Display only. One card per contract the engine would buy now (call, put) and per
// held contract: what the model says its PREMIUM will do in the next 5 minutes. ─────────────────────────────────
function renderForecast(s) {
  const f = s.forecast, grid = $("fcgrid"), say = $("fcsay"), foot = $("fcfoot"), hint = $("fchint");
  if (!grid) return;
  const txt = (el, t) => { if (el) el.textContent = t; };
  if (!f) { setHTML(grid, `<p class="small">Forecast is off.</p>`); txt(say, ""); txt(foot, ""); txt(hint, ""); return; }
  const mins = Math.round((f.horizon_s || 300) / 60), bar = fmt(f.barrier_pct, 0);
  const p = (x) => nil(x) ? "—" : `${Math.round(x * 100)}%`;
  const sp = (x) => nil(x) ? "—" : `${x >= 0 ? "+" : "−"}${Math.abs(x * 100).toFixed(1)}%`;
  txt(hint, f.rows && f.rows.length ? `${f.signals || 0} signal${f.signals === 1 ? "" : "s"} today` : "");
  if (!f.rows || !f.rows.length) {
    setHTML(grid, `<p class="small">No forecast right now: ${idEsc(f.why || "waiting")}.</p>`);
    txt(say, "");
  } else {
    txt(say, forecastHeadline(f.rows, mins, bar));
    const html = f.rows.map((r) => {
      const who = r.tag === "exe" ? "would buy now" : r.tag === "held" ? "held by a book" : "near the money";
      const up = Math.max(0, r.up || 0), dn = Math.max(0, r.down || 0), fl = Math.max(0, 1 - up - dn);
      const prem = nil(r.ask) ? "" : `<span class="fc-prem">ask ₹${fmt(r.ask, 1)}</span>`;
      const rng = (q, secs) => {
        if (!q) return "";
        const lo = nil(r.ask) ? "" : ` (about ₹${fmt(r.ask * (1 + q[0]), 1)} to ₹${fmt(r.ask * (1 + q[2]), 1)} from the current ask)`;
        return `<div class="fc-rng"><span>Premium change in ${secs >= 60 ? Math.round(secs / 60) + " min" : secs + " s"}, estimated 10th to 90th percentile:</span><b>${sp(q[0])} to ${sp(q[2])}</b>${lo}</div>`;
      };
      return `<article class="fc-card ${r.side}${r.above_line ? " hot" : ""}">`
        + `<div class="fc-top"><span class="fc-name">${fmt(r.strike, 0)} ${sideWord(r.side)}</span>${prem}<span class="fc-tag">${who}</span></div>`
        + `<div class="fc-q">In the next ${mins} minutes, which comes first for this premium?</div>`
        + `<div class="fc-bar" title="Gain ${bar}% first / neither / lose ${bar}% first">`
        + `<i class="u" style="width:${(up * 100).toFixed(1)}%"></i><i class="n" style="width:${(fl * 100).toFixed(1)}%"></i><i class="d" style="width:${(dn * 100).toFixed(1)}%"></i></div>`
        + `<div class="fc-leg"><span class="u">+${bar}% first <b>${p(up)}</b></span><span class="n">neither <b>${p(fl)}</b></span><span class="d">−${bar}% first <b>${p(dn)}</b></span></div>`
        + rng(r.rng60, f.short_s || 60) + rng(r.rng300, f.horizon_s || 300)
        + `<div class="fc-edge">Gain chance minus loss chance: ${sp(r.edge)} · unfiltered entry level ${nil(f.line_in) ? "—" : sp(f.line_in)}${r.above_line ? " · <b>unfiltered entry level reached</b>" : ""}</div>`
        + `</article>`;
    }).join("");
    setHTML(grid, html);
  }
  const bk = f.books ? Object.keys(f.books).map((n) => `${n}: ${f.books[n]}`).join(" · ") : "";
  const miss = (f.missing || []).filter((m) => m.tag).slice(0, 3).map((m) => `${fmt(m.strike, 0)} ${sideWord(m.side)}: ${m.why}`).join(" · ");
  const last = f.last ? ` Last signal: ${f.last.book} on ${fmt(f.last.strike, 0)} ${f.last.side}.` : "";
  const ev = f.evaluation && f.evaluation.text ? ` Evaluation: ${f.evaluation.text}` : " No out-of-sample evaluation is attached to this model file.";
  const rm = f.ranges ? ` Ranges come from a separate model ${f.range_model || "—"}, fitted on data to ${f.range_trained_through || "—"}.` : " No range model loaded.";
  txt(foot, `Each forecast book, in its own words: ${bk || "—"}. `
    + `Chances come from model ${f.model || "—"}, fitted on data to ${f.trained_through || "—"}${f.in_sample ? " (it has seen today: not a test)" : ""}.`
    + rm + ev + ` Read this as a lean, not a promise.` + last + (miss ? ` No forecast for: ${miss}.` : ""));
}

// i15_continuation multiplies a change already in percent by 100 ("IV -11.0" is −0.11) and judges its own IV tick on that
// number. The page divides it back and leaves the tick out; the card's state word is the engine's and is not touched.
const ideaText = (c) => c.name !== "continuation" ? c.text || "" : String(c.text || "").replace(/ IV [✓✗]/g, "")
  .replace(/ IV ([+-]\d+(?:\.\d+)?)/g, (_, x) => ` · volatility ${sgn(+x / 100, 2)} pts`);
function renderIdeas(s) {
  const b = s.ideas, grid = $("idgrid");
  if (!grid) return;
  if (!b || !b.ideas || !b.ideas.length) {
    setHTML(grid, `<p class="small">${b ? "No idea cards loaded." : "Ideas board off."}</p>`);
    $("idhint").textContent = ""; $("idfoot").textContent = ""; return;
  }
  const nowS = clockSecs(s.now);
  const html = b.ideas.map((c) => {
    const age = c.since ? nowS - hms(c.since) : NaN;
    const fresh = !Number.isNaN(age) && age >= 0 && age < 30;
    const val = nil(c.value) ? "" : `${fmt(c.value, Math.abs(c.value) >= 100 ? 0 : Math.abs(c.value) >= 10 ? 1 : 2)}${c.unit ? " " + idEsc(c.unit) : ""}`;
    const flips = (c.flips || []).slice(1, 4).map((f) => `<i class="${f[2] || ""}">${idEsc(f[0].slice(0, 5))} ${idEsc(f[1])}</i>`).join(" · ");
    return `<div class="id-card ${c.side || ""}${c.off ? " off" : ""}${fresh ? " fresh" : ""}" title="${idEsc(c.idea)}&#10;Research: ${idEsc(c.verdict)}">
      <div class="id-t"><span>${idEsc(c.title)}</span><span>${c.since ? "since " + idEsc(c.since) : ""}</span></div>
      <div class="id-s"><b>${idEsc(c.off ? "OFF" : c.state || "—")}</b><em>${val}</em></div>
      <div class="id-x">${idEsc(c.off || ideaText(c))}</div>
      ${c.plan ? `<div class="id-p">${idEsc(c.plan)}</div>` : ""}
      ${flips ? `<div class="id-f">before: ${flips}</div>` : ""}
    </div>`;
  }).join("");
  setHTML(grid, html);
  $("idhint").textContent = `${b.ideas.length} cards · each one on its own, no combined score`;
  $("idfoot").textContent = `Hover a card for the idea and what the research found. Every change is taped to ${b.file || "ideas_<day>.jsonl"} for later testing. The champion trades on its own rules.`
    + (b.bad && b.bad.length ? ` Not loaded: ${b.bad.map((x) => x[0]).join(", ")}.` : "");
}

// ── 11 Nov: Forecast Lab panel. Its own poll of /static/live/forecast_lab.json, written by the separate forecaster
// process (apex/forecast_lab/live.py). Independent of the engine's state stream; a fault here only shows a message in
// this panel. Display only.
// 12 Nov: trade-first. A glance row of five chips (fixed height) and a <details> with the charts and tables, closed by
// default while a trade is open. A stopped or old forecaster is dimmed and says so. Each label says what its horizon
// has earned. Only what changed is redrawn: table skeletons stay (sideways scroll survives), SVGs are compared before
// they are written, a closed or off-screen detail is not drawn, and the poll slows when hidden or stopped. ──────────
const labSide = rr => rr === "CE" ? "CALL" : rr === "PE" ? "PUT" : "—";
const LAB = { t: null, p: null, cur: null, sel: null, heldSeen: null, last: 0, busy: false, timer: null, stale: null,
  staleKind: "", skew: 0, mode: "", prog: null, vis: true, dirty: false, ms: [], wrote: 0 };
const LAB_FRESH_S = 10;                 // a payload older than this (or from an earlier day) is shown as stopped
const LAB_SLOW_S = 30;                  // older than this, not ok, or unreadable: polled every 30 s
const LAB_KEY = "apex.labdetail.";      // + "holding" / "flat": this viewer's own open or closed choice
const labE = (x) => idEsc(x);
const labMin = (h) => (h % 60 ? `${h} s` : `${h / 60} min`);
const labPct = (x, d = 0) => nil(x) ? "—" : `${(x * 100).toFixed(d)}%`;
const labSgn = (x, d = 1) => nil(x) ? "—" : `${x >= 0 ? "+" : "−"}${Math.abs(x).toFixed(d)}`;
const labRs = (x, d = 1) => nil(x) ? "—" : `₹${NF(d).format(Number(x))}`;
const labSRs = (x, d = 1) => nil(x) ? "—" : `${x >= 0 ? "+" : "−"}₹${NF(d).format(Math.abs(x))}`;
const labNow = () => (Date.now() + LAB.skew) / 1000;      // the server's clock (its Date header), seconds
const labIso = (t) => {                                     // IST has no daylight saving: a fixed +5:30
  const d = new Date((Number(t) + 19800) * 1000);
  return nil(t) || Number.isNaN(d.getTime()) ? "" : d.toISOString();
};
const labDay = (t) => labIso(t).slice(0, 10);
const labWhen = (t) => { const s = labIso(t); return s ? `${s.slice(11, 16)} on ${dmy(s.slice(0, 10))}` : "an unknown time"; };
const labPut = (el, h) => { if (el && el._h !== h) { el.innerHTML = h; el._h = h; LAB.wrote += h.length; } };
const labCls = (el, c) => { if (el && el.className !== c) el.className = c; };
const labAttr = (el, k, v) => { if (el && el.getAttribute(k) !== v) el.setAttribute(k, v); };
const labTh = (html) => ({ h: 1, html });
const labTd = (html, cls = "") => ({ html, cls });

// A container drawn as a list of blocks: {html} or {table: {cls, rows: [{cls, cells: [{h, cls, html}]}]}}. The
// skeleton (wrappers, tables, rows, cells) is rebuilt only when its shape changes; otherwise only changed cells are
// written, so a table's sideways scroll, a hover and a selection survive the next second.
function labBlocks(el, blocks) {
  const sig = blocks.map((b) => b.table ? "t" + b.table.rows.map((r) => r.cells.map((c) => c.h ? "h" : "d").join("")).join("/") : "h").join("|");
  if (el._sig !== sig || !el._parts) {
    const keep = (el._parts || []).map((x) => (x && x.wrap ? x.wrap.scrollLeft : 0));
    el.innerHTML = ""; el._h = null;
    el._parts = blocks.map((b) => {
      if (!b.table) { const d = document.createElement("div"); d.className = "lab-part"; el.appendChild(d); return { div: d }; }
      const wrap = document.createElement("div"), tb = document.createElement("table");
      wrap.className = "lab-scroll"; wrap.appendChild(tb); el.appendChild(wrap);
      const rows = b.table.rows.map((r) => {
        const tr = document.createElement("tr"); tb.appendChild(tr);
        return { tr, cells: r.cells.map((c) => { const x = document.createElement(c.h ? "th" : "td"); tr.appendChild(x); return x; }) };
      });
      return { wrap, tb, rows };
    });
    el._sig = sig;
    el._parts.forEach((x, i) => { if (x.wrap && keep[i]) x.wrap.scrollLeft = keep[i]; });
  }
  blocks.forEach((b, i) => {
    const x = el._parts[i];
    if (!b.table) { labPut(x.div, b.html); return; }
    labCls(x.tb, "lab-t " + (b.table.cls || ""));
    b.table.rows.forEach((r, j) => {
      const R = x.rows[j];
      labCls(R.tr, r.cls || "");
      r.cells.forEach((c, k) => { labCls(R.cells[k], c.cls || ""); labPut(R.cells[k], c.html); });
    });
  });
}
// A row of chips {k, lab, val, cls, tip}, kept in place: only changed words, classes and tooltips are written.
function labChips(el, chips) {
  const sig = chips.map((c) => c.k || c.lab).join("|");
  if (el._sig !== sig || !el._parts) {
    el.innerHTML = ""; el._h = null;
    el._parts = chips.map(() => {
      const s = document.createElement("span"), a = document.createElement("small"), b = document.createElement("b");
      s.appendChild(a); s.appendChild(b); el.appendChild(s); return { s, a, b };
    });
    el._sig = sig;
  }
  chips.forEach((c, i) => {
    const x = el._parts[i];
    labCls(x.s, "lab-chip" + (c.cls ? " " + c.cls : "")); labAttr(x.s, "title", c.tip || "");
    put(x.a, c.lab); put(x.b, String(c.val));
  });
}

function labPoll() {
  clearTimeout(LAB.timer); LAB.timer = null;
  if (LAB.busy) { labSchedule(); return; }
  LAB.busy = true;
  const ctl = new AbortController(); const tm = setTimeout(() => ctl.abort(), 5000);
  fetch(`/static/live/forecast_lab${typeof location !== "undefined" && location.port && location.port !== "8780" ? "_" + location.port : ""}.json?ts=${Date.now()}`, { cache: "no-store", signal: ctl.signal })
    .then((r) => {
      const d = r.headers && r.headers.get ? Date.parse(r.headers.get("date") || "") : NaN;
      if (Number.isFinite(d)) LAB.skew = d + 500 - Date.now();     // the header has whole seconds
      return r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`));
    })
    .then((p) => { LAB.last = Date.now(); LAB.err = null; labTake(p); })
    .catch((e) => {
      const m = (e && e.message) || String(e);
      if (m !== LAB.err) console.warn("Forecast Lab: the forecaster's file was not read:", m);    // once per new reason
      LAB.err = m; labTake(null);
    })
    .finally(() => { clearTimeout(tm); LAB.busy = false; labSchedule(); });
}
function labDelay() {
  const p = LAB.cur, quick = document.visibilityState === "hidden" ? 5000 : 1000;
  // one failed read of a live file (a write in progress, a busy server): try again soon, not in 30 s
  if (!p && LAB.last && Date.now() - LAB.last < 20000 && !LAB.stale) return quick;
  if (!p || !p.ok || nil(p.t) || labNow() - p.t > LAB_SLOW_S) return 30000;
  return quick;
}
function labSchedule() { clearTimeout(LAB.timer); LAB.timer = setTimeout(labPoll, labDelay()); }

// What is wrong with the file, as one sentence for the panel, or null when it is live.
function labStaleOf(p) {
  const from = LAB.p && !nil(LAB.p.t) ? ` The numbers below are from ${labWhen(LAB.p.t)}.` : "";
  if (!p) {
    if (LAB.last && Date.now() - LAB.last < 20000) return { msg: LAB.stale, kind: LAB.staleKind };   // one failed read
    return { kind: "gone", msg: "The Forecast Lab is not running. Trading does not need it." + from };
  }
  if (nil(p.t)) return { kind: "fault", msg: "The forecaster's file has no time on it." + from };
  const now = labNow();
  if (now - p.t > LAB_FRESH_S || labDay(p.t) < labDay(now))
    return { kind: "old", msg: `Forecaster stopped at ${labWhen(p.t)}${LAB.p && !nil(LAB.p.t) ? `: the numbers below are from ${LAB.p.t !== p.t ? labWhen(LAB.p.t) : "then"}.` : ". Nothing is shown until it runs again."}` };
  if (!p.ok) return { kind: "fault", msg: `No forecast at ${labWhen(p.t)}: ${String(p.why || "the forecaster reports a fault").replace(/\.$/, "")}.` + from };
  return { msg: null, kind: "" };
}
function labTake(p) {
  LAB.cur = p;
  const fresh = !!(p && p.ok && !nil(p.t) && p.t !== LAB.t);
  if (fresh) { LAB.t = p.t; LAB.p = p; }
  const st = labStaleOf(p), turned = st.msg !== LAB.stale;
  LAB.stale = st.msg; LAB.staleKind = st.kind;
  try { (window.apexPanelData = window.apexPanelData || {}).lab = st.msg ? null : (LAB.p || null); } catch (e) { }   // read only by the LIVE panel's one total
  if (fresh || turned) renderLab(LAB.p || p || {});
  labAge(p);
}
function labTry(id, fn, p) {
  try { fn(p); } catch (e) {
    console.error(`Forecast Lab: ${id} failed to draw`, e);
    const el = $(id);
    if (el && String(el.tagName).toLowerCase() !== "svg") {
      el._sig = null; el._parts = null;
      labPut(el, `<p class="lab-none">This part failed to draw (${labE(e && e.message)}). The rest of the panel is unaffected.</p>`);
    }
  }
}
function labAge(p) {
  const sec = $("fcsec"), gl = $("labglance"), h = $("labhint"), st = LAB.stale;
  if (sec) sec.classList.toggle("lab-stale", !!st);
  if (gl) gl.classList.toggle("lab-stale", !!st);
  labTry("labglance", labGlance, LAB.p || p || {});
  labTry("labif", labIf, LAB.p || p || {});
  if (!h) return;
  let txt, cls = "";
  if (!p) { if (!st) return; txt = "forecaster not reachable"; cls = "lab-dead"; }
  else if (st) { txt = LAB.staleKind === "old" ? `last update ${labWhen(p.t)}: the forecaster has stopped` : `as of ${labWhen(p.t)}: ${p.why || "no forecast"}`; cls = "lab-dead"; }
  else if (p.stale) { txt = `as of ${p.now}: no forecast, ${p.stale}`; cls = "lab-dead"; }
  else {
    const a = p.age || {};
    const ages = [nil(a.fut) ? null : `futures quote ${fmt(a.fut, 1)} s old`, nil(a.path) ? null : `futures forecast ${fmt(a.path, 0)} s old`, nil(a.sim) ? null : `option forecast ${fmt(a.sim, 0)} s old`].filter(Boolean).join(" · ");
    txt = `as of ${p.now}${ages ? " · " + ages : ""}`;
  }
  put(h, txt); labCls(h, cls);
}

// ── open or closed detail: closed by default while holding, open when flat; the viewer's own choice per state wins
function labPref(mode) {
  try { const v = localStorage.getItem(LAB_KEY + mode); return v === "1" ? true : v === "0" ? false : null; }
  catch (e) { return null; }           // storage blocked (private window, preview): the default applies, nothing is lost
}
function labSetPref(mode, open) {
  try { localStorage.setItem(LAB_KEY + mode, open ? "1" : "0"); }
  catch (e) { console.warn("Forecast Lab: the open or closed choice is not remembered:", e && e.message); }
}
function labHeld(p) {        // the account's held contract {key, strike, side, opt, entry, qty, book}, or null
  const o = ((p && p.options) || []).find((x) => x.tag === "held") || null, h = (p && p.held) || null;
  if (!o && !(h && !nil(h.strike))) return null;
  const hs = h ? (h.side === 0 || h.side === "CE" ? "CE" : h.side === 1 || h.side === "PE" ? "PE" : String(h.side || "")) : "";
  const same = !!h && (!o || (Number(h.strike) === Number(o.strike) && (!hs || hs === o.side)));
  const ent = same ? Number(h.entry) : NaN, q = same ? Number(h.qty) : NaN;
  const strike = o ? o.strike : Number(h.strike), side = o ? o.side : hs;
  return { key: `${strike}${side}`, strike, side, opt: o, entry: ent > 0 ? ent : null, qty: q > 0 ? q : null, book: same ? h.book || null : null };
}
const labHolding = (p) => document.body.classList.contains("holding") || (!LAB.stale && !!(p && (labHeld(p) || (p.earned || {}).holding)));
function labMode(p) {
  const d = $("labdetail"); if (!d) return;
  const mode = labHolding(p) ? "holding" : "flat";
  if (mode === LAB.mode) return;
  LAB.mode = mode;
  const pref = labPref(mode), open = pref === null ? mode === "flat" : pref;
  if (!!d.open !== open) { LAB.prog = open; d.open = open; }      // the toggle event this causes is not the viewer's
}
const labDetailOn = () => { const d = $("labdetail"); return !d || (!!d.open && LAB.vis); };
function labWire() {
  const d = $("labdetail");
  if (d) d.addEventListener("toggle", () => {
    const ours = LAB.prog !== null && !!d.open === LAB.prog;
    LAB.prog = null;
    if (!ours && LAB.mode) labSetPref(LAB.mode, !!d.open);
    if (d.open && LAB.dirty) labDetail(LAB.p);
  });
  if (d && typeof IntersectionObserver === "function")
    new IntersectionObserver((es) => { for (const e of es) LAB.vis = e.isIntersecting; if (LAB.vis && LAB.dirty) labDetail(LAB.p); }, { rootMargin: "200px" }).observe(d);
  if (typeof MutationObserver === "function")
    new MutationObserver(() => { const was = LAB.mode; labMode(LAB.cur); if (LAB.mode !== was && LAB.p) renderLab(LAB.p); }).observe(document.body, { attributes: true, attributeFilter: ["class"] });
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") labPoll(); });
  let rz = null;
  window.addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(() => { if (LAB.p && labDetailOn()) { labTry("labfut", labFutChart, LAB.p); labTry("labopt", labOptChart, LAB.p); } }, 250); });
}

function renderLab(p) {
  const t0 = performance.now();
  labMode(p);
  if (typeof labStand === "function") labTry("labstand", labStand, p);   // voice.js (13 Nov)
  labTry("labplain", labPlain, p);
  labTry("labsay", labSay, p);
  labTry("labstrip", labStrip, LAB.cur || p);
  labDetail(p);
  LAB.ms.push(performance.now() - t0); if (LAB.ms.length > 120) LAB.ms.shift();
}
function labDetail(p) {
  if (!p) return;
  if (!labDetailOn()) { LAB.dirty = true; return; }
  LAB.dirty = false;
  labTry("labfut", labFutChart, p); labTry("labopttabs", labOptTabs, p); labTry("labopt", labOptChart, p);
  labTry("labnext", labNext, p); labTry("labwhatif", labWhatIf, p); labTry("labdecay", labDecay, p); labTry("labscore", labScore, p);
}
// 12 Nov late (owner: "very intuitive and more comprehensive"): the Forecast section's top. The forecaster's read with
// its reason, Nifty now and its normal 5-minute move, where Nifty may be in 5 / 15 / 30 minutes, a running commentary,
// every forecast option with where its premium may be, then the four plain read-outs. Built from core.plain().
const FX_TAG = { held: "your trade", buy: "to buy", atm: "at the money" };
const fxH = (h) => `${h / 60} min`;
const fxPct = (x) => nil(x) ? "—" : `${Math.round(x * 100)}%`;
const fxPos = (v, lo, hi) => Math.max(0, Math.min(100, (v - lo) / ((hi - lo) || 1) * 100));
function fxLadder(lad, F) {
  if (!lad || !lad.length || nil(F)) return "";
  const lo = Math.min(F, ...lad.map((r) => r.lo80)), hi = Math.max(F, ...lad.map((r) => r.hi80)), pad = (hi - lo) * 0.04;
  const L = lo - pad, H = hi + pad, nowX = fxPos(F, L, H);
  const rows = lad.map((r) => {
    const a = fxPos(r.lo80, L, H), b = fxPos(r.hi80, L, H), c = fxPos(r.lo50, L, H), d = fxPos(r.hi50, L, H), m = fxPos(r.mid, L, H);
    return `<div class="fx-lrow"><span class="fx-lh">${fxH(r.h)}</span><div class="fx-track">`
      + `<i class="fx-b80" style="left:${a}%;width:${b - a}%"></i><i class="fx-b50" style="left:${c}%;width:${d - c}%"></i>`
      + `<i class="fx-md" style="left:${m}%"></i><i class="fx-now" style="left:${nowX}%"></i>`
      + `<em class="fx-lo" style="left:${a}%">${fmt(r.lo80, 0)}</em><em class="fx-hi" style="left:${b}%">${fmt(r.hi80, 0)}</em></div>`
      + `<span class="fx-lw">±${fmt((r.hi80 - r.lo80) / 2, 0)}</span></div>`;
  }).join("");
  return `<h4>Where Nifty may be</h4><div class="fx-lgrid">${rows}</div>`
    + `<p class="fx-key"><i class="k80"></i>8 in 10 chances <i class="k50"></i>5 in 10 <i class="kmid"></i>middle <i class="know"></i>now ${fmt(F, 1)}</p>`;
}
function fxFeed(feed) {
  const li = (feed || []).slice(0, 12).map((e) => `<li class="fx-t-${labE(e.tone || "none")}"><time>${labE((e.t || "").slice(0, 5))}</time><span>${labE(e.text)}</span></li>`).join("");
  return `<h4>Commentary</h4>${li ? `<ol>${li}</ol>` : `<p class="fx-quiet">Nothing has changed yet. Each change of read, market, decay or ranges is written here as it happens.</p>`}`;
}
function fxOption(o) {
  const vals = [o.now].concat(...o.rows.map((r) => [r.lo, r.hi])).filter((v) => !nil(v));
  const L = Math.min(...vals), H = Math.max(...vals), nowX = fxPos(o.now, L, H);
  const pl = !nil(o.entry) ? o.now - o.entry : null;
  const rows = o.rows.map((r) => {
    const a = fxPos(r.lo, L, H), b = fxPos(r.hi, L, H), m = fxPos(r.mid, L, H), up = r.chg >= 0;
    return `<tr><th>${fxH(r.h)}</th><td class="fx-num"><b>${labRs(r.mid, 1)}</b> <span class="${up ? "up" : "down"}">${labSgn(r.chg, 1)}</span></td>`
      + `<td class="fx-rng"><div class="fx-track sm"><i class="fx-b80" style="left:${a}%;width:${b - a}%"></i><i class="fx-md" style="left:${m}%"></i><i class="fx-now" style="left:${nowX}%"></i></div>`
      + `<small>${fmt(r.lo, 0)} to ${fmt(r.hi, 0)}</small></td><td class="fx-pp">${o.tag === "held" ? "" : fxPct(r.pp)}</td></tr>`;
  }).join("");
  const race = o.race ? `<p class="fx-race">Next 5 min: <span class="up">+5% first ${fxPct(o.race.up)}</span> · <span class="down">−5% first ${fxPct(o.race.down)}</span></p>` : "";
  return `<div class="fx-opt fx-${o.side === "CE" ? "ce" : "pe"}${o.tag === "held" ? " fx-held" : ""}">`
    + `<div class="fx-oh"><b>${fmt(o.strike, 0)} ${labE(o.side)}</b><span class="fx-tag">${labE(FX_TAG[o.tag] || o.tag || "")}</span>`
    + `<span class="fx-onow">${labRs(o.now, 2)}<small>${o.tag === "held" ? "bid" : "ask"}</small></span></div>`
    + (pl === null ? "" : `<p class="fx-pnl ${pl >= 0 ? "up" : "down"}">Entry ${labRs(o.entry, 2)} · ${labSgn(pl, 2)} (${labSgn(pl / o.entry * 100, 1)}%)</p>`)
    + `<table class="fx-ot"><tr><th></th><th>expected</th><th>8 in 10 range</th><th>${o.tag === "held" ? "" : "profit odds"}</th></tr>${rows}</table>${race}</div>`;
}
// fixed slots, built once: each second only the slots whose words changed are written (the ladder moves with the price
// like the fan, so its writes are counted apart in LAB.chart)
function fxSlots(el) {
  if (el._fx) return el._fx;
  el.innerHTML = ""; el._h = null;
  const mk = (parent, cls) => { const d = document.createElement("div"); d.className = cls; parent.appendChild(d); return d; };
  const hero = mk(el, "fx-hero fx-none"), mid = mk(el, "fx-mid");
  el._fx = { hero, verdict: mk(hero, "fx-verdict"), say: mk(hero, "fx-say"), nifty: mk(hero, "fx-nifty"), mid,
    ladder: mk(mid, "fx-card fx-ladder"), feed: mk(mid, "fx-card fx-feed"), board: mk(el, "fx-boardwrap"), reads: mk(el, "lab-pl-rows") };
  return el._fx;
}
// docs/194 row 40: no two orders on the screen at once. HOLD, WATCH, PROTECT GAINS, UNDER PRESSURE and WAIT are the forecaster's own
// orders (judge 16: HOLD on 298 of 428 readings of a put sold at -9.9 %). They are not printed: the reason beside them is, and in
// the small row its first part. A lean (CALLS FAVOURED, TILT TO ...) is no order and stays.
const labWord = (v) => /^(HOLD|WATCH|PROTECT GAINS|UNDER PRESSURE|WAIT)$/.test(String((v || {}).word || "").trim()) ? "" : String((v || {}).word || "");
const labFirst = (v) => String((v || {}).why || "").split(/[,:;]|\.(?:\s|$)/)[0].trim();
function labPlain(p) {
  const el = $("labplain"); if (!el) return;
  const X = fxSlots(el), pl = p.plain, v = pl && pl.verdict;
  const chart = (h) => { const w = LAB.wrote; labPut(X.ladder, h); LAB.chart = (LAB.chart || 0) + (LAB.wrote - w); };
  const off = () => { labPut(X.nifty, ""); chart(""); labPut(X.feed, ""); labPut(X.board, ""); labPut(X.reads, ""); labCls(X.mid, "fx-mid fx-off"); };
  if (LAB.stale || !pl) {
    labCls(X.hero, "fx-hero fx-none");
    labPut(X.verdict, `<small>Forecaster</small><b>${LAB.stale ? (LAB.staleKind === "old" ? "STOPPED" : "NO FORECAST") : "UPDATE"}</b>`);
    labPut(X.say, `<p class="fx-why">${labE(LAB.stale || "This forecaster does not write the plain summary yet: restart it to get it.")}</p>`);
    off(); return;
  }
  const rows = pl.rows || [], x5 = (pl.ladder || []).find((r) => r.h === 300);
  labCls(X.hero, `fx-hero fx-${v ? (v.tone || "none") : "none"}`);
  labPut(X.verdict, v ? `<small>Forecaster's read</small>${labWord(v) ? `<b>${labE(labWord(v))}</b>` : ""}<span class="fx-conf">confidence: ${labE(v.conf || "—")}</span>` : `<small>Forecaster</small><b>NO READ YET</b>`);
  labPut(X.say, `<p class="fx-head">${labE(pl.head || "")}</p>${v ? `<p class="fx-why">${labE(v.why || "")}</p>` : ""}`
    + `<p class="fx-fine">Display only: the Conductor decides every trade and does not read this.</p>`);
  if (!v) { off(); labPut(X.reads, ""); return; }
  labPut(X.nifty, `<small>Nifty futures</small><b>${fmt(p.F, 1)}</b><span>${x5 ? `±${fmt((x5.hi80 - x5.lo80) / 2, 0)} pts in 5 min` : ""}</span>`);
  labCls(X.mid, "fx-mid");
  chart(fxLadder(pl.ladder, p.F));
  labPut(X.feed, fxFeed(pl.feed));
  labPut(X.board, (pl.board || []).length ? `<div class="fx-board-h"><h4>Where each option may be</h4><small>expected premium (middle forecast) and the range it should stay in 8 times in 10</small></div><div class="fx-board">${pl.board.map(fxOption).join("")}</div>` : "");
  labPut(X.reads, rows.map((r) => `<div class="lab-pl lab-pl-${labE(r.tone || "none")}"><h4>${labE(r.title)}</h4>`
    + `<p class="lab-pl-t">${labE(r.text)}</p>${r.note ? `<p class="lab-pl-n">${labE(r.note)}</p>` : ""}</div>`).join(""));
}
function labSay(p) {
  const el = $("labsay"); if (!el) return;
  if (LAB.stale) {
    labBlocks(el, [{ html: `<div class="lab-b lab-stop"><h3>${LAB.staleKind === "old" ? "Forecaster stopped" : "No forecast"}</h3><p>${labE(LAB.stale)}</p></div>` }]);
    return;
  }
  const say = p.say || {};
  const view = say.label && say.label[0] && say.label[0] !== "Verdict" ? say.label[0] : "Forecaster's view (display only)";
  const block = (title, lines, cls = "") => (lines && lines.length) ? `<div class="lab-b ${cls}"><h3>${labE(title)}</h3>${lines.map((x) => `<p>${labE(x)}</p>`).join("")}</div>` : "";
  // the next-horizon, decay and repricing sentences live in the tables below, with their own labels
  labBlocks(el, [block("Right now", say.now), block(view, say.do, "do"), block("What a buy case needs", say.change),
    block("My record today: what is earned", say.doing), block("The account", say.account)].filter(Boolean).map((html) => ({ html })));
}
// 'range (80 %)' only where that horizon's own record is on target today; otherwise what it caught, or unchecked
function labRangeTxt(en, kind, h) {
  const r = (((en || {}).range_h || {})[kind] || {})[String(h)];
  if (!r) return { ok: false, txt: "aimed at 80 % · not checked" };
  const k = nil(r.checks) ? "—" : fmt(r.checks, 0);
  if (r.status === "ok") return { ok: true, txt: `range (80 %) · caught ${labPct(r.cov)} on ${k} checks` };
  if (r.status === "unchecked") return { ok: false, txt: `aimed at 80 % · unchecked (${k} of 10 checks)` };
  return { ok: false, txt: `aimed at 80 % · caught ${labPct(r.cov)} on ${k} checks, ${r.status === "narrow" ? "being widened" : "being narrowed"}` };
}
// the spread in futures points: what buying at the ask and selling at the bid costs over the last price
const labSpreadPts = (o) => (!nil(o.ask) && !nil(o.bid) && !nil(o.delta) && Math.abs(o.delta) > 0.05 && o.ask >= o.bid) ? (o.ask - o.bid) / Math.abs(o.delta) : null;
// the movement options price, on the same clock as the decay break-even: sigma x F / sqrt(365 x 375) a minute
const labImplied = (c) => (c && !nil(c.atm_iv) && !nil(c.Fs) && c.atm_iv > 0) ? (c.atm_iv / 100) * c.Fs / Math.sqrt(365 * 375) : null;

function labGlance(p) {
  const el = $("labglance"); if (!el) return;
  const en = p.earned || {}, live = !LAB.stale, chips = [];
  const x5 = (p.path || []).find((f) => f.h === 300), r5 = ((en.range_h || {}).fut || {})["300"];
  if (live && x5 && r5 && r5.status === "ok")
    chips.push({ k: "rng", lab: "Next 5 min (80 %)", val: `±${fmt((x5.q90 - x5.q10) / 2, 0)} pts · ${fmt(x5.q10, 0)} to ${fmt(x5.q90, 0)}`, tip: `held the price ${labPct(r5.cov)} of the time on ${fmt(r5.checks, 0)} independent checks today` });
  else chips.push({ k: "rng", lab: "Next 5 min", val: !live || !x5 ? "no range" : `±${fmt((x5.q90 - x5.q10) / 2, 0)} pts · ${!r5 || r5.status === "unchecked" ? "not checked yet today" : r5.status === "narrow" ? "moves bigger today" : "moves smaller today"}`,
    tip: "how far Nifty usually moves in 5 minutes; marked (80 %) once today's checks show it holds the price 72 to 88 % of the time" });
  const rent = p.rent || {};
  if (live && !nil(rent.be)) {
    const pay = !nil(rent.d10) && rent.d10 >= rent.be;
    chips.push({ k: "rent", lab: "Decay", val: nil(rent.d10) ? "—" : pay ? `being paid · ${fmt(rent.ratio, 1)}× the cost` : `not paid · ${fmt(rent.ratio, 1)}× the cost`, cls: nil(rent.d10) ? "" : pay ? "up" : "down",
      tip: "the futures movement that pays for time decay (a calendar day's decay over the 375 trading minutes) against the last 10 minutes, one clock" });
  } else chips.push({ k: "rent", lab: "Decay", val: "—", tip: live ? "no option chain right now" : "not shown: the forecaster is not live" });
  const way = live ? ((p.plain || {}).rows || []).find((r) => r.k === "way") : null;
  if (way) { const m = /(no lean|(?:slight|clear) lean (?:up|down))/i.exec(way.text); chips.push({ k: "dir", lab: way && /1 minute/.test(way.text) ? "Which way, 1 min" : "Which way, 2 min", val: m ? m[1].toLowerCase() : "—", cls: way.tone === "good" ? "up" : way.tone === "bad" ? "down" : "", tip: way.note || "" }); }
  else chips.push({ k: "dir", lab: way && /1 minute/.test(way.text) ? "Which way, 1 min" : "Which way, 2 min", val: "—", tip: live ? "no lean is stated yet" : "not shown: the forecaster is not live" });
  const rd = live ? (p.plain || {}).verdict : null;     // 12 Nov late: the forecaster's read replaces the buy-case chip
  chips.push({ k: "read", lab: "Forecaster's read", val: rd ? labWord(rd) || labFirst(rd) || "—" : "—", cls: !rd ? "" : rd.tone === "good" ? "up" : rd.tone === "bad" ? "down" : "",
    tip: rd ? `${rd.why} (confidence: ${rd.conf}; display only)` : "not shown: the forecaster is not live" });
  const cur = LAB.cur;
  if (LAB.stale) {
    const t = cur && !nil(cur.t) ? cur.t : p.t;
    chips.push({ k: "age", lab: "Forecaster", val: LAB.staleKind === "gone" ? "NOT REACHABLE" : LAB.staleKind === "fault" ? "NO FORECAST" : `STOPPED ${labWhen(t)}`, cls: "stop", tip: LAB.stale });
  } else chips.push({ k: "age", lab: "Forecaster", val: cur && !nil(cur.t) ? `live · ${fmt(Math.max(0, labNow() - cur.t), 0)} s old` : "live", tip: "the age of the forecaster's last write" });
  labChips(el, chips);
}
// docs/194 panel 175: the row "if Nifty moves" for the held option was a box nobody filled. One row: what the held option gains or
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
  labAttr(el, "title", `The forecaster's estimate, not a promise: what ${fmt(o.strike, 0)} ${o.side === "CE" ? "CALL" : o.side === "PE" ? "PUT" : "—"} (${q} units) would gain or lose against its bid now (${labRs(o.bid, 2)}) if sold at the bid five minutes on, for each move of the Nifty future. Decay and the usual volatility response are in it; charges are not.`);
}
function labStrip(p) {
  const el = $("labstrip"); if (!el) return;
  const chips = [], live = !!(p && p.ok && !p.stale && !LAB.stale), br = (p && p.brain) || {}, run = (p && p.runner) || {};
  if (p && !live) chips.push({ k: "none", lab: "Forecast", val: "none", cls: "down", tip: LAB.stale || p.stale || p.why || "" });
  if (live) {
    const r = p.regime, v = p.volx, b = p.breadth, impl = labImplied(p.chain);
    if (r) chips.push({ k: "mkt", lab: "Market", val: r.name + (r.jump ? " · jump" : ""), cls: r.name === "trending" ? "hot" : "", tip: `variance ratio ${r.vr} (above 1 trends, below 1 reverses), straightness ${r.er}` });
    if (v) {
      chips.push({ k: "impl", lab: "Options price", val: nil(impl) ? "—" : `${fmt(impl, 1)} pts/min`, tip: "the movement the at-the-money implied volatility stands for, on the same clock as the decay break-even" });
      const cmp = (x) => nil(x) || nil(impl) ? "" : x >= impl ? "up" : "down", word = (x) => nil(x) || nil(impl) ? "" : x >= impl ? ", above" : ", below";
      chips.push({ k: "real", lab: "Delivered, 10 min", val: `${fmt(v.realised10, 1)} pts/min${word(v.realised10)}`, cls: cmp(v.realised10), tip: "what the future actually moved, against what options price" });
      chips.push({ k: "fc5", lab: "My forecast, next 5", val: `${fmt(v.forecast5, 1)} pts/min${word(v.forecast5)}`, cls: cmp(v.forecast5), tip: br.ok ? "the trained volatility model" : "the online volatility model (no trained models loaded)" });
    }
    if (b) chips.push({ k: "hw", lab: "Heavyweights rising", val: labPct(b.up), cls: b.up > 0.6 ? "up" : b.up < 0.4 ? "down" : "", tip: "share of the index heavyweights higher than a minute ago" });
  }
  const L = run.learning;
  if (L && typeof L === "object")
    chips.push({ k: "learn", lab: "Learning state", val: L.ok ? `${L.source==="state.json"?"":"Fallback · "}${L.source || "?"}${L.restarts ? ` · ${L.restarts} restarts` : ""}` : "cold start", cls: L.ok && L.source==="state.json" ? "" : "down",
      tip: `${L.why || ""}${nil(L.updates) ? "" : ` · ${L.updates} learning steps`}` });
  const bOn = br.ok === true || run.brain === "on", bWhy = typeof run.brain === "string" && run.brain !== "on" ? run.brain.replace(/^off: /, "") : "";
  if (br.ok !== undefined || run.brain)
    chips.push({ k: "brain", lab: "Trained models", val: bOn ? (br.trained_through ? `to ${br.trained_through}` : "on") : "off", cls: bOn ? "" : "down",
      tip: bOn ? `${br.sessions ?? "?"} sessions, built ${br.built || "?"}${br.hash ? ", " + br.hash : ""}` : `running on the online models only${bWhy ? ": " + bWhy : ""}` });
  const n = run.nightly;
  if (n && typeof n === "object") {
    const steps = Object.entries(n.steps || {}), bad = steps.filter(([, s]) => s && s.status === "fail"), ok = steps.filter(([, s]) => s && s.status === "ok").length;
    const notes = [(n.missed_days || []).length ? `missed days: ${n.missed_days.join(", ")}` : ""]
      .concat(steps.filter(([, s]) => s && s.status !== "ok").map(([k, s]) => `${k}: ${s.status}${s.why ? " (" + s.why + ")" : ""}`)).filter(Boolean);
    chips.push({ k: "night", lab: "Nightly", val: `${dmy(n.day)} · ${ok} ok${bad.length ? ` · ${bad.length} failed` : ""}`, cls: bad.length ? "down" : "", tip: notes.join("; ") || "every step ran" });
  } else if (p && p.runner) chips.push({ k: "night", lab: "Nightly", val: "no record", tip: "data/nightly_status.json was not read" });
  if (run.engine_read_err) chips.push({ k: "eng", lab: "Engine read", val: "failing", cls: "down", tip: String(run.engine_read_err) });
  labChips(el, chips);
}

function labScale(lo, hi, a, b) { const d = hi - lo || 1; return (v) => a + (v - lo) / d * (b - a); }
function labPath(pts) { return pts.map((q, i) => `${i ? "L" : "M"}${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(""); }
function labFan(svg, hist, now, fan, extra, stale) {
  // hist: [[sec_rel, value]], fan: [{h, q10, q25, q50, q75, q90, med}], extra: lines ({pts, cls}) or levels ({y, cls, label}).
  // The median is drawn only through horizons whose direction is earned (med); an old forecast draws no future.
  const W = 640, Hh = 220, R = 12, T = 10, B = 26;
  const cw = svg.clientWidth || 0, sc = cw > 0 ? cw / W : 1;
  const fs = sc < 0.95 ? Math.round(Math.min(24, 11 / Math.max(sc, 0.45)) * 10) / 10 : 11;   // about 11 px on screen
  if (svg._fs !== fs) { svg._fs = fs; svg.style.setProperty("--lab-axfs", `${fs}px`); }
  const L = Math.max(52, Math.round(fs * 4.6));
  if (stale) { fan = []; extra = (extra || []).filter((e) => e.y !== undefined); }
  const vals = hist.map((x) => x[1]).concat(fan.flatMap((x) => [x.q10, x.q90]), [now],
    (extra || []).flatMap((e) => (e.pts ? e.pts.map((x) => x[1]) : [])), (extra || []).flatMap((e) => (e.y !== undefined ? [e.y] : [])))
    .filter((v) => !nil(v));
  if (!vals.length) { labPut(svg, ""); return; }
  let lo = Math.min(...vals), hi = Math.max(...vals); const pad = (hi - lo) * 0.08 || 1; lo -= pad; hi += pad;
  const x = labScale(-1800, 1800, L, W - R), y = labScale(lo, hi, Hh - B, T);
  let s = "";
  for (let k = 0; k <= 4; k++) { const v = lo + (hi - lo) * k / 4; s += `<line class="lab-grid" x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}"/><text class="lab-ax" x="${L - 6}" y="${y(v) + fs * 0.36}" text-anchor="end">${fmt(v, hi - lo > 50 ? 0 : 1)}</text>`; }
  const ticks = [[-1800, "−30m"], [-900, "−15m"], [0, "now"], [300, "+5m"], [900, "+15m"], [1800, "+30m"]].filter((q) => fs <= 15 || q[0] !== 300);
  for (const [sec, lab] of ticks) s += `<text class="lab-ax" x="${x(sec)}" y="${Hh - 8}" text-anchor="${sec === -1800 ? "start" : sec === 1800 ? "end" : "middle"}">${lab}</text>`;
  s += `<line class="lab-now" x1="${x(0)}" x2="${x(0)}" y1="${T}" y2="${Hh - B}"/>`;
  if (fan.length && !nil(now)) {
    const band = (a, b, cls) => { const up = [[x(0), y(now)]].concat(fan.map((f) => [x(f.h), y(f[b])])), dn = fan.map((f) => [x(f.h), y(f[a])]).reverse().concat([[x(0), y(now)]]); return `<path class="${cls}" d="${labPath(up.concat(dn))}Z"/>`; };
    s += band("q10", "q90", "lab-f80") + band("q25", "q75", "lab-f50");
    const med = [];
    for (const f of fan) { if (!f.med || nil(f.q50)) break; med.push([x(f.h), y(f.q50)]); }
    if (med.length) s += `<path class="lab-med" d="${labPath([[x(0), y(now)]].concat(med))}"/>`;
  }
  for (const e of (extra || [])) {
    if (e.y !== undefined && !nil(e.y)) s += `<line class="${e.cls}" x1="${L}" x2="${W - R}" y1="${y(e.y)}" y2="${y(e.y)}"/><text class="lab-ax ${e.cls}-t" x="${W - R - 4}" y="${y(e.y) - 4}" text-anchor="end">${labE(e.label || "")}</text>`;
    else if (e.pts && e.pts.length) s += `<path class="${e.cls}" d="${labPath(e.pts.filter((q) => !nil(q[1])).map((q) => [x(q[0]), y(q[1])]))}"/>`;
  }
  if (hist.length) s += `<path class="lab-past" d="${labPath(hist.map((q) => [x(q[0]), y(q[1])]))}"/>`;
  if (!nil(now)) s += `<circle class="lab-dot" cx="${x(0)}" cy="${y(now)}" r="3.5"/>`;
  labPut(svg, s);
}
const labMed = (p, h) => { const f = (p.path || []).find((x) => x.h === h); return f && f.draw_median !== undefined ? !!f.draw_median : !!((((p.earned || {}).dir_h || {})[String(h)]) || {}).earned; };
function labFutChart(p) {
  const svg = $("labfut"); if (!svg) return;
  const fan = (p.path || []).map((f) => ({ h: f.h, q10: f.q10, q25: f.q25, q50: f.mean, q75: f.q75, q90: f.q90, med: labMed(p, f.h) }));
  const ex = []; if (!nil(p.vwap)) ex.push({ y: p.vwap, cls: "lab-ref", label: `VWAP ${fmt(p.vwap, 1)}` });
  labFan(svg, p.hist || [], p.F, fan, ex, !!LAB.stale);
}
function labOptTabs(p) {
  const el = $("labopttabs"); if (!el) return;
  const opts = p.options || [];
  if (!opts.length) { labPut(el, ""); return; }
  const key = (o) => `${o.strike}${o.side}`;
  const hk = opts.find((o) => o.tag === "held"), hkey = hk ? key(hk) : null;
  if (hkey && hkey !== LAB.heldSeen) LAB.sel = hkey;          // a newly held contract is shown once; the viewer may move on
  LAB.heldSeen = hkey;
  if (!LAB.sel || !opts.some((o) => key(o) === LAB.sel)) LAB.sel = key(opts[0]);
  const tag = { buy: "candidate", atm: "at the money", held: "held position" };
  labPut(el, opts.map((o) => `<button type="button" class="lab-tab ${o.side}${key(o) === LAB.sel ? " on" : ""}" data-k="${key(o)}">${fmt(o.strike, 0)} ${labSide(o.side)} · ${tag[o.tag] || labE(o.tag)}</button>`).join(""));
  el.onclick = (ev) => { const b = ev.target.closest("button[data-k]"); if (!b) return; LAB.sel = b.dataset.k; labTry("labopttabs", labOptTabs, p); labTry("labopt", labOptChart, p); };
}
function labOptChart(p) {
  const svg = $("labopt"); if (!svg) return;
  const o = (p.options || []).find((x) => `${x.strike}${x.side}` === LAB.sel);
  if (!o) { labPut(svg, ""); put($("labopttitle"), "Option premium"); return; }
  const path = o.path || [], ivTrend = path.some((f) => !nil(f.decay_iv)), held = o.tag === "held", hd = held ? labHeld(p) : null;
  put($("labopttitle"), `${fmt(o.strike, 0)} ${labSide(o.side)} premium${held ? " (held)" : ""}: last 30 minutes and the next 30 (dotted: time decay alone, ${ivTrend ? "calendar clock with the IV trend" : "calendar clock"})`);
  const fan = path.map((f) => ({ h: f.h, q10: f.q10, q25: f.q25, q50: f.q50, q75: f.q75, q90: f.q90, med: labMed(p, f.h) }));
  const decay = [[0, o.mid]].concat(path.map((f) => [f.h, ivTrend && !nil(f.decay_iv) ? f.decay_iv : f.decay]));
  const ex = [{ pts: decay, cls: "lab-decay" }];
  if (held) { if (hd && hd.entry) ex.push({ y: hd.entry, cls: "lab-entry", label: `entry ${labRs(hd.entry)}` }); }
  else ex.push({ y: o.ask, cls: "lab-ask", label: `buy price now ${labRs(o.ask)}` });
  labFan(svg, o.hist || [], o.mid, fan, ex, !!LAB.stale);
}
function labNext(p) {
  const el = $("labnext"); if (!el) return;
  const path = p.path || [], hs = path.map((f) => f.h);
  if (!hs.length) { labBlocks(el, [{ html: `<p class="lab-none">No futures forecast right now${p.stale ? ": " + labE(p.stale) : ""}.</p>` }]); return; }
  const en = p.earned || {}, dh = en.dir_h || {}, holding = labHolding(p), hd = labHeld(p);
  const nd = hs.filter((h) => (dh[String(h)] || {}).earned).length;
  const rows = [{ cells: [labTh("")].concat(hs.map((h) => labTh(`in ${labMin(h)}`))) }];
  rows.push({ cls: "lab-futrow", cells: [labTh(`Nifty futures<br><small>now ${fmt(p.F, 1)} · ${nd ? `direction earned at ${nd} of ${hs.length}` : "direction: no call"}</small>`)].concat(path.map((f) => {
    const rg = labRangeTxt(en, "fut", f.h), d = dh[String(f.h)];
    if (d && d.earned) return labTd(`<b>${fmt(f.mean, 1)}</b><small>${fmt(f.q10, 0)} to ${fmt(f.q90, 0)}</small><small>${labE(rg.txt)}</small><small>higher than now: ${labE(f.up_txt || labPct(f.up))}</small>${f.h <= 180 ? "<small>feed lead-lag, not tradable (docs/48)</small>" : ""}`, d.lean === "up" ? "up" : d.lean === "down" ? "down" : "");
    return labTd(`<b>${fmt(f.q10, 0)} to ${fmt(f.q90, 0)}</b><small>${labE(rg.txt)}</small>`);
  })) });
  const okH = new Set((en.buy_h || []).map(Number));
  const opts = (p.options || []).filter((o) => o.tag !== "atm").sort((a, b) => (b.tag === "held") - (a.tag === "held"));
  for (const o of opts) {
    const held = o.tag === "held", e = held && hd ? hd.entry : null, q = held && hd ? hd.qty : null, sp = labSpreadPts(o);
    const by = Object.fromEntries((o.path || []).map((f) => [f.h, f]));
    const head = held ? `${fmt(o.strike, 0)} ${labSide(o.side)} · held<br><small>${e ? `entry ${labRs(e)}` : "entry not reported"} · bid ${labRs(o.bid)} · ask ${labRs(o.ask)}</small>`
      : `${fmt(o.strike, 0)} ${labSide(o.side)}<br><small>bid ${labRs(o.bid)} · ask ${labRs(o.ask)} · ${o.side === "CE" ? "call" : "put"} candidate</small>`;
    rows.push({ cls: `lab-orow ${o.side}`, cells: [labTh(head)].concat(hs.map((h) => {
      const f = by[h]; if (!f) return labTd("—");
      const rg = labRangeTxt(en, "opt", h), dec = nil(f.decay_iv) ? f.decay : f.decay_iv;
      if (held) {
        const pl = e ? `<small>from your entry: ${labSRs(f.q10 - e)} to ${labSRs(f.q90 - e)} a unit${q ? ` (${sinr((f.q10 - e) * q)} to ${sinr((f.q90 - e) * q)})` : ""}</small>` : "";
        return labTd(`<b>${labRs(f.q10, 0)} to ${labRs(f.q90, 0)}</b><small>${labE(rg.txt)}</small>${pl}<small>decay alone ${labRs(dec)}</small>`);
      }
      const won = okH.has(h) && !holding;
      const acct = !nil(f.be) && sp !== null && labTrueFill() !== true ? ` · at the last price about ${labSgn(f.be - Math.sign(f.be) * sp, 1)} pts` : "";
      return labTd(`<b>${labRs(f.q10, 0)} to ${labRs(f.q90, 0)}</b><small>${labE(rg.txt)}</small>${won ? `<small>if bought now (ask in, bid out): ${labSgn(f.ev)}% · win ${labPct(f.pp)}</small>` : ""}<small>decay alone ${labRs(dec)}</small><small>needs ${nil(f.be) ? "—" : labSgn(f.be, 0) + " pts"} (ask in, bid out)${acct}</small>`,
        won ? (f.ev > 0 ? "up" : "down") : "");
    })) });
  }
  labBlocks(el, [{ table: { cls: "", rows } }, { html: `<p class="lab-none">Premium ranges are for the middle price. "Needs" is the futures move that pays after decay, buying at the ask and selling at the bid. ${labFillNote()}</p>` }]);
}
function labDecay(p) {
  const el = $("labdecay"); if (!el) return;
  const rows = p.decay || [], r = p.rent || {}, c = p.chain || {};
  if (!rows.length) { labBlocks(el, [{ html: `<h3 class="lab-h">Time decay across strikes</h3><p class="lab-none">No option chain right now.</p>` }]); return; }
  const ratio = r.ratio, w = nil(ratio) ? 0 : Math.min(ratio / 2, 1) * 100;
  const gauge = nil(ratio) ? "" : `<div class="lab-gauge" title="movement delivered against the movement that pays for decay (1.00 = break-even)"><i style="width:${w.toFixed(0)}%" class="${ratio >= 1 ? "up" : "down"}"></i><span class="mark"></span></div>
    <p class="small">Movement needed to pay for decay: <b>${fmt(r.be, 1)} pts a minute</b> (a calendar day's decay over the 375 trading minutes, the same clock as "Options price"). Delivered: ${fmt(r.d10, 1)} (last 10 min), ${fmt(r.d30, 1)} (last 30 min). Ratio ${fmt(ratio, 2)}: ${ratio >= 1 ? "buyers are being paid for decay" : "buyers are losing to decay"}.</p>`;
  const head = { cells: ["Option", "Premium", "IV", "Decay a min<br><small>trading clock</small>", "Decay a min<br><small>calendar clock</small>", "Calendar +<br><small>IV trend</small>",
    "Not explained by futures<br><small>decay + gamma + IV, a min, last 30 min</small>", "Per lot an hour<br><small>trading clock</small>"].map(labTh) };
  const body = rows.map((x) => ({ cls: `${x.atm ? "atm" : ""} ${x.side}`, cells: [labTd(`${fmt(x.strike, 0)} ${labSide(x.side)}`), labTd(labRs(x.mid)), labTd(fmt(x.iv, 1)), labTd(fmt(x.trade, 3)), labTd(fmt(x.theta, 3)), labTd(fmt(x.eff, 3)),
    labTd(nil(x.measured) ? "—" : fmt(x.measured, 2)), labTd(nil(x.lot_hour) ? "—" : inr(x.lot_hour))] }));
  labBlocks(el, [{ html: `<h3 class="lab-h">Time decay across strikes <small>expiry ${labE(c.exp || "—")}, ${fmt(c.dte_days, 2)} days · ATM IV ${fmt(c.atm_iv, 1)} · IV trend ${nil(c.iv_drift_min) ? "—" : labSgn(c.iv_drift_min * 60, 2)} vol pts an hour</small></h3>${gauge}` },
    { table: { cls: "lab-dt", rows: [head].concat(body) } }]);
}
function labScore(p) {
  const el = $("labscore"); if (!el) return;
  const sc = p.score || {}, L = p.learn || {}, en = p.earned || {};
  const tone = (x) => x > 0 ? "up" : x < 0 ? "down" : "";
  const pc = (x) => nil(x) ? "—" : labSgn(x * 100) + "%";
  const fh = { cells: ["Futures", "checked", "volatility<br><small>vs plain clock</small>", "caught by the<br><small>80 % range</small>", "vs \"no move\"", "vs my morning self", "direction right"].map(labTh) };
  const fut = (sc.fut || []).map((f) => ({ cells: [labTd(labMin(f.h)), labTd(String(f.n ?? "—")), labTd(pc(f.vol_skill), tone(f.vol_skill)), labTd(labPct(f.cov)), labTd(pc(f.skill), tone(f.skill)), labTd(pc(f.skill_frozen), tone(f.skill_frozen)),
    labTd(nil(f.dir_hit) ? "—" : `${labPct(f.dir_hit)} <small>of ${f.dir_n}</small>${f.lead_lag || f.h <= 180 ? "<small>feed lead-lag, not tradable (docs/48)</small>" : ""}`, f.lead_lag || f.h <= 180 ? "lab-ll" : "")] }));
  const oh = { cells: ["Premium", "checked", "my error", "\"no change\" error", "\"decay only\" error", "inside 10-90 range", "win-chance score<br><small>vs base rate, lower is better</small>"].map(labTh) };
  const opt = (sc.opt || []).filter((o) => o.n).map((o) => ({ cells: [labTd(labMin(o.h)), labTd(String(o.n)), labTd(`${fmt(o.err, 1)}%`), labTd(`${fmt(o.err_naive, 1)}%`), labTd(`${fmt(o.err_decay, 1)}%`), labTd(labPct(o.cov)),
    labTd(nil(o.brier_buy) ? "—" : `${fmt(o.brier_buy, 3)} <small>vs ${fmt(o.brier_clim, 3)}</small>`)] }));
  const W = L.weights || {}, i5 = 3;
  const wts = Object.keys(W).map((e) => `<div class="lab-w"><span>${labE(e)}</span><i style="width:${((W[e][i5] || 0) * 100).toFixed(0)}%"></i><b>${labPct(W[e][i5])}</b></div>`).join("");
  const oc = en.opt_checks || {};
  const blocks = [{ html: `<h3 class="lab-h">My record today <small>each forecast is checked when its time comes; every check adjusts the models</small></h3>` },
    { table: { cls: "", rows: [fh].concat(fut) } }];
  if (opt.length) blocks.push({ table: { cls: "", rows: [oh].concat(opt) } });
  blocks.push({ html: `<p class="small">Forecasts made seconds apart share most of their outcome. Independent checks at 5 minutes: ranges ${nil(en.range_checks) ? "—" : fmt(en.range_checks, 0)}, direction ${nil(en.dir_checks) ? "—" : fmt(en.dir_checks, 0)}, premiums ${nil(oc["300"]) ? "—" : fmt(oc["300"], 0)}. Direction is called at 60 % right on 20 with 5 earlier forward days that agree; a buy case needs premium forecasts that beat a coin and the base rate on 20 and on those days.</p>
    <div class="lab-ws"><p class="small">Weights of the direction models at 5 minutes (they shift toward whoever has been right):</p>${wts}</div>
    <p class="small">Learning steps so far: ${L.updates || 0}. Volatility scale at 5 min ${nil(L.kappa) ? "—" : fmt(L.kappa[i5], 2)}, range multiplier ${nil(L.z80) ? "—" : fmt(L.z80[i5], 2)}.</p>
    <h3 class="lab-h">Record by day <small>each day's own checked numbers; a day fitted on itself is not evidence</small></h3>` });
  const days = (p.record_days || []).slice().reverse();
  if (days.length) {
    const dhd = { cells: ["Day", "kind", "5-min range<br><small>caught</small>", "15-min range<br><small>caught</small>", "5-min direction<br><small>right</small>", "5-min win-chance score<br><small>vs base rate</small>"].map(labTh) };
    blocks.push({ table: { cls: "", rows: [dhd].concat(days.map((d) => ({ cells: [labTd(dmy(d.day)), labTd(d.forward ? "forward" : "fitted on itself"), labTd(labPct(d.cov5)), labTd(labPct(d.cov15)),
      labTd(nil(d.dir5) ? "—" : `${labPct(d.dir5)} <small>of ${fmt(d.dir5_n, 0)}</small>`), labTd(nil(d.brier5) ? "—" : `${fmt(d.brier5, 3)} <small>vs ${fmt(d.clim5, 3)}</small>`)] }))) } });
  } else blocks.push({ html: `<p class="lab-none">No earlier days on record yet.</p>` });
  labBlocks(el, blocks);
}
// docs/186 A5: how the account fills, for the Lab's notes. true on a true-fill day, false before it, null when the
// page state is not here (the Lab code also runs without a global S).
function labTrueFill() {
  const s = typeof S !== "undefined" && S ? S : null;
  return !s ? null : s.pos?.true_fill === true || !!s.book?.acct;
}
function labFillNote() {
  const tf = labTrueFill();
  return tf === true ? "The account buys through the asks, sells through the bids and pays charges."
    : tf === false ? "The account fills at the last price, which saves about one spread on the round trip."
    : "The account's own fills and charges are not in these figures.";
}
function labWhatIf(p) {
  const el = $("labwhatif"); if (!el) return;
  const hd = labHeld(p);
  const opts = (p.options || []).filter((o) => o.whatif && o.whatif.cells && o.whatif.cells.length && o.whatif.moves)
    .sort((a, b) => (b.tag === "held") - (a.tag === "held")).slice(0, 2);
  if (!opts.length) { labBlocks(el, [{ html: `<h3 class="lab-h">What if</h3><p class="lab-none">No what-if right now: it needs a fresh option forecast.</p>` }]); return; }
  // docs/184 (183 C-02): the Lab's held entry is the rule price; on a true-fill trade the account paid something else.
  const ap = typeof S !== "undefined" && S ? S.pos : null, paidN = ap && ap.true_fill === true ? Number(ap.fill_entry) : NaN;
  const paidNote = hd && hd.entry && paidN > 0 && Math.abs(paidN - hd.entry) >= 0.005
    ? `The entry used here is the signal price ${labRs(hd.entry)}; the paper purchase cost ${labRs(paidN)}, so its own result is ${labSRs(hd.entry - paidN)} a unit from these figures, before charges. ` : "";
  const blocks = [{ html: `<h3 class="lab-h">What if <small>${opts.some((o) => o.tag === "held") ? "Held contract: the result from your entry if sold then at the bid, for each move of the future. " + paidNote : ""}Candidates: bought now at the ask and sold then at the bid, for each move of the future. Decay, the spread and the usual volatility response are included. ${labFillNote()}</small></h3>` }];
  for (const o of opts) {
    const held = o.tag === "held", e = held && hd ? hd.entry : null, q = held && hd ? hd.qty : null, w = o.whatif;
    const head = { cells: [labTh(`${fmt(o.strike, 0)} ${labSide(o.side)}<br><small>${held ? (e ? `from your entry at ${labRs(e)}` : "held · entry not reported") : `bought now at ${labRs(o.ask)}`}</small>`)]
      .concat(w.moves.map((m) => labTh(`futures ${m === 0 ? "flat" : labSgn(m, 0)}`))) };
    const rows = w.cells.map((c) => ({ cells: [labTh(`after ${labMin(c.h)}`)].concat((c.row || []).map((x) => {
      if (held && e) { const d = x[0] - e; return labTd(`<b>${labSRs(d)}</b><small>${labRs(x[0])}${q ? ` · ${sinr(d * q)}` : ""}</small>`, d > 0 ? "up" : "down"); }
      if (held) return labTd(`<b>${labRs(x[0])}</b>`);
      return labTd(`<b>${labSgn(x[1])}%</b><small>${labRs(x[0])}</small>`, x[1] > 0 ? "up" : "down");
    })) }));
    blocks.push({ table: { cls: `lab-wi ${o.side}`, rows: [head].concat(rows) } });
  }
  labBlocks(el, blocks);
}
labWire();
labPoll();

// 23 Dec (docs/187 item 1): one-line labels that end in "…" show their whole text when the pointer rests on them.
// Only an element whose own text is cut, and only when it has no tooltip of its own.
function fullTextOnHover(e) {
  const el = e.target;
  if (!el || el.nodeType !== 1 || el.children.length > 2) return;
  if (el.scrollWidth <= el.clientWidth + 1) { if (el.dataset.fullText) { el.removeAttribute("title"); delete el.dataset.fullText; } return; }
  if (el.title && !el.dataset.fullText) return;
  if (getComputedStyle(el).textOverflow !== "ellipsis") return;
  const t = (el.textContent || "").trim();
  if (t && el.title !== t) { el.title = t; el.dataset.fullText = "1"; }
}
if (typeof document !== "undefined" && document.addEventListener) document.addEventListener("mouseover", fullTextOnHover, { passive: true });
