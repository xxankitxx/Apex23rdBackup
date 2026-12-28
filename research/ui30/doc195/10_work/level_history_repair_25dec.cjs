'use strict';
// docs/195 part 10. The history repair of the support and resistance charts under attack. Constructed publications only.
// node tests/level_history_repair_25dec.cjs     SRC = another static folder · UPTO = 1, 2 or 3: how many of the three patches are in
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const dir=process.env.SRC||path.join(__dirname,'../apex/static'), upto=+(process.env.UPTO||3);
const DAY='2026-12-24',WEEK='2026-12-29',T=Date.parse(DAY+'T10:00:00+05:30')/1000;
const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
const store=()=>{const m=new Map();return {getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v))};};
// The owner's one line in insight-model.js, changed as he would change it. `spy` shows the charts' own memory.
function page(on=true,sessionStorage=store()){
  const w={niftyBreadth:[],sessionStorage};
  for(const n of ['insight-levels.js','insight-model.js']){
    let x=fs.readFileSync(path.join(dir,n),'utf8');
    x=x.replace(/LEVEL_HISTORY_REPAIR: (true|false),/,'LEVEL_HISTORY_REPAIR: '+on+',').replace('levels.interrupt = pause;','levels.interrupt = pause; levels.spy=desks;');
    new Function('window',x)(w);
  }
  assert.equal(w.ApexSwitches.LEVEL_HISTORY_REPAIR,on);assert.ok(w.ApexLevels.spy);
  return Object.assign(w,{calc:w.ApexEvidence.create()});
}
const state=(t,px,o={})=>{const {stamp=t,...more}=o;return {now:ist(t),published_s:t,mode:'live',feed:'LIVE',phase:'OPEN',champion:'conductor',conductor:{policy:'pair',features:[],inputs:{paused:false}},
  w0:WEEK,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.1},eq:[],heroes:[],trades:[],pos:null,atm:25000,fut_ltp:px,fut:px,fut_age:.1,
  fut_trade_stamp_s:stamp,fut_trade_age_s:stamp>t?null:t-stamp,...more};};
const HOLD=[25030,25012,25001,25000,25001,25012,25020];          // comes to 25,000, stays above, leaves: one test held
class Chart{
  constructor(on,storage){this.w=page(on,storage);this.t=T;this.id='FUT';}
  see(px,o){this.r=this.w.ApexLevels(state(this.t,px,o),'CE',{}).structure;this.t++;return this;}
  path(list,o){for(const p of list)this.see(p,o);return this;}
  base(){for(let i=0;i<3;i++)this.path(HOLD);return this;}        // three tests held
  at(price=25000){const d=this.w.ApexLevels.spy.get(this.id),z=d?.zones.find(z=>Math.abs(z.p-price)<=z.w);const n=(a,k)=>(a||[]).filter(x=>x.side===1&&(!k||x.kind===k)).length;
    return {held:n(z?.reactions),broke:n(z?.fails,'break'),gap:n(z?.fails,'gap'),stalled:n(z?.fails,'timeout'),unseen:n(z?.unseen),open:!!z&&z.touch!==null,restarts:d?.gaps??0};}
}
const is=(c,want,why)=>{const got=c.at();for(const k in want)assert.equal(got[k],want[k],(why||'')+' '+k+' '+JSON.stringify(got));};
let bad=0;const check=(patch,name,fn)=>{if(patch>upto)return;try{fn();console.log('ok',patch,'·',name);}catch(e){bad++;console.error('FAIL',patch,'·',name,'·',e.message.split('\n')[0]);}};
const UP=[25001,25012,25020], TOUCH=[25012,25001,25000];

