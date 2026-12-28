// ApexOptions: "What I would do now", the Conductor's own first-person voice (13 Nov, owner point 4).
// Loaded after app.js and commentary.js; render() calls renderVoice(s). Display only: nothing here trades.
// Contract: s.voice from apex/engine/voice.py (mode, headline, lines, trigger, books, would_buy, hold, day, recent).
"use strict";

const VOICE_PILL = {
  WAITING: ["WAIT", "v-wait"], IMPULSE: ["WATCHING THE IMPULSE", "v-near"], ARMED: ["GET READY", "v-near"],
  ZONE: ["READY TO BUY", "v-fire"], PENDING: ["BUYING", "v-fire"], HOLDING: ["IN A TRADE", "v-hold"],
  EXITING: ["SELLING", "v-exit"], STOOD_DOWN: ["DONE FOR NOW", "v-wait"], PAUSED: ["PAUSED", "v-wait"], OFF: ["OFF", "v-wait"],
};
// 25 Dec: this card gives no verdict on the held trade. The live card at the top is the one place that says HOLD or not; here
// the pill is a plain state, and "near" comes from the same reading as the live card's warning (ApexTrade.view().near).
const NEAR_PILL = { stop: ["NEAR STOP", "v-near"], target: ["NEAR TARGET", "v-near"] };
function heldPill(h) {
  if (h.level === "EXITING") return ["SELLING", "v-exit"];
  let near = null;
  try { near = typeof window !== "undefined" && window.ApexTrade ? window.ApexTrade.view()?.near : null; } catch (e) { near = null; }
  return NEAR_PILL[near] || ["IN A TRADE", "v-hold"];
}
const vesc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const vnum = (x, d = 0) => (x === null || x === undefined || Number.isNaN(+x)) ? "—" : (+x).toFixed(d);

function voiceGauge(label, now, need, max, note) {
  // one bar: filled to now/need; past need it glows; max (when given) marks where the idea is dropped
  if (now === null || now === undefined || !need) return "";
  const top = Math.max(need, max || 0) * 1.1;
  const w = Math.max(0, Math.min(100, 100 * Math.abs(now) / top)), nd = 100 * need / top;
  const mk = max ? `<i class="vg-max" style="left:${(100 * max / top).toFixed(1)}%" title="drop the idea past here"></i>` : "";
  return `<div class="vg${Math.abs(now) >= need ? " met" : ""}"><span class="vg-l">${vesc(label)}</span>` +
    `<span class="vg-bar"><b style="width:${w.toFixed(1)}%"></b><i class="vg-need" style="left:${nd.toFixed(1)}%"></i>${mk}</span>` +
    `<span class="vg-n">${vnum(Math.abs(now))} / ${vnum(need)}${note ? " " + vesc(note) : ""}</span></div>`;
}

function voiceTrigger(v) {
  const t = v.trigger || {}, a = t.arm;
  if (v.hold || !t || t.no_forward || t.warm) return "";
  if (a) {
    return voiceGauge("impulse", a.impulse_pts, t.need_pts, null, "pts") +
      voiceGauge("pullback", a.pullback_pts, a.need_pts, a.max_pts, `pts (${vnum(a.pullback_pct)} %)`) +
      (a.in_zone ? voiceGauge("turn back", Math.max(0, a.resume_pts || 0), a.resume_need, null, `pts · fires at ${vnum(a.fire_level, 1)}`) : "");
  }
  return voiceGauge(`move in ${t.vel_min} min`, t.move_pts, t.need_pts, null, "pts") +
    (t.range_pts !== null && t.range_pts !== undefined ? `<p class="vt-note">${vesc(t.window_min ?? 20)}-min range ${vnum(t.range_pts)} pts · ${vnum(t.gap_hi)} under the high · ${vnum(t.gap_lo)} over the low</p>` : "");
}

