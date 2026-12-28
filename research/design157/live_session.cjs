'use strict';
// Constructed messages only. No broker, tape, HTTP, Python or real writes.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..'),source=file=>fs.readFileSync(path.join(root,'apex',file),'utf8');
const w={evidenceObserver:true};
for(const name of ['levels','stocks','flows','model','research'])
  vm.runInNewContext(source('static/insight-'+name+'.js'),{window:w});
const {create,move,required,fees,sweep,termChanges,priceCandidate}=w.ApexResearch;
const day='2026-12-22',front=day,next='2026-12-29';
const t=Date.parse(day+'T10:00:00+05:30')/1000;
const key=(strike,rr)=>'NIFTY|OPT|'+front+'|'+strike+'|'+rr;
const sample=sec=>({
  now:new Date((t+sec+19800)*1000).toISOString().slice(0,19).replace('T',' '),published_s:t+sec,
  mode:'live',champion:'conductor',feed:'LIVE',w0:front,w1:next,reconnects:0,
  blackout:{on:false,gaps_today:0},health:{lag_s:.3},atm:25000,lot_size:65,slice_limit:1755,
  book:{capital:100000},trades:[],greek_age_s:.1,fut_ltp:25010,fut_trade_age_s:.2,fut_age:.1,
  heroes:[24900,24950,25000,25050,25100].flatMap(strike=>['CE','PE'].map(rr=>({
    rr,strike,bid:99,ask:100,iv:15,age_s:.2,bqty:2000,aqty:2000,depth_age_s:.1,depth_bid:99,
    depth_bqty:2000,ttq:1000+65*sec,sbo:10,sso:10,imb_o:0,imb_q:0,
    delta:rr==='CE'?.5:-.5,gamma:.004,theta:-.01,vega:3})))
});
const s=sample(0),h=s.heroes[4],put=s.heroes[5];
assert.equal(sweep([[99,65],[98,65]],130,false),98.5);
assert.equal(sweep([[99,65]],130,false),null);
assert.equal(sweep([[99,65],[100,65]],130,false),null);
assert.equal(sweep([[99,65],[99,65]],130,true),null);
assert.equal(sweep([[99,65],[100,65]],130,true),99.5);
assert.equal(sweep([[99,0]],1,true),null);
assert.ok(Math.abs(fees(1756,100000,false,1755)-(1.18*(40+35.63)+150))<.00001);
assert.equal(move(h,80,5,-1),move(put,-80,5,-1));
assert.equal(move({...h,gamma:.5},100,0,0),99.75);
assert.ok(required(h,10,5,-1)>required(h,10,5,0));
assert.equal(required(h,500,5,0),null);
const depth={stamp:t-.1,received:t-.1,asks:[[100,1200,7]],bids:[[99,1000,9]],volume:100};
const a={qty:975,coverage:86,grade:'Well supported',score:41,net:41,pending:false,rows:Array.from({length:6},()=>({value:23}))};
const judge=(d=depth,extra={},model=h)=>priceCandidate(s,model,{...a,...extra},d,{resistance:{distance:60}},{n:0});
assert.equal(judge().why,'Eligible for comparison');
const missingPriceInput=(override,qty)=>priceCandidate({...s,...override},h,{...a,qty},depth,{},{}).why;
assert.match(missingPriceInput({slice_limit:undefined},975),/Quantity 975 known .*slice limit/);
assert.match(missingPriceInput({lot_size:0},975),/Lot size/);
assert.match(missingPriceInput({},976),/lot quantity/);
assert.match(missingPriceInput({slice_limit:0},null),/lot quantity/);
assert.equal(judge({...depth,stamp:t+.1}).buy,undefined);
assert.equal(judge({...depth,bids:[]}).bid,undefined);
assert.equal(judge({...depth,bids:[[99,200,5]]}).bid,undefined);
assert.equal(judge(depth,{score:null}).why,'Combined grade withheld');
assert.equal(judge(depth,{pending:true}).why,'Confirmation or support incomplete');
assert.equal(judge(depth,{qty:1040},{...h}).needs,undefined);
assert.equal(judge(depth,{}, {...h,gamma:null}).bid,99);
assert.equal(judge(depth,{}, {...h,gamma:null}).needs,undefined);
const terms=(at,v)=>({t:at,monthly:next,
  terms:{[front]:{'25000|CE':[100+v,101+v,at]},[next]:{'25000|CE':[120,121,at]}},
  oi:{[front]:{'25000|CE':[200-5*v,at]},[next]:{'25000|CE':[400+v,at]}}});
