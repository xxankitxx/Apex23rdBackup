'use strict';
// Idea 7 (docs/181 section 7 and 8): one consolidated reading with three
// adjacent explanations, a factual paragraph, the thin-evidence guard, the
// write-once stage records and the drill-down facts slot. Constructed
// publications only. No gateway, engine, network or market data.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function helpers(file,stop,names){
  const js=fs.readFileSync(path.join(__dirname,file+'.cjs'),'utf8');
  assert.ok(js.indexOf(stop)>0);
  return new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {'+names+'}')(require,__dirname);
}
const {model,fakeDOM,data,pos,panel,source,section,app}=helpers('dashboard_169',"test('AVWAP timing",
  'model,fakeDOM,data,pos,panel,source,section,app');
let cases=0;
function test(name,fn){
  try{fn();cases++;}catch(e){console.error('FAIL',name);throw e;}
}
const E=()=>model().ApexEvidence;
// One raw factor from its covered points and signed points, as docs/181 tabulates them.
const row=(budget,covered,points)=>covered>0?{quality:covered/budget,value:100*points/covered,detail:'x',pending:false}:{reason:'missing'};
const budgets=[15,20,30,12,15,8],ids=['anchor','stocks','flow','position','structure','sellers'];
const raw=(covered,points)=>Object.fromEntries(ids.map((id,i)=>[id,row(budgets[i],covered[i],points[i])]));

test('the 22 Dec 14:22:52 observation yields the paragraph docs/181 says the panel could have produced',()=>{
  const A=E();
  const a=A.assess(raw([7,7.9608,30,12,.2344,8],[-3,2.3991,9.1598,-2.5817,.0797,1.7582]),false,true);
  assert.ok(Math.abs(a.coverage-65.1952)<1e-4 && Math.abs(a.net-7.8151)<1e-4);
  Object.assign(a,{side:'CE',strike:25300,qty:1040,bidQty:2275,
    context:{held:true,clock:'14:22:52',src:'spot_pb45',next:['flatten by 15:10'],
      controller:{plan:'source',text:'Filler’s own exit rules'},
      peers:{state:'complete',known:4,expected:4,rows:['ts_c20_9y','spot_orb45','apex_edge','noise_brk']
        .map(book=>({book,state:'neutral',strike:null,rr:null,pending:false}))}}});
  const text=A.brief(a);
  for(const part of ['Filler holds 1,040 of the 25300 call.','against none','flat Leader, Opening range, Pullback, Breakout','4 of 4 verified',
    'Supporting · Queue change +9.16, Nifty stocks +2.4 points.',
    'Threatening · AVWAP -3, Open interest -2.58 points.',
    'The readings cover 65.2 of 100 points. The observed balance is +7.82 and the missing inputs could move it between -26.99 and +42.62.',
    'Top bid shows 2,275 for 1,040 units at this instant.',
    'The panel cannot establish a directional grade.',
    'The exit is managed under Filler’s own exit rules · flatten by 15:10. These readings change no order.'])
    assert.ok(text.includes(part),part+'\n'+text);
  assert.equal(A.describe(a).split('\n')[0],text);       // it leads the commentary
  const [direction,evidence,exit]=A.dials(a);
  assert.deepEqual([direction.tone,evidence.tone,exit.tone],['quiet','need','plus']);
  assert.match(direction.text,/^Leaning for · \+7\.82 on 65\.2 covered · ungraded$/);
  assert.match(evidence.text,/^65\.2 of 100 covered · missing Support & resistance 14\.77, Nifty stocks 12\.04$/);
});

test('a tiny covered budget never reads as a lean, in either direction',()=>{
  const A=E();
  for(const sign of [1,-1]){
    const a=A.assess(raw([0,0,0,12,0,8],[0,0,0,12*sign,0,8*sign]),false,true);
    assert.equal(a.coverage,20);assert.equal(a.net,20*sign);    // unanimous, and still thin
    const [direction]=A.dials({...a,qty:65,bidQty:65});
    assert.equal(direction.tone,'quiet');
    assert.match(direction.text,/^Too little to lean · /);
    assert.doesNotMatch(direction.text,/Leaning/);
  }
  assert.equal(A.dials(A.assess({},false,true))[0].text,'No direction yet');
});

test('puts mirror calls: the same evidence with the sign reversed gives the mirrored explanation',()=>{
  const A=E(),covered=[15,20,30,12,15,8],pts=[6,8,12,5,6,3];
  const up=A.assess(raw(covered,pts),true,false),down=A.assess(raw(covered,pts.map(x=>-x)),true,false);
  assert.equal(up.net,-down.net);assert.equal(up.coverage,down.coverage);
  const a=A.dials({...up,qty:65,bidQty:65})[0],b=A.dials({...down,qty:65,bidQty:65})[0];
  assert.deepEqual([a.text,b.text],['Well supported · +40','Poorly supported · -40']);
  assert.equal(up.grade,'Well supported');assert.equal(down.grade,'Poorly supported');
  assert.deepEqual([a.tone,b.tone],['plus','minus']);
});

