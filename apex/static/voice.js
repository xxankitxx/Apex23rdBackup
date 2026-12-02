// ApexOptions: "What I would do now", the Conductor's own first-person voice (13 Nov, owner point 4).
// Loaded after app.js and commentary.js; render() calls renderVoice(s). Display only: nothing here trades.
// Contract: s.voice from apex/engine/voice.py (mode, headline, lines, trigger, books, would_buy, hold, day, recent).
"use strict";

const VOICE_PILL = {
  WAITING: ["WAIT", "v-wait"], IMPULSE: ["WATCHING THE IMPULSE", "v-near"], ARMED: ["GET READY", "v-near"],
  ZONE: ["READY TO BUY", "v-fire"], PENDING: ["BUYING", "v-fire"], HOLDING: ["HOLD", "v-hold"],
  EXITING: ["SELLING", "v-exit"], STOOD_DOWN: ["DONE FOR NOW", "v-wait"], PAUSED: ["PAUSED", "v-wait"], OFF: ["OFF", "v-wait"],
};
const HOLD_PILL = { HOLD: ["HOLD", "v-hold"], NEAR: ["CLOSE TO EXIT", "v-near"], PROTECTED: ["HOLD · PROTECTED", "v-hold"],
                    EXITING: ["SELLING", "v-exit"] };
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
      x.left_s !== undefined ? `${Math.floor(x.left_s / 60)} min left` : x.at ? `at ${vesc(x.at)}` : "";
    const lvl = x.kind === "FWD_TRAIL" ? `forward ${vnum(x.fwd_level, 1)} (now ${vnum(x.fwd_now, 1)}, ${vnum(x.away_fwd)} pts)` :
      x.px !== undefined ? `bid ${vnum(x.px, 2)}` : "";
    return `<li class="${x.kind === h.nearest ? "nearest" : ""}"><span>${vesc(x.label)}</span><span>${lvl}</span><b>${away}</b></li>`;
  }).join("");
  // 15 Nov (review): distances worked from an old price are dimmed and say so (h.stale: gap | old | no_bid)
  const old = h.stale ? `<p class="vt-note v-stale">These distances use ${h.stale === "no_bid" ? "no live bid" : "an old price" +
    (h.quote_age_s !== null && h.quote_age_s !== undefined && h.stale === "old" ? ` (${vnum(h.quote_age_s)} s)` : "")}.</p>` : "";
  return `<ul class="v-ladder${h.stale ? " stale" : ""}">${rows}</ul>${old}`;
}

function voiceBooks(bs) {
  if (!bs || !bs.length) return "";
  return `<div class="v-books">` + bs.map(b =>
    `<span class="v-book ${b.veto ? "veto" : b.ready ? "ready" : "busy"}" title="${vesc(b.text)}">${vesc(b.book)}${b.veto ? " · no" : ""}</span>`).join("") + `</div>`;
}

// 2 Dec (owner: "let me know which side to enter", "which book gave that trade", "the time the trade was held"):
// the side the four readings give now (apex/engine/sidenow.py), the contract on that side and its counted record.
const BOOK_NAME = { ts_c20_9y: "Leader", c20_9y: "Leader (plain exits)", spot_orb45: "Opening-range book",
                    apex_edge: "Pullback book", noise_brk: "Breakout book" };
const bookName = (b) => b ? (BOOK_NAME[b] ? `${BOOK_NAME[b]} (${b})` : b) : "";
const vheld = (s) => (s === null || s === undefined) ? "" : `${Math.floor(s / 60)} min ${String(Math.floor(s % 60)).padStart(2, "0")} s`;

function voiceNow(v) {
  const n = v.now;
  if (!n) return "";
  const word = n.side === "CE" ? "CALL" : n.side === "PE" ? "PUT" : "NO CLEAR SIDE";
  const cls = n.side === "CE" ? "sn-ce" : n.side === "PE" ? "sn-pe" : "sn-none";
  const k = Math.abs(n.score), b = n.buy, r = n.record;
  const chips = (n.readings || []).map(x =>
    `<span class="sn-r ${x.dir > 0 ? "ce" : x.dir < 0 ? "pe" : "flat"}"><b>${x.dir > 0 ? "▲ CALL" : x.dir < 0 ? "▼ PUT" : "– neither"}</b>` +
    `<small>${vesc(x.name)}</small><em>${vesc(x.text)}</em></span>`).join("");
  const buy = !n.side ? `<p class="sn-buy">The readings are flat or disagree. No side has the lean right now.</p>` :
    b ? `<p class="sn-buy">To enter now: buy <b>${b.strike} ${b.rr}</b> at about ${vnum(b.ask, 2)} · ${b.lots} lots · ${inr(b.cost_rs)}</p>` :
      `<p class="sn-buy">To enter now: a ${word.toLowerCase()} near the money (no fresh quote to name the strike).</p>`;
  const rec = !n.side ? "" : r ?
    `<p class="sn-rec">Counted on ${r.days} recorded days (${n.expiry ? "expiry" : "normal"} days): buying this side with ${k === 4 ? "all 4 readings" : k + " more readings"} its way ` +
    `<b>won ${r.won_pct} % of ${r.n} buys</b>, average ${r.mean > 0 ? "+" : ""}${vnum(r.mean, 1)} % a buy. ` +
    (r.base_won_pct !== null && r.base_won_pct !== undefined ? `Any buy at any time: ${r.base_won_pct} %, ${r.base_mean > 0 ? "+" : ""}${vnum(r.base_mean, 1)} %. ` : "") +
    (r.won_pct < 50 ? "More of these buys lost than won: it is a lean, not a promise." : "It is a lean, not a promise.") + `</p>` :
    `<p class="sn-rec">No counted record for this reading yet.</p>`;
  return `<div class="sidenow ${cls}"><div class="sn-main"><small>WHICH SIDE NOW</small><b class="sn-word">${word}</b>` +
    `<span class="sn-k">${n.side ? `${k === 4 ? "all 4" : k + " more"} of 4 readings this way` : "for an entry of your own"}</span></div>` +
    `<div class="sn-mid">${buy}${rec}</div><div class="sn-rs">${chips}</div></div>`;
}

