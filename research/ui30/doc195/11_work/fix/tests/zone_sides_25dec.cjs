'use strict';
// docs/195 sections 5.2, 7.A, 7.B, 7.E and steps 2, 3. One zone, one identity, and each side's own history.
// These are ADDED fields (structure.facts.sides). Nothing here may move a point: that is proved over two whole recorded days
// by research/ui30/doc195/11_work/identical.mjs. LEVELS_SRC may point at another copy of the page module.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..');
const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:true}};
new Function('window',fs.readFileSync(process.env.LEVELS_SRC||path.join(root,'apex/static/insight-levels.js'),'utf8'))(w);
const L=w.ApexLevels,day='2026-12-24',W0='2026-12-29',T0=Date.parse(day+'T10:30:00+05:30')/1000;
const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
let passed=0,failed=0;
function check(name,fn){
  L.reset();w.niftyBreadth=[];
  try{fn();passed++;console.log('ok',name);}catch(e){failed++;console.error('FAIL',name,'·',String(e.message).split('\n').slice(0,3).join(' '));}
}
// One second of the page. lines = AVWAP lines standing now, the only levels near price besides 25100 and 25200 (round numbers).
function page({w0=W0,at=T0}={}){
  let t=at,last=null;
  const see=(px,lines,over={})=>{
    t+=over.step??1;const stamp=Math.floor(t)-(over.quiet||0),made=t+.35;
    w.niftyBreadth=[{day,made,stream:'cash',anchors:{day,made,generation:0,expiry:w0,previous:'2026-12-23',second:'2026-12-22',
      marks:{FUT:[px,Math.min(stamp,made)],...(over.marks||{})},options:{},future:{expiry:'2026-12-29',today:null,previous:null,second:null,
        pivots:lines.map((line,i)=>({kind:i%2?'low':'high',line,start:'09:'+(20+i),known:'09:'+(23+i)}))}}}];
    const p=t+.4,s={mode:'live',feed:'LIVE',now:ist(p),published_s:p,w0,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.1},eq:[],
      fut_ltp:px,fut:px,fut_age:.1,fut_trade_stamp_s:stamp,fut_trade_age_s:p-stamp,atm:25150,fo_close:'15:45',...(over.s||{})};
    last=L(s,over.side||'CE',{}).structure;return last;
  };
  // a walk of whole seconds, `n` seconds at each price
  const walk=(prices,lines,n=1)=>{for(const p of prices)for(let i=0;i<n;i++)see(p,lines);return last;};
  return {see,walk,wait:n=>{t+=n;},clock:()=>ist(t).slice(11),get last(){return last;},get fut(){return last.facts.sides?.FUT;},
    get sup(){return last.facts.sides.FUT.support;},get res(){return last.facts.sides.FUT.resistance;}};
}
// Volatility is not given, so a zone is 3 points wide to each side: a visit is within 3, leaving is 7.5, a break is 6 through.
const DOWN=[25160,25150,25140,25132,25131],UP=[25132,25140,25150,25160];          // a visit to 25130 from above that holds
const support=(p,lines=[25130])=>p.walk([...DOWN,...UP],lines);

