// 30 Dec: the Memory break panel (apex/engine/mempanel.py writes the file once a minute). Display only.
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id), num = Number.isFinite;
  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const WORD = { armed: "ARMED", holding: "HOLDING", done: "DONE TODAY", none: "NO LEVEL", waiting: "WAITING" };
  const px = (v) => (num(v) ? v.toFixed(2) : "–"), pct = (v) => (num(v) ? (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(1) + " %" : "–");
  const plain = (t) => String(t || "").replace(/^COUNCIL /, "");
  function card(b) {
    const r = b.record || {}, n = (b.near || [])[0];
    const near = n ? `<b>${esc(n.strike)} ${n.rr === "CE" ? "call" : "put"}</b> at ${px(n.px)}, buys near ${px(n.trigger)} <em>(${pct(n.away)} away)</em>` : "no contract near a level";
    const h = b.hold ? `<p class="mb-line">Holding <b>${esc(b.hold.strike)} ${b.hold.rr === "CE" ? "call" : "put"}</b> from ${px(b.hold.entry)}</p>` : "";
    const t = (b.trades || []).map((x) => `<p class="mb-line ${x.ret > 0 ? "up" : "down"}">${esc(x.strike)} ${x.rr === "CE" ? "call" : "put"} ${px(x.entry)} to ${px(x.exit)} <b>${pct(x.ret)}</b></p>`).join("");
    const rec = !b.record ? "the record could not be read this minute" : r.trades ? `${r.lost} lost, ${r.won} won · average ${pct(r.avg)}` : "no trade yet";
    return `<div class="mb-card"><div class="mb-top"><h3>${esc(b.label)}</h3><b class="mb-state" data-s="${esc(b.state)}">${WORD[b.state] || "–"}</b></div>` +
      `<p class="mb-line">${b.levels} fall top${b.levels === 1 ? "" : "s"} watched · ${near}</p>${h}${t || '<p class="mb-line">No trade today.</p>'}` +
      (b.last ? `<p class="mb-line mb-note">${esc(b.last.t)} ${esc(plain(b.last.note))}</p>` : "") +
      `<p class="mb-line mb-rec">Since ${esc(r.since || "today")} (${r.sessions || 0} sessions): ${rec}</p></div>`;
  }
  function draw(v, now = Date.now() / 1000) {
    const box = $("membody"), panel = $("memory"), g = document.querySelector('[data-glance="memory"]');
    if (!box) return;
    if (!v || !v.ok || !Array.isArray(v.books)) { window.PanelState?.set(panel, "waiting", { why: "The engine writes this once a minute." }); return; }
    const today = new Date((now + 19800) * 1000).toISOString().slice(0, 10), old = v.day !== today || now - v.made > 200;
    window.PanelState?.set(panel, old ? "old" : "live", { id: v.day, at: v.made, max: 1e9 });
    box.innerHTML = `<div class="mb-two">${v.books.map(card).join("").replaceAll("No trade today.", v.day !== today ? "No trade that day." : "No trade today.")}</div><p class="mb-line mb-foot">Paper only${v.day !== today ? " · last session " + esc(v.day) : ""}. On 49 recorded days the all-day version lost 67 of 193 trades, with its exit picked on those same days.</p>`;
    if (g) g.textContent = v.day !== today ? "last session" : (now - v.made > 200 ? "old · " : "") + v.books.map((b) => (WORD[b.state] || "–").toLowerCase()).join(" · ");
  }
  const suffix = () => (location.port && location.port !== "8780" ? "_" + location.port : "");
  let last = null;                                         // one failed read keeps the last answer; draw() itself marks an old one
  async function poll() {
    if (document.hidden) return;
    try { const r = await fetch(`/static/live/memory_break${suffix()}.json?t=${Date.now()}`, { cache: "no-store" }); if (r.ok) last = await r.json(); } catch { /* the last answer stands */ }
    draw(last);
  }
  window.MemoryBreak = Object.freeze({ draw });
  if (typeof fetch === "function" && $("membody")) { poll(); setInterval(poll, 15000); }
})();
