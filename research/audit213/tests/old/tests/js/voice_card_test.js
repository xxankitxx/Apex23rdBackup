// 13 Nov: the "What I would do now" card (apex/static/voice.js) renders every voice payload the engine writes
// (fixtures from tests/fixtures/voice/make_payloads.py) without throwing, with the pill, headline and the right body.
//   node tests/js/voice_card_test.js apex/static/voice.js tests/fixtures/voice
const fs = require("fs"), path = require("path"), vm = require("vm");
const [src, dir] = process.argv.slice(2);
const el = { hidden: true, className: "", innerHTML: "", textContent: "" };
const ctx = { $: (id) => (id === "voicecard" ? el : null),
              inr: (x) => (x === null || x === undefined) ? "—" : "Rs " + Math.round(x) };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(src, "utf8") + "\nthis.renderVoice = renderVoice;", ctx);
let n = 0, bad = 0;
const want = { waiting: ["WAIT", "I am flat"], armed: ["GET READY", "pullback"], zone: ["READY TO BUY", "turn back"],
               impulse: ["WATCHING THE IMPULSE", "impulse"], holding: ["IN A TRADE", "v-ladder"],
               // 15 Nov (review): an old price is dimmed, labelled, and never under a confident pill
               holding_stale: ["IN A TRADE · OLD PRICE", "v-ladder stale", "an old price (120 s)"],
               holding_gap: ["IN A TRADE · OLD PRICE", "v-ladder stale", "The data has a gap"] };
for (const f of fs.readdirSync(dir).filter(f => f.endsWith(".json") && !f.startsWith("stand"))) {
  const v = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
  const k = f.replace(".json", "");
  try {
    ctx.renderVoice({ voice: v });
    const h = el.innerHTML;
    for (const w of want[k] || []) if (!h.includes(w)) { bad++; console.log(`FAIL ${k}: missing "${w}"`); }
    if (el.hidden || !h.includes("What I would do now") || h.includes("undefined") || h.includes("NaN")) { bad++; console.log(`FAIL ${k}: bad render`); }
    if (k.startsWith("holding_") && !el.className.includes("v-wait")) { bad++; console.log(`FAIL ${k}: an old price under a confident pill`); }
    if (k === "holding" && (h.includes("OLD PRICE") || h.includes("v-ladder stale"))) { bad++; console.log("FAIL holding: a fresh price marked old"); }
    n++;
  } catch (e) { bad++; console.log(`FAIL ${k}: ${e.message}`); }
}
// 24 Dec: the pair account. Its prose shows once, and a count taken on the Leader says whose it is.
{
  const v = JSON.parse(fs.readFileSync(path.join(dir, "holding.json"), "utf8")), says = "This is Opening range's trade, held for 10 minutes.";
  v.lines = []; v.commentary = says;
  v.avwap = { hi: 25010, lo: 24890, px: 25038, hi_px: 25100, lo_px: 24800, hi_at: "a", lo_at: "b", band_pts: 40, record: [] };
  v.hold.cond = { state: "FAVOUR", readings: [{ dir: 1, name: "n", text: "t" }], record: { days: 36, n: 80, lost_pct: 51, all_lost_pct: 57, after: 1.1, fell_pct: 49 } };
  const draw = (policy, band) => { Object.assign(v.avwap, band ? { side: "CE", band: "near", gap_in: 22, anchor: "high", band_text: "near" } : { side: null, band: null });
    ctx.renderVoice({ voice: v, conductor: { policy } }); return el.innerHTML; };
  for (const band of [false, true]) {
    const p = draw("pair", band), o = draw("summit", band);
    if (p.split(says).length !== 2) { bad++; console.log("FAIL pair: the prose must show once"); }
    if (p.includes("v-commentary") || p.includes("shadow account") || /leader's/.test(p)) { bad++; console.log("FAIL pair: old wording"); }
    if (p.split("Counted on the Leader book, which this account does not follow").length !== 3) { bad++; console.log("FAIL pair: both counts must name the Leader book"); }
    if (o.includes("does not follow") || !o.includes("Counted on the leader's trades") || !o.includes("v-commentary") || o.includes("v-prose")) { bad++; console.log("FAIL other policies must not change"); }
  }
  n++;
}
// 25 Dec: the card never leaves the page. Another trade's words are taken away; the same trade's stay.
ctx.renderVoice({ pos: { key: "K", t_in: 1 } });
if (el.hidden || !el.innerHTML.includes("Waiting for the account")) { bad++; console.log("FAIL: no voice should leave a waiting line"); }
console.log(`${n} payloads rendered, ${bad} failures`);
if (bad) process.exit(1);
// 13 Nov: the stand banner (labStand) on a stand payload and on a Lab that is still warming up
{
  const st = { className: "", innerHTML: "" };
  ctx.$ = (id) => (id === "labstand" ? st : id === "voicecard" ? el : null);
  vm.runInContext("this.labStand = labStand;", ctx);
  const p = JSON.parse(fs.readFileSync(path.join(dir, "stand_payload.json"), "utf8"));
  let b = 0;
  ctx.labStand(p);
  for (const w of ["MY STAND", "BULLISH", "+64", "HOW THE MARKET IS BEHAVING", "BANKNIFTY", "HOW SURE I AM", "50 %", "st-fact pro", "st-fact con"])
    if (!st.innerHTML.includes(w)) { b++; console.log(`FAIL stand: missing "${w}"`); }
  if (!st.className.includes("st-bull")) { b++; console.log("FAIL stand: class"); }
  ctx.labStand({ stand: { ok: false, why: "needs 20 minutes of futures quotes" } });
  if (!st.innerHTML.includes("needs 20 minutes")) { b++; console.log("FAIL stand: warming text"); }
  ctx.labStand(null);
  if (!st.innerHTML.includes("waiting")) { b++; console.log("FAIL stand: null payload"); }
  console.log(`stand banner checks: ${b} failures`);
  if (b) process.exit(1);
}
