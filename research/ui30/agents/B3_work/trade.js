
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

window.ApexTrade = (() => {
  const mem = { fill: "", stop: {}, target: {}, best: null, now: null, at: 0, held: false, soldAt: 0 };
  let cur = null, sent = "";
  const SOLD_MS = 60000;
  function waits(s) {
    const rows = Array.isArray(s?.voice?.books) ? s.voice.books : [];
    if (s?.conductor?.policy !== "pair") return [];
    return PAIR_BOOKS.map((src) => {
      const b = rows.find((x) => x?.book === src) || {};
      return Object.freeze({ src, name: bookFull(src), short: bookShort(src), side: b.side || null, points: Number.isFinite(b.points) ? b.points : null, used: b.used ?? null,
        state: b.state || null, text: String(b.text || "").replace(/^(Pullback|Opening range): /, "") || null });
    });
  }
  function skipped(s) {
    return (s?.conductor?.refused || []).slice().reverse().map((r) => Object.freeze({ at: (r.time || "").slice(0, 5), src: r.book, name: bookFull(r.book), side: r.side || null, strike: r.strike ?? null, why: refWhy(r.why) }));
  }
  function compute(s, tick) {
    const nowMs = Date.now(), v = { status: "flat", src: null, name: null, strike: null, side: null, expiry: null, lots: null, units: null, paid: null, entry: null, now: null, netRs: null, netPct: null,
      bestRs: null, best: null, stop: null, stopKind: null, stopEst: false, stopNifty: null, niftyToStop: null, target: null, targetNifty: null, niftyToTarget: null, floor: null, floorArms: null, near: null,
      heldS: null, leavesInS: null, leavesAt: null, fill: null, at: null, ageMs: null, state: "WAITING", why: "", waits: [], skipped: [], skippedN: 0, buysUntil: null, buysOpen: null, receipt: null, today: { rs: null, won: null, lost: null } };
    if (!s) return v;
    const p = s.pos, frozen = isStale(), bo = s.blackout || {}, seen = Number.isFinite(live.sourceSeen) ? live.sourceSeen : live.at;
    v.waits = waits(s); v.skipped = skipped(s); v.skippedN = s.conductor?.refused_n || v.skipped.length;
    v.buysUntil = buysUntil(s);
    const clock = clockSecs(s.now), from = hms((s.entry_window || ENTRY_WINDOW).split("-")[0]);
    v.buysOpen = v.buysUntil ? clock >= from && clock < hms(v.buysUntil) && !bo.on && !frozen : null;
    const b = s.book || {}, a = b.acct;
    v.today = b.trades ? { rs: a ? a.day_rs ?? null : b.pnl_rs ?? null, won: a ? a.wins ?? null : b.wins ?? null, lost: a ? a.losses ?? null : Number.isFinite(b.wins) ? b.trades - b.wins : null } : { rs: 0, won: 0, lost: 0 };
    const closed = s.phase === "CLOSED" || clock >= hms(s.fo_close || "15:45"), pre = s.phase === "PRE";
    if (p) {
      const fill = JSON.stringify([p.key, p.t_in ?? p.time_in, p.trigger_t, p.src, p.source_instance, p.exit_plan]);
      if (mem.fill !== fill) Object.assign(mem, { fill, stop: {}, target: {}, best: null, now: null, at: 0 });
      const old = frozen || p.mark_stale || bo.on, px = old ? mem.now ?? p.last : Number.isFinite(tick) ? tick : last[p.id] ?? p.last;
      if (!old && Number.isFinite(px)) { mem.now = px; mem.at = Number.isFinite(tick) ? nowMs : seen; }
      const paid = acctOf(p, true) ? p.fill_entry : p.entry, qty = p.qty || p.lots * LOT, debit = acctOf(p, true) ? accountDebit(p, qty) : p.entry * qty;
      mem.best = Math.max(mem.best ?? -1e9, p.best_prem || 0, p.entry + (p.peak_pts || 0), Number.isFinite(px) ? px : -1e9);
      const lv = tradeLevels(p, px, spotNow(s), mem.best);
      const nearS = nearHold(mem.stop, lv.stopFrac, nowMs), nearT = nearHold(mem.target, lv.targetFrac, nowMs);
      const clockAt = p.time_exit || s.flatten_at || "15:35", cap = p.max_hold_s > 0 ? p.max_hold_s - p.hold_s : Infinity, left = Math.min(hm(clockAt) - clock, cap);
      Object.assign(v, { status: "held", src: p.src || s.conductor?.src || null, strike: p.strike, side: p.rr, expiry: p.expiry, lots: p.lots, units: Number.isFinite(qty) ? qty : null,
        paid: Number.isFinite(paid) ? paid : null, entry: p.entry, now: Number.isFinite(px) ? px : null, best: mem.best > 0 ? mem.best : null, fill,
        netRs: debit === null || !Number.isFinite(px) ? null : px * qty - debit, bestRs: debit === null || !(mem.best > 0) ? null : mem.best * qty - debit,
        stop: lv.stop, stopKind: lv.stopKind, stopEst: lv.stopEst, stopNifty: lv.stopNifty, niftyToStop: lv.niftyToStop, target: lv.target, targetNifty: lv.targetNifty, niftyToTarget: lv.niftyToTarget,
        floor: lv.floor, floorArms: lv.floorArms, near: old ? null : nearS ? "stop" : nearT ? "target" : null, heldS: p.hold_s ?? null, leavesInS: Number.isFinite(left) ? Math.max(0, left) : null, leavesAt: clockAt });
      v.netPct = v.netRs === null || !(debit > 0) ? null : 100 * v.netRs / debit;
      v.name = bookFull(v.src);
      v.at = mem.at || null; v.ageMs = mem.at ? Math.max(0, nowMs - mem.at) : null;
      v.state = !old ? "LIVE" : v.ageMs !== null && v.ageMs <= 60000 ? "PAUSED" : "OLD";
      v.why = p.pending ? "selling, waiting for a price" : bo.on ? bo.why || "data gap" : old ? "no new price" : "";
      mem.held = true; mem.soldAt = 0;
      return v;
    }
    if (mem.held) { mem.held = false; mem.soldAt = nowMs; }
    mem.fill = "";
    const t = (s.trades || [])[0];
    if (t) {
      const l = soldLine(t), ac = acctOf(t);
      v.receipt = Object.freeze({ text: l.text, src: t.src || null, name: bookFull(t.src), strike: t.strike, side: t.rr, rs: l.rs, words: l.words, at: t.time_out, in: t.time_in,
        detail: `${t.lots} lots · in ${t.time_in} at ${fmt(ac ? t.fill_entry : t.entry)} · out ${t.time_out} at ${fmt(ac ? t.fill_exit : t.exit)} · ${plainWhy(t.reason)}${ac ? ` · charges ${Number.isFinite(t.fees_rs) ? inr2(t.fees_rs) : "—"} · ${ac.legs} · rule price ${sinr(t.pnl_rs)} before charges` : ""}` });
    }
    const pe = s.pos_pending;
    if (pe) {
      const k = String(pe.key || "").split("|"), src = s.conductor?.owner || pe.book || null;
      Object.assign(v, { status: "pending", src: typeof src === "object" ? src?.book || null : src, expiry: k[2] || null, strike: +k[3] || null, side: k[4] || null });
      v.name = v.src === "conductor" ? "the account" : bookFull(v.src);
    } else if (closed) v.status = "closed";
    else if (mem.soldAt && nowMs - mem.soldAt < SOLD_MS && t) Object.assign(v, { status: "sold", src: t.src || null, name: bookFull(t.src), strike: t.strike, side: t.rr, lots: t.lots, units: t.qty ?? null, netRs: v.receipt.rs });
    v.at = seen || null; v.ageMs = seen ? Math.max(0, nowMs - seen) : null;
    v.state = closed || pre ? "NOT NOW" : frozen && v.ageMs > 60000 ? "OLD" : frozen || bo.on ? "PAUSED" : "LIVE";
    v.why = pre ? "the market is not open yet" : closed ? "the market is closed" : bo.on ? bo.why || "data gap" : frozen ? "no new data" : "";
    return v;
  }
  function refresh(tick) {
    let v;
    try { v = compute(S, tick); }
    catch (e) { console.log(e); v = { ...(cur || compute(null)), state: "FAILED", near: null, why: "the trade could not be read" }; }
    for (const k of ["waits", "skipped", "today"]) Object.freeze(v[k]);
    cur = Object.freeze(v);
    const sig = JSON.stringify({ ...v, at: 0, ageMs: v.state === "LIVE" ? 0 : Math.round((v.ageMs || 0) / 1000) });
    if (sig !== sent) { sent = sig; try { document.dispatchEvent(new CustomEvent("apex:trade", { detail: cur })); } catch (e) { console.log(e); } }
    return cur;
  }
  return Object.freeze({ view: () => cur || refresh(), refresh });
})();
