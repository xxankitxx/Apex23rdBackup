'use strict';
// 28 Dec evening: the live account's record in three lines above the card. Made-up figures, no browser, no gateway.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const w={};new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/record-strip.js'),'utf8'))(w);
const L=w.ApexRecordStrip.lines;
const partial=L({day:'2026-12-28',interim:true,last:{net_rs:30000}});
A.equal(partial.length,1);A.equal(partial[0][1],'Closed early');
A.equal(L({day:'2026-12-28',round:{review_pending:true,name:'Round',done:3,sessions:20}})[3][1],'Review pending');
const d={day:'2026-12-28',basis:'order-book prices less charges',last:{trades:4,lost:2,won:2,net_rs:13870.18},
  record:{since:'2026-12-24',days:2,losing_days:0,winning_days:2,trades:8,lost:4,won:4,net_rs:32501.26},enough:{trades:8,days:2,mean:4.81,call:'too early'}};
A.deepEqual(L(d),[['LAST SESSION · 28 Dec','+₹13,870','up','2 won · 2 lost'],
  ['SINCE 24 Dec','+₹32,501','up','2 days · 0 losing · 4 won · 4 lost'],
  ['PROVEN?','Too early to tell','','8 trades · average +4.8 % a trade']]);
// a losing day and a losing record are red and carry a true minus; one day and one trade are singular
const bad=L({...d,last:{trades:1,lost:1,won:0,net_rs:-11232.4},record:{...d.record,days:1,losing_days:1,net_rs:-11232.4,won:0,lost:1},enough:{trades:1,days:1,mean:-10.46,call:'a loss is showing'}});
A.deepEqual(bad[0].slice(1,3),['−₹11,232','down']);A.equal(bad[1][3],'1 day · 1 losing · 0 won · 1 lost');A.deepEqual(bad[2],['PROVEN?','A loss is showing','down','1 trade · average −10.5 % a trade']);
// nothing to show: no scorecard, or one without a day. Missing figures are a dash, never "undefined" or "NaN"
A.equal(L(null),null);A.equal(L({}),null);
const thin=L({day:'2026-12-29'});A.equal(thin[0][1],'–');A.equal(thin[1][3],'No days yet');A.doesNotMatch(JSON.stringify(thin),/undefined|NaN|null/);
// the page: the strip stands above the card, its script is a required file, the text is never under 12 px
const html=fs.readFileSync(path.join(__dirname,'../apex/static/index.html'),'utf8'),css=fs.readFileSync(path.join(__dirname,'../apex/static/quotes.css'),'utf8');
A.ok(html.indexOf('id="recordStrip"')>0&&html.indexOf('id="recordStrip"')<html.indexOf('id="liveCard"'));A.match(html,/record-strip\.js" defer/);
for(const m of css.matchAll(/\.record-strip[^{]*\{[^}]*font:\d+ (\d+)px/g))A.ok(+m[1]>=12);
A.match(fs.readFileSync(path.join(__dirname,'../run_apex.py'),'utf8'),/"record-strip\.js"/);
console.log('PASS record strip: three lines, tones, empty states, place on the page');
// the round: before it begins, while it runs with a challenger ahead or none, and when it is over
const rd=o=>L({...d,round:{name:'Round 1',done:5,sessions:20,over:false,challengers:5,leader:null,leader_ahead_rs:null,passed:[],...o}})[3];
A.equal(L(d).length,3);
A.deepEqual(rd({done:0}),['ROUND 1 · SESSION 0 OF 20','5 challengers','','first session is counted after its close']);
// while the round runs the strip shows the count only: no leader and no amount to act on early (docs/225 M-08)
A.deepEqual(rd({}),['ROUND 1 · SESSION 5 OF 20','Counting','','5 challengers · read once, at the end']);
A.deepEqual(rd({leader:'Pair, 20 % plan',leader_ahead_rs:3568.4}),['ROUND 1 · SESSION 5 OF 20','Counting','','5 challengers · read once, at the end']);
A.deepEqual(rd({done:20,over:true}),['ROUND 1 · OVER','Live account stays','','no challenger passed']);
A.deepEqual(rd({done:20,over:true,passed:['Pair + two']}),['ROUND 1 · OVER','Pair + two is a candidate','','must lead again next round']);
A.deepEqual(rd({done:20,over:true,incomplete:true}),['ROUND 1 · OVER','Too few clean sessions','','see Progress for which days']);
console.log('PASS record strip: the round line');
// 31 Dec (docs/248): the overnight rule followed on paper, always named as paper
const ov=(o,p={})=>L({...d,overnight:{trades:0,lost:0,won:0,net_rs:0,need:40,verdict:'counting: 0 of 40 trades',open:null,...o},...p})[3];
A.deepEqual(ov({}),['OVERNIGHT RULE · PAPER ONLY','No trade yet','','judged at 40 trades']);
A.deepEqual(ov({open:{day:'2026-12-31',expiry:'2027-01-05',worth_rs:null}}),['OVERNIGHT RULE · PAPER ONLY','First trade open','','judged at 40 trades']);
A.deepEqual(ov({trades:3,lost:2,won:1,net_rs:-4210.4,open:{}}),['OVERNIGHT RULE · PAPER ONLY','−₹4,210','down','2 lost · 1 won · one open · judged at 40 trades']);
A.equal(ov({trades:40,lost:25,won:15,net_rs:-900,verdict:'FAIL: drop it'})[3],'25 lost · 15 won · failed');
A.equal(L({...d,overnight:null}).length,3);
console.log('PASS record strip: the overnight paper line');