check('a zone keeps one identity: contract, expiry, birth price and birth time',()=>{
  const p=page();support(p);const id=p.sup.id;
  assert.match(id,/^FUT\|2026-12-29\|25130\|2026-12-24 10:30:01$/);
  p.walk([25165,25170],[25130]);assert.equal(p.sup.id,id);
  assert.equal(p.sup.known,'10:30:01');assert.equal(p.sup.level,25130);assert.equal(p.sup.width,3);
});
check('a line that blinks for a few seconds comes back as the same zone, tested or not',()=>{
  const p=page();p.walk([25160,25160],[25130]);const id=p.last.facts.sides.FUT.below.id;assert.ok(id.includes('|25130|'));
  p.walk([25160,25160,25160],[]);assert.ok(!p.last.facts.sides.FUT.below?.id.includes('|25130|'),'gone while its line is gone');
  p.walk([25160],[25131]);assert.equal(p.last.facts.sides.FUT.below.id,id);assert.equal(p.last.facts.sides.FUT.below.level,25131);
});
check('another expiry never inherits a zone',()=>{
  const p=page();support(p);const id=p.sup.id;
  p.see(25160,[25130],{s:{w0:'2027-01-05'}});
  assert.equal(p.sup.id,null);assert.notEqual(p.last.facts.sides.FUT.below.id,id);
});
check('candidate, at the level, tested, each with its time',()=>{
  const p=page();p.walk([25160,25150],[25130]);let z=p.last.facts.sides.FUT.below;assert.equal(z.state,'candidate');assert.equal(z.visits,0);
  p.walk([25140,25132],[25130]);z=p.last.facts.sides.FUT.below;assert.equal(z.state,'undecided');assert.equal(z.why,'price is at the level');assert.equal(z.was,'candidate');assert.equal(z.visits,1);
  p.walk([25131,...UP],[25130]);assert.equal(p.sup.state,'tested');assert.equal(p.sup.since,'10:30:07');assert.equal(p.sup.firstTest,'10:30:07');assert.deepEqual([p.sup.visits,p.sup.held],[1,1]);
});
check('support that broke, then held from below, is resistance: first role and present role',()=>{
  const p=page();support(p);assert.deepEqual([p.sup.first,p.sup.role,p.sup.turned],['support','support',false]);
  p.walk([25150,25140,25131,25122,25115,25110],[25130]);                             // through it
  const b=p.last.facts.sides.FUT.above;assert.equal(b.state,'broken');assert.deepEqual([b.first,b.role],['support','resistance']);assert.equal(b.turned,false);
  p.walk([25121,25129,25128,25120,25110],[25130]);                                    // back up to it from below, and refused
  assert.equal(p.res.state,'tested');assert.deepEqual([p.res.first,p.res.role,p.res.turned],['support','resistance',true]);
  assert.deepEqual([p.res.visits,p.res.held,p.res.broke],[3,2,1]);
});
check('a break that is taken back is its own state',()=>{
  const p=page();support(p);p.walk([25150,25131,25122],[25130]);assert.equal(p.last.facts.sides.FUT.above.state,'broken');
  p.walk([25130,25135],[25130]);let z=p.last.facts.sides.FUT.below;assert.deepEqual([z.state,z.was],['undecided','broken'],'not back until it is two widths above');
  p.walk([25136],[25130]);z=p.last.facts.sides.FUT.below;assert.deepEqual([z.state,z.was,z.price],['came back','broken',25136]);assert.deepEqual([z.broke,z.back,z.turned],[1,1,false]);
});
check('a break taken back without a new visit is seen too',()=>{
  const p=page();support(p);p.walk([25150,25131,25122],[25130]);p.walk([25126,25135,25138],[25130]);
  const z=p.last.facts.sides.FUT.below;assert.deepEqual([z.state,z.back],['came back',1]);
});
check('no answer in 90 seconds is undecided, and what was known before is kept',()=>{
  const p=page();support(p);p.walk([25150,25140],[25130]);p.walk([25131],[25130],95);
  assert.equal(p.sup.state,'undecided');assert.equal(p.sup.why,'no answer in 90 seconds');assert.equal(p.sup.was,'tested');assert.equal(p.sup.stalled,1);assert.equal(p.sup.broke,0);
});
check('a gap in the price during a visit is undecided, never a failure',()=>{
  const p=page();support(p);p.walk([25150,25140,25131],[25130]);p.wait(20);p.see(25150,[25130]);
  assert.equal(p.sup.state,'undecided');assert.equal(p.sup.why,'the price was not seen');assert.equal(p.sup.was,'tested');assert.deepEqual([p.sup.broke,p.sup.unseen],[0,1]);
});
check('through a level while nobody watched is undecided, whatever the points say',()=>{
  const p=page();support(p);p.wait(20);p.see(25110,[25130]);
  const z=p.last.facts.sides.FUT.above;assert.equal(z.state,'undecided');assert.equal(z.why,'passed while the price was not seen');assert.deepEqual([z.broke,z.role],[0,'resistance']);
});
check('support has its own 30 second change while no resistance was ever tested',()=>{
  const p=page();support(p);p.walk([25160],[25130],40);
  assert.equal(p.last.facts.record.balance_30s,null,'the pair has none');
  assert.equal(p.res.id,null);assert.match(p.res.why,/held/);
  assert.equal(typeof p.sup.s30.change,'number');assert.equal(p.sup.s300.change,null);assert.equal(p.sup.s300.why,'watched only since 10:30:01');
  const q=page();q.walk([25160],[25130],40);q.walk([...DOWN,...UP],[25130]);assert.equal(q.sup.s30.change,null);assert.match(q.sup.s30.why,/^first held 10:30:47$/);
});
check('losing the resistance does not wipe the support',()=>{
  const p=page(),two=[25130,25170];
  p.walk([25150,25140,25131,25140,25150,25160,25169,25160,25150],two);assert.ok(p.sup.id&&p.res.id);
  p.walk([25150],two,35);assert.equal(typeof p.sup.s30.change,'number');assert.equal(typeof p.fut.both.s30.change,'number');
  assert.equal(p.fut.both.s30.change,p.last.facts.record.balance_30s,'both there: the same number as the pair has today');
  p.walk([25160,25169,25177],two);                                                    // the resistance breaks
  assert.equal(p.res.id,null);assert.match(p.res.why,/^25170 broke 10:30:47$/);assert.equal(p.res.last.level,25170);
  assert.equal(typeof p.sup.s30.change,'number','the support keeps its own');
  assert.equal(p.fut.both.s30.change,null);assert.match(p.fut.both.s30.why,/resistance/);
});
check('another level nearest now is compared with itself, and says so',()=>{
  const p=page(),two=[25130,25160];
  p.walk([...DOWN,...UP,25170,25180],two);p.walk([25170,25161,25170,25180],two);p.walk([25185],two,40);   // both held from above
  assert.equal(p.sup.level,25160);const own=p.sup.strength;assert.equal(p.sup.s30.other,undefined);
  p.walk([25175,25165,25155,25150,25145],two);                                       // 25160 breaks, 25130 is the nearest that held
  assert.equal(p.sup.level,25130);assert.equal(typeof p.sup.s30.change,'number');assert.equal(p.sup.s30.other,25160,'25160 stood here 30 seconds ago');
  assert.notEqual(p.sup.strength-p.sup.s30.change,own,'not compared with the old one');
});
check('the price stood on the other side then: no change, and the reason',()=>{
  const p=page();support(p);p.walk([25150],[25130],20);p.walk([25140,25131,25122,25115,25110],[25130]);p.walk([25121,25129,25120,25110],[25130]);
  assert.ok(p.res.id);assert.deepEqual(p.res.s30,{change:null,why:'the price was on the other side then'});
});
check('the change is split into place, age and tests, and the parts add up',()=>{
  const p=page();support(p);p.walk([25160],[25130],40);let q=p.sup.s30;
  assert.ok(Math.abs(q.place+q.age+q.tests-q.exact)<.051);assert.equal(q.place,0);assert.ok(q.age<0);assert.equal(q.tests,0);
  p.walk([25145],[25130],2);q=p.sup.s30;assert.ok(q.place>0,'nearer');assert.equal(q.tests,0);
  p.walk([25131,25140],[25130]);q=p.sup.s30;assert.ok(q.tests>0,'a second hold');assert.ok(Math.abs(q.place+q.age+q.tests-q.exact)<.051);
});
check('no fresh futures price: the last levels stay and say since when',()=>{
  const p=page();support(p);const id=p.sup.id;
  const r=p.see(25160,[25130],{s:{fut_age:9,fut_trade_age_s:9}});
  assert.equal(r.facts.sides.FUT.support.id,id);assert.match(r.facts.sides.FUT.paused,/since 10:30:09/);
});
check('no fresh price on another day or expiry: the old levels are not shown',()=>{
  const p=page(),old={fut_age:9,fut_trade_age_s:9};support(p);
  assert.ok(p.see(25160,[25130],{s:old}).facts.sides.FUT);
  assert.equal(p.see(25160,[25130],{s:{...old,w0:'2027-01-05'}}).facts.sides.FUT,undefined,'another expiry');
  const t=Date.parse('2026-12-28T09:15:02+05:30')/1000;
  assert.equal(p.see(25160,[25130],{s:{...old,now:ist(t),published_s:t}}).facts.sides.FUT,undefined,'the next day');
});
check('the held option has the same card',()=>{
  const p=page(),pos={strike:25150,rr:'CE',expiry:W0,t_in:T0,src:'x'};let t=T0;
  for(const x of [126,124,122,120.2,121.5,124,125]){t++;p.see(25160,[25130],{marks:{'25150|CE':[x,t]},s:{pos}});}
  const h=p.last.facts.sides.held;assert.equal(h.chart,'25150|CE');assert.equal(h.support.id,'25150|CE|2026-12-29|120|2026-12-24 10:30:01');
  assert.deepEqual([h.support.state,h.support.held],['tested',1]);
});
check('the opposite premium stands beside the held one, and is left out where it is not watched',()=>{
  const p=page(),pos={strike:25150,rr:'CE',expiry:W0,t_in:T0,src:'x'};let t=T0;
  for(const x of [114,116,118,119.8,118.5,116,115]){t++;p.see(25160,[25130],{marks:{'25150|CE':[240-x,t],'25150|PE':[x,t]},s:{pos}});}
  const o=p.last.facts.sides.opposite;assert.equal(o.chart,'25150|PE');assert.equal(o.resistance.level,120);assert.deepEqual([o.resistance.state,o.resistance.held],['tested',1]);
  t++;p.see(25160,[25130],{marks:{'25150|CE':[125,t]},s:{pos:{...pos,strike:24000}}});assert.equal(p.last.facts.sides.opposite,undefined);
  t++;p.see(25160,[25130],{marks:{'25150|CE':[125,t],'25150|PE':[115,t]}});assert.equal(p.last.facts.sides.held,undefined);assert.equal(p.last.facts.sides.opposite,undefined,'no trade, no pair');
});
check('the saved record keeps its forty names in their order',()=>{
  const p=page();p.walk([25150,25140,25131,25140,25150,25160,25169,25160,25150],[25130,25170]);
  const k=Object.keys(p.last.facts.record);assert.equal(k[0],'sigma15');assert.deepEqual(k.slice(36,40),['premiums_tested','tests','covered','value']);
});
console.log(passed+' passed, '+failed+' failed');process.exit(failed?1:0);
