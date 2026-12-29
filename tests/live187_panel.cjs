'use strict';
// docs/187 (23 Dec), the LIVE panel: sweep size test, the 5-second hold, one total and one call, the call's own
// record, seller-pressure states, the fold, and account rows named by the engine.
// Constructed publications only. No gateway, engine, network or market data.   node tests/live187_panel.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function helpers(file,stop,names){
  const js=fs.readFileSync(path.join(__dirname,file+'.cjs'),'utf8');
  assert.ok(js.indexOf(stop)>0);
  return new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {'+names+'}')(require,__dirname);
}
const {model,fakeDOM,data,pos,panel,source,section,app}=helpers('dashboard_169',"test('AVWAP timing",
  'model,fakeDOM,data,pos,panel,source,section,app');
const Q=helpers('ideas182_queue','// ---- Full-quantity exit','flow,make,hold,warm,carry,hero,read,ladder,deep,badge,bounded,T,day');
let cases=0;
function test(name,fn){
  try{fn();cases++;}catch(e){console.error('FAIL',name);throw e;}
}
const plain=x=>JSON.parse(JSON.stringify(x));

// ------------------------------------------------------------ 1. sweep size test
test('the gate is a date: before 24 Dec the top bid alone decides, exactly as recorded',()=>{
  assert.equal(Q.flow.SWEEP_FROM,'2026-12-24');
  Q.warm(10);
  const s=Q.hold(Q.make(10));Q.hero(s).bqty=Q.hero(s).depth_bqty=260;Q.carry(s,Q.deep(Q.T+9.9));
  const f=Q.read(s);                                             // the fixture day is 22 Dec
  assert.equal(f.essential,false);assert.equal(f.sizeBasis,'top');assert.equal(f.depthShort,false);
  assert.equal(Q.badge(f.facts,'Size test').text,'Size test for the grade: top bid only · not met');
});
function sweepDay(fn){
  const was=Q.flow.SWEEP_FROM;Q.flow.SWEEP_FROM=Q.day;
  try{fn();}finally{Q.flow.SWEEP_FROM=was;}
}
test('from the gate day a fresh bid with depth and a full quantity are enough: 260 at the top, 1,040 held, score allowed',()=>sweepDay(()=>{
  Q.warm(10);
  const s=Q.hold(Q.make(10));Q.hero(s).bqty=Q.hero(s).depth_bqty=260;Q.carry(s,Q.deep(Q.T+9.9));
  const f=Q.read(s);
  assert.equal(f.essential,true);assert.equal(f.sizeBasis,'sweep');assert.equal(f.depthShort,false);
  assert.equal(f.exitVerdict,'sweep');assert.equal(f.bidQty,260);
  assert.equal(Q.badge(f.facts,'Size test').text,'Size test for the grade: sweep of visible bids · met');
  assert.deepEqual([f.facts.record.size_test,f.facts.record.size_test_met,f.facts.record.depth_short],['sweep',true,false]);
  Q.bounded(f.facts);
}));
test('visible bids that cannot take everything still give a score, with a "depth short" badge',()=>sweepDay(()=>{
  Q.warm(10);
  const s=Q.hold(Q.make(10));Q.hero(s).bqty=Q.hero(s).depth_bqty=260;
  Q.carry(s,Q.ladder(Q.T+9.9,[[100,260,3],[99.5,100,2]]));       // 360 visible of 1,040
  const f=Q.read(s);
  assert.equal(f.essential,true);assert.equal(f.depthShort,true);
  assert.match(Q.badge(f.facts,'Depth short').text,/^Depth short · visible bids take 360 of 1,040$/);
  assert.equal(f.facts.record.depth_short,true);
  Q.bounded(f.facts);
}));
test('no valid fresh bid, or no quantity: still withheld on the gate day',()=>sweepDay(()=>{
  Q.warm(10);
  let s=Q.hold(Q.make(10));Q.hero(s).depth_age_s=Q.hero(s).age_s=30;           // stale quote
  assert.equal(Q.read(s).essential,false);
  s=Q.hold(Q.make(11));Q.hero(s).bid=Q.hero(s).depth_bid=0;                     // no bid
  assert.equal(Q.read(s).essential,false);
  s=Q.make(12);                                                               // flat, and no quantity to size
  assert.equal(Q.flow(s,'CE',{qty:0}).flow.essential,false);
  assert.equal(Q.flow(s,'CE',{qty:1040}).flow.essential,true);
}));

