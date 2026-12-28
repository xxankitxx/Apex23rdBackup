import re
P="D:/ApexOptions/apex/static/panels.js"
s=open(P,encoding="utf8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def cut(a,z,b):
    global s
    i=s.index(a); j=s.index(z,i); s=s[:i]+b+s[j:]
r("""        if(name==='agree'||name==='trade_card')invalidate(name==='agree'?'agree':'tcard','Unable to display this update.');
""","""        if(name==='agree'||name==='trade_card')rest(name==='agree'?'agree':'tcard','failed','This update could not be drawn.');
""")
# ---- helpers + one state for each panel
r("""  // the counted record of one reading turning one way, as a sentence
""","""  // 25 Dec: one place for the day's rules. A late file or a pause never empties a panel: the last picture stays with the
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
  // a file older than this is OLD on the screen, whatever the poll says
  const lateFile = (v, s) => !!(v && Number.isFinite(v.made) && Date.now() / 1000 - v.made > s);
  // a few words on a closed fold's own line: <span data-glance="agree"></span>, placed by index.html
  function glance(name, text) {
    if (typeof document === "undefined" || !document.querySelectorAll) return;
    for (const el of document.querySelectorAll(`[data-glance="${name}"]`)) if (el.textContent !== text) el.textContent = text;
  }
  // a bar split in two or three, with its counts in words beside it: colour is never the only sign
  function split(parts, label) {
    const t = Math.max(1, parts.reduce((a, x) => a + x[0], 0));
    return `<div class="gl-split" role="img" aria-label="${esc(label)}"><div class="gl-words">${parts.map((x) => `<span class="${x[2]}"><b>${x[0]}</b> ${esc(x[1])}</span>`).join("")}</div>` +
      `<div class="gl-bar">${parts.map((x) => `<i class="${x[2]}" style="width:${(100 * x[0] / t).toFixed(1)}%"></i>`).join("")}</div></div>`;
  }

  // the counted record of one reading turning one way, as a sentence
""")
# ---- indicators
cut("    if (invalid || mismatch) {\n","    P.ind = v;\n","""    if (invalid || mismatch) {
      const why = mismatch ? `The minutes in this file do not line up (${v.nb} closed, ${v.hist?.bull?.length ?? 0} in the history). The next good minute replaces it.`
        : v?.ok === false ? "The indicators could not be worked out this minute." : "The first closed minute of the session brings them.";
      const today = !SUF ? new Date().toLocaleDateString("en-CA") : null;
      for (const id of ["indc", "indb"]) if (!panelRest(id, why, why, v?.day || today)) P.indSig = "";
      if (!P.on_indc) glance("ind", "waiting for the first minute");
      return;
    }
""")
r("""    const sig = `${v.day}|${v.nb}|${v.made}`;
""","""    const sig = `${v.day}|${v.nb}|${v.made}`, lateInd = lateFile(v, 200);
    for (const id of ["indc", "indb"]) { panelLive(id, v.day, v.made); if (lateInd) panelRest(id, "The indicator file has stopped renewing."); }
    glance("ind", `${v.count.bull} up · ${v.count.side} flat · ${v.count.bear} down`);
""")
r("""`${v.count.n-v.count.off}/${v.count.n} readings ready · one-minute bars · as of ${esc(v.t)}${stale(v)}`""",
  """`${esc(v.t)}${v.count.off ? ` · ${v.count.off} of ${v.count.n} still filling` : ""}${stale(v)}`""")
r("""`${(v.breaches || []).length ? esc(v.breaches[0].t) + " newest turn" : "no turn yet"} · ${v.n_setups || 0} setups today${stale(v)}`""",
  """`${(v.breaches || []).length} newest turns · ${v.n_setups || 0} setups today${stale(v)}`""")
cut("""    $("indcbody").innerHTML = `
""","    // breaches\n","""    // 25 Dec: the glance is one split bar. The count copies the last ten minutes and does not tell the next ten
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
""")
r("""    $("indbbody").innerHTML = `
      <div class="ib-grid">""","""    const b0 = (v.breaches || [])[0], s0 = (v.setups || [])[0];
    $("indbbody").innerHTML = `
      <div class="gl-line">${b0 ? `<span><small>Newest turn</small><b>${esc(b0.name)}</b> ${chip(b0.to)} ${esc(b0.t)}</span>` : `<span>No reading has turned yet.</span>`}
        ${s0 ? `<span><small>Newest pattern</small><b>${esc(s0.name)}</b> <span class="chip3 ${s0.side === 1 ? "s1" : "s-1"}">${s0.side === 1 ? "CALL SIDE" : "PUT SIDE"}</span> ${esc(s0.t)}</span>` : ""}</div>
      <p class="gl-note">Turns and patterns did no better than chance on past days.</p>
      ${foldMore($("indbbody"), `every turn, every pattern, all ${c.n} readings and how they are counted`, `
      <div class="ib-grid">""")
r("""${s.side === 1 ? "CALL SETUP" : "PUT SETUP"}""","""${s.side === 1 ? "CALL SIDE" : "PUT SIDE"}""")
r("""<summary>All ${c.n} readings, by group</summary>${all}</details>
      ${foldMore($("indbbody"), "how a turn is counted · what is left out", `<p class="ib-foot">""","""<summary>All ${c.n} readings, by group</summary>${all}</details>
      <p class="ib-foot">""")
# ---- shadow books
cut("    if (!v || !v.ok) { if (P.sh)","    const recCell = ","""    if (!v || !v.ok) { panelRest("shadow", "The shadow books' file has not arrived.", "No shadow book has traded yet today."); return; }
    P.sh = v;
    const t = v.total || {};
    panelLive("shadow", v.day, v.made);
    if (lateFile(v, 60)) panelRest("shadow", "The shadow books' file has stopped renewing.");
    $("shhint").textContent = `${v.t || ""}`;
    glance("shadow", `${t.up || 0} up · ${t.down || 0} down`);
    const sig = JSON.stringify([v.rows, P.filter, P.copies, P.liveBooks, [...P.open]]);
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
""")
r("""${esc(r.name)}<small>${r.kind === "account" ? "shadow account" : "book"}</small></td>""",
  """${esc(nameOf(r.name))}${isLive(r) ? `<i class="gl-own">LIVE ACCOUNT'S BOOK</i>` : ""}<small>${r.kind === "account" ? "shadow account" : "book"}${!P.copies && twins.get(r.name).length > 1 ? ` · ${twins.get(r.name).length - 1} more with the same trades` : ""}</small></td>""")
r("""        h += (r.trades || []).map((x) =>""","""        const g = twins.get(r.name);
        if (!P.copies && g.length > 1) h += `<tr class="tr"><td colspan="7">Same trades today: ${g.slice(1).map((x) => esc(nameOf(x.name))).join(" · ")}</td></tr>`;
        h += (r.trades || []).map((x) =>""")
r("""x.src ? " · from " + esc(x.src) : \"\"""","""x.src ? " · from " + esc(nameOf(x.src)) : \"\"""")
r("""    $("shbody").innerHTML = `<div class="sh-tools">${btn("all", `All that traded (${(v.rows || []).length})`)}${btn("open", `Holding now (${t.open || 0})`)}${btn("acct", "Shadow accounts")}</div>
      <div""","""    $("shbody").innerHTML = split([[t.up || 0, "books up", "up"], [t.down || 0, "books down", "down"]], `${t.up || 0} books up, ${t.down || 0} down`) +
      `<p class="gl-note">${groups.size} different sets of trades: many books are copies.</p>` +
      foldMore($("shbody"), `${t.trades || 0} trades, ${t.lost || 0} lost, ${t.won || 0} won · every book`, `<div class="sh-tools">${btn("all", `All that traded (${(v.rows || []).length})`)}${btn("open", `Holding now (${t.open || 0})`)}${btn("acct", "Shadow accounts")}<button type="button" data-copies aria-pressed="${!!P.copies}">${P.copies ? "Hide copies" : "Show copies"}</button></div>
      <div""")
r("""</tbody></table></div>
      ${foldMore($("shbody"), "what “won” means here", `<p class="ib-foot">"Won\"""","""</tbody></table></div>
      <p class="ib-foot">"Won\"""")
r("""which nobody may have been offering.</p>`)}`;
""","""which nobody may have been offering.</p>`);
""")
r("""    if (b) { P.filter = b.dataset.f;""","""    if (b && b.dataset.copies != null) { P.copies = !P.copies; P.shSig = ""; renderShadow(P.sh); return; }
    if (b) { P.filter = b.dataset.f;""")
open(P,"w",encoding="utf8",newline="").write(s)
