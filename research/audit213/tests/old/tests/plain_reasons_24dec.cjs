// The closed-trade reasons and the flat reasons of the live pair, in plain words (app.js plainWhy, plainFlat).
const fs = require("fs"), path = require("path"), vm = require("vm"), assert = require("assert");
const src = fs.readFileSync(path.join(__dirname, "../apex/static/app.js"), "utf8").replace(/\r\n/g, "\n");
const cut = (a, b) => { const i = src.indexOf(a); assert(i >= 0, a); return src.slice(i, src.indexOf(b, i) + b.length); };
const cx = {}; vm.createContext(cx);
vm.runInContext('const councilWhy = () => null;\n' + cut("const REF_BOOK = ", "};") + "\n" + cut("const plainFlat = ", "; };") + "\n" +
  cut("const plainWhy = ", '\n') + "\nthis.f = plainFlat; this.w = plainWhy;", cx);
const W = { "STOP (premium -10.1 %)": "Stop loss · 10.1 % under the entry", "STOP (premium -10.4 %, hard stop -10 %)": "Stop loss · 10.4 % under the entry",
  "TARGET (premium +21.4 %)": "Target reached · 21.4 % over the entry", "TIME (max hold 30 min)": "Time limit · held 30 minutes",
  "TIME (15:00 flatten)": "15:00 close", "LOCK (184.05 fell 10.3 % from best 205.10; armed +18 % at 10:06:25)": "Profit lock · 10.3 % off the best 205.10",
  "FLOOR (+3 % after +10 %)": "Profit floor · fell back to 3 % after 10 %", STOP: "Stop loss", "": "" };
for (const [k, v] of Object.entries(W)) assert.strictEqual(cx.w(k), v);
const F = { "": "Flat, no signal qualifies yet", "flat: no eligible trigger": "Flat, no signal qualifies yet", "flat: data blackout": "Flat, prices are stopped or just back",
  "flat: spot_orb45 entry lapsed: spread": "Flat, Opening range: entry lapsed: spread", "flat: premium ₹90.0 unaffordable": "Flat, premium ₹90.0 unaffordable" };
for (const [k, v] of Object.entries(F)) assert.strictEqual(cx.f(k), v);
console.log("plain reasons ok");