function voiceLadder(h) {
  const rows = (h.exits || []).map(x => {
    const away = x.away_px !== null && x.away_px !== undefined ? `${vnum(x.away_px, 2)} away` :
      x.away_spot !== null && x.away_spot !== undefined ? `${vnum(x.away_spot, 0)} points away` :
      x.left_s !== undefined ? `${Math.floor(x.left_s / 60)} min left` : x.at ? `at ${vesc(x.at)}` : "";
    const lvl = x.kind === "FWD_TRAIL" ? `forward ${vnum(x.fwd_level, 1)} (now ${vnum(x.fwd_now, 1)}, ${vnum(x.away_fwd)} pts)` :
      x.px !== undefined ? `${vesc(({print:"option", spot:"Nifty", bid:"bid"})[x.price_basis] || "bid")} ${vnum(x.px, 2)}` : "";
    return `<li class="${x.kind === h.nearest ? "nearest" : ""}"><span>${vesc(x.label)}</span><span>${lvl}</span><b>${away}</b></li>`;
  }).join("");
  // 15 Nov (review): distances worked from an old price are dimmed and say so (h.stale: gap | old | no_bid)
  const old = h.stale ? `<p class="vt-note v-stale">These distances use ${h.stale === "no_bid" ? "no live bid" : "an old price" +
    (h.quote_age_s !== null && h.quote_age_s !== undefined && h.stale === "old" ? ` (${vnum(h.quote_age_s)} s)` : "")}.</p>` : "";
  const basis = h.exit_plan ? `<p class="vt-note">Exit rules · ${vesc(bookName(h.manager) || h.exit_plan)} · levels are triggers, not guaranteed fills</p>` : "";
  return basis + `<ul class="v-ladder${h.stale ? " stale" : ""}">${rows}</ul>${old}`;
}

function voiceBooks(bs) {
  if (!bs || !bs.length) return "";
  return `<div class="v-books">` + bs.map(b =>
    `<span class="v-book ${b.veto ? "veto" : b.ready ? "ready" : "busy"}" title="${vesc(bookName(b.book))} · ${vesc(b.text)}">${vesc(bookName(b.book))}${b.state ? " · " + vesc(b.state) : b.veto ? " · no" : ""}</span>`).join("") + `</div>`;
}

// 2 Dec (owner: "let me know which side to enter", "which book gave that trade", "the time the trade was held"):
// the side the four readings give now (apex/engine/sidenow.py), the contract on that side and its counted record.
const BOOK_NAME = { ts_c20_9y: "Leader", c20_9y: "Leader (plain exits)", spot_orb45: "Opening-range book",
                    apex_edge: "Pullback book", noise_brk: "Breakout book", spot_pb45: "Filler book" };
// 25 Dec: the names come from book-names.js; the short list above is only for a page where that file did not load
const bookNames = () => (typeof window !== "undefined" && window.ApexBooks) || null;
const bookName = (b) => !b ? "" : bookNames() ? bookNames().name(b) : BOOK_NAME[b] || b;
// 23 Dec: the engine's own sentences name books by code; the card shows the same names as everywhere else on the page
const plainVoice = (t) => (bookNames() ? bookNames().text(String(t ?? "")) : String(t ?? "")).replace(/\b(ts_c20_9y|c20_9y|spot_orb45|apex_edge|noise_brk|spot_pb45)\b/g, (b) => BOOK_NAME[b])
  .replace(/^flat: no eligible trigger\.?$/, "No trade open. No signal qualifies yet.").replace(/ ?flat: no eligible trigger\.?/g, " No signal qualifies yet.");
const vheld = (s) => (s === null || s === undefined) ? "" : `${Math.floor(s / 60)} min ${String(Math.floor(s % 60)).padStart(2, "0")} s`;