let result=termChanges(terms(t,10),s,terms(t-60,0));
assert.equal(result.calendars.length,1);
assert.equal(result.calendars[0].change,-10);
assert.equal(result.shifts[0].overlap,10);
assert.equal(termChanges(terms(t,10),s,terms(t-50,0)).shifts.length,0);
assert.equal(termChanges(terms(t+1,10),s,terms(t-60,0)).calendars.length,0);
assert.equal(termChanges(terms(t,10),{...s,atm:25050},terms(t-60,0)).calendars.length,0);
const exitCase={...sample(1),conductor:{parallel:[{book:'test',active:true,accounting:{pending:{
  key:key(25000,'CE'),t_in:t-20,exit_trigger_t:t,t_out:t+.8,qty:975,depth_buy:98
}}}]}};
const snap=(stamp,qty)=>({t:t+1,depth:{'25000|CE':{stamp,received:stamp,bids:[[99,qty,1]]}}});
const quote=w.ApexResearch.exits;
assert.equal(quote(exitCase,[snap(t-.1,2000)],[]).length,0);
assert.equal(quote(exitCase,[snap(t-.1,2000),snap(t+.2,2000)],[])[0].price,99);
assert.equal(quote(exitCase,[snap(t+.1,65),snap(t+.2,2000)],[])[0].price,undefined);
assert.equal(quote({...exitCase,published_s:t+8},[snap(t+7,2000)],[])[0].net,undefined);
const position={key:key(25000,'CE'),src:'test',qty:975,strike:25000,rr:'CE',entry:91,trigger_t:t+.5,t_in:t+.8};
function auxiliary(m){
  const b=require('./live_avwap.cjs').observer(m);
  b.anchors.context={...terms(m.published_s,2),oiClock:'field',markets:{'BANK|SPOT':[51111,m.published_s]},
    depth:{'25000|CE':{...depth,received:m.published_s,stamp:m.published_s}}};
  // Same roster cardinality as production. Only one row has valid weight.
  b.stream='ok';b.stocks=[['EXAMPLE',1,'Example',m.published_s,270],
    ...Array.from({length:49},(_,i)=>['MISSING'+i,0,'Missing',null,null])];
  return b;
}
// The front contract on expiration day loses prior-location credit only
// for the shared decrease. Mirror the same comparison on the put.
const decay=auxiliary(s);
for(const k of ['25000|CE','25000|PE']){
  decay.anchors.options[k]=[90,110,120];
  decay.anchors.marks[k]=[100,t];
}
decay.anchors.swings=null;
w.niftyBreadth=[decay];
const pair=w.ApexLevels(s,'CE',{}).anchor.breakdown.pairs[0];
assert.equal(pair.own.open,.5);assert.equal(pair.opp.open,-.5);
const hist=create(),calc=w.ApexEvidence.create(),b=auxiliary(s);
w.niftyBreadth=[b];
let f=calc.next(s,'CE',null),data=hist.sample(s,f,b);
assert.equal(data.rows.length,8);assert.equal(data.stress.n,12);
assert.equal(data.market.markets.length,1);assert.equal(data.market.stocks.length,1);
assert.equal(data.rows.find(r=>r.k==='25000|CE').bid,99);
const held={...sample(1),pos:position};
const after=auxiliary(held);
after.anchors.context.depth['25000|CE'].bids=[[99,300,1],[98,1000,5]];
w.niftyBreadth=[after];
f=calc.next(held,'CE',null);data=hist.sample(held,f,after);
// Events are identified by contract, side and price (docs/183 E-02): ₹99
// loses eight orders and 700 units, ₹98 appears with five orders and 1,000
// units, the bid book as a whole has three orders fewer.
const tracked=data.books.find(r=>r.k==='25000|CE');
const level=(side,mark)=>tracked.pulses.find(p=>p.k==='25000|CE'&&p.side===side&&p.mark===mark);
assert.equal(tracked.pulses.length,2);
assert.equal(level(0,99).delta,-8);assert.equal(level(0,99).size,-700);assert.equal(level(0,99).cls,'withdrawal');
assert.equal(level(0,98).delta,5);assert.equal(level(0,98).size,1000);assert.equal(level(0,98).cls,'build');
assert.equal(level(0,99).depthDelta,-3);assert.equal(level(0,98).depthDelta,-3);
assert.equal(level(0,99).volume,0);assert.equal(level(0,99).attributed,0);
// The larger change sorts first in the list, but the single legacy pulse is the best-bid event.
assert.equal(tracked.pulses[0],level(0,98));assert.equal(tracked.strongest,level(0,98));
assert.equal(data.books[0],tracked);
assert.ok(data.books[0].pulse);assert.equal(data.books[0].pulse.delta,-8);
assert.equal(data.books[0].pulse.depthDelta,-3);assert.equal(data.books[0].pulse.mark,99);
assert.ok(data.peak.price>98&&data.peak.price<99);assert.equal(data.markers.length,1);
assert.equal(data.rows.length,1);assert.equal(f.reviews[0].entry.capturedBy,'observer');
const restored=w.ApexEvidence.create(),saved=JSON.parse(JSON.stringify(calc.journal()));
restored.merge(held,saved);
assert.equal(restored.review(held)[0].entry.at,t);
assert.equal(restored.review({...held,pos:{...position,trigger_t:t+.4}})[0].entry,undefined);
assert.equal(restored.review({...held,champion:'wrong'})[0].entry,undefined);
saved.entries[0][1].lead=-.2;
restored.merge(held,saved);
assert.equal(restored.review(held)[0].entry,undefined);
assert.ok(hist.sample({...sample(5),blackout:{on:true}},f,b).paused);
assert.equal(hist.sample(sample(7),calc.next(sample(7),'CE',null),b).route,'waiting');
// Exercise the real reader and serializer with in-memory file and pipe doubles.
const files=new Map(),events={},boot={exports:{}};
let now=t;
const fake={
  statSync:p=>({size:(files.get(p)||'').length}),readFileSync:p=>files.get(p),
  existsSync:p=>files.has(p),appendFileSync:(p,x)=>files.set(p,(files.get(p)||'')+x),
  writeFileSync:(p,x)=>files.set(p,x),renameSync:(src,dst)=>{files.set(dst,files.get(src));files.delete(src);}
};
const world={global:{},__dirname:'/',module:boot,process:{stdin:{},pid:123},console,
  Buffer:{byteLength:x=>x.length},Date:class extends Date {static now(){return now*1000;}},
  require:p=>{
    if(p==='node:fs')return fake;
    if(p==='node:path')return path;
    if(p==='node:readline')return {createInterface:()=>({on:(key,fn)=>{events[key]=fn;}})};
    vm.runInNewContext(source('static/'+p.replaceAll('\\','/').split('/').at(-1)),{window:world.global.window});
  }};
