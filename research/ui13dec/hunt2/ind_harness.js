// feeds apex/static/panels.js (read only) one indicators payload after another through a stub DOM
const fs = require("fs"), path = require("path"), vm = require("vm");
const root = path.resolve(__dirname, "../../..");
const src = fs.readFileSync(path.join(root, "apex/static/panels.js"), "utf8");
function run(payloads, port) {
  const els = {};
  const el = (id) => (els[id] = els[id] || { id, innerHTML: "", hidden: false, textContent: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, querySelector() { return null; }, querySelectorAll() { return []; }, addEventListener() {}, dataset: {}, style: {} });
  let k = 0; const warns = [];
  const ctx = {
    document: { getElementById: (id) => (["indc", "shadow", "indchint", "indbhint", "indcbody", "indbbody"].includes(id) ? el(id) : null), querySelector: () => null, readyState: "complete", visibilityState: "visible", addEventListener() {} },
    location: { port: String(port || 8780) }, console: { warn: (...a) => warns.push(a.map(String).join(" ")), log: console.log, error: console.error },
    AbortController, Date, Math, isFinite, Number, String, Set, Map, JSON, Promise, Object, Array,
    setTimeout: (fn, ms) => { if (ms === 10000 && k < payloads.length) setImmediate(fn); return 0; }, clearTimeout() {},
    fetch: (url) => { if (!/\/indicators/.test(url)) return Promise.resolve({ ok: false }); ctx.lastUrl = url; const p = payloads[k++]; if (p === "throw") return Promise.reject(new Error("net")); if (p === 404) return Promise.resolve({ ok: false, status: 404, json: () => Promise.reject(new Error("x")) }); return Promise.resolve({ ok: true, json: () => Promise.resolve(JSON.parse(JSON.stringify(p))) }); },
  };
  vm.createContext(ctx); vm.runInContext(src, ctx);
  return new Promise((res) => setTimeout(() => res({ els, warns, url: ctx.lastUrl }), 300));
}
const strip = (h) => h.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
const bad = (h) => (h.match(/.{0,60}(undefined|NaN|\bnull\b|Infinity|\[object).{0,40}/g) || []).slice(0, 6);
module.exports = { run, strip, bad, root };
if (require.main === module) (async () => {
  const L = (f) => JSON.parse(fs.readFileSync(f, "utf8"));
  const live = path.join(root, "apex/static/live");
  const cases = {
    real_8792: [L(path.join(live, "indicators_8792.json"))],
    real_live_11dec: [L(path.join(live, "indicators.json"))],
    nb1: [L(path.join(__dirname, "view_nb1.json"))], nb2: [L(path.join(__dirname, "view_nb2.json"))], nb30: [L(path.join(__dirname, "view_nb30.json"))],
    first_404: [404, 404], not_ok: [{ ok: false }], good_then_404: [L(path.join(live, "indicators.json")), 404], good_then_throw: [L(path.join(live, "indicators.json")), "throw"],
  };
  const m = L(path.join(live, "indicators_8792.json"));
  const c1 = JSON.parse(JSON.stringify(m)); delete c1.cats; delete c1.left_out; delete c1.rows; delete c1.hist; delete c1.breaches; delete c1.setups; c1.phase = null; cases.missing_lists = [c1];
  const c2 = JSON.parse(JSON.stringify(m)); delete c2.count; cases.no_count = [c2];
  const c3 = JSON.parse(JSON.stringify(m)); c3.phase.scores[0].v = null; c3.phase.composite = null; c3.phase.since = null; c3.phase.trail = []; c3.count.net = null; cases.phase_nulls = [c3];
  for (const [name, pl] of Object.entries(cases)) {
    const r = await run(pl, name === "real_8792" ? 8792 : 8780);
    const c = strip(r.els.indcbody ? r.els.indcbody.innerHTML : ""), b = r.els.indbbody ? r.els.indbbody.innerHTML : "";
    console.log("=== " + name, "| url", (r.url || "").replace(/\?.*/, ""));
    console.log(" hint:", strip((r.els.indchint || {}).innerHTML || ""), "||", strip((r.els.indbhint || {}).innerHTML || ""));
    console.log(" body:", c.slice(0, 420));
    console.log(" rows:", (b.match(/class="ib-row"/g) || []).length, "breach li:", (b.match(/<li class="to/g) || []).length, "bad c:", bad(r.els.indcbody ? r.els.indcbody.innerHTML : ""), "bad b:", bad(b), "warns:", r.warns);
  }
})();