// 23 Dec (owner: "dials and badges, not paragraphs"): voiceNow and voiceCond give { glance, more }. The glance is the
// word, one counted figure and the readings; the sentences go behind the card's one "More" line.
const NO_PART = { glance: "", more: "" };
function voiceNow(v, held) {
  const n = v.now;
  if (!n) return NO_PART;
  const word = n.side === "CE" ? "CALL" : n.side === "PE" ? "PUT" : "NO CLEAR SIDE";
  const cls = n.side === "CE" ? "sn-ce" : n.side === "PE" ? "sn-pe" : "sn-none";
  const k = Math.abs(n.score), b = n.buy, r = n.record;
  const chips = (n.readings || []).map(x =>
    `<span class="sn-r ${x.dir > 0 ? "ce" : x.dir < 0 ? "pe" : "flat"}"><b>${x.dir > 0 ? "▲ CALL" : x.dir < 0 ? "▼ PUT" : "– neither"}</b>` +
    `<small>${vesc(x.name)}</small></span>`).join("");
  const facts = (n.readings || []).map(x => `<li><b>${vesc(x.name)}</b> ${vesc(x.text)}</li>`).join("");
  const buy = !n.side ? `<p class="sn-buy">The readings are flat or disagree. No side has the lean right now.</p>` :
    b ? `<p class="sn-buy">Indicative quote · <b>${b.strike} ${b.rr}</b> at ${vnum(b.ask, 2)} · ${b.lots} lots · ${inr(b.cost_rs)}</p>` :
      `<p class="sn-buy">No fresh quote for a ${word.toLowerCase()} near the money.</p>`;
  const odds = !n.side ? "" : r ? `<p class="v-odds"><b>won ${r.won_pct} %</b> of ${r.n} such buys${r.base_won_pct !== null && r.base_won_pct !== undefined ? ` · any buy: ${r.base_won_pct} %` : ""}</p>` :
    `<p class="v-odds">not counted yet</p>`;
  const rec = !n.side ? "" : r ?
    `<p class="sn-rec">Counted on ${r.days} recorded days (${n.expiry ? "expiry" : "normal"} days): buying this side with ${k === 4 ? "all 4 readings" : k + " more readings"} its way ` +
    `<b>won ${r.won_pct} % of ${r.n} buys</b>, average ${r.mean > 0 ? "+" : ""}${vnum(r.mean, 1)} % a buy. ` +
    (r.base_won_pct !== null && r.base_won_pct !== undefined ? `Any buy at any time: ${r.base_won_pct} %, ${r.base_mean > 0 ? "+" : ""}${vnum(r.base_mean, 1)} %. ` : "") +
    (r.won_pct < 50 ? "More of these buys lost than won: it is a lean, not a promise." : "It is a lean, not a promise.") + `</p>` :
    `<p class="sn-rec">No counted record for this reading yet.</p>`;
  return { more: (facts ? `<ul class="v-facts">${facts}</ul>` : "") + buy + odds + rec, glance: `<div class="sidenow ${cls}"><div class="sn-main"><small>DAY DIRECTION${held ? " · FOR A NEW TRADE, NOT THIS ONE" : ""}</small><b class="sn-word">${word}</b>` +
    `<span class="sn-k">${n.side ? `${k === 4 ? "all 4" : k + " more"} of 4 readings this way` : "the readings disagree"}</span></div>` +
    `<div class="sn-rs">${chips}</div></div>` };
}

// market conditions for the held trade (apex/engine/conditions.py): the word, the five readings and the counted
// record. Display only. The record is printed beside the word because the word is not a forecast.
// 24 Dec: the pair account (Pullback first, Opening range second) does not follow the Leader, whose trades these counts are
const PAIR_SRC = "Counted on the Leader book, which this account does not follow";
function voiceCond(h, pair) {
  const c = h && h.cond;
  if (!c) return NO_PART;
  const word = c.state === "AGAINST" ? "AGAINST" : c.state === "FAVOUR" ? "WITH" : "MIXED";
  const cls = c.state === "AGAINST" ? "cn-bad" : c.state === "FAVOUR" ? "cn-good" : "cn-mixed";
  const w = (c.readings || []).filter(x => x.dir > 0).length, a = (c.readings || []).filter(x => x.dir < 0).length;
  const chips = (c.readings || []).map(x =>
    `<span class="sn-r ${x.dir > 0 ? "ce" : x.dir < 0 ? "pe" : "flat"}"><b>${x.dir > 0 ? "✓ with" : x.dir < 0 ? "✗ against" : "– neither"}</b>` +
    `<small>${vesc(x.name)}</small></span>`).join("");
  const facts = (c.readings || []).map(x => `<li><b>${vesc(x.name)}</b> ${vesc(x.text)}</li>`).join("");
  const r = c.record, f = c.first || {};
  const seen = [f.AGAINST ? `first read against at ${vesc(f.AGAINST)}` : "", f.FAVOUR ? `first read in favour at ${vesc(f.FAVOUR)}` : ""].filter(Boolean).join(" · ");
  const rec = c.state === "MIXED" ? `<p class="sn-rec">Neither side of the market has three readings more than the other.</p>` : r ?
    `<p class="sn-rec">${pair ? `${PAIR_SRC}, over` : "Counted on the leader's trades over"} ${r.days} recorded days: of ${r.n} trades that read this way, <b>${r.lost_pct} % ended as losers</b> ` +
    `(all trades: ${r.all_lost_pct} %). From the first such second the option still changed by <b>${r.after > 0 ? "+" : ""}${vnum(r.after, 1)} %</b> of the entry price on average, ` +
    `and fell further in ${r.fell_pct} % of them. It describes the market now; it has not told what comes next.</p>` :
    `<p class="sn-rec">No counted record for this reading yet.</p>`;
  // the counted share is another book's (the Leader) on the pair account, so it is in the fold with its source, not here
  return { more: (facts ? `<ul class="v-facts">${facts}</ul>` : "") + (seen ? `<p class="sn-rec">Market: ${seen}.</p>` : "") + rec,
    glance: `<div class="cond ${cls}"><div class="sn-main"><small>MARKET, FOR THIS TRADE</small><b class="cn-word">${word}</b>` +
    `<span class="sn-k">${w} with, ${a} against, of 5</span></div><div class="sn-rs">${chips}</div></div>` };
}

