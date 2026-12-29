// 29 Dec, owner: a CE bought plays "Call utha", a PE bought plays "Put utha"; anything else keeps the plain entry sound.
const fs = require("fs"), path = require("path"), assert = require("assert");
const src = fs.readFileSync(path.join(__dirname, "..", "apex", "static", "app.js"), "utf8");
const cut = (from, to) => { const a = src.indexOf(from); assert(a >= 0, from); const b = src.indexOf(to, a); assert(b > a, to); return src.slice(a, b); };
let n = 0; const ok = (name, f) => { f(); n++; console.log("PASS", name); };

const entryCue = new Function(cut("function entryCue(text) {", "function tapeSound(s) {") + "; return entryCue;")();
ok("entry line with CE picks the call sound", () => {
  assert.strictEqual(entryCue("BUY 2 lots NIFTY 25300 CE (2026-12-29) @ 101.50 · pullback · via apex_edge"), "entryCE");
  assert.strictEqual(entryCue("BUY 12 lots NIFTY 25350.5 CE (x) @ 9.05"), "entryCE");
});
ok("entry line with PE picks the put sound", () => assert.strictEqual(entryCue("BUY 3 lots NIFTY 25350 PE (2026-12-29) @ 88.00 · ORB"), "entryPE"));
ok("no side, or a side word elsewhere, keeps the plain sound", () => {
  for (const t of ["", null, undefined, "BUY 1 lot NIFTY FUT @ 25300", "entered · PE side done", "BUY NIFTY 25300 PEX"]) assert.strictEqual(entryCue(t), "entry");
});