// ------------------------------------------------------------ 2. the hold
const E=model().ApexEvidence;
test('a valid reading is kept for 35 seconds, shows its age, and never crosses a contract, a fill or a sale',()=>{
  const s=data(100,pos),a={strike:25000,side:'CE'},k=E.steadyKey(s,a);
  let r=E.steady(null,k,100,{score:12});
  assert.deepEqual(plain([r.value,r.age,r.held]),[{score:12},0,false]);
  let keep=r.keep;
  r=E.steady(keep,k,101.5,null);assert.deepEqual(plain([r.value,r.held]),[{score:12},true]);assert.ok(r.age>E.CALL.age_s);       // any kept reading shows its age
  r=E.steady(r.keep,k,134.9,null);assert.equal(r.held,true);assert.ok(r.age>34);
  r=E.steady(r.keep,k,135.01,null);assert.deepEqual([r.value,r.held,r.keep],[null,false,null]);   // over 35 s: gone
  assert.equal(E.steady(keep,k,99,null).value,null);                                              // an older clock never revives it
  // another contract, a fill, a sale: the key changes and nothing is carried over
  const other=[E.steadyKey(s,{strike:25050,side:'CE'}),E.steadyKey(s,{strike:25000,side:'PE'}),
    E.steadyKey({...s,pos:null},a),E.steadyKey({...s,pos:{...pos,t_in:pos.t_in+1}},a),
    E.steadyKey({...s,trades:[{t_out:99}]},a),E.steadyKey({...s,w0:'2026-12-31'},a)];
  assert.equal(new Set([k,...other]).size,7);
  for(const key of other)assert.equal(E.steady(keep,key,100.5,null).value,null);
  assert.deepEqual([E.CALL.hold_s,E.CALL.age_s],[35,0]);
});

// ------------------------------------------------------------ 3. one total, one call
test('every state of the badge, holding and flat, at the documented thresholds',()=>{
  const b=(t,n,h)=>E.callState(t,n,h).badge;
  assert.deepEqual([b(20,3,true),b(19.9,3,true),b(-19.9,3,true),b(-20,3,true)],
    ['HOLD','SPLIT','SPLIT','AGAINST']);
  assert.deepEqual([b(20,3,false),b(0,5,false),b(-20,3,false)],['TAKE','NO CLEAR LEAD','STAY AWAY']);
  for(const [t,n] of [[80,2],[80,0],[null,5],[NaN,5]])assert.deepEqual(plain(E.callState(t,n,true)),{bucket:'none',badge:'TOO FEW ANSWERS',tone:'quiet'});
  // 23 Dec: a change to a weight needs a new version, or the call's own record mixes two different calls
  assert.equal(E.CALL.version,5);
  assert.deepEqual(plain(E.CALL.weights),{evidence:1,winchance:0,reach:0,forecast:1,conditions:1,sidenow:1,books:1,sidewatch:1,premium:1,desks:1,lab:1});
  assert.deepEqual([E.CALL.take,E.CALL.away,E.CALL.min],[20,-20,3]);
});
const reading=(extra={})=>({side:'CE',strike:25000,coverage:80,net:40,...extra});
function heldState(){
  const s=data(102,pos);
  s.pos={...pos,win_chance:{p_show:70},conviction:{chips:[['touch',60],['tgt',40],['stop',15]]}};
  s.forecast={rows:[{side:'CE',strike:25000,tag:'held',up:.55,down:.30},{side:'PE',strike:25000,tag:'exe',up:.2,down:.6}]};
  s.voice={hold:{cond:{readings:[{dir:1},{dir:1},{dir:-1},{dir:0}]}},now:{side:'CE',score:2}};
  return s;
}
const sideFiles=()=>({agree:{agree:[{held:true},{held:true},{held:true}],disagree:[{held:true}]},side:{ok:true,day:'2026-12-23',made:101,calls:'clear',puts:'away'},
  hold:{ok:true,day:'2026-12-23',events:[{active:true,side:'CE'}]},
  card:{ready:true,desks:[{readings:[{verdict:'fewer'},{verdict:'more'},{verdict:'fewer'}]}]},
  lab:{path:[{h:120,mu:2,sd:10}]}});