function voiceFrom(h) {
  if (!h) return "";
  const f = h.from || {};
  return `<div class="v-from"><span><small>GIVEN BY</small><b>${vesc(f.name || h.src || "unknown")}</b>${f.book ? ` <i>${vesc(f.book)}</i>` : ""}</span>` +
    `<span><small>WHAT IT DOES</small>${vesc(f.what || "—")}</span>` +
    `<span><small>ENTERED</small><b>${vesc(h.since || "—")}</b></span>` +
    `<span><small>HELD FOR</small><b>${vheld(h.held_s) || "—"}</b></span></div>` +
    (h.record ? `<p class="v-record"><small>CHANCE OF WINNING, AS COUNTED</small>${vesc(h.record)}</p>` :
      `<p class="v-record"><small>CHANCE OF WINNING, AS COUNTED</small>Too few live trades of this book to count a record yet.</p>`);
}

function renderVoice(s) {
  const el = $("voicecard");
  if (!el) return;
  const v = s.voice;
  if (!v) { el.hidden = true; return; }
  el.hidden = false;
  const h = v.hold;
  let [word, cls] = h ? (HOLD_PILL[h.level] || HOLD_PILL.HOLD) : (VOICE_PILL[v.mode] || VOICE_PILL.WAITING);
  if (h && h.stale && h.level !== "EXITING") [word, cls] = [word + " · OLD PRICE", "v-wait"];   // never a confident pill on an old price
  const d = v.day || {};
  const side = h ? h.rr : v.trigger && v.trigger.arm ? v.trigger.arm.side : null;
  const wb = v.would_buy;
  el.className = "voicecard " + cls + (side === "CE" ? " side-ce" : side === "PE" ? " side-pe" : "");
  el.innerHTML =
    `<div class="v-head"><span class="v-pill">${word}</span><h2>What I would do now</h2>` +
    `<span class="v-day">today ${d.trades || 0} trade${d.trades === 1 ? "" : "s"}, ${d.won || 0} won, ${inr(d.pnl_rs)} · capital ${inr(v.capital)} · ${vesc(v.time || "")}</span></div>` +
    voiceNow(v) +
    `<p class="v-own"><small>${h ? "THE ACCOUNT'S OPEN TRADE" : "THE ACCOUNT'S OWN NEXT TRADE"}</small></p>` +
    `<p class="v-headline">${vesc(v.headline)}</p>` + voiceFrom(h) +
    (v.commentary ? `<div class="v-commentary"><strong>Current situation and next action</strong><p>${vesc(v.commentary)}</p><small>Account decision as of ${vesc(v.time || "unknown")}; display-only explanation.</small></div>` : "") +
    `<div class="v-body"><div class="v-left">` +
    (v.lines && v.lines.length ? `<ul class="v-lines">${v.lines.map(x => `<li>${vesc(x)}</li>`).join("")}</ul>` : "") +
    `</div><div class="v-right">` +
    (h ? voiceLadder(h) : voiceTrigger(v)) +
    (wb ? `<p class="v-buy">I would buy <b>${wb.strike} ${wb.rr}</b> @ ${vnum(wb.ask, 2)} · ${wb.lots} lots · ${inr(wb.cost_rs)}${wb.approx ? " (expiry picker: about)" : ""}</p>` : "") +
    voiceBooks(v.books) + `</div></div>` +
    (v.recent && v.recent.length ? `<p class="v-recent">Last: ${v.recent.slice(-3).reverse().map(r => `${vesc(r.time)} ${vesc(r.event)}${r.book ? " " + vesc(bookName(r.book)) : ""}${r.ret_pct !== null && r.ret_pct !== undefined ? ` ${(+r.ret_pct).toFixed(1)} %` : ""}`).join(" · ")}</p>` : "");
}

// ── 13 Nov: the Forecast Lab's stand banner (core.stand): the word, the strength, how the market is behaving, and
// how sure I am, with the rule's measured record beside it. A description of who is in control, not a forecast.
function labStand(p) {
  const el = $("labstand");
  if (!el) return;
  const s = p && p.stand;
  if (!s || !s.ok) { el.className = "lab-stand st-none"; el.innerHTML = `<p class="st-wait">My stand: ${vesc((s && s.why) || (p && p.why) || "waiting for the forecaster")}.</p>`; return; }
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
