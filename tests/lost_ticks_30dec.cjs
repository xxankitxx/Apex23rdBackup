// Runs the page's own socket, clock and tick code (old or new) against a timed stream. Counts ticks accepted for one contract.
'use strict';
// 30 Dec 2026: the owner lost ticks and prices on the live panel. A steady delay on a busy laptop was learnt as a clock
// change; when it cleared, every tick looked newer than now and was thrown away (up to 39 % in the third case here).
const A=require('node:assert/strict');
const fs=require('fs');const src=fs.readFileSync(process.argv[2]||require('path').join(__dirname,'../apex/static/app.js'),'utf8');const cut=(a,b)=>src.slice(src.indexOf(a),src.indexOf(b));
function run(name,delayAt,clockAt=()=>0,blankMax=.5,secs=60){
  let now=1e9,perf=0; const socks=[];
  class WS{constructor(u){this.u=u;this.readyState=1;socks.push(this)} close(){this.readyState=3;this.onclose&&this.onclose()}}
  const D={now:()=>now+clockAt(perf/1000)*1000};
  const quoteBits=src.slice(src.indexOf('const QUOTE_MS'),src.indexOf('function heldQuote('));
  const liveBits=cut('const live = { at:','function connectState()').replace(/async function recoverState[\s\S]*$/,'');
  const tick=cut('function tickSampleAt(','function onTick(');
  const on=src.slice(src.indexOf('function onTick('),src.indexOf('function paintPx('));
  const f=new Function('Date','performance','location','WebSocket','window','requestAnimationFrame','retry','fetch','document',`
   let INST={7:{key:'X'}},REGV=1,loading=false,S={mode:'live',phase:'CTS',feed:'LIVE',pos:null};const tickQ=[],ages=[],last={},legs={},ATM={ce:-1,pe:-1},tries={ticks:0,state:0};
   function loadInstruments(){REGV=1;return Promise.resolve()}
   ${quoteBits}
   ${liveBits}
   ${tick}
   ${on}
   connectTicks();REGV=1;return {waited,quotes:()=>quotes,fresh:()=>!!recentQuote(quotes[7],Date.now()),live,recover:typeof recoverTicks==='function'?recoverTicks:()=>{}};`);
  const p=f(D,{now:()=>perf},{hostname:'127.0.0.1',host:'x'},WS,{},()=>{},()=>{},()=>Promise.reject(),{body:{classList:{contains(){return false}}}});
  const q=[];let sent=0,seen=0,blank=0,n=0,lastPx=0;
  for(let ms=0;ms<secs*1000;ms+=20){ perf=ms; now=1e9+ms; const t=ms/1000;
    if(ms%620===0) q.push([ms+1000*delayAt(t),'t',{v:1,r:[[7,100+(++sent)/100,99,101,65,65,1,1,1]],gateway_time_s:now/1000}]);
    if(ms%240===0) q.push([ms+1000*delayAt(t),'s',{gateway_time_s:now/1000}]);
    q.sort((a,b)=>a[0]-b[0]);
    while(q.length&&q[0][0]<=ms){const [,k,d]=q.shift(); if(k==='s')p.waited(d); else {const s=socks.at(-1); s.onmessage({data:JSON.stringify(d)}); const x=p.quotes()[7]?.px; if(x&&x!==lastPx){seen++;lastPx=x}}}
    if(ms%1000===0)p.recover(); n++; if(ms>1500&&!p.fresh())blank++; }
  const lost=sent-seen-q.filter(x=>x[1]==='t').length;
  if(process.env.SHOW) console.log(name.padEnd(56),'sent',sent,'lost',lost,'blank',(blank*.02).toFixed(1)+' s','reopened',socks.length-1);
  A.equal(lost,0,name+': '+lost+' of '+sent+' ticks lost'); A.ok(blank*.02<=blankMax,name+': price blank '+(blank*.02).toFixed(1)+' s');
}
run('normal',()=>0.01);
run('laptop busy: 2 s delay from 10 s to 20 s',t=>t>10&&t<20?2:0.01);
run('busy on and off: 2 s delay, 6 s in every 12',t=>t>5&&t%12<6?2:0.01);
run('busy on and off, uneven arrival after',t=>t>5&&t%12<6?2:(Math.sin(t*7)+1)*.35);
run('Windows sets the clock back 5 s, page follows late',()=>0.01,t=>t>20&&t<50?5:0,4.5);
run('page clock 0.6 s behind the server',()=>0.01,t=>t>20?-.6:0);
run('page clock 10 s jump back at 30 s',()=>0.01,t=>t<30?10:0,4.5);
// The server's own times still decide what is older: a row it received earlier never replaces a newer one.
A.match(src,/if \(sample >= q\.sample && made < q\.made\) return;/);
console.log('PASS · no tick is thrown away for its clock');