check(1,'a trade 1 to 4 s late erases nothing, also as the first one after a reconnect',()=>{
  for(const k of [1,2,3,4]){const c=new Chart().base();c.see(25018,{stamp:c.t-k-1}).path([25020,25020]);is(c,{held:3,restarts:0},k+' s late');}
  const c=new Chart().base();c.see(25018,{stamp:c.t-2,reconnects:1}).path([25020,25020],{reconnects:1});is(c,{held:3,restarts:1},'after a reconnect');
});
check(1,'an older trade sent again for nine seconds is no gap: the next trades settle the visit',()=>{
  const c=new Chart().base().path(TOUCH), last=c.t-1;for(let i=0;i<9;i++)c.see(25000,{stamp:last-2});c.path(UP);is(c,{held:4,restarts:0});
});
check(1,'a clock up to five seconds slow is no gap; farther ahead, or five seconds late, a price is not used and the visit stays undecided',()=>{
  for(const k of [1,2,3,4,5]){const c=new Chart().base();for(const p of [...TOUCH,...UP])c.see(p,{stamp:c.t+k});is(c,{held:4,restarts:0},k+' s ahead');}
  // Eight seconds ahead: refused. Six seconds late: first nothing new for six seconds, then trades too old to use.
  for(const off of [8,-6]){const c=new Chart().base().path(TOUCH),last=c.t-1;if(off<0)for(let i=0;i<6;i++)c.see(25000,{stamp:last});
    for(const p of [24990,24980,24980,24980,24980,24990,25001])c.see(p,{stamp:c.t+off});if(off>0)c.t+=off;c.path([25012,25020,25020]);is(c,{held:3,broke:0,open:false},off+' s');}
});
check(1,'one publication without a quote age is no gap; over five seconds between two quotes is one',()=>{
  let c=new Chart().base().path(TOUCH).see(25000,{fut_age:null}).path(UP);is(c,{held:4,restarts:0},'half written');
  c=new Chart().base().path(TOUCH);const last=c.t-1;for(let i=1;i<=4;i++)c.see(25000,{stamp:last,fut_age:.1+i});c.t+=.25;c.see(25001,{stamp:Math.floor(c.t),fut_age:0}).path([25012,25020]);is(c,{held:3,restarts:1},'silence of 5.35 s');
});
check(1,'a real gap with price on the other side is no failure; the table says "passed unseen"',()=>{
  for(const k of [6,20,120]){const c=new Chart().base();c.t+=k;c.path([24980,24980]);is(c,{held:3,broke:0,gap:0,unseen:1,restarts:1},k+' s');
    assert.match(JSON.stringify(c.r.facts.tables),/candidate · passed unseen 10:0\d:\d\d/);assert.doesNotMatch(JSON.stringify(c.r.facts.tables),/broke unseen/);}
});
check(1,'a visit open before a real gap is never settled after it',()=>{
  for(const after of [UP,[24980,24980],[25000,25000,...UP]]){const c=new Chart().base().path(TOUCH);c.t+=6;c.path(after);is(c,{held:3,broke:0,gap:0,stalled:0});}
});
const month=(c,m)=>{const made=c.t;c.w.niftyBreadth=[{day:DAY,made,stream:'cash',anchors:{day:DAY,expiry:WEEK,generation:0,previous:'2026-12-22',second:'2026-12-21',made,marks:{FUT:[25020,made],'25000|CE':[100,made]},options:{},future:{expiry:m}}}];};
check(1,'another day, weekly expiry, mode or futures month inherits nothing; a replay begun again starts a new chart',()=>{
  for(const o of [{w0:'2027-01-05'},{mode:'sim'}]){const c=new Chart().base().path([25020,25020],o);is(c,{held:0,broke:0,gap:0,restarts:0},JSON.stringify(o));}
  let c=new Chart().base();c.t+=86400;c.path([25020,25020]);is(c,{held:0},'next day');
  c=new Chart().base();c.t-=10;c.path([25020,25020]);is(c,{held:0},'ten seconds back');
  c=new Chart();for(let i=0;i<3;i++)for(const p of HOLD){month(c,WEEK);c.see(p);}is(c,{held:3});month(c,'2027-01-28');c.see(24900);is(c,{held:0,broke:0,gap:0},'another month');
});
check(1,'model: a fault flag or a clock set back by a second keeps the tests, another weekly expiry does not',()=>{
  for(const [name,edit,held] of [['fault',o=>({conductor:{policy:'pair',features:[],fault:true,inputs:{paused:false}}}),3],['clock',(o,c)=>{c.t-=1;return {};},3],['expiry',()=>({w0:'2027-01-05'}),0]]){
    const c=new Chart(true),see=(px,o)=>{c.w.calc.next(state(c.t,px,o),'CE');c.t++;};
    for(let i=0;i<3;i++)HOLD.forEach(p=>see(p));is(c,{held:3},name);const o=edit({},c);[25020,25020,25020].forEach(p=>see(p,o));is(c,{held},name);
  }
  const c=new Chart().base();c.w.ApexLevels.reset();c.see(25020);is(c,{held:0},'a wipe without a reason wipes');
});
check(1,'option chart: late trades keep the tests; a strike that comes back below its level after a pause has not failed',()=>{
  const c=new Chart();c.id='25000|CE';const see=(px,late=0,o)=>{const made=c.t;c.w.niftyBreadth=[{day:DAY,made,stream:'cash',anchors:{day:DAY,expiry:WEEK,generation:0,previous:'2026-12-22',second:'2026-12-21',made,marks:px?{'25000|CE':[px,made-late]}:{},options:{},future:{}}}];c.see(25020,o);};
  for(let i=0;i<3;i++)for(const p of [101.6,101.2,100.1,100,100.1,101.2,101.6])see(p);assert.equal(c.at(100).held,3);
  see(101.5,4);see(101.6);assert.equal(c.at(100).held,3);assert.equal(c.at(100).restarts,0);
  for(let i=0;i<60;i++)see(0);see(96);see(96);const z=c.at(100);assert.deepEqual([z.held,z.broke,z.gap,z.unseen],[3,0,0,1]);
});
check(1,'over forty charts the futures chart is never thrown out',()=>{
  const c=new Chart().base(),made=()=>c.t;for(let k=0;k<19;k++){const m={};for(let s=24000;s<=25200;s+=50)m[s+'|CE']=m[s+'|PE']=[100,made()];
    c.w.niftyBreadth=[{day:DAY,made:made(),stream:'cash',anchors:{day:DAY,expiry:WEEK,generation:0,previous:'2026-12-22',second:'2026-12-21',made:made(),marks:m,options:{},future:{}}}];c.see(25020,{atm:25000-50*k,fut_age:9,stamp:T+20});}
  assert.ok(c.w.ApexLevels.spy.size>20);is(c,{held:3});
});
check(1,'switch off: everything counts as before',()=>{
  let c=new Chart(false).base();c.see(25018,{stamp:c.t-2});is(c,{held:0},'late');
  c=new Chart(false).base();c.t+=6;c.see(24980);is(c,{held:3,gap:1,unseen:0},'gap');
  c=new Chart(false).base().path(TOUCH);const last=c.t-1;for(let i=0;i<8;i++)c.see(25000,{stamp:last});c.path(UP);is(c,{held:3,restarts:1},'quiet');assert.equal(c.w.sessionStorage.getItem('apex.levels.v1'),null);
});
check(2,'no trade for a minute while quotes go on: the reading stands and says so; silence ends it',()=>{
  const c=new Chart().base(),last=c.t-1,shown=c.r.quality;assert.ok(shown>0);
  for(let i=0;i<60;i++){c.see(25020,{stamp:last});assert.equal(c.r.quality,shown,'second '+i);}
  assert.match(JSON.stringify(c.r.facts.badges),/No futures trade for 60 s · quotes still arriving/);
  for(let i=1;i<=7;i++)c.see(25020,{stamp:last,fut_age:i});assert.equal(c.r.quality,0);c.path([25020,25020]);is(c,{held:3,restarts:1});
});
check(3,'a reload keeps the finished tests and leaves the open visit undecided; the next morning, another expiry and an hour later find nothing',()=>{
  const tab=()=>{const s=store(),c=new Chart(true,s).base().path(TOUCH);const n=new Chart(true,s);n.t=c.t+2;return n;};
  let n=tab().path([25000,...UP]);is(n,{held:3,broke:0,gap:0,restarts:1});n.path(HOLD);is(n,{held:4});
  n=tab();n.t+=86400;n.see(25020);is(n,{held:0},'next morning');n=tab();n.see(25020,{w0:'2027-01-05'});is(n,{held:0},'expiry');n=tab();n.t+=3600;n.see(25020);is(n,{held:0},'an hour later');
  n=tab();n.t+=30;n.path([24980,24980]);is(n,{held:3,broke:0,gap:0,unseen:1},'price below after the reload');
  const s=store(),c=new Chart(true,s);for(let i=0;i<3;i++)for(const p of HOLD){month(c,WEEK);c.see(p);}
  for(const late of [false,true]){n=new Chart(true,s);n.t=c.t+2;if(late)n.see(25020);month(n,'2027-01-28');n.see(24900);is(n,{held:0,broke:0,gap:0,unseen:0},'another futures month after the reload');}
});
process.exitCode=bad?1:0;