// the alarm player: side file when loaded, else the plain entry file, else nothing (the synth cue then plays)
const mk = () => {
  const played = []; const win = {};
  const ctx = { currentTime: 10, destination: {}, createBufferSource: () => ({ connect() { }, start(t) { played.push({ buf: this.buffer, t }); } }), createGain: () => ({ gain: {}, connect() { } }) };
  const body = cut("const ALARM = {", "SFX.entryCE");
  const api = new Function("audioCtx", "window", "fetch", body + "; return { ALARM, alarmBuf, playAlarm, loadAlarms };")(() => ctx, win, () => new Promise(() => { }));
  return { ...api, played, win };
};
ok("the two files are listed and exist, with their engine copies", () => {
  const { ALARM } = mk();
  assert.strictEqual(ALARM.entryCE, "/static/sounds/call_utha.mp3"); assert.strictEqual(ALARM.entryPE, "/static/sounds/put_utha.mp3");
  for (const f of ["call_utha.mp3", "put_utha.mp3", "call_utha.wav", "put_utha.wav", "trade_bell_voice.mp3"])
    assert(fs.statSync(path.join(__dirname, "..", "apex", "static", "sounds", f)).size > 50000, f);
});
ok("loadAlarms asks for all four files once", () => {
  const { alarmBuf, loadAlarms } = mk(); loadAlarms(); loadAlarms();
  assert.deepStrictEqual(Object.keys(alarmBuf).sort(), ["entry", "entryCE", "entryPE", "premium", "stoploss"]);
});
ok("a loaded side file plays, at the delay asked", () => {
  const m = mk(); m.alarmBuf.entryCE = { duration: 4.9, id: "ce" }; m.alarmBuf.entryPE = { duration: 4.7, id: "pe" }; m.alarmBuf.entry = { duration: 3.9, id: "plain" };
  assert.strictEqual(m.playAlarm("entryCE", 0), true); assert.strictEqual(m.playAlarm("entryPE", 5100), true);
  assert.deepStrictEqual(m.played.map(p => p.buf.id), ["ce", "pe"]); assert(Math.abs(m.played[1].t - 15.1) < 1e-9);
  assert.strictEqual(m.win.__lastAlarm.kind, "entryPE");
});
ok("side file still loading or failed: the plain entry alarm plays instead", () => {
  const m = mk(); m.alarmBuf.entry = { duration: 3.9, id: "plain" }; m.alarmBuf.entryCE = "loading"; m.alarmBuf.entryPE = null;
  assert.strictEqual(m.playAlarm("entryCE"), true); assert.strictEqual(m.playAlarm("entryPE"), true);
  assert.deepStrictEqual(m.played.map(p => p.buf.id), ["plain", "plain"]);
});
ok("nothing loaded: returns false so the synth cue plays; premium never borrows the entry file", () => {
  const m = mk(); assert.strictEqual(m.playAlarm("entryCE"), false);
  m.alarmBuf.entry = { duration: 3.9 }; assert.strictEqual(m.playAlarm("premium"), false); assert.strictEqual(m.played.length, 0);
});
ok("the tape hands the side cue to the sound and keeps 'entry' for the banner; synth fallbacks exist", () => {
  assert(src.includes('const cue = kind === "flat" || kind === "unknown" ? "ui" : kind === "entry" ? entryCue(e.x) : kind === "loss" && stopLossExit(e.x) ? "stoploss" : kind;'));
  assert(src.includes("sfx(cue, at);"));
  assert(src.includes("tradeFlash(e, kind)")); assert(src.includes("SFX.entryCE = SFX.entryPE = () => SFX.entry();"));
  assert(/kind === "entry" \? 5100/.test(src));
});
// ---- the stop-loss line: the owner's chosen clip on a loss taken by the stop-loss itself ----
const stopLossExit = new Function(cut("function stopLossExit(text) {", "function tapeSound(s) {") + "; return stopLossExit;")();
const exitCue = new Function(cut("function exitCue(x) {", "// 29 Dec (owner): a call bought") + "; return exitCue;")();
const line = (reason, acct) => `PE 25350 3 lots · 88.00 → 79.10 = -8.90 pts / ₹-1,736 (rule price, before charges) · ${reason} · via spot_orb45 · account after charges ${acct} (order book) · capital ₹98,100`;
ok("stop-loss exits are recognised, trails, locks, stalls and time exits are not", () => {
  for (const r of ["STOP (premium -10.3 %)", "STOP (premium -10.0 %, hard stop -10 %)", "STOP (impulse origin 25650.2)", "COUNCIL SL", "STOP"]) assert.strictEqual(stopLossExit(line(r, "₹-2,010.50")), true, r);
  for (const r of ["TRAIL (locked 4 % at 10:02:03)", "LOCK (60.00 fell 11.8 % from best 68.00; armed 18 % at 11:21:07)", "COUNCIL FWD_TRAIL", "COUNCIL STALL", "COUNCIL STALL_LOCK", "COUNCIL BE_LOCK", "COUNCIL SLOW", "STOPPED", "TIME (max hold 30 min)", "TARGET (premium +20.2 %)"])
    assert.strictEqual(stopLossExit(line(r, "₹-2,010.50")), false, r);
  assert.strictEqual(stopLossExit(""), false); assert.strictEqual(stopLossExit(null), false);
  assert.strictEqual(stopLossExit("CE 25300 2 lots · 100.00 → 90.00 = -10.00 pts / ₹-1,300 · STOP (premium) · capital ₹98,700"), true);   // the older line shape
});
ok("only a LOSS by the stop-loss gets the line: the cue is decided on the money first", () => {
  const cue = x => { const kind = exitCue(x); return kind === "loss" && stopLossExit(x) ? "stoploss" : kind; };
  assert.strictEqual(cue(line("STOP (premium -10.3 %)", "₹-2,010.50")), "stoploss");
  assert.strictEqual(cue(line("COUNCIL SL", "₹-640.00")), "stoploss");
  assert.strictEqual(cue(line("COUNCIL FWD_TRAIL", "₹-640.00")), "loss");
  assert.strictEqual(cue(line("LOCK (60.00 fell 11.8 % from best 68.00)", "₹-120.00")), "loss");
  assert.strictEqual(cue(line("STOP (premium -10.3 %)", "₹+310.00")), "win");
  assert.strictEqual(cue(line("STOP (premium -10.3 %)", "₹+0.00")), "flat");
});
ok("the stop-loss file is listed, exists, plays when loaded and never borrows another alarm", () => {
  const m = mk(); assert.strictEqual(m.ALARM.stoploss, "/static/sounds/stoploss_line.mp3");
  for (const f of ["stoploss_line.mp3", "stoploss_line.wav"]) assert(fs.statSync(path.join(__dirname, "..", "apex", "static", "sounds", f)).size > 50000, f);
  m.alarmBuf.entry = { duration: 3.9, id: "plain" }; assert.strictEqual(m.playAlarm("stoploss"), false);      // not loaded: the synth loss cue plays
  m.alarmBuf.stoploss = { duration: 5.5, id: "line" }; assert.strictEqual(m.playAlarm("stoploss", 0), true);
  assert.deepStrictEqual(m.played.map(p => p.buf.id), ["line"]);
  assert(src.includes("SFX.stoploss = () => SFX.loss();")); assert(/cue === "stoploss" \? 5700/.test(src));
});
ok("app.js keeps CRLF line endings", () => assert(!/[^\r]\n/.test(src)));
console.log(n + " checks passed");