function voiceAvwap(v, pair) {
  const a = v && v.avwap;
  if (!a || (a.hi === null && a.lo === null)) return NO_PART;
  const n1 = x => x === null || x === undefined ? "—" : (+x).toLocaleString("en-IN", {minimumFractionDigits: 1, maximumFractionDigits: 1});
  const cap = t => t ? t.charAt(0).toUpperCase() + t.slice(1) : "";
  const chip = (cls, head, name, text) => `<span class="sn-r ${cls}"><b>${head}</b><small>${name}</small><em>${text}</em></span>`;
  const chips = chip("pe", `AVERAGE ${n1(a.hi)}`, "since the five-day HIGH", `high ${n1(a.hi_px)} on ${vesc(a.hi_at)}`) +
    chip("ce", `AVERAGE ${n1(a.lo)}`, "since the five-day LOW", `low ${n1(a.lo_px)} on ${vesc(a.lo_at)}`) +
    chip("flat", `FUTURE ${n1(a.px)}`, "last finished minute", a.stale ? `only ${a.n_prior} earlier session${a.n_prior === 1 ? "" : "s"} on file: not the full five days` : "five earlier sessions and today");
  const recs = (a.record || []).map(r =>
    `${vesc(cap(r.label))}: <b>${r.n} trades, ${r.lost_pct} % lost, ${r.per_trade > 0 ? "+" : ""}${vnum(r.per_trade, 1)} % a trade</b>`).join(". ");
  const signs = new Set((a.record || []).map(r => r.per_trade > 0));
  let word, cls, sub, mid;
  if (a.side && a.band) {
    const what = a.side === "CE" ? "CALL" : "PUT", dirn = a.side === "CE" ? "above" : "below";
    word = a.band === "near" ? "ENTRY NEAR THE 5-DAY AVERAGE" : a.band === "far" ? "ENTRY STRETCHED FROM THE 5-DAY AVERAGE" : "ENTRY ON THE WRONG SIDE OF THE 5-DAY AVERAGE";
    cls = a.band === "near" ? "cn-good" : "cn-mixed";
    sub = a.band === "wrong" ? `this ${what} was taken ${vnum(Math.abs(a.gap_in), 0)} points ${a.side === "CE" ? "below" : "above"} the average since the five-day ${a.anchor}` :
      `this ${what} was taken ${vnum(a.gap_in, 0)} points ${dirn} the average since the five-day ${a.anchor}` ;
    if (a.gap_now !== null && a.gap_now !== undefined) sub += ` · now ${vnum(Math.abs(a.gap_now), 0)} points ${a.gap_now >= 0 ? dirn : (a.side === "CE" ? "below" : "above")}`;
    mid = `<p class="sn-rec">${pair ? `${PAIR_SRC}: entries` : "Counted on the leader's entries"} ${vesc(a.band_text || "")}. ${recs || "No counted record yet"}.` +
      (signs.size > 1 ? ` <b>The two records disagree</b>, so this is a reading and not a forecast.` : ` It has not told which single trade wins.`) + `</p>`;
  } else {
    word = "5-DAY AVERAGE PRICES"; cls = "cn-mixed";
    sub = "volume-weighted average of the future since the five-day high and low";
    mid = pair ? `<p class="sn-rec">${PAIR_SRC}: it made money only on entries within ${vnum(a.band_pts, 0)} points beside the average, and most of those still lost.</p>` :
      `<p class="sn-rec">Over two years of real option prices the leader made money only on entries within ${vnum(a.band_pts, 0)} points beside the supportive average ` +
      `(a call just above the lower one, a put just below the upper one), and most of those trades still lost. The recorded days do not agree. A shadow account takes only those entries; the real account is unchanged.</p>`;
  }
  return { glance: "", more: `<div class="cond avw ${cls}"><div class="sn-main"><small>FIVE-DAY AVWAP</small><b class="cn-word">${word}</b><span class="sn-k">${sub}</span></div>` +
    `<div class="sn-mid">${mid}</div><div class="sn-rs">${chips}</div></div>` };
}

