// ApexOptions — the live-trade commentary panel (council 5: T05 data contract, T09 visual design).
// Loaded after app.js; render() calls renderCommentary(s, now) right after renderPos(s, now).
// Uses app.js helpers: $, nil, fmt, sgn, sinr, tone, clamp, clockSecs, dur, RM, pnlBuf, isStale.
// Silent by design (2 Nov): verdicts and warnings are not trades; sound belongs to the tape (app.js sfx).
//
// State-blob contract (engine → gateway → page), everything optional; absent ⇒ the last picture stays, dated (25 Dec):
//   s.commentary = {trade_id, verdict: {level, state, score, reason, since}, items: [...], review: item|null,
//                   entry_card: {grade, lines[3], time}|null, review_card: {grade?, lines[3], pnl_rs, ret_pct, time, t}|null,
//                   n_today, eval_ms}
//   item = {t (engine clock s), time "hh:mm:ss", kind, tone, text, score, key, n, slots?: {stocks: {SYM: helping|hurting}}}
//   Items arrive newest FIRST; the DOM diff key is key|n|t (a template can fire more than once).
//   Tones: warning|caution|confidence|praise|lesson|information (a 'review' tone maps to the review card).
"use strict";

const CMT = {
  MAX_DOM: 40,            // li nodes kept in the feed (older ones are dropped; the footer counts them)
  ONE_S: 60,              // the one remark on the page changes at most once a minute, a warning at once
  ANIM_MS: 350,           // .new class lifetime (≥ the 320 ms keyframe)
  FLASH_MS: 650,
  SYMS: ["HDFCBANK", "ICICIBANK", "RELIANCE", "BHARTIARTL", "LT", "SBIN", "AXISBANK", "INFY", "KOTAKBANK", "M&M", "TCS", "ITC", "BAJFINANCE", "HINDUNILVR"],
};
const TONES = new Set(["confidence", "caution", "warning", "information", "praise", "lesson", "review"]);
const cmt = { nodes: new Map(), posKey: "", lastWarnKey: "", shown: false, one: null, oneAt: 0 };

