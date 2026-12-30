// 30 Dec: the Memory break panel draws both books, an old day, and unsafe text. node tests/memory_break_30dec.cjs
const fs = require("fs"), path = require("path"), vm = require("vm"), assert = require("assert");
const el = () => ({ innerHTML: "", textContent: "" }), nodes = { membody: el(), memory: el() }, g = el(); let state = null;
const ctx = { window: { PanelState: { set: (_, s) => { state = s; } } }, document: { getElementById: (i) => nodes[i], querySelector: () => g }, location: { port: "" }, console };
vm.runInNewContext(fs.readFileSync(path.join(__dirname, "../apex/static/memory-break.js"), "utf8"), ctx);
const now = Date.parse("2026-12-31T05:00:00Z") / 1000, rec = { since: "2026-12-17", sessions: 10, trades: 1, lost: 1, won: 0, avg: -12.1 };
const v = { ok: true, day: "2026-12-31", made: now - 20, books: [
  { book: "mem_brk", label: "First five minutes", state: "done", levels: 0, near: [], trades: [], last: { t: "09:20", note: "no contract closed <b>over</b>" }, record: rec },
  { book: "mem_day", label: "All day", state: "armed", levels: 1, near: [{ strike: 25000, rr: "PE", px: 80, trigger: 110, away: 37.5 }], trades: [{ strike: 25100, rr: "CE", entry: 100, exit: 90, ret: -10.3 }], record: { since: null, sessions: 1, trades: 0 } }] };
ctx.window.MemoryBreak.draw(v, now);
const h = nodes.membody.innerHTML; let n = 0; const ok = (c, m) => { assert(c, m); n++; };
ok(state === "live", "live"); ok(h.includes("ARMED") && h.includes("DONE TODAY"), "states"); ok(h.includes("25000 put") && h.includes("110.00"), "level");
ok(h.includes("1 lost, 0 won"), "losses first"); ok(h.includes("no trade yet"), "empty record"); ok(h.includes("&lt;b&gt;"), "escaped"); ok(g.textContent === "done today · armed", "fold line");
ctx.window.MemoryBreak.draw({ ...v, day: "2026-12-30" }, now); ok(state === "old" && nodes.membody.innerHTML.includes("last session 2026-12-30"), "yesterday is dated");
ctx.window.MemoryBreak.draw(null, now); ok(state === "waiting", "no file");
console.log(n + " checks passed");