test('the exit explanation separates unknown, short and sufficient top-bid size',()=>{
  const A=E(),a=A.assess(raw([15,20,30,12,15,8],[1,1,1,1,1,1]),false,false);
  const exit=(qty,bidQty)=>A.dials({...a,qty,bidQty})[2];
  assert.deepEqual(exit(null,500),{k:'Exit',tone:'need',text:'Exit · full quantity unknown'});
  assert.equal(exit(1040,null).tone,'need');
  assert.deepEqual(exit(1040,260),{k:'Exit',tone:'minus',text:'Exit · top bid covers 260 of 1,040 units'});
  assert.equal(exit(1040,1040).tone,'plus');
});

// docs/183 H-02, C-03: these three cases were rewritten on 23 Dec. The earlier
// versions pinned behaviour the review showed to be wrong (a partial peer list
// read as "none against"; an open position carrying exit_trigger_t, a state the
// engine does not publish; a close finalised without a closed trade). The
// full acceptance cases are in tests/ideas184_model.cjs.
const others=['spot_orb45','apex_edge','noise_brk','spot_pb45'];
const peer=(book,state,rr=null,strike=null,extra={})=>({book,instance:book,state,rr,strike,pending:false,...extra});
const flatRows=()=>others.map(b=>peer(b,'neutral'));
function held(t,extra={},rows=[peer('spot_orb45','against','PE',25100),...flatRows().slice(1)]){
  const s=data(t,{...pos,...extra});
  s.now='2026-12-23 10:03:'+String(Math.floor(t)%60).padStart(2,'0');
  s.conductor.alignment={key:s.pos.key,t_in:s.pos.t_in,trigger_t:s.pos.trigger_t,rr:s.pos.rr,src:s.pos.src,
    source_instance:s.pos.src,expected:others,rows};
  return s;
}
test('who disagrees comes only from this publication’s matching, fresh peer rows',()=>{
  const A=E();
  const c=A.context(held(102));
  assert.equal(c.peers.state,'complete');
  assert.deepEqual(c.peers.rows.filter(r=>r.state==='against'),[{book:'spot_orb45',state:'against',strike:25100,rr:'PE',pending:false}]);
  assert.equal(c.src,'ts_c20_9y');assert.equal(c.clock,'10:03:42');
  // a record for another fill or a stale record supplies no comparison at all
  const other=held(102);other.conductor.alignment.t_in=99;
  assert.equal(A.context(other).peers.state,'unavailable');
  const stale=held(102);stale.conductor.alignment.stale=true;
  assert.equal(A.context(stale).peers.state,'unavailable');
  // a stale row makes that one book unknown, by name; it is not counted as flat or as "none against"
  const row=A.context(held(102,{},[peer('spot_orb45','against','PE',25100,{stale:true}),...flatRows().slice(1)])).peers;
  assert.deepEqual([row.state,row.known,row.expected],['partial',3,4]);
  assert.equal(row.rows.find(r=>r.book==='spot_orb45').state,'unavailable');
  assert.equal(A.context(data(102)).held,false);
  const text=A.brief({...A.assess({},false,true),side:'CE',strike:25000,qty:975,bidQty:null,context:A.context(other)});
  assert.ok(text.includes('The other books’ current positions are unavailable for this publication.'));
  assert.ok(A.brief({...A.assess({},false,true),side:'CE',strike:25000,qty:975,context:c}).includes('against Opening range (25100 PE)'));
  assert.ok(A.brief({...A.assess({},false,true),side:'CE',strike:25000,qty:975,context:{...c,peers:row}}).includes('unknown Opening range'));
});

test('fill, exit-decision and close readings are written once and never replaced',()=>{
  const w=model(),m=w.ApexEvidence.create();
  m.next(data(100.75),'CE');
  const first=m.next(held(102),'CE');
  const st=first.reviews[0].stages;
  assert.equal(st.fill.at,102);assert.equal(st.fill.qty,975);assert.equal(st.decision,undefined);
  assert.equal(st.fill.lag,.8);
  assert.equal(st.fill.peers.rows.find(r=>r.state==='against').book,'spot_orb45');
  m.next(held(103),'CE');
  assert.equal(m.next(held(103.5),'CE').reviews[0].stages.fill.at,102);          // not replaced by a later reading
  // the exit is decided at 103.7 and waits for its fill: the engine publishes
  // that as pending.since on the open position. The reading it was decided on
  // is the last one at or before 103.7, never the 104 reading that reports it.
  const deciding=m.next(held(104,{pending:{since:103.7,reason:'TEST stop'}}),'CE').reviews[0].stages;
  assert.equal(deciding.decision.at,103.5);assert.equal(deciding.decision.exact,true);
  assert.equal(deciding.decision.decision_t,103.7);assert.equal(deciding.decision.source,'pending exit');
  assert.ok(Math.abs(deciding.decision.age-.2)<1e-9);
  // flat again, with the closed trade reported: the last held reading closes it
  const flat=data(105);
  flat.trades=[{...pos,t_out:104.6,exit_trigger_t:103.7,reason:'TEST exit',pnl_rs:-500,time_in:'10:03:21',time_out:'10:03:24'}];
  const closed=m.next(flat,'CE').reviews[0];
  assert.equal(closed.stages.close.at,104);assert.equal(closed.stages.close.t_out,104.6);
  assert.equal(closed.stages.close.reason,'TEST exit');
  assert.equal(closed.stages.fill.at,102);assert.equal(closed.stages.decision.at,103.5);
  // a differing observer value is kept beside the original, never over it
  const journal=m.journal();
  assert.equal(journal.stages.length,1);
  const foreign=JSON.parse(JSON.stringify(journal));
  // The alternate -1 must be obtainable from its six contributions.
  const alt=foreign.stages[0][1].fill;
  alt.split=alt.split.map(([, ,budget],i)=>[0,i===0?1:0,budget]);
  Object.assign(alt,{at:102,net:-1,score:-1,grade:'Mixed',strictGrade:'Mixed',lo:-1,hi:-1,
    factors:[-1,0,0,0,0,0],capturedBy:'observer'});
  foreign.stages[0][1].close={...foreign.stages[0][1].close,at:999};                // from the future: ignored
  m.merge(flat,foreign);
  const after=m.review(flat)[0].stages;
  assert.equal(after.fill.net,closed.stages.fill.net);
  assert.equal(after.fill.also.length,1);
  assert.equal(after.fill.also[0].net,-1);assert.equal(after.fill.also[0].capturedBy,'observer');
  assert.equal(after.close.at,104);assert.equal(after.close.also,undefined);
});

