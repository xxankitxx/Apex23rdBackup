// The present module with its repair on: late trade, real gap with an open test, other expiry, slow clock. node gaps_test.mjs [levels.js]
import fs from 'node:fs'; import assert from 'node:assert/strict';
const file=process.argv[2]||'before/insight-levels.js', open=Date.parse('2026-12-24T09:15:00+05:30')/1000, ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
const rig=(on=true)=>{const w={niftyBreadth:[],evidenceObserver:true,ApexSwitches:{LEVEL_HISTORY_REPAIR:on}};new Function('window',fs.readFileSync(file,'utf8').replace('levels.interrupt = pause;','levels.interrupt = pause; levels.__d=desks;'))(w);
  let t=open+600; const L=w.ApexLevels, go=(px,{dt=1,back=1,age=.1,w0='2026-12-29',clock=0}={})=>{t+=dt;const p=t-clock,st=Math.floor(t)-back,a=p-st;
    return L({mode:'live',feed:'LIVE',now:ist(p),published_s:p,w0,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:1},fut_ltp:px,fut_prev:25460,fut:px,fut_age:age,fut_trade_stamp_s:st,fut_trade_age_s:a<0?null:a,fut_book:{ttq:1},atm:25400,eq:[],fo_close:'15:45'},'CE',{}).structure;};
  return {L,go,d:()=>L.__d.get('FUT')};};
const tests=d=>d.zones.reduce((n,z)=>n+z.reactions.length+z.fails.length,0), z400=d=>d.zones.find(z=>z.p===25400);
// price path: falls to 25,400, bounces 30 points: one completed test of the round number
const down=[...Array(16)].map((_,i)=>25430-2*i), up=[...Array(16)].map((_,i)=>25400+2*i);
const one=(on)=>{const r=rig(on);for(const p of [...down,...up])r.go(p);assert.ok(z400(r.d()).reactions.length===1);return r;};
let ok=0;const t=(name,f)=>{try{f();ok++;console.log('PASS',name);}catch(e){console.log('FAIL',name,e.message.slice(0,200));}};
for(const back of [2,3])t('repair on: a trade stamped '+(back-1)+' s earlier keeps the finished test and the watch',()=>{const r=one(true),d=r.d(),n=tests(d),w=d.t-d.since;r.go(25431,{dt:.4,back});assert.equal(r.d(),d);assert.equal(tests(r.d()),n);r.go(25431,{dt:.6});assert.ok(r.d().t-r.d().since>=w);assert.equal(r.d().gaps,0);});
t('repair off: the same trade erases them',()=>{const r=one(false),d=r.d();r.go(25431,{dt:.4,back:3});assert.notEqual(r.d(),d);assert.equal(tests(r.d()),0);});
t('repair on: 12 s without a trade while quotes come is no gap',()=>{const r=one(true),d=r.d();for(let i=1;i<=12;i++)r.go(25430,{back:1+i});r.go(25431);assert.equal(r.d(),d);assert.equal(d.gaps,0);});
t('repair on: 8 s of silence with a test open: the open test is left undecided, the finished one stays',()=>{const r=one(true);for(const p of down.slice(1))r.go(p);const d=r.d(),z=z400(d);assert.notEqual(z.touch,null,'a test is open');const n=tests(d);
  r.go(25404,{dt:8});assert.equal(r.d(),d);assert.equal(d.gaps,1);assert.equal(tests(d),n,'nothing decided');for(const p of [25410,25420,25430])r.go(p);assert.equal(z.reactions.length,1,'the bounce seen after the gap does not count for the test opened before it');});
t('repair on: price found far below after the silence: one "broken unseen" is written',()=>{const r=one(true);for(const p of down.slice(1))r.go(p);const z=z400(r.d());r.go(25380,{dt:8});assert.deepEqual(z.fails.map(f=>f.kind),['gap']);});
t('repair on: another weekly expiry starts empty',()=>{const r=one(true),d=r.d();r.go(25431,{w0:'2027-01-05'});assert.notEqual(r.d(),d);assert.equal(tests(r.d()),0);});
t('repair on: a trade stamped 1.9 s ahead of the clock is read',()=>{const r=one(true);assert.ok(Number.isFinite(r.go(25431,{back:0,clock:1.9}).facts.record.watch_s));});
t('repair on: a trade stamped 2.5 s ahead of the clock is not read, and the watch goes on',()=>{const r=one(true),d=r.d();assert.equal(r.go(25431,{back:-3,dt:.5}).facts?.record?.watch_s,undefined);r.go(25431,{dt:1});assert.equal(r.d(),d);assert.equal(d.gaps,0);});
t('repair on: one look without a quote age restarts the watch (the fault patch A removes)',()=>{const r=one(true),d=r.d();r.go(25431,{age:null});r.go(25431);assert.equal(d.gaps,1);});
console.log(ok,'of 10 pass');
