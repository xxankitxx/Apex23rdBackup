'use strict';
// docs/195 sections 5.2 and 7.A. Does the level depend on the order in which the same lines arrive? Switch STEADY_LEVEL_ZONES.
// Off (today): yes, and these tests say so. On: no. LEVELS_SRC may point at another copy of the page module.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..'),src=fs.readFileSync(process.env.LEVELS_SRC||path.join(root,'apex/static/insight-levels.js'),'utf8');
const day='2026-12-24',W0='2026-12-29',T0=Date.parse(day+'T10:30:00+05:30')/1000,ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
let passed=0,failed=0;
function check(name,fn){try{fn();passed++;console.log('ok',name);}catch(e){failed++;console.error('FAIL',name,'·',String(e.message).split('\n').slice(0,4).join(' '));}}
const orders=a=>a.length<2?[a]:a.flatMap((x,i)=>orders([...a.slice(0,i),...a.slice(i+1)]).map(r=>[x,...r]));
function page(steady){
  const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:true,...(steady===undefined?{}:{STEADY_LEVEL_ZONES:steady})}};new Function('window',src)(w);
  let t=T0,last=null;
  const see=(px,lines,s={})=>{
    t+=1;const made=t+.35,p=t+.4;
    w.niftyBreadth=[{day,made,stream:'cash',anchors:{day,made,generation:0,expiry:W0,previous:'2026-12-23',second:'2026-12-22',marks:{FUT:[px,t]},options:{},
      future:{expiry:W0,today:null,previous:null,second:null,pivots:lines.map((line,i)=>({kind:i%2?'low':'high',line,start:'09:'+(20+i),known:'09:'+(23+i)}))}}}];
    last=w.ApexLevels({mode:'live',feed:'LIVE',now:ist(p),published_s:p,w0:W0,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.1},eq:[],
      fut_ltp:px,fut:px,fut_age:.1,fut_trade_stamp_s:t,fut_trade_age_s:p-t,atm:25150,fo_close:'15:45',...s},'CE',{}).structure;return last;
  };
  return {see,walk:(prices,lines,s)=>{for(const p of prices)see(p,lines,s);return last;},get rec(){return last.facts.record;},
    get levels(){return last.facts.tables.find(x=>x.title==='Nifty futures levels').rows.map(r=>r[0]).filter(x=>x>25105&&x<25195).sort((a,b)=>a-b);},
    get points(){return .15*last.quality*(last.value||0);},get last(){return last;}};
}
const THREE=[25120,25125,25130],VISIT=[25150,25150,25140,25131,25127,25126,25127,25134,25142,25150];
const each=(steady,run)=>new Set(orders(THREE).map(o=>JSON.stringify(run(page(steady),o))));

check('today (switch off or absent): three lines, six orders, more than one picture',()=>{
  for(const off of [false,undefined])assert.ok(each(off,(p,o)=>{p.walk([25150,25150],o);return p.levels;}).size>1);
});
check('on: the same three lines in the same second give one picture for all six orders',()=>{
  const got=each(true,(p,o)=>{p.walk([25150,25150],o);return p.levels;});assert.equal(got.size,1);assert.deepEqual(JSON.parse([...got][0]),[25122.5,25130]);
});
check('on: also when they come one after the other',()=>{
  assert.equal(each(true,(p,o)=>{for(let k=1;k<=3;k++)p.see(25150,o.slice(0,k));p.see(25150,o);return p.levels;}).size,1);
  assert.ok(each(false,(p,o)=>{for(let k=1;k<=3;k++)p.see(25150,o.slice(0,k));p.see(25150,o);return p.levels;}).size>1,'off: not so');
});
check('on: the same visit is credited to the same level with the same points',()=>{
  const run=(p,o)=>{p.walk(VISIT,o);return [p.rec.sup_level,p.rec.sup_held,p.rec.sup_strength,+p.points.toFixed(6)];};
  assert.equal(each(true,run).size,1);assert.ok(each(false,run).size>1,'off: not so');
});
check('on: many lines of one family have one vote together',()=>{
  const p=page(true),close={fut_prev:25124};p.walk([25150,25150],[25120,25120.5,25121,25121.5],close);
  assert.deepEqual(p.levels,[25122.75]);                       // half way from the AVWAP lines to the close, not in the crowd of AVWAP lines
});
check('on: while price is at the level its line may move, the level stands still',()=>{
  const p=page(true);p.walk([25150,25150,25140,25132],[25130]);
  for(const line of [25132,25134,25135,25135.5]){p.see(25131,[line]);assert.deepEqual(p.levels,[25130]);}
  p.see(25140,[25139]);assert.equal(p.rec.sup_held,1);assert.equal(p.rec.sup_level,25130);
  assert.deepEqual(p.levels,[25130,25139],'the line has gone on: a level of its own, not yet tested');
});
check('on: an untested level follows its line, and one that comes to the price is no test',()=>{
  const p=page(true);p.walk([25150,25150],[25130]);p.walk([25150],[25133]);assert.deepEqual(p.levels,[25133]);
  p.walk([25150,25150],[25149]);p.walk([25160,25170,25160],[25149]);assert.equal(p.rec.sup_held,null,'the line went to the price');
});
check('on: it never takes a last step towards a price that is about to reach it',()=>{
  const p=page(true);p.walk([25150,25150,25139],[25130]);p.see(25139,[25134]);assert.deepEqual(p.levels,[25130]);
  p.walk([25132,25140],[25134]);assert.deepEqual([p.rec.sup_level,p.rec.sup_held],[25130,1]);
});
check('a level is thrown away in the middle of a visit today, and kept with the switch on',()=>{
  for(const [on,held] of [[false,null],[true,1]]){const p=page(on);p.walk([25150,25150,25140,25131],[25130]);p.walk([25131,25140],[]);assert.equal(p.rec.sup_held,held);}
});
check('an open-interest wall that trembles with the futures-index difference can be tested only with the switch on',()=>{
  // strike 25140 plus the difference, 0 or 8 points from one second to the next. Then price goes up to it and is refused.
  const path=[...Array(9).fill(25120),25128,25134,25138,25139,25134,25128,25120];
  const run=on=>{const p=page(on);path.forEach((px,i)=>{const spot=px-(i%2?0:8);
    p.see(px,[],{spot,spot_range:{age:0},chain_expiry:W0,chain:[],pressure:{walls_up:[[25140,1e6]],walls_dn:[],chain_age:10,chain_rejected:null}});});return p.rec;};
  assert.equal(run(false).res_held,null,'today it is a new level every second and is never tested');
  const r=run(true);assert.deepEqual([r.res_level,r.res_held],[25140,1]);
});
console.log(passed+' passed, '+failed+' failed');process.exit(failed?1:0);
