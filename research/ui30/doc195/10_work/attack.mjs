// The attack: every case first says what should happen, then runs on the real page modules.
// node attack.mjs <folder with insight-levels.js + insight-model.js> <off|on> [out.json]      exit code 1 when a case fails
import fs from 'node:fs';
import {page,Engine,levelAt,structureOf,ist,at} from './sim.mjs';
const [,,dir,mode,out]=process.argv;
const LEVEL=25000, LAT=.35;                       // a trade reaches the laptop 0.35 s after its second begins

class Run{
  constructor(o={}){this.o={day:'2026-12-24',from:'10:00:00',...o};this.e=new Engine(this.o);this.p=page({dir,mode});
    this.T=at(this.o.day,this.o.from);this.t=this.T+.45;this.q=[];this.pubs=0;this.seen=0;this.blank=0;this.undecided=0;this.wiped=0;this.levels=0;this.prev=null;this.last=null;this.hook=null;this.sec=0;this.cover=[];}
  // one trade at second `sec` (exchange), stamped `off` seconds away from its true second, plus the quote half a second later
  trade(sec,px,{off=0,arrive=LAT,qty}={}){this.q.push([this.T+sec+arrive,()=>this.e.packet(this.T+sec+arrive,this.T+sec+off,px,qty)]);this.q.push([this.T+sec+arrive+.5,()=>this.e.quote(this.T+sec+arrive+.5)]);return this;}
  late(sec,k,px=25018,from=sec){return this.trade(sec,px,{off:from-sec-k,arrive:.6});}
  quotes(a,b){for(let x=a;x<b;x+=.8)this.q.push([this.T+x+.1,()=>this.e.quote(this.T+x+.1)]);return this;}
  option(sec,px,{key='25000|CE',off=0}={}){return this.do(sec+LAT,r=>{r.e.marks[key]=[px,r.T+sec+off];});}
  options(sec,prices,o){prices.forEach((p,i)=>this.option(sec+i,p,o));return this;}
  do(sec,fn){this.q.push([this.T+sec,()=>fn(this)]);return this;}
  path(sec,prices,o){prices.forEach((p,i)=>this.trade(sec+i,p,o));return this;}
  play(to){
    this.q.sort((x,y)=>x[0]-y[0]);
    for(;this.t<this.T+to;this.t+=.5){
      while(this.q.length&&this.q[0][0]<=this.t)this.q.shift()[1]();
      if(this.mute)continue;                                  // the engine publishes nothing
      if(this.packet)this.p.w.niftyBreadth=[this.e.packetOf(this.t)];
      const before=this.snap(), s=this.e.state(this.t,this.over?.(this)||{});
      this.r=this.p.calc.next(s,'CE'); this.pubs++; this.count(before);
      const rec=structureOf(this.r)?.facts?.record; if(rec&&Number.isFinite(rec.watch_s))this.seen++;else this.blank++;
      this.cover.push(15*(structureOf(this.r)?.quality||0));
    }
    return this;
  }
  snap(){const d=this.p.desk(this.id?.[0]);return d?{d,t:d.t,z:new Map(d.zones.map(z=>[z.id,{touch:z.touch,n:z.reactions.length+z.fails.length}]))}:null;}
  count(b){
    const d=this.p.desk(this.id?.[0]); if(!b)return;
    if(!d||d!==b.d){for(const z of b.z.values()){if(z.touch!==null)this.undecided++;if(z.n){this.levels++;this.wiped+=z.n;}}return;}
    for(const z of d.zones){const o=b.z.get(z.id);if(!o||o.touch===null||z.touch===o.touch)continue;
      const done=[...z.reactions,...z.fails].some(x=>x.t===d.t&&x.kind!=='gap');if(!done)this.undecided++;}
  }
  // price leaves the round level 25,000, comes back and escapes: one test held. Seven seconds.
  hold(sec){return this.path(sec,[25012,25001,25000,25001,25012,25020]);}
  base(){this.path(0,[25030,25030]);for(const s of [2,8,14])this.hold(s);return this;}      // three tests held by second 20
  now(side=1){const v=levelAt(this.p,this.id?this.id[1]:LEVEL,this.id?this.id[0]:'FUT',side);return {...v,undecided:this.undecided,wiped:this.wiped,blank:this.blank,pubs:this.pubs};}
}
const cases=[];
const c=(id,name,should,fn,want)=>cases.push({id,name,should,fn,want});
const kept=(h,o={})=>({held:h,broke:0,gap:0,stalled:0,wiped:0,...o});
const UP=[25001,25012,25020,25020], DOWN=[24999,24990,24980,24980];
const visit=(r,sec)=>r.path(sec,[25012,25001,25000]);        // the visit opens at sec+1

