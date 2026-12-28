'use strict';
// docs/195 section 5.2 and step 3, show only: while a trade is held, the levels of its option and of the other side of the same strike
// are always there, inside the eight charts or not, and nothing the score reads changes. Constructed publications, no engine.
//   node tests/held_pair_195.cjs     (SRC = another static folder · OLD = the folder before the change: then every result is compared with it)
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const dir=process.env.SRC||path.join(__dirname,'../apex/static'), old=process.env.OLD;
const load=(d,sw={})=>{const w={niftyBreadth:[],ApexSwitches:sw};new Function('window',fs.readFileSync(path.join(d,'insight-levels.js'),'utf8'))(w);return w;};
const day='2026-12-24',expiry='2026-12-29',T=Date.parse(day+'T10:00:00+05:30')/1000, ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
let bad=0,n=0;const test=(s,f)=>{n++;try{f();console.log('ok  ',s);}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,6).join(' | '));}};
const POS={key:'NIFTY|OPT|'+expiry+'|25500|PE',strike:25500,rr:'PE',expiry,t_in:T,qty:65,src:'apex_edge'};
// one publication, half a second after the full second `t`: `px` = price of each option that traded in it
function go(w,second,{atm=25500,px={},pos=POS,fut=25410,side='PE',late={}}={}){
  const t=second+.5, marks={FUT:[fut,t-.2]};for(const k in px)marks[k]=[px[k],t-.2-(late[k]||0)];
  w.niftyBreadth=[{day,made:t-.05,stream:'cash',anchors:{day,made:t-.05,generation:0,expiry,previous:'2026-12-23',second:'2026-12-22',marks,options:{},context:{depth:{}},
    future:{expiry,today:null,previous:null,second:null,pivots:[],earlier:[]}}}];
  return w.ApexLevels({now:ist(t),published_s:t,mode:'live',feed:'LIVE',w0:expiry,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.1},eq:[],
    domino:{sigma15:5},atm,pos,...(fut?{fut_ltp:fut,fut_age:.1,fut_trade_stamp_s:t-.2,fut_trade_age_s:.2}:{})},side,{brief:true}).structure;
}
// 25500 PUT comes down to 100, holds, leaves; the call rises to 110, is turned back, leaves
const P=[104,104,102,100.1,100,100.1,101.5,104],C=[106,106,108,109.9,110,109.8,108.5,106];
const start=w=>{let r;P.forEach((p,i)=>{r=go(w,T+i,{px:{'25500|PE':p,'25500|CE':C[i]}});});return r;};
test('inside the eight: own and other side carry the very levels of the scored charts, own first',()=>{
  const w=load(dir),r=start(w),q=r.facts.pair;A.ok(q);
  A.deepEqual([q.own.strike,q.own.side,q.own.price,q.other.side,q.other.price],[25500,'PE',104,'CE',106]);
  A.deepEqual([q.own.below.at,q.own.below.tested,q.own.below.held],[100,true,1]);A.deepEqual([q.other.above.at,q.other.above.tested],[110,true]);
  A.equal(r.reactions['25500|PE'].support.level,q.own.below.at);A.equal(r.reactions['25500|CE'].resistance.level,q.other.above.at);
  A.deepEqual([q.own.above.at,q.own.above.tested],[110,false]);                              // not tested yet is said, not hidden
});
test('calm: a level stays until the price is two widths through it, is marked while the price stands at it, and a nearer one waits a minute',()=>{
  const w=load(dir);start(w);let i=8;const at=(p,n=1)=>{let r;for(let k=0;k<n;k++)r=go(w,T+i++,{px:{'25500|PE':p,'25500|CE':106}});return r.facts.pair.own.below;};
  for(const p of [101,100.3,100.1,99.8,99.5,100.2,99.9,101]){const q=at(p);A.deepEqual([p,q.at,q.here,q.held>0],[p,100,p<=100.4,true]);}      // width 0.40; its record is that of a support all the time
  A.equal(at(99.1).at,95);                                                                    // 0.90 through: the next one below
  for(const p of [98,96.5,95.1,95,95.1,96.2,98])at(p);                                         // 95 holds as well, so both are lasting levels
  A.deepEqual([at(104).at,at(104,50).at],[95,95]);const q=at(104,12);A.deepEqual([q.at,q.here,q.held>0],[100,false,true]);      // back above 100: it has to stand for a minute
});
test('taken up first is a level two per cent away; only when there is none, the nearest one: never an empty side',()=>{
  const w=load(dir);let r;for(let i=0;i<4;i++)r=go(w,T+i,{px:{'25500|PE':101,'25500|CE':109}});
  const {own,other}=r.facts.pair;A.deepEqual([own.above.at,own.below.at,other.above.at,other.below.at],[110,100,110,100]);
  const y=load(dir);start(y);[99.1,98,96.5,95.1,95,95.1,96.2,98,101].forEach((p,i)=>go(y,T+8+i,{pos:null,px:{'25500|PE':p,'25500|CE':106}}));      // 100 and 95 have both held; then the purchase at 101
  A.equal(go(y,T+17,{px:{'25500|PE':101,'25500|CE':106}}).facts.pair.own.below.at,95);
});
test('Nifty moves away and the strike leaves the eight: both keep their tested levels, and go on learning',()=>{
  const w=load(dir);start(w);let r;
  for(let i=8;i<40;i++)r=go(w,T+i,{atm:25300,px:{'25500|PE':104+(i%3)*.1,'25500|CE':106-(i%3)*.1,'25300|PE':20,'25300|CE':190}});
  const q=r.facts.pair;A.equal(r.reactions['25500|CE'],undefined);                            // the call is out of the scored charts
  A.deepEqual([q.own.below.at,q.own.below.held,q.other.above.at,q.other.above.held,q.other.age],[100,1,110,1,0]);
});
test('no trade in the option for half a minute: the levels stay, with their age',()=>{
  const w=load(dir);start(w);let r;for(let i=8;i<38;i++)r=go(w,T+i,{px:{'25400|PE':50}});
  const q=r.facts.pair;A.deepEqual([q.own.price,q.own.age,q.own.below.at,q.own.why],[104,30,100,null]);
});
test('no futures price and no option price at all: the pair is still there and says why',()=>{
  const w=load(dir),r=go(w,T,{fut:null,px:{}});A.deepEqual([r.facts.pair.own.price,r.facts.pair.own.why,r.facts.ruler],[null,'waiting for a price',null]);
});
test('an option of another expiry: said, never read from the weekly one',()=>{
  const w=load(dir);let r;for(let i=0;i<9;i++)r=go(w,T+i,{px:{'25500|PE':104},pos:{...POS,expiry:'2027-01-05'}});
  A.deepEqual([r.facts.pair.own.price,r.facts.pair.own.why],[null,'other expiry, no chart']);
});
test('no trade: no pair, and the next trade starts with its own',()=>{
  const w=load(dir);start(w);A.equal(go(w,T+8,{pos:null,px:{'25500|PE':104}}).facts.pair,undefined);
  const q=go(w,T+9,{pos:{...POS,strike:25450},px:{'25450|PE':80,'25450|CE':130}}).facts.pair;A.deepEqual([q.own.strike,q.own.price,q.other.price],[25450,80,130]);
});
test('a second trade on the same strike has the whole record of the scored chart; another day has nothing of yesterday',()=>{
  const w=load(dir);start(w);for(let i=8;i<20;i++)go(w,T+i,{pos:null,px:{'25500|PE':104,'25500|CE':106}});          // sold; the scored chart goes on: 100 holds again
  [102,100.1,100,100.1,101.5,104].forEach((p,i)=>go(w,T+20+i,{pos:null,px:{'25500|PE':p,'25500|CE':106}}));
  let q=go(w,T+26,{px:{'25500|PE':104,'25500|CE':106}}).facts.pair;A.deepEqual([q.own.below.at,q.own.below.held,q.other.above.held],[100,2,1]);
  const y=load(dir);start(y);const next=T+4*86400-2700;y.niftyBreadth=[];                                               // 28 Dec 09:15: no price yet
  const s={now:ist(next+.5),published_s:next+.5,mode:'live',feed:'LIVE',w0:expiry,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.1},eq:[],atm:25500,pos:POS};
  A.deepEqual([y.ApexLevels(s,'PE',{brief:true}).structure.facts.pair.own.price,y.ApexLevels(s,'PE',{brief:true}).structure.facts.pair.own.why],[null,'waiting for a price']);
});
test('a pause stops an open visit from being judged',()=>{
  const w=load(dir);P.slice(0,5).forEach((p,i)=>go(w,T+i,{px:{'25500|PE':p}}));w.ApexLevels.interrupt();
  let r;P.slice(5).forEach((p,i)=>{r=go(w,T+5+i,{px:{'25500|PE':p}});});A.equal(r.facts.pair.own.below.tested,false);
});
// a long random walk: Nifty wanders over many strikes with two trades held; the option prices follow it
function walk(w,seconds,each){
  let a=20261224;const rnd=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296;};
  let x=25500;for(let i=0;i<seconds;i++){
    x+=(rnd()-.5)*9+(i<seconds/2?.12:-.16);const atm=Math.round(x/50)*50,px={};
    for(let k=atm-250;k<=atm+250;k+=50)for(const rr of ['CE','PE']){const m=(rr==='CE'?x-k:k-x);if(rnd()<.93)px[k+'|'+rr]=Math.max(.5,Math.round(20*(m/2+Math.sqrt(m*m/4+3600)))/20);}
    const pos=i>200&&i<seconds*.55?{...POS,strike:25500,rr:'CE',key:'a'}:i>seconds*.6?{...POS,strike:25600,rr:'PE',key:'b'}:null;
    each(go(w,T+i,{atm,px,pos,fut:x+30,side:pos?pos.rr:'CE',late:rnd()<.02?{[atm+'|CE']:3}:{}}),i,atm,pos);
  }
}
test('the picture charts have the same price and, for the same level, the same record as the scored chart while the strike is one of the eight',()=>{
  const w=load(dir);let same=0,out=0;
  walk(w,2400,(r,i,atm,pos)=>{if(!pos||!r.facts?.pair)return;for(const q of [r.facts.pair.own,r.facts.pair.other]){const x=r.reactions?.[q.strike+'|'+q.side];if(!x||q.age>0){out++;continue;}
    A.equal(q.price,x.price);for(const [mine,his] of [[q.below,x.support],[q.above,x.resistance]])if(mine&&his&&mine.at===his.level){same++;A.deepEqual([mine.held,mine.failed],[his.count,his.failed+his.stalled],'second '+i);}}});
  A.ok(same>400&&out>300,same+' '+out);
});
if(old)test('OLD: value, share, points, reactions, saved record, badges, tables and words are the same in every second',()=>{
  const a=[],b=[];walk(load(old),2400,r=>a.push(r));walk(load(dir),2400,r=>b.push(r));let pairs=0;
  a.forEach((r,i)=>{const {facts,...rest}=b[i],{pair,...f}=facts||{};if(pair)pairs++;A.deepEqual({...rest,...(facts?{facts:f}:{})},r,'second '+i);});A.ok(pairs>1500,'pairs '+pairs);
});
console.log(n-bad+' of '+n+' passed');process.exit(bad?1:0);
