'use strict';
// Doc 195: two facts that must never be mixed. THIS TRADE gave back so much from its own best; THE DAY gave back so much from its best
// closed total. The account's real closed trades of 23 and 24 Dec 2026. Uses the page rig of trade_view_25dec.cjs, no browser.
//   node tests/giveback_195.cjs
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const src=fs.readFileSync(path.join(__dirname,'trade_view_25dec.cjs'),'utf8'),stop=src.indexOf("test('Pullback: stop");assert(stop>0);
const rig=src.slice(0,stop).replace("'\\nreturn {register(","'\\nreturn {lockGain:typeof lockGain===\"undefined\"?null:lockGain,register(");
const {page,flat,held}=new Function('require','__dirname','process','console',rig+'\nreturn {page,flat,held};')(require,__dirname,process,console);
let n=0;const test=(name,fn)=>{n++;try{fn();}catch(e){console.error('FAIL',name,'\n ',String(e.message).split('\n').slice(0,6).join('\n  '));process.exitCode=1;}};
const near=(a,b,d=.011)=>assert(Number.isFinite(a)&&Math.abs(a-b)<=d,`${a} is not ${b}`);

// in, out, purchase time, book, strike, side, units, rule price in, best points of the rule price, paid, sold, both charges, after charges
const row=([time_in,time_out,t_in,book,strike,rr,qty,entry,peak_pts,fill_entry,fill_exit,fees_rs,net_rs,reason])=>({time_in,time_out,t_in,trigger_t:t_in-.3,src:book,key:`NIFTY|OPT|2026-12-29|${strike}|${rr}`,strike,rr,
  dir:rr==='CE'?1:-1,expiry:'2026-12-29',qty,lots:qty/65,entry,peak_pts,fill_entry,fill_exit,fees_rs,net_rs,pnl_rs:0,reason,true_fill:true,fill_in:'sweep',fill_out:'sweep',hold_s:600});
const D23=[['09:24:01','09:31:20',1797998041.0859,'noise_brk',25450,'CE',520,173.65,8.35,174.0125,154.11875,241.87,-10586.62,'TRAIL'],
  ['09:33:48','09:46:28',1797998628.0087,'apex_edge',25400,'CE',520,173.45,35.2,171.55,208.3875,295.48,18860.02,'TARGET'],
  ['10:22:22','10:58:05',1798001542.3192,'spot_orb45',25450,'PE',585,184.5,24.15,182.55,165.60555555555555,281.35,-10193.85,'STOP'],
  ['14:16:55','14:19:21',1798015615.2648,'spot_orb45',25500,'CE',650,149.9,11.15,147.925,159.145,289.17,7003.83,'BOOK at 25500']].map(row);
const D24=[['09:28:57','09:45:54',1798084737.6242,'apex_edge',25500,'PE',715,136.15,29.2,135.7,165.25,317.81,20810.44,'TARGET'],
  ['10:00:13','10:26:48',1798086613.5765,'spot_orb45',25450,'PE',780,150.55,35.85,149.9,167.45,350.7,13338.3,'LOCK'],
  ['11:06:54','11:10:50',1798090614.8295,'apex_edge',25400,'PE',845,154.05,.15,154.06153846153848,138.51923076923077,330.62,-13463.87,'STOP'],
  ['11:45:59','12:15:59',1798092959.5093,'apex_edge',25350,'CE',845,139.05,9.35,138.6,136.55,321.54,-2053.79,'TIME']].map(row);
const sum=a=>+a.reduce((s,t)=>s+t.net_rs,0).toFixed(2);
const book=a=>({trades:a.length,acct:{day_rs:sum(a),wins:a.filter(t=>t.net_rs>0).length,losses:a.filter(t=>t.net_rs<0).length}});
const after=(a,k,x={})=>flat({trades:a.slice(0,k).reverse(),book:book(a.slice(0,k)),...x});       // the engine sends the newest first
const open=(t,last,x={})=>({key:t.key,strike:t.strike,rr:t.rr,dir:t.dir,expiry:t.expiry,lots:t.lots,qty:t.qty,entry:t.entry,last,best_prem:t.entry,peak_pts:0,true_fill:true,fill_entry:t.fill_entry,fill_in:'sweep',
  buy_fee:76.27,t_in:t.t_in,trigger_t:t.trigger_t,hold_s:600,time_in:t.time_in,src:t.src,source_instance:t.src,g:{delta:.5},...x});
const holding=(a,k,last,x)=>({...after(a,k),pos:open(a[k],last,x)});
const day=v=>[v.dayBestRs,v.dayBestAt,v.dayBackRs];