test('eleven readings, each mapped to −1…+1; nine counted with equal weight, two shown and not counted',()=>{
  const c=E.callTotal(heldState(),reading(),sideFiles());
  const got=Object.fromEntries(c.rows.map(r=>[r.id,Number(r.x.toFixed(4))]));
  assert.deepEqual(got,{evidence:.5,winchance:.4,reach:.5,forecast:1,conditions:.25,sidenow:.5,books:.5,sidewatch:1,premium:.5,desks:.3333,lab:.5});
  assert.deepEqual(c.rows.filter(r=>r.weight===0).map(r=>r.id),['winchance','reach']);   // still there, with a value
  const {winchance,reach,...counted}=got, mean=Object.values(counted).reduce((a,b)=>a+b,0)/9*100;
  assert.ok(Math.abs(c.total-mean)<.01);assert.deepEqual([c.n,c.of,c.holding,c.badge],[9,9,true,'HOLD']);
  // the same market read for the other side turns the directional readings round
  const s=heldState();s.pos=null;
  const p=E.callTotal(s,reading({side:'PE',net:-40}),sideFiles());
  const put=Object.fromEntries(p.rows.map(r=>[r.id,r.x]));
  assert.deepEqual(Object.keys(put),['evidence','forecast','sidenow','sidewatch','premium','lab']);   // held-only readings are not asked when flat
  assert.deepEqual(Object.values(put).map(x=>Number(x.toFixed(2))),[-.5,-1,-.5,-1,-.5,-.5]);
  assert.deepEqual([p.of,p.badge],[6,'STAY AWAY']);
});
test('holding: the forecast counts under either engine label, for the held contract only',()=>{
  // 24 Dec: the engine labels a held contract "exe" while it would still buy it, and the reading was dropped at all four fills
  const x=rows=>{const s=heldState();s.forecast={rows};return E.callTotal(s,reading(),sideFiles()).rows.find(r=>r.id==='forecast').x;};
  const r=(tag,extra={})=>({side:'CE',strike:25000,tag,up:.55,down:.30,...extra});
  assert.equal(x([r('held')]),1);assert.equal(x([r('exe')]),1);
  assert.equal(x([r('exe',{strike:25050})]),null);assert.equal(x([r('exe',{side:'PE'})]),null);assert.equal(x([r('near')]),null);
});
test('the size pill follows the score\u2019s own size check: a fresh bid when the sale sweeps the visible bids',()=>{
  const js=source('insights.js'),cut=/  function checks\(a\) \{[\s\S]*?\n  \}\n/.exec(js.replace(/\r/g,''))[0];
  const checks=new Function('esc',cut+'return checks;')(String),base={coverage:80,qty:1040,bidQty:260,flowReady:true,rows:[{},{}]};
  assert.match(checks({...base,sizeBasis:'sweep'}),/<span class="need">Full depth unknown/);
  assert.match(checks({...base,sizeBasis:'sweep',exitVerdict:'short'}),/<span class="need">Depth short/);
  assert.match(checks({...base,sizeBasis:'sweep',exitVerdict:'sweep'}),/<span class="met">Full sweep · top bid 260 \/ 1040 units<\/span>/);
  assert.match(checks({...base,sizeBasis:'top'}),/<span class="need">Top bid 260 \/ 1040 units<\/span>/);
  assert.match(checks({...base,sizeBasis:'sweep',bidQty:0}),/<span class="need">Full depth unknown/);
});
test('the help text says what the total is, uses the words of the card, and that it trades nothing',()=>{
  const html=source('index.html'),held=E.callTotal(heldState(),reading(),sideFiles()),s=heldState();s.pos=null;
  const flat=E.callTotal(s,reading(),sideFiles()),help=/<details id="insHow">[\s\S]*?<\/details>/.exec(html)[0];
  assert.deepEqual([held.of,flat.of],[9,6]);
  for(const word of ['HOLD','SPLIT','AGAINST','TAKE','NO CLEAR LEAD','STAY AWAY'])assert.ok(help.includes(word),word);
  assert.match(help,/one ninth while holding or one sixth while flat/);assert.match(help,/not proven to pick winners/);
  assert.doesNotMatch(html,/of 11 readings|averages every reading on the screen|TAKE CHEAPER/);
});
test('a missing reading stays null with its share unearned; under three there is no call',()=>{
  const s=heldState();
  let c=E.callTotal(s,reading(),{});                     // the observer: no side files
  assert.deepEqual([c.n,c.of],[4,9]);
  assert.deepEqual(c.rows.filter(r=>r.x==null).map(r=>r.id),['books','sidewatch','premium','desks','lab']);
  assert.ok(Math.abs(c.total-(.5+1+.25+.5)/9*100)<1e-9);
  assert.equal(Object.values(E.callShares(c).by).reduce((a,b)=>a+b,0),25);
  const positive=heldState();positive.voice={now:{side:'CE',score:4}};
  const three=E.callTotal(positive,reading({net:80}),{});
  assert.equal(three.n,3);
  assert.ok(Math.abs(three.total-100/3)<1e-9);
  assert.equal(E.callShares(three).total,33);
  const partial=E.callTotal({...positive,now:'2026-12-29 10:15:00'},reading({net:25,coverage:25}),{});
  assert.equal(partial.rows.find(r=>r.id==='evidence').x,.25);
  assert.equal(E.callMoved(c,three),null); // the missing .25 / 9 is less than three points
  s.pos={...pos};s.forecast=null;s.voice={};
  c=E.callTotal(s,reading(),null);
  assert.deepEqual([c.n,c.of,c.badge,c.bucket],[1,9,'TOO FEW ANSWERS','none']);
  // nothing at all, broken shapes, wrong types: no throw, no number invented
  for(const [st,a,x] of [[{},{},{}],[{pos:{win_chance:'x',conviction:{chips:[1,2]}},forecast:{rows:'no'},voice:{hold:{cond:{readings:[]}},now:7}},{side:'CE'},{agree:{agree:[],disagree:[]},side:{ok:true},hold:{ok:true,events:null},card:{ready:true,desks:[{}]},lab:{plain:{rows:[{k:'way',text:null}]}}}],
      [null,null,undefined]]){
    const r=E.callTotal(st,a,x);
    assert.deepEqual([r.total,r.n,r.badge],[null,0,'TOO FEW ANSWERS']);
  }
  // thin six-row coverage, a stale side watch, yesterday's premium file, an unready card
  const x=sideFiles();x.side.made=-500;x.hold.day='2026-12-22';x.card.ready=false;
  c=E.callTotal(heldState(),reading({coverage:20}),x);
  assert.deepEqual(c.rows.filter(r=>r.x==null).map(r=>r.id),['evidence','sidewatch','premium','desks']);
  // both a thrust for and against are live: the premium reading is neutral, not missing
  x.hold={ok:true,day:'2026-12-23',events:[{active:true,side:'CE'},{active:true,side:'PE'}]};
  assert.equal(E.callTotal(heldState(),reading(),x).rows.find(r=>r.id==='premium').x,0);
});

