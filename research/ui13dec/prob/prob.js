// ── 13 Dec: the probability block of the position band, redrawn (owner: "the probability calculations are
// not being displayed aesthetically"). Display only: nothing here is read for a decision.
//
// HOW TO PORT INTO apex/static/app.js (line numbers as the file stood on 13 Dec, 2,438 lines, CRLF):
//
//   A. lines 206-231  the comment above winBadge, winBadge(), winLine(), updateLiveHold() and its
//                     `setInterval(updateLiveHold, 1000);`
//        -> replace with PART A of this file. `liveHoldBase` / `liveHoldSince` (lines 204-205) stay.
//
//   B. lines 734-786  inside bandTemplate(): from the comment "29 Nov (docs/118): with a reach card the three
//                     chips are the card's own" through the closing backtick of `const hudHtml = ...;`
//                     (the consts ck, cvChip3, c10, c20, c30, needPts and hudHtml)
//        -> replace with the single line:      const hudHtml = probHud(p);
//           and paste PART B of this file above `function bandTemplate`. Lines 730-732 (cv, ex, ls) stay:
//           `ex` is still read by explHtml; cv and ls become unused there and may be deleted.
//
//   C. line 861       in bindBand(), the id list
//        -> add:  "hudgauge", "hudarc", "hudneedle", "hudwinp", "hudpnone", "hudclock", "hudclockbar",
//                 "huddist", "huddfill", "huddnow", "huddtxt"
//
//   D. line 952       in renderPos(), directly after `const rl = renderRail(s, p);`
//        -> add the line:      probTrack(s, p);
//
// Every element id the old block had is still there, on the element that now carries the same figure:
//   hudbadge (read out, not drawn)  huddirective + hudguidance (inside the fold)  hudp10 (touches +10 %)
//   hudp20 (target first)  hudp30 (stop first: chip index 2, as before)  hudpeak (points to the target)
//   hudwin (what the live chance was counted on)  hudlivetag  hudlivemsg  hudratchetmap  stepsl stepcushion
//   stepbe steprunner (from ratchetMapHtml, untouched).
// Every field the old block read is still read: pos.win_chance {p, band, book_n, book_won} and now also
//   {p_show, source, book_p, trades, days, brier, brier_flat}; pos.conviction {badge_class, badge, score, chips,
//   chips_checked {chips, n, days, note}, p_10, p_20, p_30, probability_status, reach.need, reach.p,
//   reach.p_stop_first, reach.p_clock, reach.minutes, premium_plan.required_underlying_points, directive,
//   guidance_detail, holding_horizon, trail_elasticity}; pos.live_status; and for the distance track
//   pos.dir, pos.rr, pos.spot_in, pos.fut_in, pos.spot_now.

// ═══ PART A ══════════════════════════════════════════════════════════════════════════════════════════════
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
  if (winShown(w) === null) return "No count exists for this book: the table covers the account's four books only.";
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
  if (E.hudwin) E.hudwin.innerHTML = v === null ? `<span class="pr-basis">Not counted for this book: the table covers the account's four books</span>` : winLine(w);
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

// ═══ PART B ══════════════════════════════════════════════════════════════════════════════════════════════
// The race, set at entry: [label, chance in 100] for touch, target first, stop first. Where the counted correction
// exists (chips_checked, docs/130) the corrected chance is the one shown, as before; the card's own figures go to the
// tooltip and the fold. "Neither" is what is left of 100.
function prRace(cv) {
  const raw = cv.chips, ck = cv.chips_checked && cv.chips_checked.chips;
  if (!raw || raw.length !== 3) return null;
  const c = (i) => (ck && ck[i]) ? ck[i] : raw[i];
  const touch = c(0), tgt = c(1), stop = c(2);
  if (nil(tgt[1]) || nil(stop[1])) return null;
  const s = clamp(Number(stop[1]), 0, 100), t = clamp(Number(tgt[1]), 0, 100);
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
        <div class="hud-win" id="hudwin">${v === null ? `<span class="pr-basis">Not counted for this book: the table covers the account's four books</span>` : winLine(w)}</div>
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
    raceHtml = `<p class="pr-none">No counted odds for this entry: the card needs the entry price, the option's readings and 30 minutes of Nifty history.</p>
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