test('24 Dec, the day: best closed total 34,148.74 at 10:26, 15,517.66 of it gone at the end',()=>{
  const want=[[20810.44,'09:45:54',0],[34148.74,'10:26:48',0],[34148.74,'10:26:48',13463.87],[34148.74,'10:26:48',15517.66]];
  want.forEach((w,i)=>{const g=page();g.set(after(D24,i+1));const v=g.refresh();near(v.dayBestRs,w[0]);assert.equal(v.dayBestAt,w[1]);near(v.dayBackRs,w[2]);near(v.today.rs,w[0]-w[2]);});
});
test('23 Dec, the day: nothing is "given back" while no sale has stood above zero; then 3,190.02 at the end',()=>{
  const g=page();g.set(after(D23,1));assert.deepEqual(day(g.refresh()),[null,null,null]);
  for(const [k,back] of [[2,0],[3,10193.85],[4,3190.02]]){g.set(after(D23,k));const v=g.refresh();near(v.dayBestRs,8273.4);assert.equal(v.dayBestAt,'09:46:28');near(v.dayBackRs,back);}
});
test('no trade yet: no best, nothing given back',()=>{const g=page();g.set(flat());assert.deepEqual(day(g.refresh()),[null,null,null]);assert.equal(g.view().tradeBackRs,null);});
test('the open trade never moves the day: the same three figures at any price',()=>{
  for(const px of [60,150,186.4,400]){const g=page();g.set(holding(D24,1,px));const v=g.refresh();assert.equal(v.status,'held');near(v.dayBestRs,20810.44);near(v.dayBackRs,0);}
});
test('this trade while held: from its own best price to now, both before the charge of selling',()=>{
  const g=page();g.set(holding(D24,1,186.4));let v=g.refresh();near(v.bestRs,28393.73);near(v.tradeBackRs,0);
  g.set(holding(D24,1,167.6));v=g.refresh();near(v.bestRs,28393.73);near(v.tradeBackRs,14664);near(v.bestRs-v.netRs,v.tradeBackRs);
});
test('this trade after the sale: best and result after BOTH charges, kept with the receipt until the next purchase',()=>{
  const g=page();g.set(holding(D24,1,186.4));g.refresh();g.set(after(D24,2));let v=g.refresh();
  assert.equal(v.status,'sold');near(v.netRs,13338.3);near(v.bestRs,28119.3);near(v.tradeBackRs,14781);near(v.bestRs-v.netRs,v.tradeBackRs);near(v.dayBackRs,0);   // the trade gave back, the day did not
  g.clock.ms+=61000;g.set(after(D24,2));v=g.refresh();assert.equal(v.status,'flat');near(v.receipt.bestRs,28119.3);near(v.receipt.backRs,14781);assert.equal(v.bestRs,null);
  g.set(holding(D24,2,154.2));v=g.refresh();assert.equal(v.receipt,null);assert.equal(v.tradeBackRs,null);                                                     // the next trade inherits nothing
});
test('a trade that never stood above its cost gave nothing back, held or sold; the day did',()=>{
  const g=page();g.set(holding(D24,2,140));let v=g.refresh();assert.equal(v.tradeBackRs,null);g.set(after(D24,3));v=g.refresh();assert.equal(v.status,'sold');assert.equal(v.tradeBackRs,null);near(v.dayBackRs,13463.87);
});
test('a gain that became a loss: 23 Dec 10:22, best +14,987, result −10,194',()=>{
  const g=page();g.set(holding(D23,2,208.65,{buy_fee:71.7}));let v=g.refresh();near(v.bestRs,15196.8);g.set(after(D23,3));v=g.refresh();near(v.bestRs,14987.15);near(v.tradeBackRs,25181);
});
test('a reload after the sale: the best comes from the row, and without it the page says nothing',()=>{
  const g=page();g.set(after(D24,2));near(g.refresh().receipt.bestRs,28119.3);
  const q=page(),bare=D24.map(({peak_pts,...t})=>t);q.set(after(bare,2));const r=q.refresh().receipt;assert.equal(r.bestRs,null);assert.equal(r.backRs,null);near(q.view().dayBestRs,34148.74);
});
test('rows that do not add up to the day (more than were sent, or one unknown): no figure instead of a wrong one',()=>{
  const g=page();g.set({...after(D24,4),trades:D24.slice(1).reverse()});assert.deepEqual(day(g.refresh()),[null,null,null]);
  g.set({...after(D24,4),trades:[{...D24[3],net_rs:null},...D24.slice(0,3).reverse()]});assert.deepEqual(day(g.refresh()),[null,null,null]);
});
test('a book without its own fills is counted on its rule result',()=>{
  const g=page(),a=[[300,'09:50:00'],[-120,'10:10:00']].map(([pnl_rs,time_out])=>({...D24[0],true_fill:undefined,net_rs:undefined,pnl_rs,time_out}));
  g.set(flat({trades:a.slice().reverse(),book:{trades:2,pnl_rs:180,wins:1}}));const v=g.refresh();near(v.dayBestRs,300);assert.equal(v.dayBestAt,'09:50:00');near(v.dayBackRs,120);
});
test('the lock is named by what its floor keeps, not by the +18 % that switched it on',()=>{
  const g=page();assert(g.lockGain,'no lockGain');const p=open(D24[1],177.65,{lock_armed:true,lock_pct:18,lock_floor:159.885});
  assert.equal(g.lockGain(p),6);assert.equal(g.lockGain({...p,lock_floor:167.76}),11);assert.equal(g.lockGain({...p,true_fill:false}),6);assert.equal(g.lockGain({...p,lock_floor:null}),null);
});
test('the live card: the trade in its money line, the day in the line of the day, never in one sentence',()=>{
  const w={performance:{now:()=>0}};for(const f of ['score-trail.js','live-card.js'])new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static',f),'utf8'))(w);
  const box={getItem:()=>null,setItem(){}},step=v=>w.ApexLiveCard.control({store:box,clock:()=>0,wall:()=>1798088000}).step(null,v).m,g=page();
  g.set(holding(D24,1,186.4));g.refresh();g.set(holding(D24,1,167.6));let m=step(g.refresh());
  assert.equal(m.money.b,'best +₹28,394 ▼ ₹14,664');assert.doesNotMatch(m.money.b+m.money.c+m.money.d,/day/i);assert.equal(m.small[0].label,'BOOKED TODAY');
  // 30 Dec: a premium high cannot establish an attainable full-size profit.
  g.set(after(D24,2));m=step(g.refresh());assert.match(m.foot,/^SOLD \+₹13,338 .* · High print ₹186\.40 · Paper exit ₹167\.45$/);assert.deepEqual([m.money.label,m.money.text,m.money.b,m.money.d],['TODAY AFTER CHARGES','+₹34,149','2 won · 0 lost','']);
  assert.doesNotMatch(m.foot,/28,119|14,781/);assert.match(m.footMore,/full order/i);
  g.set(holding(D24,2,154.2));g.refresh();g.set(after(D24,3));m=step(g.refresh());assert.doesNotMatch(m.money.b,/▼/);assert.deepEqual([m.money.text,m.money.b],['+₹20,685','2 won · 1 lost']);assert.equal(m.money.d,'Day best +₹34,149 ▼ ₹13,464');
  g.set(holding(D24,3,139));m=step(g.refresh());assert.equal(m.small[0].label,'BOOKED TODAY · BEST +₹34,149 ▼ ₹13,464');assert.equal(m.small[0].text,'+₹20,685');assert.match(m.small[0].tip,/closed trades only/i);
  for(const s of [m.money.b,m.money.c,m.small[0].label])assert(s.split(/\s+/).length<=12,s);
  const q=page();q.set(after(D24,4));m=w.ApexLiveCard.control({store:{getItem:()=>null,setItem(){}},clock:()=>0,wall:()=>1798094000}).step(null,q.refresh()).m;            // no trade, a fresh page
  assert.equal(m.money.d,'Day best +₹34,149 ▼ ₹15,518');
});
test('a fall larger than the best is ALL, never more than the gain (23 Dec 10:22: best +14,987, result −10,194)',()=>{
  const w={performance:{now:()=>0}};for(const f of ['score-trail.js','live-card.js'])new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static',f),'utf8'))(w);
  const box={getItem:()=>null,setItem(){}},step=v=>w.ApexLiveCard.control({store:box,clock:()=>0,wall:()=>1798003000}).step(null,v).m,g=page();
  g.set(holding(D23,2,208.65,{buy_fee:71.7}));g.refresh();g.set(holding(D23,2,166.05,{buy_fee:71.7}));let m=step(g.refresh());
  assert.equal(m.money.b,'best +₹15,197 ▼ ALL');assert.equal(m.small[0].label,'BOOKED TODAY');
  g.set(after(D23,3));m=step(g.refresh());assert.match(m.foot,/ · High print ₹208\.65 · Paper exit ₹165\.61$/);assert.deepEqual([m.money.text,m.money.b],['−₹1,920','1 won · 2 lost']);assert.equal(m.money.d,'Day best +₹8,273 ▼ ALL');
  g.set(holding(D23,3,150,{buy_fee:75}));m=step(g.refresh());assert.equal(m.small[0].label,'BOOKED TODAY · BEST +₹8,273 ▼ ALL');assert.equal(m.small[0].text,'−₹1,920');
});
console.log(process.exitCode?'FAILED':'PASS',n,'giveback cases');