// ---------- control
c('0','control: nothing goes wrong','3 tests held',()=>new Run().base().path(20,[25020,25020,25020]).play(24),kept(3,{restarts:0}));
// ---------- late trades: `late(sec,k)` arrives a quarter second after the trade of second `sec` and is stamped k seconds before it
for(const k of [1,2])c('L'+k,`a trade ${k} s late, no visit open`,'the 3 tests stay, the watch goes on',
  ()=>new Run().base().path(20,[25020,25020,25020]).late(22,k).path(23,[25020,25020]).play(26),kept(3,{restarts:0}));
c('L3','a trade 3 s late (the feed itself refuses it)','the 3 tests stay, the watch goes on',
  ()=>new Run().base().path(20,[25020,25020,25020]).late(22,3).path(23,[25020,25020]).play(26),kept(3,{restarts:0}));
c('L3x','a trade 3 s late handed straight to the chart','the 3 tests stay, the watch goes on',
  ()=>new Run({refuse:false}).base().path(20,[25020,25020,25020]).late(22,3).path(23,[25020,25020]).play(26),kept(3,{restarts:0}));
c('L4','two late trades in a row, 2 s and then 4 s behind the newest (the feed lets both through)','the 3 tests stay, the watch goes on',
  ()=>{const r=new Run().base().path(20,[25020,25020,25020]).late(22,2);return r.trade(22,25018,{off:-4,arrive:.9}).path(23,[25020,25020]).play(26);},kept(3,{restarts:0}));
c('Lv','a trade 1 s late while price is at the level, then price leaves upward','the test counts as held: 4',
  ()=>visit(new Run().base(),20).late(22,1,25000).path(23,UP).play(28),kept(4,{restarts:0,undecided:0}));
c('Lw','price is at the level, a late trade carries a price 20 points under it, then price leaves upward','one look a second in order: held 4, the late price is left out',
  ()=>visit(new Run().base(),20).late(22,1,24980).path(23,UP).play(28),kept(4,{restarts:0,undecided:0}));
c('Lq','price is at the level, a trade 2 s older is sent again and again for 9 s (the usual form on both days), then price leaves upward','held: 4, no newer trade was hidden',
  ()=>visit(new Run().base(),20).late(22,2,25000).quotes(23,32).path(31,UP).play(36),kept(4,{restarts:0,undecided:0}));
c('Lr','a reconnect, and the first trade after it is 1 s late','the 3 tests stay, the watch starts again once',
  ()=>new Run().base().path(20,[25020,25020,25020]).do(22.55,r=>r.e.reconnects++).late(22,1).path(23,[25020,25020,25020]).play(27),kept(3,{restarts:1}));
// ---------- the same second twice
c('S1','two trades in the same second, both above the level','nothing changes',
  ()=>{const r=new Run().base().path(20,[25020,25020]);r.trade(21,25015,{arrive:.6});return r.path(22,[25020,25020]).play(25),r;},kept(3,{restarts:0}));
c('S2','same second twice, the second trade 20 points under the level, next second back above',
  'one look a second is the rule: nothing is lost, the stab is not seen',
  ()=>{const r=visit(new Run().base(),20);r.trade(22,24980,{arrive:.6});return r.path(23,UP).play(28),r;},kept(4,{restarts:0}));
// ---------- stamps ahead of the laptop's clock
for(const k of [1,2,3,4,5])c('A'+k,`stamps ${k} s ahead of the laptop for 30 s, one whole test inside`,'the test is seen: 4 held, no restart',
  ()=>{const r=new Run().base().path(20,[25020,25020]);for(let i=0;i<30;i++){const px=i<10?25020:[25012,25001,25000,25001,25012,25020][i-10]??25020;r.trade(22+i,px,{off:k});}
    return r.quotes(52,52+k).path(52+k,[25020,25020,25020]).play(57+k);},kept(4,{restarts:0}));
