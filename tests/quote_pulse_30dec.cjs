'use strict';
// Real browser transport functions, deterministic clocks, fake WS and deferred
// registry reads. No service, browser session or market data is required.
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const app=fs.readFileSync(path.join(__dirname,'../apex/static/app.js'),'utf8').replace(/\r\n/g,'\n');
const cut=(start,end)=>{const i=app.indexOf(start),j=app.indexOf(end,i); A(i>=0&&j>i);return app.slice(i,j);};
function page() {
  const clock={now:1000000}, sockets=[], requests=[], seen=[], retries=[], timers=[];
  class WS {
    constructor(url){this.readyState=0;this.url=url;sockets.push(this);}
    open(){this.readyState=1;this.onopen();}
    close(){this.readyState=3;this.onclose();}
    push(data,lag=0){this.onmessage({data:JSON.stringify({...data,gateway_time_s:(clock.now-lag)/1000})});}
    row(price,version=1,lag=0){this.push({v:version,r:[[1,price]]},lag);}
    pulse(lag=0){this.push({hb:1},lag);}
  }
  function fetch(url,options){
    A.equal(url,'/api/instruments');
    return new Promise((resolve,reject)=>requests.push({signal:options.signal,reject,
      reply:(version,key='NIFTY|FUT')=>resolve({json:async()=>({version,items:[{key,id:1}]})})}));
  }
  const now=()=>clock.now, setTimeout=(fn,ms)=>{const t={fn,ms};timers.push(t);return t;};
  const api=new Function('performance','Date','location','WebSocket','fetch','seen','retries','setTimeout','clearTimeout',[
    'const live={},localGateway=()=>true,$=()=>null,put=()=>{},setAtmIds=()=>{},renderAtm=()=>{};',
    cut('let INST =','const validPrice ='),
    cut('async function loadInstruments()', '// Reconnect with jittered'),
    'const tries={ticks:0};function retry(name,fn){retries.push(fn);}',
    cut('function tickSampleAt(', 'function onTick('),
    'function onTick(row,at){seen.push([row[1],at,INST[row[0]].key]);}',
    'S={mode:"live",phase:"CTS",feed:"LIVE"};',
    'return {S,tickLink,loadInstruments,connectTicks,recoverTicks,down:()=>tickDown,version:()=>REGV,loading:()=>loading};',
  ].join('\n'))({now},{now},{host:'local.invalid'},WS,fetch,seen,retries,setTimeout,t=>t.cleared=true);
  return {...api,clock,sockets,requests,seen,retries,timers,advance(ms){clock.now+=ms;api.recoverTicks();}};
}
const flush=()=>new Promise(resolve=>setImmediate(resolve));
(async()=>{
  A(/function checkStale\([^)]*\) \{[\s\S]{0,120}recoverTicks\(\)/.test(app));
  const a=page();a.connectTicks();const old=a.sockets[0];old.open();
  A.match(old.url,/clock=1&fast=1&cadence=1&hb=1/);
  for(let i=0;i<10;i++){a.advance(1000);old.pulse();}
  A.equal(a.sockets.length,1);A.equal(a.requests.length,0);A.equal(a.seen.length,0);
  // 30 Dec: a pulse stamped ahead of this clock did arrive, so the link is alive; only the clock correction is off.
  a.advance(4499);old.pulse(-1000);a.advance(4000);A.equal(a.sockets.length,1);old.pulse();
  old.row(99);a.requests[0].reply(1);await flush();
  A.deepEqual(a.seen,[[99,a.clock.now,'NIFTY|FUT']]);
  a.advance(4499);old.pulse(6000);a.advance(1);
  A.equal(a.sockets.length,2);A(a.down());A.equal(a.retries.length,0);
  const fresh=a.sockets[1];fresh.open();fresh.pulse();A(a.down(),'heartbeat cannot revive quotes');
  old.row(777);old.onclose();A.equal(a.retries.length,0);A.equal(a.seen.length,1);
  fresh.row(101);a.requests[1].reply(1);await flush();A(!a.down());A.equal(a.seen.length,2);
  fresh.row(103);A.equal(a.seen[2][0],103);
  fresh.close();A(a.down());A.equal(a.retries.length,1);
  a.advance(9000);A.equal(a.sockets.length,2);
  a.retries[0]();a.retries[0]();A.equal(a.sockets.length,3);
  const b=page();b.connectTicks();b.advance(11999);A.equal(b.sockets.length,1);
  b.advance(1);A.equal(b.sockets.length,2);
  for(const delay of [6000,12000,24000,24000]){
    const n=b.sockets.length;b.sockets.at(-1).open();b.advance(delay-1);
    A.equal(b.sockets.length,n);b.advance(1);A.equal(b.sockets.length,n+1);
  }
  for(const patch of [{mode:'sim'},{phase:'CLOSED'},{phase:'PRE'},{feed:'DEAD'}]){
    const c=page();Object.assign(c.S,patch);c.connectTicks();c.sockets[0].open();c.advance(30000);A.equal(c.sockets.length,1);
  }
  // A reconnect during registry fetch, same version but a different key.
  const d=page();d.connectTicks();d.sockets[0].open();d.sockets[0].row(100);
  d.advance(4600);A(d.requests[0].signal.aborted);d.sockets[1].open();d.sockets[1].row(105);
  d.requests[0].reply(1,'OLD');await flush();A.equal(d.version(),-2);A(d.loading());
  d.requests[1].reply(1,'NEW');await flush();A.equal(d.version(),1);A(!d.loading());A(!d.down());
  A.deepEqual(d.seen,[[105,d.clock.now,'NEW']]);
  // An instrument response that ignores abort still cannot revive stale data.
  const e=page(),start=e.loadInstruments();A.equal(e.timers[0].ms,3000);e.timers[0].fn();
  A(e.requests[0].signal.aborted);e.requests[0].reply(1);await start;A.equal(e.version(),-1);
  A(e.timers[0].cleared);
  console.log('PASS · quiet ticks, stale/future pulses, bounded recovery, socket ownership, session gates and registry races');
})().catch(e=>{console.error(e);process.exitCode=1;});
