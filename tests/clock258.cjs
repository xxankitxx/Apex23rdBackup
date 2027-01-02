'use strict';
// Consume the actual state handler and marketTime implementation with an
// injected browser delay between sampling the transport and installing state.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const app=path.join('apex','static','app.js');
function session(folder,delay,host){
  const src=fs.readFileSync(path.join(folder,app),'utf8');
  const code=src.slice(src.indexOf('const live = { at:'),src.indexOf('function checkStale('));
  const clock=src.slice(src.indexOf('  const marketTime = ('),src.indexOf('  const bidSample = '));
  assert.ok(clock.length&&code.length);
  let at=1000000,ws,draws=0;
  const env=new Function('window','document','Date','performance','location','WebSocket','render',
    'let S=null,tries={};const $=()=>null,nil=x=>x==null,checkStale=()=>{};'+code+clock+
    ';connectState();return {live,time:()=>marketTime(S,Date.now())};')(
    {DashboardHealth:{received(){at+=delay;}},ApexInsights:{update(){}}},
    {body:{classList:{contains(){return false;}}}},{now:()=>at},{now:()=>at},{hostname:host,host},
    class{constructor(){ws=this;}},()=>draws++);
  function send(d){ws.onmessage({data:JSON.stringify(d)});}
  const source={mode:'live',now:'open',gateway_time_s:1000,published_s:999.8};
  send(source);
  assert.equal(draws,1);
  const lag=(at/1000-env.time())*1000;
  const stamp=env.live.sourceSeen;
  at+=140;send({...source,gateway_time_s:at/1000});
  assert.ok(env.live.sourceSeen<=stamp);
  send({hb:1,gateway_time_s:at/1000});
  assert.ok(env.live.sourceSeen<=stamp);
  return Math.round(lag*1000)/1000;
}
const results=[];
for(const host of ['127.0.0.1','screen.example'])for(const ms of [0,1,3,17,132,580]){
  const lag=session(path.resolve(__dirname,'..'),ms,host);
  assert.equal(Math.abs(lag),0);
  const old=process.argv[2]?session(process.argv[2],ms,host):undefined;
  if(process.argv[2])assert.equal(Math.abs(old),ms);
  results.push({host,ms,old,lag});
}
console.log(JSON.stringify(results));
