'use strict';
// Browser transport unit tests. No server, market feed or engine.
const A = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const src = fs.readFileSync(path.join(__dirname, '../apex/static/app.js'), 'utf8');
const quoteTime = new Function('localGateway', 'live',
  src.slice(src.indexOf('function tickSampleAt('),src.indexOf('function connectTicks()'))+';return tickSampleAt;');
const local = quoteTime(()=>true,{}), remote = quoteTime(()=>false,{quick:12});
A.equal(local({},9000),9000);
A.equal(local({gateway_time_s:2},9000),2000);
A.equal(local({gateway_time_s:9.1},9000),9000);
A.equal(local({gateway_time_s:10},9000),9000);   // 30 Dec: a wait cannot make a tick newer; the correction is wrong, the tick is not
A.equal(remote({gateway_time_s:1},15000),13000);
const code = src.slice(src.indexOf('const live = { at:'),src.indexOf('function checkStale('));
function setup(hostname='127.0.0.1'){
  let now=1000000, completed, calls=0;
  const sockets=[], draws=[], retries=[];
  class WS {
    constructor(){ this.readyState=1; sockets.push(this); }
    push(d){ this.onmessage({data:JSON.stringify(d)}); }
    close(){ this.readyState=3; this.onclose(); }
  }
  function fetch(url){
    A.equal(url,'/api/state'); calls++;
    return new Promise(r=>{completed=d=>r({ok:true,json:async()=>d});});
  }
  const ctx = new Function('window','document','Date','performance','location','WebSocket','fetch','render','retry',
    'let S=null, tries={};const $=()=>null,nil=x=>x==null,checkStale=()=>{};'+code+
    ';connectState();return {live,recoverState};')(
    {ApexInsights:{update(){}}},{body:{classList:{contains(){return false;}}}},
    {now:()=>now},{now:()=>now},{hostname,host:hostname},WS,fetch,
    d=>draws.push(d.published_s),(_,cb)=>retries.push(cb));
  const data=(delay=0,spent=0)=>({mode:'live',now:'open',gateway_time_s:now/1000-delay,published_s:now/1000-delay-spent});
  const tick=dt=>{now+=dt};
  return {...ctx,sockets,draws,retries,tick,data,reply:d=>completed(d),calls:()=>calls};
}
(async()=>{
  const a=setup(), first=a.sockets[0];
  first.push(a.data(40)); A.equal(a.draws.length,0);
  first.push(a.data(.4,.3)); A.equal(a.draws.length,1);
  A.ok(Math.abs(a.live.sourceSeen-999300)<.01);
  await a.recoverState(); A.equal(a.calls(),0);
  a.tick(40000);
  const rescue=a.recoverState(); await a.recoverState(); A.equal(a.calls(),1);
  // The replacement must already exist before HTTP returns, even on a busy client.
  A.equal(a.sockets.length,2);A.equal(first.readyState,3);
  first.push(a.data(39)); A.equal(a.draws.length,1);
  a.reply(a.data()); await rescue;
  A.deepEqual(a.draws.map(v=>Math.round(v*1000)),[999300,1040000]); A.equal(a.sockets.length,2); A.equal(first.readyState,3);
  first.push(a.data());first.onclose();A.equal(a.retries.length,0);A.equal(a.draws.length,2);
  a.tick(8000);const second=a.sockets[1];second.push({hb:1,gateway_time_s:1048,feed_age_ms:12001});
  await a.recoverState(); A.equal(a.calls(),1); // A feed guard must stay in force.
  a.tick(5000);const race=a.recoverState();const old=a.data();
  a.tick(500);a.sockets.at(-1).push(a.data());a.reply(old);await race;
  A.equal(a.sockets.length,3);A.equal(a.draws.at(-1),1053.5);
  a.tick(7000);const slow=a.recoverState();const snapshot=a.data();
  a.tick(1600);a.reply(snapshot);await slow;A.equal(a.draws.length,3);
  a.tick(7000);const obsolete=a.recoverState();a.reply(a.data(0,6));await obsolete;
  A.equal(a.draws.length,3);A.equal(a.sockets.length,5);
  a.tick(7000);await a.recoverState();A.equal(a.sockets.length,5);
  a.tick(6000);const lagged=a.recoverState();a.reply(a.data(6));await lagged;
  A.equal(a.draws.length,3);A.equal(a.sockets.length,6);
  a.sockets.at(-1).close();A.equal(a.retries.length,1);a.retries[0]();a.retries[0]();A.equal(a.sockets.length,7);
  const b=setup('screen.example');
  b.sockets[0].push(b.data(120));b.tick(10000);
  A.equal(b.draws.length,1);
  const sync=b.recoverState();b.reply(b.data(124));await sync;A.equal(b.draws.length,2);
  const c=setup();c.sockets[0].push(c.data());c.tick(6000);
  c.sockets[0].push(c.data(5));A.equal(c.sockets.length,2);
  c.sockets[0].push(c.data());A.equal(c.draws.length,1);
  c.reply(c.data());await new Promise(r=>setImmediate(r));
  A.equal(c.draws.length,2);
  // 28 Dec: a Windows clock correction the browser has not picked up yet. Frames keep their rhythm with one
  // constant offset. Ahead: it could be a queue, so the page waits about three seconds. Behind: no queue does that, so it
  // carries on at once (30 Dec). Always on the same socket.
  for (const skew of [3, -2, -.6]) {
    const d=setup(); for (let i=0;i<50;i++) { d.tick(100); d.sockets[0].push(d.data(skew)); }
    A.ok(skew>0 ? d.draws.length>=15 && d.draws.length<=21 : d.draws.length===50, `clock step ${skew}: ${d.draws.length} drawn`); A.equal(d.sockets.length,1);
  }
  // One odd clock reading leaves no correction behind once the clocks agree again (30 Dec).
  const o=setup(); o.sockets[0].push(o.data(-1)); A.equal(Math.round(o.live.skew),-1); o.tick(100); o.sockets[0].push(o.data(.05)); A.equal(o.live.skew,0);
  // A queue that drains in a burst is not a clock step: nothing older than 1.5 s is drawn.
  const e=setup(); for (let i=0;i<50;i++) e.sockets[0].push(e.data(5-i*.1));
  A.ok(e.draws.length>=14 && e.draws.length<=16, `burst: ${e.draws.length} drawn`);
  console.log('PASS · bounded fallback, stale frames, clock offset, feed guard, socket races and retries');
})().catch(e=>{console.error(e);process.exitCode=1});