test('a re-entry in the same strike gets its own records, and a mismatched contract gets none',()=>{
  const w=model(),m=w.ApexEvidence.create();
  m.next(held(102),'CE');
  const flat=data(103);flat.trades=[{...pos,t_out:102.5}];
  m.next(flat,'CE');
  const again={...pos,t_in:104.2,trigger_t:104};
  const s=held(105,{t_in:104.2,trigger_t:104});s.trades=flat.trades;
  const r=m.next(s,'CE').reviews;
  assert.equal(r[0].stages.fill.at,105);assert.equal(r[1].stages.fill.at,102);
  // the only held reading (102) is from before the 102.5 sale, so it closes the first trade
  assert.equal(r[1].stages.close.at,102);
  assert.equal(m.journal().stages.length,2);
  const bad=held(106,{...again,key:'NIFTY|OPT|2026-12-24|25050|CE'});          // key and strike disagree
  assert.equal(m.next(bad,'CE').reviews[0].stages,undefined);
});

test('drill-down facts reach a displayed reading only, and the page escapes them',()=>{
  const w=model();
  const facts={badges:[{text:'<img src=x onerror=1>',tone:'plus'}],
    tables:[{title:'T<b>',head:['A','B'],rows:[['<i>x</i>',1.23456],[null,'ok']]}],record:{n:3}};
  w.ApexStocks=()=>({quality:1,value:85,detail:'known input',pending:false,facts});
  const m=w.ApexEvidence.create(),f=m.next(data(100.75),'CE');
  assert.equal(f.current.rows[1].facts,facts);
  for(const [,r] of f.candidates)if(r!==f.current&&r!==f.other)assert.equal(r.rows[1].facts,undefined);
  const {get,document}=fakeDOM();
  document.querySelectorAll=()=>[];document.body={classList:{contains:()=>false}};
  const nodes=[];
  document.createElement=()=>{
    const kids=[0,1,2,3,4].map(()=>({innerHTML:''}));
    const node={id:'',open:true,innerHTML:'',addEventListener(){},lastElementChild:{innerHTML:'',children:kids},
      querySelector:()=>({textContent:'',className:''})};
    nodes.push(node);return node;
  };
  get('liveJump').options=[];get('liveJump').add=()=>{};
  get('insFactors').appendChild=()=>{};get('insWatch').open=false;
  for(const id of ['insBasket','insLedger','insReview'])get(id).open=false;
  get('insOptions').querySelectorAll=()=>[];
  new Function('window','document','prEsc',section(app,'const REF_BOOK =','function refWhy('))(w,document,String);
  panel(w,document).paint=()=>{};
  w.SessionPanel.load=()=>{};w.DashboardHealth={report(){}};
  new Function('window','document','Option',source('insights.js'))(w,document,function Option(){});
  w.ApexInsights.update(data(101));
  const shown=nodes[1].lastElementChild.children[1].innerHTML;                   // the stocks card, facts cell
  assert.ok(shown.includes('&lt;img src=x onerror=1&gt;'),shown);
  assert.ok(!shown.includes('<img')&&!shown.includes('<i>x</i>')&&shown.includes('T&lt;b&gt;'));
  assert.ok(shown.includes('<td>1.23</td>')&&shown.includes('<th scope="row">—</th>'));
  const readout=get('insReadout').innerHTML;
  assert.match(readout,/ins-dials/);
  for(const k of ['Direction','Evidence','Exit'])assert.ok(readout.includes('<i>'+k+'</i>'),k);
});

console.log('PASS '+cases+' idea-7 cases: paragraph, three explanations, thin guard, mirror, stages, facts');