c('Ab','price is at the level, then stamps run 3 s ahead for 20 s while price falls to 24,980 and comes back, then all is normal',
  'broken once, or undecided; never held',
  ()=>{const r=visit(new Run().base(),20);[24990,24980,24980,24980,24985,24990,24995,25001,25005,25012,25012,25012].forEach((p,i)=>r.trade(23+i,p,{off:3}));
    return r.path(38,[25012,25020,25020,25020]).play(43);},{held:3,wiped:0,never:'held'});
c('Ab8','the same with stamps 8 s ahead (the page may not use such a price)','nobody saw it: undecided, never held',
  ()=>{const r=visit(new Run().base(),20);[24990,24980,24980,24980,24985,24990,24995,25001,25005,25012,25012,25012].forEach((p,i)=>r.trade(23+i,p,{off:8}));
    return r.path(44,[25012,25020,25020,25020]).play(49);},{held:3,wiped:0,undecided:1,never:'held'});
c('Dl','price is at the level, then every trade reaches the laptop 6 s late for 20 s while price falls to 24,980 and comes back',
  'nobody saw it in time: undecided, never held',
  ()=>{const r=visit(new Run().base(),20).quotes(23,50);for(let i=0;i<20;i++)r.trade(23+i,i>2&&i<12?24980:25001,{arrive:6.2});return r.path(50,[25012,25020,25020,25020]).play(55);},{held:3,wiped:0,undecided:1,never:'held'});
// ---------- quotes go on, nobody trades
for(const k of [6,20,60]){
  c('Q'+k,`no trade for ${k} s, quotes go on, no visit open`,'the 3 tests stay, the watch goes on',
    ()=>new Run().base().path(20,[25020,25020]).quotes(22,22+k).path(21+k,[25020,25020,25020]).play(25+k),kept(3,{restarts:0}));
  c('Qv'+k,`price is at the level, no trade for ${k} s, quotes go on, then it leaves upward`,'held: 4 (nothing was hidden)',
    ()=>{const r=visit(new Run().base(),20).quotes(23,23+k);return r.path(22+k,UP).play(27+k);},kept(4,{restarts:0,undecided:0}));
}
c('Q95','price is at the level, no trade for 95 s, quotes go on, then it leaves upward','no escape in 90 s: stalled 1',
  ()=>{const r=visit(new Run().base(),20).quotes(23,118);return r.path(117,UP).play(122);},kept(3,{stalled:1,restarts:0}));
c('Qm','one publication catches the quote half written (no quote age), price at the level, then it leaves upward','held: 4, nothing was missed',
  ()=>{const r=visit(new Run().base(),20);r.over=x=>x.t>x.T+22.9&&x.t<x.T+23.3?{fut_age:null}:{};return r.path(23,UP).play(28);},kept(4,{restarts:0,undecided:0}));
// ---------- the feed really stops
// From 20 s the engine's own guard steps in: data gap after 10 s without a futures quote, lifted after 20 s of fresh quotes.
const guard=(r,from,k)=>{if(k>10)r.do(from+10.2,x=>{x.e.blackout=true;}).do(from+k+20,x=>{x.e.blackout=false;x.e.gaps++;});return k>10?from+k+20:from+k;};
for(const k of [6,20,120]){
  c('G'+k,`a real gap of ${k} s, price unchanged, no visit open`,'the 3 tests stay, one restart',
    ()=>{const r=new Run().base().path(20,[25020,25020]),n=guard(r,22,k);for(let i=0;22+k+i<n+4;i++)r.trade(22+k+i,25020);return r.play(n+4);},kept(3,{restarts:1}));
  c('Gv'+k,`price is at the level, a real gap of ${k} s, price unchanged, then it leaves upward`,'undecided: 3 held, nothing failed',
    ()=>{const r=visit(new Run().base(),20),n=guard(r,23,k);let i=0;for(;23+k+i<n;i++)r.trade(23+k+i,25000);return r.path(23+k+i,UP).play(23+k+i+4.5);},kept(3,{restarts:1,undecided:1}));
  c('Gj'+k,`a real gap of ${k} s, price was 20 above the level and is 20 below it afterwards`,'nobody saw it: undecided, 3 held, 0 failed',
    ()=>{const r=new Run().base().path(20,[25020,25020]),n=guard(r,22,k);for(let i=0;22+k+i<n+4;i++)r.trade(22+k+i,24980);return r.play(n+4);},kept(3,{restarts:1}));
}
c('Gs','price is at the level, a silence of 5.2 s between two quotes (23 Dec 13:45), then it leaves upward','over 5 s: undecided, 3 held',
  ()=>new Run().base().path(20,[25012,25001]).trade(22,25000,{arrive:.1}).trade(27,25001,{arrive:.8}).path(28,[25012,25020,25020,25020]).play(33),kept(3,{restarts:1,undecided:1}));