// ------------------------------------------------------------ 4. the call's own record
const closedRow=extra=>({...pos,reason:'TEST exit',pnl_rs:-500,...extra});
test('the fill stage carries the call, and the record counts account trades by the state they were entered under',()=>{
  const m=model().ApexEvidence.create();
  for(const s of [data(100.75),heldOf(102),heldOf(103)])m.next(s,'CE');
  const flat=data(105);flat.trades=[closedRow({t_out:104.6,true_fill:true,net_rs:-812.5,pnl_rs:900})];
  m.next(flat,'CE');
  const st=m.review(flat)[0].stages;
  assert.deepEqual(Object.keys(st.fill.call),['v',...(E.turned().length?['sw']:[]),'b','total','n','of','x']);   // sw: the switches turned, when any is
  assert.ok(['take','cheaper','away','none'].includes(st.fill.call.b));assert.equal(st.fill.call.of,9);assert.equal(Object.keys(st.fill.call.x).length,11);
  const rec=E.callRecord(m.review(flat));
  assert.equal(rec.rows.length,1);
  assert.deepEqual(plain(rec.rows[0]),{id:pos.key+'@'+pos.t_in,b:st.fill.call.b,won:false,total:st.fill.call.total,money:-812.5});   // cash after charges decides, not the rule price
  assert.deepEqual(rec.counts[st.fill.call.b],[0,1]);
  const mk=(b,money,i,extra={})=>({held:false,trade:{key:'K'+i,t_in:i,pnl_rs:money,...extra},stages:{fill:{call:{v:E.CALL.version,b,total:1,n:3,of:6}}}});
  const r=E.callRecord([mk('take',10,1),mk('take',-5,2),mk('cheaper',0,3),mk('away',-1,4),mk('away',7,5),mk('none',3,6),
    {held:true,trade:{key:'H',t_in:9,pnl_rs:1},stages:{fill:{call:{b:'take'}}}},      // still open: not counted
    mk('bogus',5,7),{held:false,trade:{key:'N',t_in:8,pnl_rs:null},stages:{fill:{call:{b:'take'}}}},
    {held:false,trade:{key:'O',t_in:10,pnl_rs:4},stages:{}},null]);                   // older trade without a call
  assert.deepEqual(plain(r.counts),{take:[1,2],cheaper:[0,1],away:[1,2],none:[1,1]});
  assert.deepEqual(plain(E.callRecord(null).counts),{take:[0,0],cheaper:[0,0],away:[0,0],none:[0,0]});
});
function heldOf(t){
  const s=data(t,{...pos});
  s.conductor.alignment={key:pos.key,t_in:pos.t_in,trigger_t:pos.trigger_t,rr:pos.rr,src:pos.src,source_instance:pos.src,expected:[],rows:[]};
  return s;
}

