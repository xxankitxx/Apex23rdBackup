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
  function tcChance(hl) {
    const ch = hl.chance, run = hl.run && hl.run.n ? hl.run : null, live = !!(ch && ch.k10 != null);
    const won = run ? run.small + run.ran : 0;
    return { live, run,
      k: live ? Math.min(10, Math.max(0, Math.round(ch.k10))) : run ? tcIn10(won, run.n) : null,
      p: live && ch.p != null && isFinite(ch.p) ? Math.min(100, Math.max(0, ch.p)) : run ? 100 * won / run.n : null };
  }

  function tcDial(hl, c) {
    const pt = (deg) => { const a = Math.PI * (1 - deg / 180); return `${(126 + 100 * Math.cos(a)).toFixed(1)} ${(126 - 100 * Math.sin(a)).toFixed(1)}`; };
    let segs = "";
    for (let i = 0; i < 10; i++) segs += `<path class="tc-seg${c.k != null && i < c.k ? " on" : ""}" style="transition-delay:${i * 30}ms" d="M${pt(i * 18 + 1.3)} A100 100 0 0 1 ${pt(i * 18 + 16.7)}"/>`;
    const tone = c.k == null ? "" : c.k <= 3 ? " t-lo" : c.k <= 6 ? " t-mid" : " t-hi";
    const words = c.live ? (hl.chance.words && hl.chance.words.split(/\s+/).length <= 6 ? hl.chance.words : "ended in profit from here")
      : c.run ? (c.run.counted ? "the book's own counted record" : "all four books' counted record") : "no counted record yet";
    let chips = "";
    if (c.live && hl.gain_pct != null) chips += `<span class="tc-chip">now <b>${tcS(hl.gain_pct, 1)} %</b></span>`;
    if (c.live && hl.held_min != null) chips += `<span class="tc-chip">held <b>${tcN(hl.held_min)} min</b></span>`;
    if (c.live && hl.band) chips += `<span class="tc-chip" title="On days the table had not seen: when it said ${esc(hl.band.lo)} to ${esc(hl.band.hi)} in 100, ${tcN(hl.band.happened)} in 100 ended in profit (${tcN(hl.band.n)} readings).">checked on unseen days <b>${tcN(hl.band.happened)} in 100</b></span>`;
    if (!c.live && c.run) chips += `<span class="tc-chip">in-trade count starts at <b>1 min</b></span>`;
    return `<div class="tc-box tc-dial${tone}" title="${esc(hl.big || "")}">` +
      `<span class="tc-cap">Chance of ending in profit · ${c.live ? "now" : "at entry"}</span>` +
      `<svg class="tc-gauge" viewBox="0 0 252 142" role="img" aria-label="${c.k == null ? "No counted record" : "About " + c.k + " in 10 ended in profit"}">${segs}` +
      (c.p == null ? "" : `<line class="tc-pin" x1="4" y1="126" x2="13" y2="126" style="transform:rotate(${(c.p * 1.8).toFixed(1)}deg)"/>`) +
      `<text class="tc-end" x="26" y="140" text-anchor="middle">0</text><text class="tc-end" x="226" y="140" text-anchor="middle">10</text>` +
      `<text x="126" y="120" text-anchor="middle"><tspan class="tc-k">${c.k == null ? "–" : c.k}</tspan><tspan class="tc-u" dx="8">in 10</tspan></text></svg>` +
      `<div class="tc-book">${esc(hl.book || "This book")}</div><div class="tc-line">${esc(words)}</div>` +
      (chips ? `<div class="tc-chips">${chips}</div>` : "") + `</div>`;
  }

  const tcCols = (run) => [run.lost, run.small, run.ran].map((n) => `minmax(84px, ${Math.max(n, 0.001)}fr)`).join(" ");
  function tcOutcome(hl, c) {
    const run = c.run;
    if (!run) return `<div class="tc-box tc-out"><span class="tc-cap">How its trades ended</span><p class="tc-none">No counted record for this book yet.</p></div>`;
    const cols = tcCols(run), who = run.counted ? esc(hl.book) + "'s" : "the account's";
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
        `<div class="tc-nm"><b title="${esc(b.name || "")}">${esc(b.label || b.name || "")}${b.is_source ? '<i class="tc-src">this trade</i>' : ""}</b>` +
        `<span>${b.trades ? `${b.trades} trade${b.trades === 1 ? "" : "s"} · ${lost} lost, ${b.won || 0} won` : "no closed trade yet"}</span></div>` +
        `<div class="tc-pl ${d > 0 ? "up" : d < 0 ? "down" : ""}">${tcS(d, 1)} %<small>today</small></div>` +
        `<div class="tc-st ${st}"><b>${st === "with" ? "WITH YOU" : st === "against" ? "AGAINST" : "FLAT"}</b><span>${det}</span></div></div>`;
    });
    return `<div title="${esc(note)}"><div class="tc-row"><span class="tc-cap">Today's top three books</span>` +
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
    return `<div title="${esc(v.summary || "")}"><div class="tc-row"><span class="tc-cap">Five desks · a light is on only when the record differs</span>` +
      `<span><b>${differ}</b> of ${all} readings differ from the usual record</span></div><div class="tc-desks">${h}</div></div>`;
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
  function tcFold(v) {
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
    return `<details class="tc-fold"${P.tcOpen ? " open" : ""}><summary>${n ? `Details: all ${n} readings and the small print` : "Details: the small print"}</summary>` +
      (n ? `<div class="tc-tbl"><div class="tc-tr h"><div>Reading</div><div>Now</div><div>State at entry</div><div>To 20 Nov</div><div>After 20 Nov</div><div>Against usual</div></div>${rows}</div>` : "") +
      `<ul class="tc-fine">${fine.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></details>`;
  }

  function renderCard(v) {
    const sec = $("tcard"), box = $("tcardbody"), hint = $("tcardhint"), sub = $("tcardsub");
    if (!sec || !box) return;
    if (!v || !v.ok || !v.held) { if (v && v.ok && !sec.hidden) { sec.hidden = true; P.tcSig = ""; P.tcWas = null; P.tcLast = null; } return; }
    sec.hidden = false; P.tcLast = v;
    if (!P.tcRz) {                                        // the ruler is drawn to the width it has: draw again when that changes
      P.tcRz = true;
      window.addEventListener("resize", () => { clearTimeout(P.tcRzT); P.tcRzT = setTimeout(() => { if (P.tcLast) renderCard(P.tcLast); }, 150); });
    }
    const sig = box.clientWidth + JSON.stringify(v);   // drawn again only when the data or the width changed if (sig === P.tcSig) return; P.tcSig = sig;
    const t = v.trade || {}, hl = v.headline || {}, c = tcChance(hl);
    if (sub) sub.textContent = "counted records of past trades · not advice";
    if (hint) hint.textContent = `${hl.book || ""} · ${t.strike || ""} ${t.side === "CE" ? "call" : t.side === "PE" ? "put" : ""} · paid ₹${tcN(t.entry, 2)} at ${t.time_in || "–"}` + (v.t ? ` · desks as of ${v.t}` : "");
    let h = `<div class="tc-top">${tcDial(hl, c)}${tcOutcome(hl, c)}</div>` + tcLeaders(v);
    h += v.ready ? tcDesks(v) + tcRulerBox(v.ruler) : `<div class="tc-wait">${esc(v.why || "The desks are waiting for their first reading.")}</div>`;
    box.innerHTML = h + tcFold(v);
    const rl = box.querySelector(".tc-rl"); if (rl && v.ruler) tcRulerDraw(rl, v.ruler);
    const fold = box.querySelector(".tc-fold"); if (fold) fold.addEventListener("toggle", () => { P.tcOpen = fold.open; });
    // a changed value moves from where it stood: the dial's steps, its pin and the bar's three parts
    const now = { k: c.k, p: c.p, cols: c.run ? tcCols(c.run) : "" }, was = P.tcWas; P.tcWas = now;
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