function voiceFrom(h) {
  if (!h) return "";
  const f = h.from || {};
  return `<div class="v-from"><span><small>GIVEN BY</small><b>${vesc(bookNames() ? bookName(h.src || f.book) || f.name : f.name || h.src || "unknown")}</b></span>` +
    `<span><small>ENTERED</small><b>${vesc(h.since || "—")}</b></span>` +
    `<span><small>HELD FOR</small><b>${vheld(h.held_s) || "—"}</b></span></div>`;
}

function voiceRecord(h) {
  const what = h && (bookNames() && bookNames().what(h.src) || (h.from || {}).what);
  return !h ? "" : (what ? `<p class="v-record"><small>WHAT THE BOOK DOES</small>${vesc(what)}</p>` : "") + (h.record ? `<p class="v-record"><small>SOURCE HISTORY</small>${vesc(plainVoice(h.record))}</p>` :
      `<p class="v-record"><small>SOURCE HISTORY</small>No matching record available.</p>`);
}

// The card has two parts that stay in the page: the glance, and one "More" fold. The figures change twice a second, so
// the fold is never rebuilt (a rebuilt fold loses the click and closes itself); only the text inside it is.
function voiceParts(el) {
  if (typeof document === "undefined" || !document.createElement || !el.appendChild) return null;
  if (el._parts && el._parts.live.parentNode === el) return el._parts;
  el.textContent = "";
  const live = document.createElement("div"), fold = document.createElement("details"), sum = document.createElement("summary"), inner = document.createElement("div");
  fold.className = "ph-more v-more";
  sum.innerHTML = "<b>More</b> <span>why · past records · five-day averages</span>";
  fold.appendChild(sum); fold.appendChild(inner); el.appendChild(live); el.appendChild(fold);
  return (el._parts = { live, inner, fold });
}

