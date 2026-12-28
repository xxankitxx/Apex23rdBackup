'use strict';
// 28 Dec 2026 (docs/214). The waiting row of the four AVWAP lights names the option the rule watches: the PUT for a
// CALL trade and the CALL for a PUT trade (docs/196 point 17: it said "15m call below" for both). The two "no rules"
// tags fit their 122 px column. The observer's day file may grow to 192 MiB, and the page says the same figure.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(path.join(__dirname,'..',f),'utf8');
const panels=read('apex/static/panels.js');
const m=panels.match(/const STEP4 = (\(side\) => \[[^\n]*\]);/);
assert(m,'the waiting-row labels are a function of the side');
const STEP4=eval(m[1]);
assert.deepEqual(STEP4('CE'),['15m put below','Futures','5m bounce','1m hold']);
assert.deepEqual(STEP4('PE'),['15m call below','Futures','5m bounce','1m hold']);
assert.deepEqual(STEP4(undefined),['15m below','Futures','5m bounce','1m hold']);   // no side yet: no wrong side named
assert(panels.includes('STEP4(x?.side).map((label) => ({ label, state: "wait" }))'));
const app=read('apex/static/app.js');
assert(app.includes('"RAW-ENTRY": "No rules buy", "RAW-EXIT": "No rules sell"'));
assert(!/No rules · (buy|sell)/.test(app));
assert(read('apex/session_evidence.cjs').includes('const budget=192*1024*1024;'));
const panel=read('apex/static/session-panel.js');
assert(panel.includes("' / 192 MiB'")&&!panel.includes('128 MiB'));
assert(!panel.includes('rule price'));                                              // one name on the page: signal price
console.log('ok mends 28 dec');
