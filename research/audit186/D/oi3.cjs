'use strict';
// Auditor D · independent OI generator against the real ApexFlows module.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
let envelope=null;
const window={ApexLevels:{cross:()=>null,source:()=>({a:envelope,b:null,route:'independent'})}};
for(const name of ['flows','research'])
  vm.runInNewContext(fs.readFileSync('D:/ApexOptions/apex/static/insight-'+name+'.js','utf8'),{window},{filename:name});
const flow=window.ApexFlows;
const day='2026-12-22',T=Date.parse(day+'T10:00:00+05:30')/1000,K=25300;
// deterministic PRNG (mulberry32)
function rng(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
// chainAt(index) -> Map strike -> [c,p] or null ; ev[leg] in 'w','b',undefined ; gap = seconds between the two polls
function make(i,c){
  const t=T+i,at=i>=c.gap?c.gap:0,index=i>=c.gap?1:0;
  const heroes=[-100,-50,0,50,100].flatMap(n=>['CE','PE'].map(rr=>{
    const strike=K+n,e=i>=c.gap?c.ev[strike+rr]:null,bid=e==='w'?98:e==='b'?102:100,iv=e==='w'?14:e==='b'?16:15;
    return {rr,strike,id:2*strike+Number(rr==='CE'),ttq:1000+i+200,age_s:.2,depth_age_s:.2,bid,depth_bid:bid,ask:bid+.2,
      depth_bqty:200,bqty:200,aqty:200,sb:1000,ss:1000,sbo:4,sso:5,imb_q:0,imb_o:0,iv,vega:2,delta:rr==='CE'?.5:-.5,gamma:.001,theta:-.01};
  }));
  return {now:day+' 10:00:00',mode:'live',feed:'LIVE',published_s:t,atm:K,spot:K,w0:day,w1:'2026-12-29',heroes,
    reconnects:0,health:{lag_s:.1},blackout:{on:false,gaps_today:0},fut_age:.1,fut_bid:K,fut_ask:K+1,fut_depth_age_s:.2,
    fut_ltp:K+.5,fut_trade_age_s:.5,greek_age_s:.3,lot_size:65,slice_limit:1755,book:{capital:14000},
    chain_stamp_s:T+at,pressure:{chain_age:i-at,pair_skew_s:c.skew??2},chain_expiry:day,chain:c.chain[index]};
}
function position(c,side,upto){
  envelope=null;flow.reset();
  const end=upto??c.gap;
  for(let i=0;i<end;i++)flow.prepare(make(i,c));
  return flow(make(end,c),side,{qty:130}).position;
}
const flat=()=>{const a=[];for(let k=K-500;k<=K+500;k+=50)a.push([k,k===K-500?47620:47619,k===K-500?47620:47619]);return a;};
function show(name,changes,ev,gap=90,side='CE'){
  const c0=flat(),c1=flat();
  for(const [leg,d] of Object.entries(changes)){const k=Number(leg.slice(0,-2)),j=leg.endsWith('CE')?1:2;c1.find(r=>r[0]===k)[j]+=d;}
  const p=position({gap,chain:[c0,c1],ev},side),f=p.facts;
  console.log('\n== '+name+' · read for '+side);
  console.log('value',p.value,'quality',p.quality,'reason',p.reason,'| points of 12:',p.value==null?null:(12*p.quality*p.value/100).toFixed(3));
  if(!f.tables.length){console.log(f.badges.map(b=>b.text).join(' | '));return;}
  const recon=f.tables.find(t=>/How the OI/.test(t.title));
  for(const r of recon.rows)console.log('  ',recon.head.map((h,i)=>h+'='+r[i]).join(' · '));
  for(const r of f.tables[0].rows.filter(r=>Number(r[1])))console.log('   row',JSON.stringify(r));
  console.log('  badges:',f.badges.map(b=>b.text).join(' | '));
}
// A · two bearish-for-calls events that the net-first rule cancels to zero
show('A confirmed call writing +10000 at ATM, call longs leaving -10000 at ATM+50 (premium and IV down)',{[K+'CE']:10000,[(K+50)+'CE']:-10000},{[K+'CE']:'w',[(K+50)+'CE']:'w'});
// D · the only corroborated event is short covering, the reading is against the call
show('D +10000 unknown far strike, -4000 confirmed short covering at ATM',{[(K+300)+'CE']:10000,[K+'CE']:-4000},{[K+'CE']:'b'});
// E · polls 180 s apart (one poll missed at a ~97 s cadence): inside the 200 s allowance
show('E same as A, polls 180 s apart',{[K+'CE']:10000,[(K+50)+'CE']:-10000},{[K+'CE']:'w',[(K+50)+'CE']:'w'},180);
show('F polls 134 s apart, pair skew 2 s',{[K+'CE']:10000},{[K+'CE']:'w'},134);
show('G polls 132 s apart',{[K+'CE']:10000},{[K+'CE']:'w'},132);