function renderVoice(s) {
  const el = $("voicecard");
  if (!el) return;
  const v = s.voice, stateOf = typeof window !== "undefined" ? window.PanelState : null;
  el.hidden = false;
  if (!v) {      // 25 Dec: the card never leaves the page. The last words of this trade stay, dated; another trade's do not
    const id = s.pos ? [s.pos.key, s.pos.t_in].join("|") : "flat";
    const keep = !!el._body && el._id === id && (!stateOf || stateOf.set(el, "old", { id, at: el._at, max: Infinity, why: "The account's words have not arrived." }));
    if (keep) return;
    if (stateOf) stateOf.set(el, "waiting", { why: "The account's words have not arrived." });
    const wait = `<div class="v-head"><h2>What I would do now</h2></div><p class="v-headline">Waiting for the account's first words.</p>`, p = voiceParts(el);
    if (p) { if (p.body !== wait) { p.live.innerHTML = wait; p.body = wait; } p.inner.innerHTML = ""; p.more = null; p.fold.hidden = true; } else el.innerHTML = wait;
    el.className = "voicecard v-wait"; el._body = "";
    return;
  }
  const h = v.hold;
  el._id = s.pos ? [s.pos.key, s.pos.t_in].join("|") : "flat"; el._at = s.published_s;
  if (stateOf) stateOf.set(el, "live", { id: el._id, at: s.published_s, max: Infinity });
  let [word, cls] = h ? heldPill(h) : (VOICE_PILL[v.mode] || VOICE_PILL.WAITING);
  if (v.summit && v.mode === "PENDING") word = "AWAITING FILL";
  if (v.summit && h && h.level === "EXITING") word = "EXIT PENDING";
  if (h && h.stale && h.level !== "EXITING") [word, cls] = [word + " · " + (h.stale === "no_bid" ? "NO VALID QUOTE" : "OLD PRICE"), "v-wait"];
  const d = v.day || {};
  // docs/184 (183 C-02): on a true-fill day the count and the money are the account's own, after charges;
  // the rule-price figure stays beside it, labelled. Older days draw exactly as before.
  const voiceDay = d => d.net_trades > 0 && d.net_trades === d.trades
    ? `${d.won_net || 0} won · ${d.lost_net || 0} lost after charges, ${typeof d.net_rs === "number" && isFinite(d.net_rs) ? inr(d.net_rs) : "cash unknown"}${d.estimated ? " est." : ""} · signal prices ${inr(d.pnl_rs)}`
    : `${d.won || 0} won, ${inr(d.pnl_rs)}`;
  const side = h ? h.rr : v.trigger && v.trigger.arm ? v.trigger.arm.side : null;
  const wb = v.would_buy;
  el.className = "voicecard " + cls + (side === "CE" ? " side-ce" : side === "PE" ? " side-pe" : "");
  const bad = s.book && s.book.unreadable;      // docs/186 A10: closed rows the engine could not read, left out of the sums
  const now = voiceNow(v, !!h), pair = !!s.conductor && s.conductor.policy === "pair", cond = voiceCond(h, pair), avw = voiceAvwap(v, pair);
  // the pair's own words are two to four short sentences and there is no list of lines: they are shown once, in its place
  const words = pair && v.commentary && !(v.lines && v.lines.length) ? String(v.commentary) : "", head = String(v.headline || "");
  const rest = (head && words.startsWith(head) ? words.slice(head.length) : words).trim();      // never the headline twice
  const prose = rest ? `<p class="v-prose">${vesc(plainVoice(rest))}</p>` : "";
  const body =
    `<div class="v-head"><span class="v-pill">${word}</span><h2>What I would do now</h2>` +
    `<span class="v-day">today ${d.trades || 0} trade${d.trades === 1 ? "" : "s"}, ${voiceDay(d)} · capital ${inr(v.capital)} · <time aria-live="off"></time></span></div>` +
    (bad ? `<p class="v-bad" role="alert"><b>${bad} trade record${bad === 1 ? "" : "s"} unreadable</b> · left out of today's totals</p>` : "") +
    (v.summit ? "" : now.glance) +
    `<p class="v-own"><small>${h ? "THE ACCOUNT'S OPEN TRADE" : "THE ACCOUNT'S OWN NEXT TRADE"}</small></p>` +
    `<p class="v-headline">${vesc(plainVoice(v.headline))}</p>` + voiceFrom(h) + cond.glance +
    `<div class="v-body${words && (h || !rest) ? " v-one" : ""}"><div class="v-left">` +
    (v.lines && v.lines.length ? `<ul class="v-lines">${v.lines.map(x => `<li>${vesc(plainVoice(x))}</li>`).join("")}</ul>` : "") +
    (h ? "" : prose) + `</div><div class="v-right">` +
    (h ? voiceLadder(h) : voiceTrigger(v)) +
    (wb ? `<p class="v-buy">I would buy <b>${wb.strike} ${wb.rr}</b> @ ${vnum(wb.ask, 2)} · ${wb.lots} lots · ${inr(wb.cost_rs)}${wb.approx ? " (expiry picker: about)" : ""}</p>` : "") +
    voiceBooks(v.books) + `</div></div>` + (v.summit ? now.glance : "") +
    (v.recent && v.recent.length ? `<p class="v-recent">Last: ${v.recent.slice(-3).reverse().map(r => `${vesc(r.time)} ${vesc(r.event)}${r.book ? " " + vesc(bookName(r.book)) : ""}${r.ret_pct !== null && r.ret_pct !== undefined ? ` ${(+r.ret_pct).toFixed(1)} %` : ""}`).join(" · ")}</p>` : "");
  const more =
    (v.commentary && !words ? `<div class="v-commentary"><strong>Current situation and next action</strong><p>${vesc(plainVoice(v.commentary))}</p><small>Account decision as of <time aria-live="off"></time> · display only</small></div>` : "") +
    (h ? prose : "") + now.more + cond.more + voiceRecord(h) + avw.more;
  if (typeof document !== "undefined" && document.querySelectorAll) for (const g of document.querySelectorAll('[data-glance="voice"]')) {
    const t = h ? "in a trade" : word.toLowerCase(); if (g.textContent !== t) g.textContent = t;
  }
  el._body = body + more;
  const parts = voiceParts(el);      // null only outside a browser (the Node check): one block, nothing folded
  if (!parts) {
    if (el.innerHTML !== body + more) el.innerHTML = body + more;
  } else {
    if (parts.body !== body) { parts.live.innerHTML = body; parts.body = body; }
    if (parts.more !== more) { parts.inner.innerHTML = more; parts.more = more; parts.fold.hidden = !more; }
  }
  for (const t of el.querySelectorAll?.("time") || []) {
    if (t.textContent !== (v.time || "unknown")) t.textContent = v.time || "unknown";
  }
}