vm.runInNewContext(source('session_evidence.cjs'),world);
const worker=()=>boot.exports.main('out','public');
worker();
const snapshot=()=>JSON.parse(files.get(path.join('out','current.json')));
function send(seq,m){
  now=m.published_s;
  files.set(path.join('public','nifty_breadth.json'),JSON.stringify(auxiliary(m)));
  events.line(seq+'\t'+JSON.stringify(m));
}
send(2,s);
const start=snapshot();
assert.equal(start.candidates.length,10);assert.equal(start.analysis.rows.length,8);
send(4,held);
const opened=snapshot();
assert.equal(opened.journal.entries[0][1].at,t);
assert.equal(opened.health.starts,1);
worker();
const end={...sample(2),trades:[{...position,pnl_rs:-3500}]};
send(8,end);
assert.equal(snapshot().health.starts,2);
assert.equal(snapshot().health.skipped,1);
assert.equal(snapshot().journal.entries[0][1].at,t);
assert.equal(snapshot().analysis.counts.n,3);
send(10,{...sample(3),mode:'demo'});
assert.equal(snapshot().at,t+2);
const lines=files.get(path.join('out',day+'.jsonl')).trim().split('\n');
assert.equal(lines.length,3);
assert.equal(JSON.parse(lines[0]).other.contract[1],'PE');
assert.equal(JSON.parse(lines[1]).other,null);
// Minimal DOM doubles check every expandable section, safe fallback and identity.
const nodes=new Map();
function node(id){
  if(!nodes.has(id))nodes.set(id,{open:true,parentElement:{open:true,addEventListener(){}},lastElementChild:{},addEventListener(){}});
  return nodes.get(id);
}
let stashed=null;
const browser={ApexEvidence:w.ApexEvidence};
const panel=source('static/session-panel.js').replace('window.SessionPanel={','window.setSnapshot=p=>{saved=p;};window.SessionPanel={');
vm.runInNewContext(panel,{window:browser,document:{getElementById:node}});
browser.setSnapshot(start);
const ui=browser.SessionPanel,m=w.ApexEvidence.create();
const raw=m.next(s,'CE',null);
const chosen=ui.choose(s,raw,m);
assert.equal(chosen.sessionStamp,t);
ui.paint(s,chosen);
assert.equal(node('sessionEvidence').hidden,false);
for(const id of ['Room','Zones','Queue','Breadth','Risk','Health']){
  const html=node('session'+id).lastElementChild.innerHTML;
  assert.match(html,/<table>/);
  assert.doesNotMatch(html,/NaN|undefined|Infinity/);
}
assert.equal(ui.choose({...s,reconnects:1},raw,m),raw);
assert.equal(ui.choose({...s,atm:s.atm+50},raw,m),raw);
assert.equal(ui.choose({...s,published_s:t+4},raw,m),raw);
assert.equal(ui.choose({...s,published_s:t-.1},raw,m),raw);
assert.equal(ui.choose(held,raw,m),raw);
browser.setSnapshot(opened);
m.merge(held,opened.journal);
const review=ui.choose(held,m.next(held,'CE',null),m);
assert.equal(review.reviews[0].entry.at,t);ui.paint(held,review);
assert.match(node('sessionRoom').lastElementChild.innerHTML,/Pre-trigger/);
browser.apexPanelPolls={indicators:{received:2,tries:4,last:t,errors:0,status:'Not ready'}};
ui.paint(s,raw);
assert.match(node('sessionHealth').lastElementChild.innerHTML,/50%/);
assert.equal(node('sessionRoom').hidden,true);
ui.clear();
assert.equal(node('sessionEvidence').hidden,true);
module.exports={flat:s,held,start,opened,end,closed:snapshot()};
console.log('PASS constructed session observer, expiry, depth, costs, entry, restart, closed result, time and panel contracts.');