c('Gvj','price is at the level, a real gap of 6 s, price 20 below it afterwards','nobody saw it: 3 held, 0 failed, undecided',
  ()=>{const r=visit(new Run().base(),20);return r.path(29,[24980,24980,24980]).play(33);},kept(3,{restarts:1,undecided:1}));
c('Gjr','after that gap price comes back above, tests the level and leaves','the old record counts again: 4 held, 0 failed',
  ()=>new Run().base().path(20,[25020,25020]).path(28,[24980,24980,24980,24995,25005,25012]).hold(34).play(41),kept(4,{restarts:1}));
c('Gp','the engine publishes nothing for 6 s while trades go on, price at the level','undecided: 3 held, nothing failed',
  ()=>{const r=visit(new Run().base(),20);r.do(23,x=>{x.mute=true;}).do(29,x=>{x.mute=false;});return r.path(23,[25000,25000,25000,25000,25000,25000,25001,25012,25020]).play(34);},kept(3,{restarts:1,undecided:1}));
// ---------- the data guard stops the page and lets it go on
c('P','the data guard pauses for 25 s, price at the level before, 12 above it after','undecided: 3 held, nothing failed',
  ()=>{const r=visit(new Run().base(),20);r.do(23,x=>{x.e.blackout=true;}).do(48,x=>{x.e.blackout=false;x.e.gaps++;});for(let i=0;i<25;i++)r.trade(23+i,25000);return r.path(48,[25012,25020,25020,25020]).play(53);},kept(3,{restarts:1,undecided:1}));
c('Pj','the data guard pauses for 25 s, price above the level before and below it after','nobody saw it: 3 held, 0 failed',
  ()=>{const r=new Run().base().path(20,[25020,25020]);r.do(22,x=>{x.e.blackout=true;}).do(47,x=>{x.e.blackout=false;x.e.gaps++;});for(let i=0;i<25;i++)r.trade(22+i,25020-2*i);return r.path(47,[24975,24975,24975,24975]).play(52);},kept(3,{restarts:1}));
// ---------- nothing may be inherited
const none={held:0,broke:0,gap:0,stalled:0};
c('D','the page stays open overnight, next day','nothing is inherited',()=>{
  const r=new Run().base().path(20,[25020]).play(22), T=at('2026-12-25','09:20:00');
  Object.assign(r.e,{day:'2026-12-25',open:at('2026-12-25','09:15:00'),hi:25020,lo:25020});r.T=T;r.t=T+.45;return r.path(0,[25020,25020,25020]).play(4);},none);
c('E','the weekly expiry changes','nothing is inherited',()=>new Run().base().do(20.2,r=>{r.e.w0='2027-01-05';}).path(20,[25020,25020,25020]).play(24),none);
c('Fm','the publication changes to another futures month, 120 points lower','another contract: nothing is inherited, nothing failed',()=>{const r=new Run().base().path(20,[25020,25020]).do(22.1,r=>{r.e.month='2027-01-28';}).path(22,[24900,24900,24900]);r.packet=true;return r.play(26);},none);
// ---------- the option charts (level 100 of the 25000 call; its zone is 0.40 either side)
const OUT=[101.2,100.1,100,100.1,101.2,101.6];
const opt=()=>{const r=new Run().path(0,Array(24).fill(25020)).options(0,[101.6,101.6]);r.packet=true;r.id=['25000|CE',100];for(const x of [2,8,14])r.options(x,OUT);return r;};
c('O0','option chart: nothing goes wrong','3 tests held',()=>opt().options(20,[101.6,101.6,101.6]).play(24),kept(3,{restarts:0}));
c('O3','option chart: two late trades in a row, together 4 s','the 3 tests stay',()=>opt().options(20,[101.6,101.6]).option(22,101.5,{off:-4}).option(23,101.6).play(25),kept(3,{restarts:0}));
c('O2','option chart: the strike leaves the eight for 3 minutes and comes back 4 % under the level','nobody watched it: 3 held, 0 failed',
  ()=>{const r=opt().options(20,[101.6,101.6]).path(24,Array(190).fill(25020)).options(22,Array(190).fill(96));r.over=x=>x.t>x.T+22&&x.t<x.T+202?{atm:25300}:{};return r.play(212);},kept(3,{restarts:1}));