// ------------------------------------------------------------ 5. the panel itself
function page(store,foldOpen,session){
  const {get,document}=fakeDOM(),w=model(),nodes=[];
  document.querySelectorAll=()=>[];
  document.body={classList:{contains:()=>false}};
  document.createElement=()=>{
    const kids=[0,1,2,3,4].map(()=>({innerHTML:''}));
    const small={textContent:'',className:''};
    const node={id:'',open:true,innerHTML:'',addEventListener(){},lastElementChild:{innerHTML:'',children:kids},small,querySelector:()=>small};
    nodes.push(node);return node;
  };
  get('liveJump').options=[];get('liveJump').add=()=>{};
  get('insFactors').appendChild=()=>{};get('insWatch').open=false;
  for(const id of ['insBasket','insLedger','insReview'])get(id).open=false;
  get('insDetails').open=foldOpen;
  get('insOptions').querySelectorAll=()=>[];
  new Function('window','document','prEsc',section(app,'const REF_BOOK =','function refWhy('))(w,document,String);
  panel(w,document).paint=()=>{};
  w.SessionPanel.load=()=>{};w.DashboardHealth={report(){}};
  new Function('window','document','Option','localStorage','sessionStorage',source('insights.js'))(w,document,function Option(){},store,session||memory());
  return {w,get,nodes,document,view:()=>w.ApexInsights.view()};
}
const memory=(seed={})=>{const m={...seed};return {m,getItem:k=>k in m?m[k]:null,setItem:(k,v)=>{m[k]=String(v);}};};
test('fold closed: word, total, count and nine rows come from view(); an honest empty record; the six rows are not built',()=>{
  const {w,get,view}=page(memory(),false);
  const s=heldState();s.heroes=data(102,pos).heroes;
  w.apexPanelData=sideFiles();get('insReview').open=true;
  w.ApexInsights.update(s);
  const v=view(),h=get('insHistory').innerHTML;
  assert.ok(['HOLD','SPLIT','AGAINST'].includes(v.word));assert.deepEqual([v.held,v.strike,v.side,v.state],[true,25000,'CE','live']);
  assert.deepEqual([v.answered,v.possible,v.rows.length],[9,9,9]);
  assert.match(h,/TAKE 0 won of 0 · NO CLEAR LEAD 0 won of 0 · STAY AWAY 0 won of 0/);
  assert.match(h,/today · TAKE 0 won of 0/);assert.match(h,/No trade counted yet · the call is unproven/);
  assert.equal(get('insReadout').innerHTML,'');                  // behind the closed fold
});
test('fold open: the six rows are drawn as before, and seller pressure says what its zero means',()=>{
  const {w,get,nodes}=page(memory(),true);
  w.ApexInsights.update(data(101));
  assert.match(get('insReadout').innerHTML,/ins-dials/);
  assert.doesNotMatch(nodes[5].small.textContent,/^(quiet|no data)/);       // 85 of 100 is a reading: points, no state word
  // a zero with full quality is "no side"; no quality is "no data"
  const quiet={quality:1,value:0,detail:'known input',pending:false},none={quality:0,value:null,detail:'',pending:true};
  for(const [f,want] of [[quiet,/^no side · wing prices level · /],[none,/^no data · /]]){
    const q=page(memory(),true),base=q.w.ApexFlows;
    q.w.ApexFlows=(...a)=>({...base(...a),sellers:f});
    q.w.ApexInsights.update(data(101));
    assert.match(q.nodes[5].small.textContent,want);
    for(const i of [0,1,2,3,4])assert.doesNotMatch(q.nodes[i].small.textContent,/^(quiet|no data)/);
  }
});
test('a card without data says why once: no second "Unavailable", no badge that repeats the sentence',()=>{
  const why='Waiting for a fresh AVWAP price snapshot from the current connection.',q=page(memory(),true);
  const none={quality:0,value:null,detail:'Unavailable',reason:why,pending:true,items:['One thing it needs.'],facts:{badges:[{text:why,tone:'need'},{text:'4 of 8 fresh',tone:'need'}],tables:[]}};
  q.w.ApexLevels=()=>({structure:{quality:0,value:null,pending:true},anchor:{...none,forStrike:()=>none}});
  q.w.ApexInsights.update(data(101));
  const h=q.nodes[0].lastElementChild.children.map(x=>x.innerHTML).join('');
  assert.equal(h.split(why).length-1,1,h);assert.equal((h.match(/Unavailable/g)||[]).length,1);
  assert.match(h,/4 of 8 fresh/);assert.match(h,/15 points held back/);
});
test('the held strip prints "no side" or "no data" for seller pressure, and plain points for every other row',()=>{
  const mk=()=>({textContent:'',className:'',hidden:true,kids:[],append(...k){this.kids.push(...k);},replaceChildren(...k){this.kids=k;}});
  const panel=mk(),w={ApexEvidence:{sig:x=>x==null?'—':(x>0?'+':'')+x}};
  new Function('window','document',source('held.js'))(w,{getElementById:()=>panel,createElement:mk});
  const ids=['anchor','stocks','flow','position','structure','sellers'];
  const frame=sellers=>({reviews:[{held:true,trade:{strike:25000,rr:'CE'},entry:null}],
    current:{strike:25000,side:'CE',rows:ids.map(id=>id==='sellers'?{id,label:id,...sellers}:{id,label:id,quality:1,value:0,points:0})}});
  const shown=()=>panel.kids.slice(1).map(box=>box.kids[3].textContent);
  w.showHeldEvidence(frame({quality:1,value:0,points:0}));
  assert.deepEqual(shown(),['0','0','0','0','0','no side']);assert.equal(panel.hidden,false);
  w.showHeldEvidence(frame({quality:0,value:null,points:null}));
  assert.equal(shown()[5],'no data');
  w.showHeldEvidence(frame({quality:1,value:-40,points:-3.2}));
  assert.equal(shown()[5],'-3.2');
});
test('flat with a middling total: no clear lead, the other side beside it; a paused feed keeps the total with its age and no colour of its own',()=>{
  const {w,view}=page(memory(),false),s=data(101);
  s.forecast={rows:[{side:'CE',strike:25000,tag:'exe',up:.30,down:.33},{side:'PE',strike:25000,tag:'exe',up:.1,down:.4}]};s.voice={now:{side:null,score:0}};
  w.apexPanelData={side:{ok:true,day:'2026-12-23',made:100,calls:'unsettled',puts:'unsettled'}};
  w.ApexLevels=w.ApexStocks=w.ApexFlows=undefined;                    // evidence silent: three answers, near zero
  w.ApexInsights.update(s);
  const v=view();
  assert.deepEqual([v.held,v.side,v.word,v.tone,v.other.side],[false,'CE','NO CLEAR LEAD','split','PE']);
  w.ApexInsights.update({...s,published_s:102,blackout:{on:true}});
  const p=view();
  assert.deepEqual([p.state,p.total,p.key],['paused',v.total,v.key]);assert.equal(p.at,101);
});
test('the record is kept per trade under one versioned key: all days and today apart, never counted twice',()=>{
  const version=Number(/\n    version:(\d+),/.exec(source('insight-model.js'))[1]);
  const recordKey='apex.liveCall.v'+version+(E.turned().length?'.'+E.turned().join('.'):'');   // a turned switch has its own record
  const seed={v:1,trades:{'OLD|1@5':{d:'2026-12-22',b:'take',w:1,v:version},'OLD|2@6':{d:'2026-12-22',b:'away',w:0,v:version},
    'BAD@1':{d:'2026-12-22',b:'nonsense',w:1},'BAD@2':null}};
  const store=memory({[recordKey]:JSON.stringify(seed)});
  const {w,get}=page(store,false);get('insReview').open=true;w.recordHtml=()=>get('insHistory').innerHTML;
  get('insDetails').open=true;
  w.ApexInsights.update(data(100.75));w.ApexInsights.update(heldOf(102));w.ApexInsights.update(heldOf(103));
  const flat=data(105);flat.trades=[closedRow({t_out:104.6,true_fill:true,net_rs:812.5})];
  w.ApexInsights.update(flat);w.ApexInsights.update({...flat,published_s:106});       // seen twice: counted once
  const saved=JSON.parse(store.m[recordKey]);
  assert.equal(saved.v,1);
  assert.deepEqual(Object.keys(saved.trades).sort(),['OLD|1@5','OLD|2@6',pos.key+'@'+pos.t_in].sort());
  const mine=saved.trades[pos.key+'@'+pos.t_in];
  assert.deepEqual([mine.d,mine.w],['2026-12-23',1]);
  const h=w.recordHtml();
  const n=k=>Number(new RegExp('<span>.*?'+k+' (\\d+) won of (\\d+)').exec(h)[2]);
  assert.equal(n('TAKE')+n('NO CLEAR LEAD')+n('STAY AWAY'),mine.b==='none'?2:3);
  assert.match(h,/today · TAKE \d won of \d · NO CLEAR LEAD \d won of \d · STAY AWAY \d won of \d/);
  assert.match(h,/Only \d trades? counted · the call is unproven/);
  // a replay or a review day never writes the record
  const st2=memory(),q=page(st2,false);
  q.w.ApexInsights.update({...data(100.75),mode:'replay'});
  assert.deepEqual(st2.m,{});
});
test('the health check reads the live card while the six rows are folded away',()=>{
  const js=source('dashboard-health.js');
  assert.match(js,/folded=\$\('insDetails'\)\?\.open===false/);
  assert.match(js,/folded\?callShown:inDom&&scoreParts\.every\(shown\)/);
});