// ── 13 Nov: the Forecast Lab's stand banner (core.stand): the word, the strength, how the market is behaving, and
// how sure I am, with the rule's measured record beside it. A description of who is in control, not a forecast.
// a command line is no use on the screen: when the forecaster is off the banner only says so
const noStand = (why) => !why ? "waiting for the forecaster" : /cannot be read|not reachable/i.test(why) ? "none, the forecaster is not running. The account does not need it" : String(why).replace(/\.$/, "");
function labStand(p) {
  const el = $("labstand");
  if (!el) return;
  const s = (typeof LAB !== "undefined" && LAB.stale) ? { ok: false, why: String(LAB.stale).replace(/\.$/, "") } : p && p.stand;
  if (!s || !s.ok) { el.className = "lab-stand st-none"; el.innerHTML = `<p class="st-wait">My stand: ${vesc(noStand((s && s.why) || (p && p.why)))}.</p>`; return; }
  const cls = s.word === "BULLISH" ? "st-bull" : s.word === "BEARISH" ? "st-bear" : "st-side";
  const pos = Math.max(0, Math.min(100, 50 + s.strength / 2));
  const facts = (s.facts || []).map(f => `<span class="st-fact ${f.pro === true ? "pro" : f.pro === false ? "con" : ""}">${vesc(f.text)}</span>`).join("");
  const r = s.record || {};
  el.className = "lab-stand " + cls;
  el.innerHTML =
    `<div class="st-left"><small>MY STAND</small><b class="st-word">${vesc(s.word)}</b>` +
    `<span class="st-since">since ${vesc(s.since)} · held ${s.held_min} min${s.pending ? ` · turning ${vesc(s.pending.toLowerCase())}?` : ""}</span>` +
    `<span class="st-num">${s.strength > 0 ? "+" : ""}${s.strength}<small> strength out of 100 (how one-sided, not a chance)</small></span>` +
    `<span class="st-meter"><i style="left:${pos.toFixed(1)}%"></i><em class="l">sellers</em><em class="r">buyers</em></span></div>` +
    `<div class="st-mid"><small>HOW THE MARKET IS BEHAVING</small><p>${vesc(s.say)}</p><div class="st-facts">${facts}</div></div>` +
    `<div class="st-right"><small>HOW SURE I AM</small><p>Next 15 min: a coin toss. This stand was right ${vnum(r.hit15, 0)} % at 15 minutes (${r.days_better} of ${r.days} days better than half).</p>` +
    `<p>It describes who is in control now. It is not a reason to buy; the Conductor ignores it.</p></div>`;
}