c('O4','option chart: the weekly expiry changes','nothing is inherited',()=>opt().do(20.2,r=>{r.e.w0='2027-01-05';}).options(20,[101.6,101.6,101.6,101.6]).play(24),none);
c('O5','another strike at the same price','nothing is inherited',()=>{const r=opt().options(20,[101.6,101.6,101.6]).options(20,[101.6,101.6,101.6],{key:'24950|CE'});r.id=['24950|CE',100];return r.play(23);},none);
c('M','the at-the-money strike runs 900 points in 40 s (over 40 charts) while the future is quiet','the 3 futures tests stay',()=>{
  const r=new Run().base().path(20,[25020,25020]).quotes(22,75);r.packet=true;const all=[];for(let k=24000;k<=25200;k+=50)all.push(k+'|CE',k+'|PE');
  for(let i=0;i<60;i++)r.do(i+LAT,x=>{for(const k of all)x.e.marks[k]=[100,x.T+i];});r.over=x=>({atm:25000-50*Math.max(0,Math.min(18,Math.floor((x.t-x.T-28)/2)))});
  return r.path(75,[25020,25020,25020]).play(79);},kept(3));
// ---------- reload
c('R','the page is reloaded after 3 tests, price at the level','the 3 tests come back, the visit is undecided',()=>{
  const r=visit(new Run().base(),20).play(23);r.p=page({dir,mode,storage:r.p.storage});return r.path(25,UP).play(30);},kept(3,{restarts:1}));
c('Rd','reloaded the next morning','nothing is inherited',()=>{
  const r=new Run().base().path(20,[25020]).play(22), T=at('2026-12-25','09:20:00');r.p=page({dir,mode,storage:r.p.storage});
  Object.assign(r.e,{day:'2026-12-25',open:at('2026-12-25','09:15:00'),hi:25020,lo:25020});r.T=T;r.t=T+.45;return r.path(0,[25020,25020,25020]).play(4);},none);
// ---------- further attacks
c('C1','the laptop clock is set back by 1 s','the 3 tests stay (the trade seconds come from the exchange)',()=>{
  const r=new Run().base().path(20,[25020,25020]).play(22.2);r.t-=1;for(let i=0;i<4;i++)r.trade(22+i,25020,{arrive:-.65});return r.play(25);},kept(3));
c('F','the account reports a fault for a moment','the 3 tests stay',()=>new Run().base().path(20,[25020,25020]).do(21,r=>{r.e.fault=true;}).path(22,[25020,25020]).play(25),kept(3));

let bad=0; const rows=[];
const only=process.env.ONLY?.split(',');
for(const x of cases){
  if(only&&!only.includes(x.id))continue;
  let got,err=null; try{const r=x.fn();got=r.now();}catch(e){err=e.stack.split('\n').slice(0,3).join(' ');got={};}
  const miss=Object.entries(x.want).filter(([k,v])=>k==='never'?got.held>3:got[k]!==v);
  const ok=!err&&!miss.length; if(!ok)bad++;
  const say=err||`${got.held} held, ${got.broke} broken, ${got.gap} counted as broken unseen, ${got.stalled} stalled, ${got.unseen} crossed unseen, ${got.undecided} undecided, ${got.wiped} finished tests erased, ${got.restarts} restarts, no futures reading in ${got.blank} of ${got.pubs} publications`;
  rows.push({id:x.id,name:x.name,should:x.should,ok,got,say});
  console.log((ok?'ok   ':'FAIL ')+x.id.padEnd(5)+x.name+'\n        should: '+x.should+'\n        is:     '+say);
}
console.log(`\n${dir} · switch ${mode}: ${cases.length-bad} of ${cases.length} as they should be`);
if(out)fs.writeFileSync(out,JSON.stringify(rows,null,1));
process.exitCode=bad?1:0;