// ------------------------------------------------------------ 6. the page and its styles
test('the evidence fold: two folds; the six rows and every sentence sit inside the closed one',()=>{
  const html=source('index.html'),css=source('insights.css');
  const at=id=>{const i=html.indexOf('id="'+id+'"');assert.ok(i>0,id);return i;};
  const order=['insOptions','insHow','insDetails','insFactors','insRequirements','insBasket','insReadout','insLedger','insMethod'];
  assert.deepEqual([...order].sort((a,b)=>at(a)-at(b)),order);
  assert.match(html,/<details id="insDetails"><summary>/);assert.doesNotMatch(html,/<details id="insDetails" open/);
  assert.doesNotMatch(html,/<details id="insHow" open/);
  const how=html.slice(at('insHow'),at('insDetails'));
  assert.ok((how.match(/<li>/g)||[]).length<=6);
  assert.match(how,/buys and sells nothing/);
  // no sentence in the panel may clip: no hidden overflow, ellipsis or clamp
  const mine=css.slice(css.indexOf('/* What the word was at each purchase'),css.indexOf('/* Three small pictures'));
  assert.ok(mine.length>300);
  for(const bad of [/overflow:\s*hidden/,/text-overflow/,/line-clamp/,/white-space:\s*nowrap/,/max-height/])assert.doesNotMatch(mine,bad);
  for(const f of ['app.js','index.html','commentary.js','style.css']){
    const b=fs.readFileSync(path.join(__dirname,'..','apex','static',f));
    let crlf=0,lf=0;for(let i=0;i<b.length;i++)if(b[i]===10){lf++;if(b[i-1]===13)crlf++;}
    assert.equal(crlf,lf,f+' must keep CRLF on every line');
  }
});

test('under three answers: the number stands, the word says so, no colour',()=>{
  const q=page(memory(),false),few=data(102,{...pos});few.voice={now:{side:'CE',score:2}};
  q.w.ApexFlows=(...a)=>({position:{quality:0,value:null,pending:true},sellers:{quality:0,value:null,pending:true},flow:{quality:0,value:null,pending:true,ready:false,essential:false,bidQty:null}});
  q.w.ApexStocks=()=>({quality:0,value:null,pending:true});
  q.w.ApexLevels=()=>({structure:{quality:0,value:null,pending:true},anchor:{quality:0,value:null,pending:true,forStrike:()=>({quality:0,value:null,pending:true})}});
  q.w.ApexInsights.update(few);
  let v=q.view();                                          // the first five seconds of a page: the other files are still on their way
  assert.deepEqual([v.state,v.shown,v.answered,v.possible],['waiting','–',1,9]);
  q.w.ApexInsights.update({...few,published_s:104});v=q.view();assert.equal(v.state,'waiting');
  q.w.ApexInsights.update({...few,published_s:107});v=q.view();
  assert.deepEqual([v.word,v.tone,v.shown,v.answered,v.note],['TOO FEW ANSWERS','none','+6',1,'']);      // K3-14: the count stands once, beside the word
  few.voice={};few.published_s=108;q.w.ApexInsights.update({...few,pos:{...pos,t_in:102.5}});
  const none=q.view();assert.deepEqual([none.total,none.shown,none.word,none.state],[null,'–','','waiting']);
});

