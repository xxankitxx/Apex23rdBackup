// 6 Dec: three panels fed by two side files the live engine writes (never by the 2 Hz state, which stays small):
//   /static/live/indicators.json   once a minute  -> "Indicator count" and "Indicator breaches and setups"
//   /static/live/shadow_books.json every 5 s      -> "Shadow books today"
// Display only. A fault here cannot touch the trade band, the sound or the banner (app.js runs those first).
(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const esc = (x) => String(x == null ? "" : x).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const pct = (x) => (x == null || !isFinite(x) ? "–" : Math.round(x * 100) + " %");
  const sgn = (x, d) => (x == null || !isFinite(x) ? "–" : (x > 0 ? "+" : "") + Number(x).toFixed(d == null ? 1 : d));
  const WORD = { "1": "bullish", "-1": "bearish", "0": "sideways" };
  const chip = (s) => `<span class="chip3 ${s === 1 ? "s1" : s === -1 ? "s-1" : s === 0 ? "s0" : "sx"}">${s == null ? "not ready" : WORD[s].toUpperCase()}</span>`;
  const P = { ind: null, indSig: "", sh: null, shSig: "", open: new Set(), filter: "all", seen: new Set(), first: true };

  // a replay or simulator on its own port writes indicators_<port>.json; the live system (8780) the plain name
  const SUF = location.port && location.port !== "8780" ? "_" + location.port : "";
  function get(name, ms, take) {
    const run = () => {
      const ctl = new AbortController(); const tm = setTimeout(() => ctl.abort(), 4000);
      fetch(`/static/live/${name}${SUF}.json?ts=${Date.now()}`, { cache: "no-store", signal: ctl.signal })
        .then((r) => (r.ok ? r.json() : null)).then((j) => { try { take(j); } catch (e) { console.warn("panels:", name, e); } })
        .catch(() => { try { take(null); } catch (e) { /* nothing */ } })
        .finally(() => { clearTimeout(tm); setTimeout(run, document.visibilityState === "hidden" ? ms * 4 : ms); });
    };
    run();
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
    const x = (i) => (i / 374) * W, y = (v) => H / 2 - (v / mx) * (H / 2 - 3);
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
  function phaseBlock(p) {
    if (!p) return "";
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
      const r = x.rec ? `${x.rec.side} ${pct(x.rec.w10)} of ${x.rec.n}` : (v == null ? "not ready" : `under ±${x.cut == null ? "–" : x.cut}: no lean`);
      return `<div class="ph-sc${x.id === "composite" ? " all" : ""}"><span class="nm">${esc(x.name)}${x.id === "composite" ? "" : ` <small>${Math.round(x.w * 100)} %</small>`}</span>
        <span class="track"><i style="left:${v >= 0 ? 50 : 50 - w}%;width:${w}%;background:${v >= 0 ? "var(--up)" : "var(--down)"}"></i></span>
        <b class="${v > 0 ? "up" : v < 0 ? "down" : ""}">${v == null ? "–" : sgn(v, 0)}</b><span class="rc">${r}</span></div>`;
    };
    const trail = (p.trail || []).slice(0, 5).map((t) => `${esc(t.t)} ${esc(t.name)}${t.dir === 1 ? " ▲" : t.dir === -1 ? " ▼" : ""}`).join(" · ");
    return `<div class="ph">
      <div class="ph-head"><small>Phase of the move</small><b class="${p.dir === 1 ? "up" : p.dir === -1 ? "down" : ""}">${esc(p.name)}${dirw ? " " + dirw : ""}</b>
        <span>${p.since ? "since " + esc(p.since) : "since the open"}${p.share != null ? ` · the market stands here ${pct(p.share)} of the time` : ""}</span></div>
      <div class="ph-rail">${rail}</div>
      <div class="ph-scores">${(p.scores || []).map(sc).join("")}${sc(p.composite)}</div>
      <p class="ic-note">${rec} ${trail ? "Earlier today: " + trail + "." : ""} Scores run from −100 (bearish) to +100 (bullish); the weights are the document's own, which it calls illustrative. The figure beside a score is what the trade it points to did on the recorded days when the score stood this far out.</p>
    </div>`;
  }

  function stale(v) {
    if (!v || !v.made) return "";
    const age = Date.now() / 1000 - v.made;
    return age > 200 ? ` <span class="pn-stale">· last computed ${Math.round(age / 60)} min ago</span>` : "";
  }

  function renderInd(v) {
    if (!v || !v.ok) {
      if (!P.ind) return;                                   // keep the waiting line; keep the last good view otherwise
      $("indchint").innerHTML = `<span class="pn-stale">no fresh file</span>`;
      return;
    }
    P.ind = v;
    const sig = `${v.day}|${v.nb}|${v.made}`;
    $("indchint").innerHTML = `${v.count.n} readings · one-minute bars · as of ${esc(v.t)}${stale(v)}`;
    $("indbhint").innerHTML = `${(v.breaches || []).length ? esc(v.breaches[0].t) + " newest turn" : "no turn yet"} · ${v.n_setups || 0} setups today${stale(v)}`;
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
    $("indcbody").innerHTML = `
      <div class="ic-top">
        ${tile("bull", "Bullish", c.bull, pct(c.bull / Math.max(1, c.n - c.off)) + " of the ready ones")}
        ${tile("bear", "Bearish", c.bear, pct(c.bear / Math.max(1, c.n - c.off)) + " of the ready ones")}
        ${tile("side", "Sideways / no lean", c.side, c.off ? `${c.off} not ready yet` : "all readings ready")}
        <div class="ic-spark"><small>Bullish minus bearish through the day, now ${sgn(c.net, 0)}</small>${spark(v.hist || {})}</div>
      </div>
      ${bar(c.bull, c.side, c.bear)}
      ${phaseBlock(v.phase)}
      <div class="ic-cats">${(v.cats || []).map((k) => `<div class="ic-cat"><span class="nm">${esc(k.name)}</span>
        <span class="ct"><span class="up">${k.bull}</span> · ${k.side} · <span class="down">${k.bear}</span></span>${bar(k.bull, k.side, k.bear)}</div>`).join("")}</div>
      ${note}`;
    // breaches
    const fresh = (k) => { const f = !P.first && !P.seen.has(k); P.seen.add(k); return f ? " fresh" : ""; };
    const br = (v.breaches || []).map((b) => `<li class="to${b.to}${fresh(b.t + b.id + b.to)}"><span class="t">${esc(b.t)}</span>
        <span class="nm">${esc(b.name)}<small>${esc(WORD[b.frm])} → ${esc(WORD[b.to])}</small></span>${chip(b.to)}
        ${b.to === 0 ? `<span class="rec">back to no lean</span>` : recLine(b.rec, b.to)}</li>`).join("");
    const su = (v.setups || []).map((s) => `<li class="to${s.side}${fresh("s" + s.t + s.id + s.side)}" title="${esc(s.what)}"><span class="t">${esc(s.t)}</span>
        <span class="nm">${esc(s.name)}</span><span class="chip3 ${s.side === 1 ? "s1" : "s-1"}">${s.side === 1 ? "CALL SETUP" : "PUT SETUP"}</span>
        ${recLine(s.rec, s.side)}</li>`).join("");
    P.first = false;
    const cats = {};
    (v.rows || []).forEach((r) => { (cats[r.cat] = cats[r.cat] || []).push(r); });
    const all = (v.cats || []).map((k) => `<div class="ib-catname">${esc(k.name)} · ${k.bull} bullish, ${k.bear} bearish, ${k.side} sideways</div>
      <div class="ib-rows">${(cats[k.id] || []).map((r) => `<div class="ib-row" title="${r.rec ? esc(`turning ${WORD[r.s]}: +10 before -10 in ${pct(r.rec.w10)} of ${r.rec.n}; no reason ${pct(r.rec.base)}`) : ""}">${chip(r.s)}
        <span class="nm">${esc(r.name)}</span><span class="vl">${esc(r.val || "")}${r.since ? " · since " + esc(r.since) : ""}</span></div>`).join("")}</div>`).join("");
    const was = document.querySelector("#indbbody details.ib-all");
    const openAll = was ? was.open : false;
    $("indbbody").innerHTML = `
      <div class="ib-grid">
        <div class="ib-col"><h3>Readings that turned (${(v.breaches || []).length} newest)</h3><ol class="ib-list">${br || `<li><span class="t">–</span><span class="nm">no reading has turned yet</span></li>`}</ol></div>
        <div class="ib-col"><h3>Setups completed today (${v.n_setups || 0})</h3><ol class="ib-list">${su || `<li><span class="t">–</span><span class="nm">no setup has completed yet</span></li>`}</ol></div>
      </div>
      <details class="ib-all"${openAll ? " open" : ""}><summary>All ${c.n} readings, by group</summary>${all}</details>
      <p class="ib-foot">${rec ? `Counted record: ${esc(rec.rule)}; ${rec.days} recorded days, all of them the days the rules were looked at on (no independent check). A turn is not an order to trade. ` : ""}
      Readings with no direction of their own (width, range, volume, entropy) say sideways when quiet and take the direction of the move when active.
      Left out of your list: ${(v.left_out || []).map((x) => `${esc(x.name)} (${esc(x.why)})`).join("; ")}.</p>`;
  }

  function renderShadow(v) {
    if (!v || !v.ok) { if (P.sh) $("shhint").innerHTML = `<span class="pn-stale">no fresh file</span>`; return; }
    P.sh = v;
    const t = v.total || {};
    const age = v.made ? Date.now() / 1000 - v.made : 0;
    $("shhint").innerHTML = `${t.books || 0} books traded · ${t.open || 0} holding now · ${t.trades || 0} trades, ${t.lost || 0} lost, ${t.won || 0} won · ${t.up || 0} books up, ${t.down || 0} down${age > 60 ? ` <span class="pn-stale">· ${Math.round(age / 60)} min old</span>` : ""}`;
    const sig = JSON.stringify([v.rows, P.filter, [...P.open]]);
    if (sig === P.shSig) return;
    P.shSig = sig;
    const rows = (v.rows || []).filter((r) => (P.filter === "open" ? r.open : P.filter === "acct" ? r.kind === "account" : true));
    const recCell = (r) => (r.rec ? `<span class="rec">${pct(r.rec.won / r.rec.n)} won <small>of ${r.rec.n} live trades, ${sgn(r.rec.sum / r.rec.n, 1)} % a trade</small></span>` : `<span class="rec"><small>no earlier live trades</small></span>`);
    const body = rows.map((r) => {
      const o = r.open, ex = P.open.has(r.name);
      let h = `<tr class="bk${o ? " open" : ""}" data-n="${esc(r.name)}"><td class="nm"><span class="caret">${ex ? "▾" : "▸"}</span>${esc(r.name)}<small>${r.kind === "account" ? "shadow account" : "book"}</small></td>
        <td>${o ? `${esc(o.k)} ${esc(o.rr)} at ${esc(o.e)} since ${esc(o.i || "")} · <b class="${o.p > 0 ? "up" : o.p < 0 ? "down" : ""}">${sgn(o.p, 1)} pts (${sgn(o.r, 1)} %)</b>` : `<span class="mist">flat</span>`}</td>
        <td class="r">${r.n}</td><td class="r">${r.lost} lost · ${r.won} won</td>
        <td class="r"><b class="${r.pts > 0 ? "up" : r.pts < 0 ? "down" : ""}">${sgn(r.pts, 1)}</b></td><td class="r">${sgn(r.pct, 1)} %</td><td>${recCell(r)}</td></tr>`;
      if (ex) {
        h += (r.trades || []).map((x) => `<tr class="tr"><td>${esc(x.i || "")} → ${esc(x.o || "")}${x.src ? " · from " + esc(x.src) : ""}</td>
          <td>${esc(x.k)} ${esc(x.rr)} · in ${esc(x.e)} · out ${esc(x.x)}</td><td class="r"></td><td class="r">${esc(x.why || "")}</td>
          <td class="r"><b class="${x.p > 0 ? "up" : x.p < 0 ? "down" : ""}">${sgn(x.p, 1)}</b></td><td class="r">${sgn(x.r, 1)} %</td><td></td></tr>`).join("") ||
          `<tr class="tr"><td colspan="7">no closed trade yet today</td></tr>`;
        if (r.n > (r.trades || []).length) h += `<tr class="tr"><td colspan="7">the newest ${(r.trades || []).length} of ${r.n} trades are shown</td></tr>`;
      }
      return h;
    }).join("");
    const btn = (k, lab) => `<button type="button" data-f="${k}" aria-pressed="${P.filter === k}">${lab}</button>`;
    const sc = document.querySelector("#shbody .sh-scroll"), top = sc ? sc.scrollTop : 0;
    $("shbody").innerHTML = `<div class="sh-tools">${btn("all", `All that traded (${(v.rows || []).length})`)}${btn("open", `Holding now (${t.open || 0})`)}${btn("acct", "Shadow accounts")}</div>
      <div class="sh-scroll"><table class="sh-t"><thead><tr><th>Book</th><th>Holding now</th><th class="r">Trades</th><th class="r">Lost · won</th><th class="r">Points</th><th class="r">Sum of %</th>
      <th>Counted record${v.rec_to ? ` to ${esc(v.rec_to)}` : ""}</th></tr></thead><tbody>${body || `<tr><td colspan="7" class="mist">nothing to show for this filter</td></tr>`}</tbody></table></div>
      <p class="ib-foot">"Won" is the share of this book's own earlier live paper trades that closed in profit (${v.rec_days || 0} live days): a count of what happened, not a forecast for the next trade. Every book starts each day with its own paper money and goes all-in.</p>`;
    const sc2 = document.querySelector("#shbody .sh-scroll"); if (sc2) sc2.scrollTop = top;
  }

  document.addEventListener("click", (e) => {
    const b = e.target.closest && e.target.closest("#shbody .sh-tools button");
    if (b) { P.filter = b.dataset.f; P.shSig = ""; renderShadow(P.sh); return; }
    const r = e.target.closest && e.target.closest("#shbody tr.bk");
    if (r) { const n = r.dataset.n; if (P.open.has(n)) P.open.delete(n); else P.open.add(n); P.shSig = ""; renderShadow(P.sh); }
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
      <h3><b>${e.strike} ${e.side}</b> is growing while the index sits still ${oiTag(c.oi)}${c.tight ? `<span class="ph-tag">VERY STILL</span>` : ""}${e.active ? `<span class="ph-now">NOW</span>` : ""}</h3>
      <p class="ph-line">Index is at <b>${f1(c.s)}</b> and has not moved more than <b>${f1(c.rng)}</b> points from here since ${esc(e.cur_then_t)}. Then this ${SIDE[e.side]} cost <b>${f1(c.p0)}</b>; ${c.gap} minutes later it costs <b>${f1(c.p1)}</b>.</p>
      <p class="ph-line">Decay alone puts it at ${f1(c.fair)}. It is <b>${sgn(c.extra)}</b> dearer than that${c.raw != null ? ` (${sgn(c.raw)} against the start of the sit, like for like)` : ""}.</p>
      <div class="ph-split"><span>from the forward <b>${sgn(c.basis)}</b></span><span>from volatility <b>${sgn(c.vol)}</b></span><span>${e.strike} ${other} against decay <b>${c.other == null ? "–" : sgn(c.other)}</b></span></div>
      <p class="ph-line">${e.why ? esc(e.why.charAt(0).toUpperCase() + e.why.slice(1)) + "." : ""} Flagged for ${e.mins} minute${e.mins === 1 ? "" : "s"} since ${esc(e.start)}.</p>
      ${chance(e, c, v)}
      ${oiLine(e, c, rec)}
      <p class="ph-line">Since first flagged (${f1(e.start_px)}): now <b>${f1(e.now_px)}</b> (${sgn(e.since_pct)} %), best ${sgn(e.best_pct)} %, worst ${sgn(e.worst_pct)} %.</p>
      ${recText(rec, e.side, c)}
    </div>`;
    }
    const came = c.exc < 0 ? `dipped ${Math.abs(Math.round(c.exc))} points and came back` : `rose ${Math.abs(Math.round(c.exc))} points and came back`;
    return `<div class="ph-card ${e.side.toLowerCase()}">
      <h3><b>${e.strike} ${e.side}</b> costs more than it did at this level ${oiTag(c.oi)}${e.active ? `<span class="ph-now">NOW</span>` : ""}</h3>
      <p class="ph-line">Index is back at <b>${f1(c.s)}</b>. It was here at ${esc(e.cur_then_t)}, ${came}. Then this ${SIDE[e.side]} cost <b>${f1(c.p0)}</b>; ${c.gap} minutes later it costs <b>${f1(c.p1)}</b>.</p>
      <p class="ph-line">Decay alone puts it at ${f1(c.fair)}. It is <b>${sgn(c.extra)}</b> dearer than that${c.raw != null ? ` (${sgn(c.raw)} against the first visit, like for like)` : ""}.</p>
      <div class="ph-split"><span>from the forward <b>${sgn(c.basis)}</b></span><span>from volatility <b>${sgn(c.vol)}</b></span><span>${e.strike} ${other} against decay <b>${c.other == null ? "–" : sgn(c.other)}</b></span></div>
      <p class="ph-line">${e.why ? esc(e.why.charAt(0).toUpperCase() + e.why.slice(1)) + "." : ""} Dearer than at <b>${c.beats} of ${c.refs}</b> earlier visits to this level in the last hour. Flagged for ${e.mins} minute${e.mins === 1 ? "" : "s"} since ${esc(e.start)}.</p>
      ${chance(e, c, v)}
      ${oiLine(e, c, rec)}
      <p class="ph-line">Since first flagged (${f1(e.start_px)}): now <b>${f1(e.now_px)}</b> (${sgn(e.since_pct)} %), best ${sgn(e.best_pct)} %, worst ${sgn(e.worst_pct)} %.</p>
      ${recText(rec, e.side, c)}
    </div>`;
  }
  function renderHold(v) {
    const box = $("pholdbody"), sec = $("phold"), hint = $("pholdhint");
    if (!box) return;
    if (!v || !v.ok) { return; }
    const sig = JSON.stringify([v.t, v.events && v.events.length, v.events && v.events[0]]);
    if (sig === P.holdSig) return; P.holdSig = sig;
    const ev = v.events || [], act = ev.filter((e) => e.active);
    act.sort((x, y) => ((y.cur || {}).extra || 0) - ((x.cur || {}).extra || 0));      // the strongest first
    sec.classList.toggle("on", act.length > 0);
    if (hint) hint.textContent = `${v.t ? "to " + v.t : ""}${ev.length ? " · " + ev.length + " today" : ""}`;
    let h = "";
    if (act.length) h += `<div class="ph-cards">${act.map((e) => holdCard(e, v.record, v)).join("")}</div>`;
    else h += `<p class="ph-none">Nothing held up right now. Every option near the money is at or below what it cost the last time the index stood here, and none is growing while the index sits.</p>`;
    const old = ev.filter((e) => !e.active);
    if (old.length) {
      h += `<table class="ph-tbl"><thead><tr><th>Flagged</th><th>Kind</th><th>Option</th><th>Index</th><th>Cost there before</th><th>When flagged</th><th>Extra over decay</th><th>Lasted</th><th>Chance of +10 % when flagged</th><th>Open interest</th><th>Now</th><th>Best since</th><th>Worst since</th></tr></thead><tbody>` +
        old.map((e) => `<tr><td>${esc(e.start)}–${esc(e.last)}</td><td>${e.mode === "sat" ? "sat still" : "came back"}</td><td><b>${e.strike} ${e.side}</b></td><td>${f1(e.level)}</td><td>${f1(e.then_px)} at ${esc(e.then_t)}</td><td>${f1(e.start_px)}</td><td>${sgn(e.extra_start)} (peak ${sgn(e.extra_max)})</td><td>${e.mins} min</td><td>${e.prob_start && e.prob_start.win10 ? f1(e.prob_start.win10.p) + " %" : "–"}</td><td class="ph-oitd ${(e.cur || {}).oi || ""}">${e.oi_start ? (e.oi_start === (e.cur || {}).oi ? e.oi_start : e.oi_start + ", then " + ((e.cur || {}).oi || "–")) : "–"}</td>` +
          `<td class="${e.since_pct > 0 ? "up" : e.since_pct < 0 ? "dn" : ""}">${f1(e.now_px)} (${sgn(e.since_pct)} %)</td><td class="up">${sgn(e.best_pct)} %</td><td class="dn">${sgn(e.worst_pct)} %</td></tr>`).join("") + `</tbody></table>`;
    }
    const r = v.rule || {};
    h += `<p class="ph-foot">How it is found: once a minute, the ${r.strikes} strikes nearest the index on each side. The index must be within ${r.tol} points of where it stood ${r.gap_min} to ${r.gap_max} minutes ago, having been at least ${r.away} points away in between. A second kind, "sat still", is the same test when the index never went ${r.away} points away in that time (marked very still inside ${r.tight} points). The option must cost at least ${r.min_dearer || 4} points more than then, like for like, and at least ${r.min_extra} points more than decay allows. "From the forward" means the futures stand higher over the same index (calls dearer, puts cheaper); "from volatility" means both sides are dearer.${v.err ? " Reading error: " + esc(v.err) : ""}</p>`;
    box.innerHTML = h;
  }

  // 10 Dec (owner): the account's trade against every other book, and the counted win chance as that moves.
  function agList(rows) {
    return rows.map((x) => `<li class="${x.acct ? "acct" : ""}${x.held ? " held" : ""}"><b>${esc(x.book)}</b>${x.acct ? ` <span class="ag-tag">account book</span>` : ""} <span>${esc(x.how)}</span></li>`).join("");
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
  function renderAgree(v) {
    const box = $("agreebody"), hint = $("agreehint"), sec = $("agree");
    if (!box || !v || !v.ok) return;
    const sig = JSON.stringify([v.t, v.trade && v.trade.time_in, v.trade && v.trade.open]);
    if (sig === P.agreeSig) return; P.agreeSig = sig;
    const tb = v.table, t = v.trade;
    if (hint) hint.textContent = `${v.t ? "at " + v.t : ""}${tb ? ` · counted on ${tb.n} past trades (${tb.n - tb.won} lost, ${tb.won} won), ${tb.days} days` : " · no counted record yet"}`;
    sec.classList.toggle("on", !!(t && t.open));
    if (!t) { box.innerHTML = `<p class="ph-none">No trade yet today. When the account buys, this panel names the book that gave the trade and lists every other book as agreeing, disagreeing or silent.</p>`; return; }
    const side = t.rr === "CE" ? "call" : "put";
    let h = `<p class="ag-head"><b>${esc(t.book)}</b> gave this trade${t.acct_book ? "" : " (not one of the account's own books)"}: <b>${t.strike} ${esc(t.rr)}</b> bought at ${f1(t.entry)} at ${esc(t.time_in)}. <span class="ag-why">${esc(t.why || "")}</span></p>`;
    if (!t.open) {
      const l = v.last, f = v.first;
      h += `<p class="ph-line">Sold at ${esc(t.time_out)}: <b class="${t.ret_pct > 0 ? "up" : "dn"}">${sgn(t.ret_pct)} %</b>. ${esc(t.reason || "")}</p>`;
      if (f) h += `<p class="ph-line">At the start <b>${f.a}</b> books agreed and <b>${f.d}</b> disagreed (win chance ${f.p == null ? "–" : f1(f.p) + " %"}). At the end <b>${l ? l.a : "–"}</b> agreed and <b>${l ? l.d : "–"}</b> disagreed (${l && l.p != null ? f1(l.p) + " %" : "–"}).</p>`;
      h += agSteps(v.path);
      box.innerHTML = h; return;
    }
    const c = v.chance, f = v.first, ag = v.agree || [], dis = v.disagree || [], sil = v.silent || [];
    const mv = c && f && f.p != null ? c.p - f.p : null;
    h += `<div class="ag-top"><div class="ag-num"><span>Win chance by agreement</span><b>${c ? f1(c.p) + " %" : "–"}</b>` +
      `<i class="${mv > 0 ? "up" : mv < 0 ? "dn" : ""}">${mv == null ? "" : mv === 0 ? "unchanged since entry" : sgn(mv) + " points since entry (" + f1(f.p) + " %)"}</i></div>` +
      `<div class="ag-cnt"><span class="up"><b>${ag.length}</b> agree</span><span class="dn"><b>${dis.length}</b> disagree</span><span><b>${sil.length}</b> silent</span></div>${agPath(v.path)}</div>`;
    if (c) h += `<p class="ph-line">How it is counted: ${esc(c.group)}, ${c.after_s ? Math.round(c.after_s / 60) + (c.after_s < 90 ? " minute" : " minutes") + " into the trade" : "at entry"}. Of <b>${c.n}</b> past trades like that, <b>${c.lost}</b> lost and <b>${c.won}</b> won. All ${c.base_n} past trades together won ${f1(c.base)} %. This is a count of book agreement only; it is not the book's own record or the reach card.</p>`;
    else h += `<p class="ph-line">No counted record yet, so no chance is shown. The lists below are live.</p>`;
    h += `<div class="ag-cols"><div><h4 class="up">Agree: ${side} (${ag.length})</h4><ul>${agList(ag) || "<li>none</li>"}</ul></div>` +
      `<div><h4 class="dn">Disagree: ${side === "call" ? "put" : "call"} (${dis.length})</h4><ul>${agList(dis) || "<li>none</li>"}</ul></div>` +
      `<div><h4>Silent (${sil.length})</h4><p class="ag-sil">${sil.map(esc).join(", ") || "none"}</p></div></div>`;
    h += agSteps(v.path);
    h += `<p class="ph-foot">A book agrees when it holds the same side now, or bought that side in the last ${Math.round((v.recent_s || 600) / 60)} minutes. It disagrees when that is the other side. Otherwise it is silent. Accounts that only copy books and the control books are left out. Many shadow books are close copies of one another, so 30 books agreeing is not 30 separate opinions.</p>`;
    box.innerHTML = h;
  }

  function start() {
    if ($("agree")) get("agree", 1000, renderAgree);            // 10 Dec: about 4 KB, rewritten only when it changes
    if ($("phold")) get("premium_hold", 2000, renderHold);      // 7 Dec, owner: "faster" (was 10 s; the file is about 5 KB)
    if (!$("indc") || !$("shadow")) return;
    get("indicators", 10000, renderInd);
    get("shadow_books", 5000, renderShadow);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
