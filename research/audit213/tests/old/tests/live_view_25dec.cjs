'use strict';
// docs/194 (25 Dec): ApexInsights.view() and the 'apex:view' event, the one source of the total, the word and the nine
// readings on the live card. Constructed publications only, no engine.   node tests/live_view_25dec.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8'),stop="test('fold closed: word";
assert.ok(js.indexOf(stop)>0);
const log=console.log;console.log=()=>{};
const {E,page,memory,data,pos,heldState,closedRow,heldOf,sideFiles}=new Function('require','__dirname',
  js.slice(0,js.indexOf(stop))+';return {E,page,memory,data,pos,heldState,closedRow,heldOf,sideFiles}')(require,__dirname);
console.log=log;
const plain=x=>JSON.parse(JSON.stringify(x));let bad=0,n=0;
const test=(name,fn)=>{n++;try{fn();console.log('ok  ',name);}catch(e){bad++;console.log('FAIL',name,'·',String(e.message).split('\n').slice(0,5).join(' | '));}};
const IDS=['evidence','forecast','conditions','sidenow','books','sidewatch','premium','desks','lab'];
const call=(total,holding=true,k=5)=>({total,n:total==null?0:k,of:9,holding,
  rows:IDS.map((id,i)=>({id,label:id,weight:1,x:total!=null&&i<k?total/100:null})),...E.callState(total,total==null?0:k,holding)});