// ------------------------------------------------------------ 6b. cut-off text and wordy panels
test('commentary: the feed can be opened in full, the cards show every line, and nothing is cut without a sign',()=>{
  const js=source('commentary.js'),css=source('style.css'),html=source('index.html');
  assert.match(html,/<button type="button" class="cmt-allbtn" id="cmtall" aria-controls="cmtfeed" aria-expanded="false" hidden>/);
  assert.doesNotMatch(js,/\(card\.lines \|\| \[\]\)\.slice\(0, 3\)/);assert.match(js,/\(card\.lines \|\| \[\]\)\.slice\(0, 8\)/);
  // run the real measuring code against a feed that does not fit, then click the button
  const mk=()=>({hidden:true,textContent:'',cls:new Set(),attrs:{},classList:null});
  const el={cmt:mk(),cmtfeed:{...mk(),scrollHeight:777,clientHeight:288,querySelectorAll:()=>({length:9})},cmtall:mk()};
  for(const e of Object.values(el)){e.classList={toggle:(k,on)=>on?e.cls.add(k):e.cls.delete(k)};e.setAttribute=(k,v)=>{e.attrs[k]=v;};}
  let click=null;const store={};
  const fit=new Function('$','document','window','localStorage','requestAnimationFrame',
    js.slice(js.indexOf('const cmtAll ='),js.indexOf('function renderCard('))+';return {cmtFit,cmtMeasure,cmtAll};')
    (id=>el[id],{addEventListener:(k,fn)=>{if(k==='click')click=fn;}},{addEventListener(){}},{getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=v;}},fn=>{fn();return 1;});
  fit.cmtFit('9:a');
  assert.deepEqual([el.cmtall.hidden,el.cmtall.textContent,[...el.cmt.cls]],[false,'Show all 9 remarks',['cmt-cut']]);
  click({target:{id:'somethingElse'}});assert.equal(fit.cmtAll.on,false);
  click({target:{id:'cmtall'}});
  assert.deepEqual([el.cmtall.hidden,el.cmtall.textContent,[...el.cmt.cls],el.cmtall.attrs['aria-expanded'],store['apex.cmtAll']],
    [false,'Show the last three',['cmt-all'],'true','1']);
  el.cmtfeed.querySelectorAll=()=>({length:3});click({target:{id:'cmtall'}});   // 25 Dec: three remarks or fewer always stand in full: no button
  assert.deepEqual([el.cmtall.hidden,[...el.cmt.cls]],[true,[]]);
  assert.match(source('twins.css'),/#cmt:not\(\.cmt-all\) \.rmk:nth-child\(n\+4\) \{ display:none; \}/);   // 25 Dec: the last three in full, no fixed window
  assert.match(css,/"feed card" "all card" "more card"/);assert.match(css,/"card" "feed" "all" "more"/);
});
test('other panels: clamps and ellipses on sentences are gone; one-line labels show their text on hover',()=>{
  const css=source('style.css'),appjs=source('app.js');
  const rule=sel=>{const m=new RegExp('(?:^|\\})\\s*'+sel.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'\\s*\\{([^}]*)\\}','m').exec(css);assert.ok(m,sel);return m[1];};
  for(const sel of ['.tc-dk .v b','.tc-nm b','.tc-nm span','.tile .l','.lab-glance .lab-chip b, .lab-glance .lab-chip small'])
    assert.doesNotMatch(rule(sel),/line-clamp|text-overflow|overflow:\s*hidden|white-space:\s*nowrap/,sel);
  assert.match(appjs,/function fullTextOnHover\(e\)/);assert.match(appjs,/addEventListener\("mouseover", fullTextOnHover/);
  // the hover helper: a cut label gets its text as the tooltip; a label with its own tooltip is left alone
  const hover=new Function('getComputedStyle',appjs.slice(appjs.indexOf('function fullTextOnHover'),appjs.indexOf('if (typeof document !== "undefined" && document.addEventListener) document.addEventListener("mouseover"'))+';return fullTextOnHover;')(()=>({textOverflow:'ellipsis'}));
  const node=(extra={})=>({nodeType:1,children:[],scrollWidth:200,clientWidth:100,title:'',dataset:{},textContent:' CAPITAL DEPLOYED ',removeAttribute(k){this[k]='';},...extra});
  let n=node();hover({target:n});assert.deepEqual([n.title,n.dataset.fullText],['CAPITAL DEPLOYED','1']);
  n.scrollWidth=90;hover({target:n});assert.deepEqual([n.title,n.dataset.fullText],['',undefined]);         // fits again: tooltip removed
  n=node({title:'its own tooltip'});hover({target:n});assert.equal(n.title,'its own tooltip');
  n=node({scrollWidth:100});hover({target:n});assert.equal(n.title,'');
});
test('wordy panels: premium-held-up and who-agrees keep their glance and fold the rest behind "More", state kept',()=>{
  const js=source('panels.js').replace(/\r\n/g,'\n');
  const fold=new Function(js.slice(js.indexOf('function foldMore('),js.indexOf('// 10 Dec (owner): the account'))+';return foldMore;')();
  assert.equal(fold({querySelector:()=>null},'2 earlier today','<p>x</p>'),'<details class="ph-more"><summary><b>More</b> <span>2 earlier today</span></summary><p>x</p></details>');
  assert.match(fold({querySelector:()=>({open:true})},'a','b'),/^<details class="ph-more" open>/);        // the owner's choice survives a redraw
  assert.match(js,/box\.innerHTML = top \+ foldMore\(box, /);assert.match(js,/box\.innerHTML = head \+ foldMore\(box, /);
  // premium held up: with nothing live, one short line stays outside the fold
  assert.match(js,/<p class="ph-none">Nothing held up right now\.<\/p>/);
  const hold=js.slice(js.indexOf('function renderHold('),js.indexOf('function foldMore('));
  assert.ok(hold.indexOf('const top = h; h = "";')<hold.indexOf('<table class="ph-tbl">'));
  assert.ok(hold.indexOf('const top = h; h = "";')<hold.indexOf('How it is found'));
  const agree=js.slice(js.indexOf('function renderAgree('),js.indexOf('function renderMoney('));
  assert.ok(agree.indexOf('class="ag-top"')<agree.indexOf('const head = h; h = "";'));                   // the numbers stay in view
  for(const part of ['How it is counted','class="ag-cols"','agSteps(v.path);\n    h += `<p class="ph-foot">'])
    assert.ok(agree.indexOf(part)>agree.indexOf('const head = h; h = "";'),part);
});

// ------------------------------------------------------------ 7. account rows named by the engine
test('five accounts named by the engine draw under their own labels; the old four still draw without labels',()=>{
  const render=new Function('prEsc','tone',section(app,'const accountINR =','function renderRefused(')+';return renderSummitLive;')
    (x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'),()=>'');
  const row=(book,label,extra={})=>({book,...(label?{label}:{}),active:true,holding:false,pending:false,trades:2,gross:100,...extra});
  const names={conductor:'Live · y23 pool',conductor_y23:'Yesterday’s rules',conductor_pf:'Profit first',conductor_p4:'Pool of four',conductor_pp:'Plan + pressure'};
  let host={},cd={features:['entry','plan','pressure'],parallel:Object.entries(names).map(([b,l])=>row(b,l))};
  cd.parallel[1].acct={wins:1,losses:2,ref_rs:10,reconciled:true};
  render(host,cd);
  assert.match(host.hh,/5\/5 loaded/);assert.match(host.hh,/class="summitGrid" data-n="5"/);
  const titles=[...host.hh.matchAll(/<div class="summitAccount( summitPrimary)?">\s*<b>([^<]*)<\/b>/g)].map(m=>m[2]);
  assert.deepEqual(titles,Object.values(names));
  assert.equal((host.hh.match(/summitPrimary/g)||[]).length,1);
  assert.match(host.hh,/2 closed · 2 lost · 1 won/);                         // losers first
  assert.doesNotMatch(host.hh,/<b>(Original Summit|Advanced Entry|Exits \+ Pressure)<\/b>/);
  // three rows and six rows; a label is text, never markup; the live account leads even when sent last
  for(const n of [3,6]){
    host={};cd.parallel=[...Array(n-1)].map((_,i)=>row('shadow_'+i,i?'Shadow '+i:'<img src=x>')).concat([row('conductor','Live')]);
    render(host,cd);
    assert.match(host.hh,new RegExp(n+'/'+n+' loaded'));
    assert.equal((host.hh.match(/class="summitAccount/g)||[]).length,n);
    assert.match(host.hh,/<div class="summitAccount summitPrimary">\s*<b>Live<\/b>/);
    assert.ok(host.hh.indexOf('summitPrimary')<host.hh.indexOf('Shadow 1'));
    assert.ok(host.hh.includes('&lt;img src=x&gt;')&&!host.hh.includes('<img'));
  }
  // one unlabelled row among labelled ones falls back to the old name, then to its book id
  host={};cd.parallel=[row('conductor','Live'),row('trial_entry'),row('new_book')];
  render(host,cd);
  assert.match(host.hh,/<b>Advanced Entry<\/b>/);assert.match(host.hh,/<b>new_book<\/b>/);
  // an older engine: no labels anywhere, the four old cards exactly
  host={};cd.parallel=['conductor','trial_summit','trial_entry','trial_plan_pressure'].map(b=>row(b));
  render(host,cd);
  assert.match(host.hh,/4\/4 loaded/);
  for(const t of ['Original Summit','Exits + Pressure','Advanced Entry'])assert.ok(host.hh.includes('<b>'+t+'</b>'),t);
  const css=source('style.css');
  assert.match(css,/\.summitGrid \{ display:grid; grid-template-columns:repeat\(auto-fit,minmax\(220px,1fr\)\)/);
});

console.log('PASS '+cases+' LIVE-panel cases (live187_panel): sweep size test, hold, total and call, record, fold, seller states, accounts');