const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const NUM_RE = /(^|[\s(])([+\-−]?₹?\d[\d,]*(?:\.\d+)?\s?(?:%|pts?|s|x|×|lots?|k)?)(?=[\s,.;:)]|$)/g;
// one regex for all the heavyweight symbols, longest first ("M&M" is escaped; "&" is already "&amp;" after esc())
const SYM_RE = new RegExp("(^|[^A-Z0-9&;])(" + CMT.SYMS.slice().sort((a, b) => b.length - a.length).map(x => esc(x).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")(?![A-Z0-9])", "g");
const itemKey = (x) => `${x.key}|${x.n ?? 0}|${x.t ?? ""}`;

// text → HTML: escape, then stock chips (neutral unless slots.stocks says helping / hurting), then tinted numerals
function decorate(text, slots) {
  let h = esc(text || "");
  const stk = (slots && slots.stocks) || {};
  h = h.replace(SYM_RE, (m, pre, sym) => {
    const raw = sym.replace("&amp;", "&"), role = stk[raw] === "helping" ? " helping" : stk[raw] === "hurting" ? " hurting" : "";
    return `${pre}<span class="stk${role}">${sym}</span>`;
  });
  const nums = (slots && slots.nums) || {};
  h = h.replace(NUM_RE, (m, pre, n) => {
    const key = n.trim(), t = nums[key] || (/^[+]/.test(key) ? "up" : /^[\-−]/.test(key) ? "down" : "");
    return `${pre}<span class="n ${t}">${key}</span>`;
  });
  return h;
}
const setH = (el, h) => { if (el.dataset.h !== h) { el.innerHTML = h; el.dataset.h = h; } };

// 25 Dec: the panel keeps its place all day; nothing on the page is hidden or shown by a trade starting or ending
function cmtShow() { const sec = $("cmt"); if (sec && sec.hidden) sec.hidden = false; cmt.shown = true; }

// The one remark on the page itself (#oneRemark). A remark stands its minute, a warning too (K5-7: a fresh warning replaced the
// standing remark at once, so the row had a new text every 17 s: 27 texts in 225 s, 113 of 270 stood under 10 s). When the minute
// is over a fresh warning comes first, otherwise the newest remark that is more than plain information. The full list is in the fold.
const RANK = { warning: 3, caution: 2, lesson: 1, praise: 1, confidence: 1, information: 0 };
const firstWords = (t) => { const a = String(t || "").trim(), k = a.search(/[.;!?](\s|$)| — /); const b = k > 24 ? a.slice(0, a[k] === " " ? k : k + 1) : a; return b.replace(/;$/, "."); };
function pickOne(list, now, cur, curAt) {
  const its = (list || []).filter(x => x && x.key && x.text && x.tone !== "review").sort((a, b) => (b.t || 0) - (a.t || 0));
  if (!its.length) return null;
  const at = (x) => (x.time ? hms(x.time) : -Infinity), here = cur && its.find(x => itemKey(x) === itemKey(cur));
  if (here && now - curAt < CMT.ONE_S) return here;
  const warn = its.find(x => x.tone === "warning" && now - at(x) < CMT.ONE_S);
  if (warn) return warn;
  const fresh = its.filter(x => now - at(x) < 3 * CMT.ONE_S);
  return fresh.sort((a, b) => (RANK[b.tone] || 0) - (RANK[a.tone] || 0) || (b.t || 0) - (a.t || 0))[0] || its[0];
}
// K5-7: the page's own two words, not an alarm: WARNING stood 3,850 of 4,653 held seconds, 969 of 1,017 in the trade that won most
const ONE_WORD = { warning: "AGAINST", caution: "CAREFUL", lesson: "LESSON", praise: "FOR", confidence: "FOR", information: "NOTE" };
const bookSays = (t) => { const N = typeof window !== "undefined" && window.ApexBooks; return N ? N.text(String(t || "")) : String(t || ""); };
function lastTrade(s) {
  const t = (s.trades || [])[0]; if (!t) return null;
  const acct = t.true_fill === true, own = typeof t.net_rs === "number" && isFinite(t.net_rs), rs = acct ? (own ? t.net_rs : null) : t.pnl_rs;
  const side = (t.rr || t.side) === "CE" ? "CALL" : (t.rr || t.side) === "PE" ? "PUT" : "";
  return { time: t.time_out || "", what: `${t.strike ?? ""} ${side}`.trim(), rs, money: rs == null ? "account result unknown" : `${sinr(rs)}${acct ? " after charges" : " at signal prices"}`, why: typeof plainWhy === "function" ? plainWhy(t.reason) : t.reason || "" };
}
function renderOne(s, now, list) {
  const el = $("oneRemark"); let h, tn = "";
  if (s.pos) {
    const x = pickOne(list, now, cmt.one, cmt.oneAt);
    if (!x) { cmt.one = null; h = `<b>NOTE</b><span>No remark on this trade yet.</span>`; }
    else {
      if (!cmt.one || itemKey(cmt.one) !== itemKey(x)) cmt.oneAt = now;
      cmt.one = x; tn = TONES.has(x.tone) ? x.tone : "information";
      const full = bookSays(x.text);
      h = `<time>${esc((x.time || "").slice(0, 8))}</time><b>${ONE_WORD[tn] || "NOTE"}</b><span title="${esc(full)}">${decorate(firstWords(full), x.slots)}</span>`;
    }
  } else {
    cmt.one = null;
    const t = lastTrade(s);
    h = t ? `<time>${esc(t.time)}</time><b>LAST TRADE</b><span>${esc(t.what)} · <i class="n ${t.rs == null ? "" : tone(t.rs)}">${esc(t.money)}</i></span>` : `<b>NOTE</b><span>No trade yet today.</span>`;
  }
  if (el) { setH(el, h); const c = "one-remark" + (tn ? " tone-" + tn : ""); if (el.className !== c) el.className = c; }
}
function remarkCount(n) {
  if (!document.querySelectorAll) return;
  for (const g of document.querySelectorAll('[data-glance="remark"]')) { const t = `${n} remark${n === 1 ? "" : "s"}`; if (g.textContent !== t) g.textContent = t; }
}

function flashWarn() {
  const sec = $("cmt"), cls = RM.matches ? "flash-warn-rm" : "flash-warn";
  sec.classList.remove("flash-warn", "flash-warn-rm"); void sec.offsetWidth; sec.classList.add(cls);
  clearTimeout(sec._fw); sec._fw = setTimeout(() => sec.classList.remove(cls), RM.matches ? 4000 : CMT.FLASH_MS);
}

function renderFeed(list) {
  const feed = $("cmtfeed");
  const items = (list || []).filter(x => x && x.key && x.text).sort((a, b) => (b.t || 0) - (a.t || 0));
  const keep = items.slice(0, CMT.MAX_DOM), keys = new Set(keep.map(itemKey));
  for (const [k, li] of cmt.nodes) if (!keys.has(k)) { li.remove(); cmt.nodes.delete(k); }
  const bulk = keep.length - cmt.nodes.size > 3;      // first fill / reconnect: many new rows at once → no animation at all
  let ref = feed.firstChild, newest = null;
  for (const x of keep) {
    const k = itemKey(x);
    let li = cmt.nodes.get(k);
    const tn = TONES.has(x.tone) ? x.tone : "information";
    if (!li) {
      li = document.createElement("li");
      li.className = `rmk tone-${tn}`; li.dataset.key = k; li.dataset.t = x.t;
      li.innerHTML = `<i class="rmk-glyph" aria-hidden="true"></i><time class="rmk-time">${esc(x.time || "")}</time><p class="rmk-text"></p>`;
      cmt.nodes.set(k, li);
      if (!bulk && !RM.matches) { li.classList.add("new"); setTimeout(() => li.classList.remove("new"), CMT.ANIM_MS); }
      if (tn === "warning" && !bulk && k !== cmt.lastWarnKey) { cmt.lastWarnKey = k; flashWarn(); }
      newest = newest || x;
    } else if (!li.classList.contains(`tone-${tn}`)) { li.className = `rmk tone-${tn}`; }
    const p = li.lastElementChild; setH(p, decorate(bookSays(x.text), x.slots));
    if (li !== ref) feed.insertBefore(li, ref);       // move into place (append when ref is null)
    else ref = ref.nextSibling;                        // already in place: advance
  }
  let wait = feed.querySelector(".cmt-wait");
  if (!keep.length) { if (!wait) { wait = document.createElement("li"); wait.className = "cmt-wait"; wait.textContent = "No remark yet."; feed.appendChild(wait); } }
  else if (wait) wait.remove();
  const more = items.length - keep.length;
  $("cmtmore").hidden = more <= 0; $("cmtmoren").textContent = more;
  cmtFit(keep.length + ":" + (keep[0] ? itemKey(keep[0]) : ""));
  if (newest) $("cmtann").textContent = newest.text;
  return items.length;
}

function renderTimeline(s, p, now, list) {
  const t0 = clockSecs((s.now || "").slice(0, 11) + p.time_in), span = Math.max(30, now - t0);   // ≥ 30 s so the first seconds are not a blur
  const X = (t) => clamp((t - t0) / span, 0, 1) * 100 + "%";
  let bestT = t0, best = -Infinity;
  for (const [t, v] of pnlBuf) if (v > best) { best = v; bestT = t; }     // best time from the P&L buffer: no engine field needed
  if (!(best > -Infinity)) best = p.peak_pts || 0;
  const pts = pnlBuf.length ? pnlBuf[pnlBuf.length - 1][1] : (p.pnl_pts || 0);
  const line = $("cmtline");
  line.classList.toggle("t-up", pts > 0.5); line.classList.toggle("t-down", pts < -0.5);
  $("cmtfill").style.width = "100%";
  $("cmtmkbest").style.left = X(bestT); $("cmtmkbest").style.display = best > 0.5 ? "" : "none";
  $("cmtmknow").style.left = "100%";
  const dots = (list || []).filter(x => x.tone !== "information" && x.time).slice(0, 24)
    .map(x => `<i class="tone-${x.tone}" style="left:${X(hms(x.time))};--tone:var(--t-${TONES.has(x.tone) ? x.tone : "information"})" title="${esc(x.time)} ${esc(x.text)}"></i>`).join("");
  setH($("cmtdots"), dots);
  setH($("cmtlinel"), `entry <b>${esc(p.time_in)}</b> · ${fmt(p.entry)}`);
  setH($("cmtliner"), `best <b class="${best > 0.5 ? "up" : ""}" title="Option points over the rule's entry price ${fmt(p.entry)}">${sgn(Math.max(best, p.peak_pts || 0), 2)} pts</b> · now <b>${dur(nil(p.hold_s) ? now - t0 : p.hold_s)}</b>`);
}

// 23 Dec (docs/187 item 1): the feed never hides text without saying so. 25 Dec: the last three remarks, each in
// full; a button opens the whole feed.
// The choice is remembered. Measured only when the list changes, on a resize, or on the click.
const cmtAll = { on: false, sig: "", raf: 0 };
try { cmtAll.on = localStorage.getItem("apex.cmtAll") === "1"; } catch (e) { }
function cmtMeasure() {
  cmtAll.raf = 0;
  const sec = $("cmt"), feed = $("cmtfeed"), btn = $("cmtall"); if (!sec || !feed || !btn) return;
  sec.classList.toggle("cmt-all", cmtAll.on);
  const n = feed.querySelectorAll(".rmk").length;
  const cut = !cmtAll.on && n > 3;                       // the last three stand in full; the rest open on the button
  sec.classList.toggle("cmt-cut", cut);
  btn.hidden = n <= 3;
  const txt = cmtAll.on ? "Show the last three" : `Show all ${n} remarks`;
  if (btn.textContent !== txt) btn.textContent = txt;
  btn.setAttribute("aria-expanded", cmtAll.on ? "true" : "false");
}
function cmtFit(sig) {
  if (sig === cmtAll.sig && sig !== null) return;
  cmtAll.sig = sig;
  if (!cmtAll.raf) cmtAll.raf = typeof requestAnimationFrame === "function" ? requestAnimationFrame(cmtMeasure) : (cmtMeasure(), 0);
}
if (typeof document !== "undefined" && document.addEventListener) {
  document.addEventListener("click", (e) => {
    if (!e.target || e.target.id !== "cmtall") return;
    cmtAll.on = !cmtAll.on;
    try { localStorage.setItem("apex.cmtAll", cmtAll.on ? "1" : "0"); } catch (err) { }
    cmtMeasure();
  });
  if (typeof window !== "undefined" && window.addEventListener) window.addEventListener("resize", () => cmtFit(null));
}

function renderCard(id, card) {
  const el = $(id); if (!card) { el.hidden = true; return; }
  el.hidden = false;
  // 23 Dec: every line the engine wrote, up to eight (it was the first three; the rest were dropped without a sign)
  const lines = (card.lines || []).slice(0, 8).map(l => `<li>${decorate(bookSays(l), card.slots)}</li>`).join("");
  setH(el.querySelector("ul"), lines);
  const lbl = el.querySelector(".cmt-card-lbl");
  if (card.grade) lbl.dataset.grade = card.grade; else delete lbl.dataset.grade;
}

// 25 Dec: the closed trade's card stays until the next purchase (it was taken away after 60 seconds). The engine's own card
// lives a minute; it is kept here for as long as the same trade is the last one, and rebuilt from the trades list after a reload.
function renderReview(s, rc) {
  const t = (s.trades || [])[0] || {};
  renderCard("cmtreview", rc);
  // docs/184 (183 C-02): on a true-fill trade the big figure is the account's own result after charges.
  const acct = rc.true_fill === true || (rc.true_fill == null && t.true_fill === true), net = rc.net_rs ?? t.net_rs;
  const own = acct && typeof net === "number" && isFinite(net), big = acct ? (own ? net : null) : (rc.pnl_rs ?? t.pnl_rs);
  const b = $("cmtreviewrs"); b.textContent = acct ? (own ? sinr(net) + " after charges" : "account result unknown") : sinr(big); b.className = "cmt-review-rs " + (big == null ? "" : tone(big));
  $("cmtreviewret").textContent = nil(rc.ret_pct ?? t.ret_pct) ? "" : `${acct ? "signal price " + sinr(rc.pnl_rs ?? t.pnl_rs) + " · " : ""}${sgn(rc.ret_pct ?? t.ret_pct, 1)} % on the premium${acct ? " before charges" : ""}${nil(t.hold_s) ? "" : ` · ${dur(t.hold_s)} held`}`;
    return;
}

function renderCommentary(s, now) {
  const sec = $("cmt"); if (!sec) return;
  const c = s.commentary || null, p = s.pos, old = isStale();
  const list = (c && c.items) || [];
  cmtShow();
  for (const id of ["cmtstate", "cmtgrade", "cmtvcard"]) { const e = $(id); if (e && !e.hidden) e.hidden = true; }     // no second verdict (R12), no grade
  const clk = (old ? "OLD " : "") + (s.now || "").slice(11); if ($("cmtclock").textContent !== clk) $("cmtclock").textContent = clk;
  const day = (s.now || "").slice(0, 10);
  if (cmt.day && cmt.day !== day) { cmt.review = null; cmt.posKey = ""; cmt.last = null; }
  cmt.day = day;
  if (p) {
    const key = p.key + p.time_in;
    if (key !== cmt.posKey) {                           // a new trade: wipe the feed
      cmt.posKey = key; cmt.reviewed = false; cmt.lastWarnKey = ""; cmt.review = null; cmt.last = null; cmt.one = null;
      for (const li of cmt.nodes.values()) li.remove(); cmt.nodes.clear();
      $("cmtreview").hidden = true;
    }
    if (sec.dataset.state !== "HOLD") sec.dataset.state = "HOLD";
    if (old && cmt.nodes.size) return;                  // frozen: the last picture stays, its clock says OLD
    if (c) cmt.last = list; const its = c ? list : cmt.last || [];      // a publication without remarks is not a trade without them
    renderOne(s, now, its);
    const n = renderFeed(its); remarkCount(n);
    setH($("cmtreason"), n ? `${n} remark${n === 1 ? "" : "s"} on this trade` : "No remark yet");
    renderTimeline(s, p, now, its);
    renderCard("cmtentry", c && c.entry_card && (c.entry_card.lines || []).length ? { ...c.entry_card, grade: null } : null);
    return;
  }
  // flat: the last trade, with its review, stays until the next purchase
  if (old && cmt.reviewed) return;
  cmt.posKey = ""; cmt.reviewed = true;
  if (sec.dataset.state !== "REVIEW") sec.dataset.state = "REVIEW";
  $("cmtentry").hidden = true;
  renderOne(s, now, list);
  const t = (s.trades || [])[0], seen = c && c.review_card;
  if (seen) {
    const post = list.filter(x => x.tone === "review" || x.kind === "review" || x.tone === "lesson" || x.tone === "praise");
    if (c.review && !post.some(x => itemKey(x) === itemKey(c.review))) post.unshift(c.review);
    cmt.review = { of: t ? t.time_out : seen.time, card: { ...seen, grade: null }, post };
  }
  if (t && cmt.review && cmt.review.of && t.time_out && cmt.review.of !== t.time_out) cmt.review = null;      // another trade's review is never kept
  const rc = cmt.review ? cmt.review.card : t ? { lines: [], pnl_rs: t.pnl_rs, ret_pct: t.ret_pct, time: t.time_out, true_fill: t.true_fill, net_rs: t.net_rs } : null;
  if (!rc) { $("cmtreview").hidden = true; setH($("cmtreason"), "No trade yet today"); renderFeed([]); remarkCount(0); return; }
  const last = lastTrade(s) || {};
  setH($("cmtreason"), `Last trade · <b class="n">${esc(last.time || rc.time || "")}</b> ${esc(last.what || "")}${last.why ? ` · ${esc(last.why)}` : ""}`);
  const n = renderFeed(cmt.review ? cmt.review.post : []); remarkCount(n);
  renderReview(s, rc);
}