// Exercise real serialization and a large six-factor snapshot across a minute boundary.
// Synthetic quote and candle construction only. All storage is local to this test.
const {report}=require('./live_coverage.cjs');
let maxChars=0;
for(let sec=4;sec<=74;sec++){
  const m=sample(sec);
  m.fut_bid=25009.9;m.fut_ask=25010;m.fut_depth_age_s=.1;
  m.fut_book={ttq:100+65*sec,imb_q:0,imb_o:0,sbo:10,sso:10};
  m.chain_stamp_s=t+4;m.chain_expiry=front;m.pressure={chain_age:sec-4};
  m.chain=Array.from({length:21},(_,i)=>[24500+i*50,5000,5000]);
  const aux=auxiliary(m),cash=report(sec);
  for(const field of ['asof','verified','stream','stocks','status','resolved'])aux[field]=cash[field];
  for(const o of m.heroes)aux.anchors.context.depth[o.strike+'|'+o.rr]={...depth,received:t+sec,stamp:t+sec};
  for(let j=0;j<2;j++){
    now=t+sec+j*.5;m.published_s=now;
    files.set(path.join('public','nifty_breadth.json'),JSON.stringify(aux));
    events.line((12+(sec-4)*4+2*j)+'\t'+JSON.stringify(m));
  }
  const json=files.get(path.join('out','current.json'));
  maxChars=Math.max(maxChars,json.length);
  const packet=JSON.parse(json);
  assert.equal(packet.at,t+sec);
  assert.equal(packet.health.failures,0);
  assert.equal(packet.analysis.market.stocks.length,50);
  assert.equal(packet.analysis.rows.length,8);
}
const thirty=snapshot();
assert.ok(thirty.analysis.comparison.covered>0);
assert.ok(thirty.candidates.find(r=>r[0]===key(25000,'CE'))[1].rows[1].quality>0);
assert.ok(maxChars<500000);
console.log('PASS 142 synthetic state publications with 50 constituents. Largest observed snapshot in characters',maxChars);
now=t+81;
events.line('300\t'+JSON.stringify(sample(75))); // Skip 296,298 and reject 300 on age.
send(302,sample(81));
assert.equal(snapshot().health.skipped,thirty.health.skipped+3);
assert.equal(snapshot().health.gaps,thirty.health.gaps+2);
assert.equal(snapshot().health.ageRejected,1);
send(304,sample(79));
send(306,sample(82));
assert.equal(snapshot().health.reordered,1);
// Isolated ports must never borrow a default instance's measurements.
boot.exports.main('isolated','public','_34721');
send(2,sample(83));
const isolated=()=>JSON.parse(files.get(path.join('isolated','current.json')));
assert.equal(isolated().analysis.market.markets.length,0);
files.set(path.join('public','nifty_breadth_34721.json'),JSON.stringify(auxiliary(sample(84))));
send(4,sample(84));
assert.equal(isolated().analysis.market.markets.length,1);
let rejected=false;
try{ boot.exports.main('isolated','public','_/../other'); }catch{rejected=true;}
assert.ok(rejected);