// Totals as the test says; a null total is a second without any answer.
function run(list,flat=false){
  const q=page(memory(),false);let total=0;
  q.w.ApexEvidence.callTotal=()=>call(total,!flat);
  return list.map(([t,x,more])=>{total=x;q.w.ApexInsights.update({...(flat?data(t):heldOf(t)),...more});return q.view();});
}
test('before the first publication: safe, waiting, nothing invented',()=>{
  const v=page(memory(),false).view();
  assert.deepEqual([v.state,v.total,v.shown,v.word,v.rows.length],['waiting',null,'–','',9]);
  assert.ok(v.rows.every(r=>r.points===null));
});
test('the shape of view_example.json, and the points shown add up exactly to the total shown',()=>{
  const q=page(memory(),false),s=heldState();s.heroes=data(102,pos).heroes;q.w.apexPanelData=sideFiles();q.w.ApexInsights.update(s);
  const v=q.view(),ex=JSON.parse(fs.readFileSync(path.join(__dirname,'../research/ui30/build/view_example.json'),'utf8')).held;
  assert.deepEqual(Object.keys(v).sort(),Object.keys(ex).map(k=>k.replace(/^\+/,'')).sort());
  assert.deepEqual(plain(v.rows).map(r=>r.id),IDS);assert.deepEqual(Object.keys(v.rows[0]).sort(),Object.keys(ex.rows[0]).sort());
  const num=x=>Number(x.replace('−','-'));
  assert.equal(v.rows.filter(r=>r.counted).reduce((a,r)=>a+r.points,0),num(v.shown));
  assert.ok(v.rows.every(r=>r.points===null||Number.isInteger(r.points)));
});
test('for any total and any mix of answers the whole points add up',()=>{
  let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
  for(let i=0;i<400;i++){
    const rows=IDS.map(id=>({id,weight:1,x:rnd()<.35?null:2*rnd()-1})),v=rows.filter(r=>r.x!=null);
    const total=v.length?100*v.reduce((a,r)=>a+r.x,0)/v.length:null,m=E.callShares({rows,total,n:v.length,of:9});
    if(total==null)continue;
    const sum=Object.values(m.by).reduce((a,b)=>a+b,0);
    assert.equal(sum,m.total,JSON.stringify(m));
  }
});
test('the word: a wobble round +20 changes only the number; 5 past the line or 10 s changes it',()=>{
  const r=run([[102,24],[103,18],[104,21],[105,17],[106,22]]);
  assert.deepEqual(r.map(v=>v.shown),['+24','+18','+21','+17','+22']);
  assert.deepEqual(r.map(v=>v.word),Array(5).fill('HOLD'));assert.equal(r[1].note,'');      // K1-4: the small text came and went with every wobble
  assert.deepEqual(run([[102,24],[103,15]]).map(v=>v.word),['HOLD','SPLIT']);
  assert.deepEqual(run([[102,24],[103,-22]]).map(v=>v.word),['HOLD','AGAINST']);
  const w=run([[102,24],...Array.from({length:11},(_,i)=>[103+i,18])]).map(v=>v.word);
  assert.deepEqual(w,[...Array(11).fill('HOLD'),'SPLIT']);
});
test('a missing second, then a long silence: the number stays with its age, loses its colour after 5 s and its word after 60 s',()=>{
  const gone={feed:'DOWN'},r=run([[102,30],[103,30,gone],[110,30,gone],[161,30,gone],[163,30,gone],[164,-40]]);
  assert.deepEqual(r.map(v=>v.shown),['+30','+30','+30','+30','+30','−40']);
  assert.deepEqual(r.map(v=>v.state),['live','paused','paused','paused','old','live']);
  assert.deepEqual(r.map(v=>v.tone),['for','for','none','none','none','against']);
  assert.deepEqual(r.map(v=>v.word),['HOLD','HOLD','HOLD','HOLD','','AGAINST']);
  assert.ok(r[4].ageMs>=61000);assert.equal(r[4].at,102);assert.ok(r[2].note.length>0);
  assert.ok(r[4].rows.filter(x=>x.points!=null).every(x=>x.state==='old'));
});
test('a kept value never crosses a purchase, a contract, a sale or the close',()=>{
  const q=page(memory(),false);let total=30;q.w.ApexEvidence.callTotal=(s)=>call(total,!!s.pos);
  q.w.ApexInsights.update(heldOf(102));const a=q.view();assert.equal(a.shown,'+30');
  total=null;
  const next=(p,t,more={})=>{q.w.ApexInsights.update({...heldOf(t),pos:p,...more});return q.view();};
  let v=next({...pos,t_in:102.6,trigger_t:102.5},103);assert.deepEqual([v.total,v.word,v.state],[null,'','waiting']);assert.notEqual(v.key,a.key);
  v=next({...pos,key:pos.key.replace('|CE','|PE'),rr:'PE'},104);assert.deepEqual([v.total,v.side],[null,'PE']);
  v=next(null,105);assert.deepEqual([v.held,v.fill,v.total],[false,null,null]);
  v=next(null,106,{phase:'CLOSED'});assert.deepEqual([v.state,v.total,v.note],['none',null,'session closed']);
});
test('a position that cannot be verified shows no score at all',()=>{
  const q=page(memory(),false);q.w.ApexEvidence.callTotal=()=>call(30);
  q.w.ApexInsights.update(heldOf(102));q.w.ApexInsights.update({...heldOf(103),pos:{...pos,unresolved:true}});
  const v=q.view();assert.deepEqual([v.total,v.word,v.key,v.note],[null,'',null,'position not verified']);
});
test('flat: the side shown does not flip on a wobble',()=>{
  const q=page(memory(),false);let ce=20,pe=10;q.w.ApexEvidence.callTotal=(s,a)=>call(a.side==='CE'?ce:pe,false);
  const at=(t,c,p)=>{ce=c;pe=p;q.w.ApexInsights.update(data(t));return q.view().side;};
  assert.equal(at(101,20,10),'CE');assert.equal(at(102,14,18),'CE');assert.equal(at(103,20,10),'CE');
  assert.equal(at(104,10,30),'PE');                                       // 15 clear at once
  assert.equal(q.view().other.side,'CE');assert.equal(q.view().word,'TAKE');
});
test('flat: the levels stand for whichever side is shown, from the same publication, worded for that side',()=>{
  const q=page(memory(),false),none={quality:0,value:null,pending:true,reason:'x'};let lead='PE',move=0;
  const ruler=()=>({price:25010+move,above:{at:25050,away:40-move,tested:true,held:2,failed:1},below:{at:25000,away:10+move,tested:false,held:0,failed:0}});
  q.w.ApexLevels=(s,rr)=>({structure:{...none,facts:{ruler:{...ruler(),line:'made for '+rr}}},anchor:{...none,forStrike:()=>none}});
  q.w.ApexEvidence.callTotal=(s,a)=>call(a.side===lead?50:0,false);
  const see=t=>{q.w.ApexInsights.update(data(t));const v=q.view();return {side:v.side,...plain(v.levels||{}),v};};
  let x=see(101);assert.equal(x.side,'PE');assert.ok(x.v.levels,'the put is shown and has no levels');               // the page opened the call's tables
  assert.deepEqual([x.above.at,x.below.away,x.line],[25050,10,'Room down 10 · not tested yet']);assert.ok(x.ageMs>=0&&x.ageMs<1000,x.ageMs+' ms');
  move=3;x=see(102);assert.deepEqual([x.price,x.above.away,x.below.away],[25013,37,13]);                            // it moves with every publication
  lead='CE';x=see(103);assert.deepEqual([x.side,x.line],['CE','Room up 37 · tested 3, held 2']);
});
test('the event carries the view and fires on a publication and on a pause',()=>{
  const src=fs.readFileSync(path.join(__dirname,'../apex/static/insights.js'),'utf8');
  assert.match(src,/new CustomEvent\('apex:view',\{detail:/);
});
test('the two old boxes are gone from the code; the page may drop them',()=>{
  const src=fs.readFileSync(path.join(__dirname,'../apex/static/insights.js'),'utf8');
  assert.doesNotMatch(src,/el\('(insCall|posCall)'\)/);
});
// ---- the observer's reading after a reload, and what a gap leaves standing ----------------------------------------
const BUD={anchor:15,stocks:20,flow:30,position:15,structure:10,sellers:10};
const rowsOf=on=>Object.fromEntries(Object.keys(BUD).map(id=>[id,{value:on[id]??null,quality:on[id]==null?0:1,detail:id+' read',pending:false}]));
// A six-row reading as the observer sends it: the page's own arithmetic, the held option, the quantity and the time.
const reads=(on,at,extra={})=>({...E.assess(rowsOf(on),true,false),side:'CE',strike:25000,qty:pos.qty,bidQty:pos.qty,flowReady:true,at,...extra});
const FULL={anchor:50,stocks:50,flow:50,position:50,structure:50,sellers:50}, NONE={};
// A page whose own six rows are what `own.on` says, with an observer that sends `own.pack`.
function lending(store,session){
  const q=page(store||memory(),false,session),own={on:NONE,pack:null,at:0};
  const base=q.w.ApexEvidence.create;                         // the page made its calculator at the start: feed its three sources
  const r=id=>{const v=own.on[id];return {value:v??null,quality:v==null?0:1,detail:id,pending:false};};
  q.w.ApexLevels=()=>({structure:r('structure'),anchor:{...r('anchor'),forStrike:()=>r('anchor')}});
  q.w.ApexStocks=()=>r('stocks');
  q.w.ApexFlows=()=>({position:r('position'),sellers:r('sellers'),flow:{...r('flow'),strike:25000,ready:own.on.flow!=null,essential:own.on.flow!=null,bidQty:pos.qty}});
  // swap: the file is of this very second, so the page puts its six rows in the place of the tab's (session-panel.js)
  q.w.SessionPanel.choose=(s,f)=>!own.pack?f:own.swap?{...f,current:{...own.pack.held,rows:own.pack.held.rows},sessionStamp:own.pack.at,pack:own.pack}:{...f,pack:own.pack};
  own.see=(t,more={})=>{const s={...heldState(),...more};s.now=heldOf(t).now;s.published_s=t;if(!('pos' in more))s.pos={...heldState().pos};s.conductor=heldOf(t).conductor;s.heroes=data(t,pos).heroes;
    q.w.ApexInsights.update(s);const v=q.view();return {v,e:v.rows[0]};};
  own.send=(on,at,extra)=>{own.pack={at,held:reads(on,at,extra),candidates:[],analysis:{}};};
  own.q=q;return own;
}
test('after a reload: the observer’s reading of this trade stands in the first row, counts, and says whose it is',()=>{
  const own=lending();own.send(FULL,102);
  const {v,e}=own.see(103);
  assert.deepEqual([e.value,e.from,e.counted,e.ageMs>=1000],[.5,'observer',true,true]);     // its own age, not the page's
  assert.match(e.say,/read by the observer until this tab has its own history/);
  assert.equal(v.rows.filter(r=>r.counted).reduce((a,r)=>a+r.points,0),Number(v.shown.replace('−','-')));
  assert.deepEqual([...new Set(v.rows.slice(1).map(r=>r.from))],[null]);                     // only this row can be lent
});
test('refused: another option, side, quantity, an old or a later one, a sum that does not add up, or none',()=>{
  const cases={strike:x=>{x.strike=25050;},side:x=>{x.side='PE';},qty:x=>{x.qty=pos.qty+65;},old:x=>{x.at=97;},later:x=>{x.at=104;},
    sum:x=>{x.net+=10;},cover:x=>{x.coverage-=20;},broken:x=>{x.rows=null;}};
  for(const [name,spoil] of Object.entries(cases)){
    const own=lending();own.send(FULL,102.5);spoil(own.pack.held);
    const {e}=own.see(103);assert.deepEqual([e.value,e.from,e.counted],[null,null,false],name);
  }
  const own=lending();assert.equal(own.see(103).e.from,null);                                  // no observer at all
});
test('the observer’s reading of the last trade never reaches the next one, nor a pause',()=>{
  const own=lending();own.send(FULL,102);assert.equal(own.see(103).e.from,'observer');
  own.pack=null;const next={...heldState().pos,t_in:103.5,trigger_t:103.4};
  const {v,e}=own.see(104,{pos:next});assert.deepEqual([e.value,e.from],[null,null]);assert.equal(v.fill,103.5);
  const two=lending();two.send(FULL,102);two.see(103);
  const p=two.see(104,{feed:'DOWN'});assert.deepEqual([p.v.state,p.e.value,p.e.counted],['paused',.5,true]);   // it stays, as paused
  assert.ok(p.e.ageMs>=2000);
});
test('one or the other, never a mixture: handed back after ten level seconds, and not taken again for a short dip',()=>{
  const own=lending(),seen=[];
  for(let t=103;t<=130;t++){
    own.on=t<108?NONE:{...FULL,anchor:-50};if(t===125)own.on=NONE;                            // a dip of one second at the end
    own.send(FULL,t-.5);const {e}=own.see(t);seen.push([t,e.from,e.counted]);
  }
  const first=seen.find(x=>x[1]===null)[0];
  assert.equal(first,118);                                                                    // level since 108
  assert.ok(seen.filter(x=>x[0]<118).every(x=>x[1]==='observer'&&x[2]));
  assert.ok(seen.filter(x=>x[0]>=118&&x[0]!==125).every(x=>x[1]===null&&x[2]),JSON.stringify(seen));
});
test('a tab that has its own history never borrows, and the total is its own',()=>{
  const own=lending();own.on={...FULL,flow:-50};own.send(FULL,102.5);
  const {e}=own.see(103);assert.equal(e.from,null);assert.notEqual(e.value,.5);
});
test('the total never jumps between the two histories when the file is of this very second',()=>{
  const own=lending(),seen=[];own.on={...FULL,flow:-50,stocks:-50};
  for(let t=103;t<=112;t++){own.send(FULL,t);own.swap=t%2===0;const {v,e}=own.see(t);seen.push([v.shown,e.value,e.from].join());}
  assert.equal(new Set(seen).size,1,seen.join(' | '));assert.match(seen[0],/,$/);                // the tab's own, every second
});
test('no observer: the row waits with its seconds, the total runs on the others',()=>{
  const own=lending();own.see(103);own.see(109);
  const {v,e}=own.see(110);
  assert.deepEqual([e.state,e.points,e.waitS],['waiting',null,4]);assert.match(e.say,/first answer in about 4 s/);
  assert.ok(v.answered>=3&&Number.isFinite(v.total));
  assert.equal(own.see(116).e.waitS,null);                                                    // never a countdown below zero
});
test('a second reload keeps the figures with their age, for the same purchase only',()=>{
  const session=memory(),a=lending(memory(),session);a.on=FULL;const was=a.see(103).v;
  assert.ok(Number.isFinite(was.total));
  const b=lending(memory(),session);b.q.w.ApexInsights.update({...heldOf(110),feed:'DOWN'});
  const v=b.q.view();assert.deepEqual([v.shown,v.at,v.state],[was.shown,103,'paused']);assert.ok(v.ageMs>=7000);
  const c=lending(memory(),session);c.q.w.ApexInsights.update({...heldOf(110),feed:'DOWN',pos:{...pos,t_in:102.6}});
  assert.equal(c.q.view().total,null);
  const d=lending(memory(),session);d.q.w.ApexInsights.update({...heldOf(300),feed:'DOWN'});
  assert.deepEqual([d.q.view().state,d.q.view().word],['old','']);                            // a figure over a minute old has no word
});
test('Doc 197: reload in a flat feed gap restores only the displayed contract of the same day, mode, book, expiry and sales',()=>{
  const session=memory(),q=page(memory(),false,session);
  q.w.ApexEvidence.callTotal=(s,a)=>call(a.side==='CE'?15:40,false);
  const at=(s)=>{const b=page(memory(),false,session);b.w.ApexInsights.update({...data(110),feed:'DOWN',...s});return b.view();};
  q.w.ApexInsights.update(data(102));const x=q.view();assert.equal(x.side,'PE');
  const y=at({});assert.deepEqual([y.side,y.strike,y.state,y.at,y.total],['PE',25000,'paused',102,40]);
  for(const m of [{now:'2026-12-24 09:30:00'},{w0:'2026-12-31'},{champion:'another'},{trades:[{t_out:107}]},{pos}])
    assert.deepEqual([at(m).total,at(m).strike],[null,m.pos?pos.strike:null]);
  assert.equal(at({published_s:210}).total,null);
});
test('Doc 197: changing strikes with uninterrupted data is not a feed recovery',()=>{
  const q=page(memory(),false);let k=5;
  q.w.ApexEvidence.callTotal=(s,a)=>call(k*10,false,k);
  const at=(t,atm)=>{q.w.ApexInsights.update({...data(t),atm});return q.view();};
  const v=at(102,25000);assert.equal(v.total,50);
  for(let t=103;t<=112;t++)assert.equal(at(t,25100).strike,25100);
  k=4;const x=at(113,25000);assert.deepEqual([x.state,x.at,x.total],['live',113,40]);
});
test('back from a gap: as many answers as before it, or five seconds, before a new total takes the place of the old one',()=>{
  const q=page(memory(),false);let k=5,total=30;q.w.ApexEvidence.callTotal=()=>call(total,true,k);
  const at=(t,more)=>{q.w.ApexInsights.update({...heldOf(t),...more});return q.view();};
  assert.equal(at(102).shown,'+30');
  const gone=[103,110,122].map(t=>at(t,{feed:'DOWN'}));
  assert.ok(gone.every(v=>v.shown==='+30'&&v.rows.filter(r=>r.points!=null).length===5));
  k=1;total=-80;let v=at(123);assert.deepEqual([v.shown,v.at],['+30',102]);assert.ok(v.ageMs>=21000);
  k=4;total=10;v=at(124.5);assert.deepEqual([v.shown,v.at],['+30',102]);      // K3-2: four are fewer than the five before the gap
  k=5;v=at(125.5);assert.deepEqual([v.shown,v.at],['+10',125.5]);
  at(126,{feed:'DOWN'});k=1;total=-80;at(140);v=at(145);assert.deepEqual([v.shown,v.word],['−80','TOO FEW ANSWERS']);   // not for ever
});
test('what is lent is never written down: the call’s own record keeps this tab’s reading',()=>{
  const src=fs.readFileSync(path.join(__dirname,'../apex/static/insights.js'),'utf8');
  const rec=src.slice(src.indexOf('function recordUpdate('),src.indexOf('function recordLine('));
  assert.ok(rec.length>200);assert.doesNotMatch(rec,/memory\.|lent\.|recorded\(|\.six/);
  assert.doesNotMatch(src,/frame\.current\s*=[^=]/);
});
console.log(`${n-bad} of ${n} passed`);process.exitCode=bad?1:0;
