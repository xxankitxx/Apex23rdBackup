'use strict';
// No tape, process launch, engine, network or saved market state. Every price,
// offer ladder, timestamp, publication and session identifier here is generated.
const assert=require('node:assert/strict');
const {settings,input}=require('./premium232.cjs');
const {base}=require('./observer187.cjs');
global.window={evidenceObserver:true};
for(const file of ['insight-levels','insight-flows','insight-research','accounts254','learning254'])
  require('../apex/static/'+file+'.js');
function methodId(names,seed='',prefix=''){
  const digest=require('node:crypto').createHash('sha256').update(seed);
  for(const name of names){
    const file=require('node:path').join(__dirname,'../apex',
      name==='session_evidence.cjs'?name:'static/'+prefix+name+'.js');
    digest.update(name+'\0'+require('node:fs').readFileSync(file,'utf8').replace(/\r\n/g,'\n')+'\0');
  }
  return digest.digest('hex');
}
const score=methodId(['levels','stocks','flows','model','research'],'','insight-').slice(0,24);
const study=methodId(['entry253','exit253','studies253'],score).slice(0,24);
const method=methodId(['accounts254','learning254','sr-paper','sr-level-books','premium-lab',
  'discovery234','forward234','execution234','session_evidence.cjs'],study);
const api=window.ApexLearning254,build='deadbeef';
const day='2027-01-04',expiry='2027-01-05',start=Date.parse(day+'T09:15:00+05:30')/1000;
const key=rr=>'NIFTY|OPT|'+expiry+'|25000|'+rr;
const leg=(rr='CE')=>({rr,key:key(rr),expiry,strike:25000});
const news=(family,i,rr='CE')=>({family,signal:start+i,rr,strike:25000,instrument:rr==='CE'?2:3});
const branch=(book='srPaper',rr='CE')=>({book,leg:{kind:'confirmed',...leg(rr)}});
const money=v=>Math.round((v+Number.EPSILON)*100)/100;
const charge=(qty,px,buy)=>money(1.18*(20*Math.ceil(qty/1755)+qty*px*.0003563)+qty*px*(buy?.00003:.0015));
const progress=(cells={},variants={})=>({day:'2027-01-01',automation254:{plan:{
  method,asOf:'2027-01-01',until:'2027-01-08',cells,variants}}});
let cases=0,steps=0;
function fixture(prior=null){
  const lab=api.create(settings,day,method,build,prior);
  const rows=[],lead=[];
  cases++;
  function send(i,o={}){
    const t=start+i;
    const {s,packet}=input(t-base,{price:o.price??100,qty:o.qty??4000,age:o.age??.1,iv:o.iv??15,
      f:o.f??0,peer:o.peer??0,spread:o.spread??.25,extra:{champion:'conductor',w0:expiry,
        spot:25000,trades:lead,...o.extra}});
    packet.day=day;packet.anchors.day=day;packet.anchors.expiry=expiry;
    const d=packet.anchors.context.depth['25000|CE'];
    if(o.asks)d.asks=o.asks;
    if(o.bids)d.bids=o.bids;
    if(o.stamp!=null)d.stamp=t-o.stamp;
    if(o.pos)s.pos=o.pos;
    if(o.sale)lead.push(o.sale);
    if(o.terminal){s.phase='CLOSED';s.feed='DONE';}
    Object.assign(s.heroes[0],{ttq:o.ttq??10000,agg_b:o.agg??25,agg_s:10,id:o.id??2});
    if(o.both||o.put){
      const h={...s.heroes[0],rr:'PE',id:3};
      packet.anchors.context.depth['25000|PE']={...d};
      if(o.put)s.heroes=[h];else s.heroes.push(h);
    }
    if(o.band){
      s.heroes=['CE','PE'].flatMap((rr,index)=>[0,1,2,-1].map((offset,j)=>{
        const strike=25000-50*(index?-1:1)*offset;
        const h={...s.heroes[0],id:2+index+j*2,strike,rr,delta:index?-.55:.55,...o.band[strike+rr]};
        h.depth_bid=h.bid;
        packet.anchors.context.depth[strike+'|'+rr]={...d,asks:[[h.ask,h.aqty]],bids:[[h.bid,h.bqty]]};
        return h;
      }));
    }
    function factor(rr,id,strike=25000){
      const setup={v:1,qualified:true,state:'confirmed',seq:1,follow:true,held:true,
        prior15:true,bounce:true,ce:25000,pe:25000};
      const reactions=o.touch?{FUT:{price:s.fut_ltp,[rr==='CE'?'support':'resistance']:{
        level:s.fut_ltp,id:'d2',found:t-20,count:1}}}:null;
      return {at:t,strike,side:rr,quoteId:id,flowReady:true,pending:false,score:40,rows:[
        {id:'anchor',value:30,quality:1,confirmation:o.confirmed?1:0,setup},
        {id:'stocks',value:o.stocks??15,quality:1},
        {id:'flow',value:o.flow??20,quality:1},{id:'oi'},
        {id:'structure',value:o.structure??-10,quality:1,reactions}],...o.frame};
    }
    const frame={current:factor('CE',2),other:factor('PE',3)};
    if(o.band)frame.candidates=new Map(s.heroes.map(h=>[
      'NIFTY|OPT|'+expiry+'|'+h.strike+'|'+h.rr,factor(h.rr,h.id,h.strike)]));
    window.niftyBreadth=[packet];
    const args={external:o.external,events:o.events,terminal:o.terminal,sequenceBreak:o.gap,
      heroes:window.ApexFlows.heroRows(s)};
    const result=lab.step(s,frame,args),written=[];
    for(const row of result){
      // Freeze exactly how session_evidence.cjs emits a journal. Later marks
      // or account state changes must never alter an earlier decision.
      const copy=JSON.parse(JSON.stringify({...row,day,at:t,v:1,seq:rows.length+1}));
      rows.push(copy);written.push(copy);
    }
    steps++;
    return written;
  }
  return {send,rows,lead};
}
function pair(i){
  return {...leg(),id:2,t_in:start+i,trigger_t:start+i-.25,src:'apex_edge',entry:100,
    entry_ask:100.25,entry_bid:100,qty:975,lots:15,true_fill:true,fill_in:'sweep',
    fill_entry:100.25,buy_fee:charge(975,100.25,true)};
}
function receipt(p,i,bid){
  const fees=money(p.buy_fee+charge(p.qty,bid,false)),net=money(p.qty*(bid-p.fill_entry)-fees);
  return {...p,t_out:start+i,exit_trigger_t:start+i-1,fill_out:'sweep',fill_exit:bid,
    fees_rs:fees,net_rs:net,capital_after:money(settings.start+net),unpriced:false};
}
function journal(withLead=false){
  const {send,rows,lead}=fixture();
  const p=pair(605);
  for(let i=0;i<540;i+=4)send(i);
  for(let i=540;i<820;i++){
    const price=i<610?100:i<630?103:130;
    const o={price,f:Math.min(90,i-540),ttq:i<610?10000:16000};
    if(withLead){
      if(i>=605&&i<633)o.pos=i===632?{...p,pending:{since:start+i}}:p;
      if(i===633)o.sale=receipt(p,i,price);
    }else if(i===605)o.events=[branch()];
    send(i,o);
  }
  for(let i=820;i<23400;i+=4)send(i,{price:130,f:90,ttq:16000});
  send(23400,{terminal:true});
  const startRow=rows[0],end=rows.at(-1),name=withLead?'apex_edge':'srPaper';
  assert.equal(startRow.kind,'start');assert.equal(startRow.method,method);
  assert.equal(end.kind,'finish');assert.equal(end.breaks,0);assert.ok(end.publications>5800);
  assert.equal(end.accounts.gaps,0);assert.equal(end.accounts.partial,false);
  assert.equal(end.accounts.missingSource,0);
  assert.equal(end.branches[name].books[name+'_base'].trades,1);
  assert.equal(end.branches[name].books[name+'_test'].trades,1);
  const ideas=rows.filter(r=>r.kind==='idea'),paths=rows.filter(r=>r.kind==='path');
  assert.equal(ideas.length,withLead?1:2);
  assert.equal(paths.length,ideas.length);
  for(const idea of ideas){
    assert.ok(idea.branch||idea.eligible);
    const b=rows.find(r=>r.kind==='funded'&&r.id===idea.id),path=paths.find(r=>r.id===idea.id);
    assert.ok(b.fill>idea.signal&&b.quoteAt>idea.signal&&b.depthAt>idea.signal);
    assert.equal(path.marks.length,36);assert.equal(path.reason,'complete');
    for(const [j,m] of path.marks.entries()){
      assert.equal(m.grid,j+1);
      const due=b.fill+5*m.grid;
      assert.ok(m.quote>due&&m.depth>due&&m.t<=due+3);
      assert.equal(m.fee,charge(b.qty,m.price,false));
      assert.equal(m.net,money(m.price*b.qty-m.fee-b.debit));
      assert.equal(!!m.offer,m.grid<=3);
    }
  }
  assert.equal(end.accounts.books.C.trades,1);assert.equal(end.accounts.books.D.trades,1);
  assert.equal(end.accounts.books.A0.trades,Number(withLead));
  return {rows,lead};
}
function detectors(){
  // Four neighbouring calls cannot turn the same move into four proposals.
  {
    const {send,rows}=fixture();
    const event=(i,rr,strike,instrument)=>({...news('cover',i,rr),strike,instrument});
    for(let i=600;i<616;i++){
      const j=(i-600)/5;
      send(i,{band:{},external:Number.isInteger(j)?[event(i,'CE',[25000,24950,24900,25050][j],2+j*2)]:[]});
    }
    assert.equal(rows.filter(r=>r.kind==='idea'&&r.eligible).length,1,'one move across four strikes');
    assert.ok(send(616,{band:{},external:[event(616,'PE',25000,3)]}).some(r=>r.kind==='idea'&&r.eligible));
    for(let i=617;i<780;i+=2)send(i,{band:{}});
    assert.ok(!send(779.9,{band:{},external:[event(779.9,'CE',24950,4)]}).some(r=>r.kind==='idea'&&r.eligible));
    assert.ok(send(780,{band:{},external:[event(780,'CE',24950,4)]}).some(r=>r.kind==='idea'&&r.eligible));
  }
  assert.equal(api.regime([{t:0,f:1},{t:59,f:100}]),'unknown');
  const series=list=>list.map((f,index)=>({t:index*7,f}));
  assert.equal(api.regime(series([50,50,50,51,51,51,51,51])),'quiet');
  assert.equal(api.regime(series([50,50,50,50,60,50,50,50])),'range');
  assert.equal(api.regime(series([50,50,50,50,60,60,60,60])),'range');
  const seven=['avwap','reversal','heavy','divergence','vacuum','premium','trend'];
  for(const [rr,dir,regime] of [['CE',1,'up'],['PE',-1,'down']]){
    const {send,rows}=fixture();
    for(let i=600;i<=660;i++){
      const last=i===660;
      const price=last?103:i>=658?101:100,qty=i>=658?1500:4000;
      send(i,{put:rr==='PE',price,qty,asks:[[price+.25,qty],[price+.5,qty]],touch:i===650,
        f:dir*(i-600),peer:-dir*(i-600),confirmed:last,stocks:last?50:10,
        structure:last?36:-5,ttq:last?15000:10000});
    }
    const ideas=rows.filter(r=>r.kind==='idea');
    assert.equal(ideas.length,1,'overlapping families must describe a single proposal');
    assert.equal(ideas[0].regime,regime);assert.equal(ideas[0].rr,rr);
    assert.equal(ideas[0].features.confirmed,true);
    assert.deepEqual(ideas[0].tags,seven);
    assert.deepEqual(rows.filter(r=>r.kind==='account_signal').map(r=>r.book),['C','D']);
    assert.ok(!send(661,{put:rr==='PE',price:104,f:dir*62,ttq:20000}).some(r=>r.kind==='idea'),
      'new evidence cannot re-arm the same contract inside cooldown');
  }
  const b={t:0,bid:99,ask:100,f:25000,peer:54000,stocks:10,structure:0,confirmed:false,aqty:500,ttq:500,
    instrument:2,depthQty:5000,depthLevels:3};
  const x={...b,ask:103,bid:102,f:25005,peer:53999,stocks:25,structure:20,confirmed:true,
    aqty:250,ttq:1000,flow:1,aggression:1,regime:'up',t:10,depthQty:2000,askConfirmed:true,
    lastTouch:{at:4,price:25002}};
  assert.deepEqual(api.patterns(x,b,1),seven);
  assert.deepEqual(api.patterns({...x,instrument:3},b,1),[]);
  for(const bad of [{ttq:500},{ttq:0}])assert.deepEqual(api.patterns({...x,...bad},b,1),seven.slice(0,3));
  for(const bad of [{askConfirmed:false},{depthQty:3000},{depthLevels:1},{ttq:999}])
    assert.deepEqual(api.patterns({...x,...bad},b,1),seven.filter(z=>z!=='vacuum'));
  assert.deepEqual(api.patterns({...x,flow:null},b,1),seven.slice(0,4));
  assert.deepEqual(api.patterns({...x,lastTouch:null},b,1),seven.filter(z=>z!=='reversal'));
  for(const [family,rr] of [['failedLow','CE'],['failedHigh','PE'],['cover','CE']]){
    const {send}=fixture();
    const e=news(family,600,rr);
    const out=send(600,{both:true,external:[e,e]});
    const ideas=out.filter(r=>r.kind==='idea');
    assert.equal(ideas.length,1);assert.equal(ideas[0].rr,rr);assert.equal(ideas[0].eligible,true);
    assert.deepEqual(ideas[0].tags,[family]);
  }
  for(const o of [{frame:{holdReason:'stale'}},{frame:{quoteId:5}},{frame:{at:start+598}},
                  {age:4},{flow:0},{spread:3},{extra:{fut_age:4}},{extra:{pos_pending:{key:key('CE')}}}]){
    const {send}=fixture();
    assert.ok(!send(600,{external:[news('cover',600)],...o}).some(r=>r.kind==='idea'));
  }
  {
    const {send}=fixture();
    const out=send(600,{both:true,external:[news('failedLow',600),news('failedHigh',600,'PE')]});
    assert.equal(out.filter(r=>r.kind==='idea'&&r.conflict&&!r.eligible).length,2);
    assert.equal(out.filter(r=>r.kind==='account_signal').length,0);
  }
}
function learned(){
  const v=progress({cover:{action:'avoid',lower:-15},'cover/up':{action:'prefer',lower:4}});
  assert.equal(api.choose(api.policy(v,day,method),'cover','up').action,'prefer');
  assert.equal(api.choose(api.policy(v,day,method),'cover','quiet').action,'avoid');
  assert.equal(api.choose(api.policy(v,day,method),'unknown','quiet'),null);
  for(const patch of [{until:'2027-01-03'},{asOf:day},{method:'wrong'},{variants:null},{cells:[]}]){
    const old=progress({cover:{action:'avoid'}});
    Object.assign(old.automation254.plan,patch);
    assert.deepEqual(api.policy(old,day,method),{cells:{},variants:{}});
  }
  assert.deepEqual(api.policy({...v,day},day,method),{cells:{},variants:{}});
  {
    const {send}=fixture(v);
    const out=send(600,{external:[news('cover',600)]});
    assert.equal(out.find(r=>r.kind==='idea').eligible,false);
    assert.ok(!out.some(r=>r.kind==='account_signal'));
  }
  {
    const {send}=fixture(progress({'failedLow':{action:'prefer',lower:100},cover:{action:'prefer',lower:30}}));
    const item=send(600,{external:[news('cover',600),news('failedLow',600)]}).find(r=>r.kind==='idea');
    assert.equal(item.family,'failedLow');assert.equal(item.forecast.lower,100);assert.equal(item.eligible,true);
  }
  {
    const {send}=fixture(progress({apex_edge:{action:'avoid',lower:-500}}));
    const out=send(600,{pos:pair(600)});
    assert.deepEqual(out.filter(r=>r.kind==='account_displaced').map(r=>r.book),['C','D']);
    assert.equal(out.find(r=>r.kind==='idea').allow,false);
    assert.deepEqual(out.filter(r=>r.kind==='account_signal').map(r=>r.book),
      ['A0','B','apex_edge_base','apex_edge_test']);
  }
  for(const p of [pair(594),{...pair(600),pending:{since:start+600}}]){
    const {send}=fixture(progress({apex_edge:{action:'avoid',lower:-500}}));
    const out=send(600,{pos:p});
    assert.equal(out.find(r=>r.kind==='idea').branch,false);
    assert.equal(out.find(r=>r.kind==='path').reason,'late source');
    assert.ok(!out.some(r=>r.kind==='account_buy'||r.kind==='account_displaced'));
  }
  for(const stocks of [-1,30]){
    const {send}=fixture(progress({}, {srPaper:'confirm'}));
    const out=send(600,{events:[branch()],stocks});
    assert.ok(out.some(r=>r.book==='srPaper_base'));
    assert.equal(out.some(r=>r.book==='srPaper_test'),stocks>0);
  }
  const sources=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion','labContinuation','labProtection'];
  {
    const {send}=fixture();
    const out=send(600,{events:sources.map(x=>branch(x))});
    assert.equal(out.filter(r=>r.kind==='idea').length,8);
    assert.equal(out.filter(r=>r.kind==='account_signal').length,16);
    assert.equal(send(601).filter(r=>r.kind==='account_buy'&&r.qty===975).length,16);
  }
}
function sampling(){
  {
    const {send,rows}=fixture();
    send(600,{events:[branch()]});
    send(601,{asks:[[100.25,650],[100.50,400]],qty:1050});
    const b=rows.find(r=>r.kind==='funded');
    assert.equal(b.qty,975);assert.equal(b.price,(650*100.25+325*100.50)/975);
    for(let i=602;i<=785;i++){
      // First bid window too thin, second has a different valid two-level
      // sweep, third has stale depth, fourth lacks a full comparison ask.
      const o=i<=609?{qty:974}:i<=614?{bids:[[100,200],[99.5,950]]}:
        i<=619?{stamp:4}:i<=624?{asks:[[100.25,500]]}:{};
      send(i,o);
    }
    const m=rows.find(r=>r.kind==='path').marks;
    assert.equal(m.length,34);
    assert.deepEqual(m.slice(0,3).map(r=>r.grid),[2,4,5]);
    assert.equal(m[0].price,(200*100+775*99.5)/975);
    assert.equal(m[0].net,money(975*m[0].price-m[0].fee-b.debit));
    assert.equal(m[1].offer,null);
  }
  {
    const {send,rows}=fixture();
    send(600,{events:[branch()]});
    for(let i=601;i<=606;i++)send(i,{qty:974});
    assert.ok(!rows.some(r=>r.kind==='funded'));
    assert.equal(rows.find(r=>r.kind==='path').reason,'no funded ask');
  }
  for(const [o,why] of [[{id:5},'changed token'],[{terminal:true},'close']]){
    const {send}=fixture();
    send(600,{events:[branch()]});
    send(601);
    for(let i=602;i<=606;i++)send(i);
    const path=send(607,o).find(r=>r.kind==='path');
    assert.equal(path.reason,why);assert.deepEqual(path.marks,[]);
  }
}
function tradeDayGaps(){
  {
    const {send,rows}=fixture();
    send(0,{gap:true});
    send(1);send(2,{gap:true});
    const end=send(3,{terminal:true}).at(-1);
    assert.equal(end.coverage.refusals.initialSequence,1);
    assert.equal(rows.filter(r=>r.kind==='break').length,1);
    assert.equal(end.breaks,1);assert.equal(end.accounts.gaps,1);
  }
  {
    const {send,rows}=fixture();
    // Every third second is fresh. Duplicate intrasecond observations and
    // stale pulses must never become extra bars or erase the rolling path.
    for(let i=600;i<=660;i++){
      send(i,{f:999,extra:{fut_trade_age_s:5}});
      if(i%3===0){
        send(i+.25,{f:i-600,price:i===660?102:100,ttq:i===660?10500:10000});
        send(i+.75,{f:i-600});
      }
    }
    const end=send(661,{terminal:true}).at(-1),idea=rows.find(r=>r.kind==='idea');
    assert.equal(idea.regime,'up');assert.equal(idea.family,'trend');
    assert.equal(end.coverage.bars,61);
    assert.deepEqual(end.coverage.regimes,{up:6,down:0,range:0,quiet:0,unknown:55});
    assert.equal(end.coverage.samples,21);
  }
  for(const dt of [20,25,26]){
    const {send}=fixture();
    send(600);
    for(let i=1;i<dt;i++)send(600+i,{extra:{fut_age:4}});
    const z=send(600+dt,{confirmed:true,flow:0,agg:0}).find(r=>r.kind==='idea');
    assert.equal(!!z,dt<=25);if(z)assert.equal(z.features.reference,start+600);
  }
  for(const rr of ['CE','PE'])for(const offset of [0,1,2,-1]){
    const {send}=fixture();
    const dir=rr==='CE'?1:-1,k=25000-dir*50*offset;
    for(let i=600;i<610;i++)send(i,{band:{}});
    const band={[k+rr]:{ask:103.25,bid:103,ttq:16000,delta:dir*.55}};
    const out=send(610,{f:dir*3,band,iv:15.5});
    const ideas=out.filter(r=>r.kind==='idea');
    assert.equal(ideas.length,1);const d=ideas[0];assert.equal(d.strike,k);
    assert.equal(d.rr,rr);assert.equal(d.family,'premium');
    assert.equal(d.features.reference,start+600);assert.equal(d.features.ivChange,.5);
    assert.equal(d.features.fChange,dir*3);assert.equal(d.features.delta,dir*.55);
    assert.equal(d.features.strike,k);assert.equal(d.features.spot,25000);
    if(rr==='CE'){
      const expected=3*.55+.5*.001*9+4*.5-.2*(375/1440)*10/60;
      assert.equal(d.features.premiumMove,3);
      assert.ok(Math.abs(d.features.residual-(3-expected))<1e-9);
    }
    const fills=send(611,{band}).filter(r=>r.kind==='funded');
    assert.equal(fills.length,1);assert.equal(fills[0].qty,910);
    const cov=send(612,{terminal:true}).at(-1).coverage;
    assert.equal(cov.samples,96);assert.equal(cov.unavailable,0);
    assert.equal(Object.keys(cov.bySlot).length,8);
    assert.ok(Object.values(cov.bySlot).every(v=>v.samples===12&&!v.misses));
  }
  {
    const {send}=fixture();
    for(let i=600;i<610;i++)send(i,{band:{}});
    const out=send(610,{f:3,band:{'24950CE':{ask:103.05,bid:103,ttq:16000},
      '25000CE':{ask:103.25,bid:103,ttq:16000},'24900CE':{ask:103.30,bid:103,ttq:16000}}});
    const ideas=out.filter(r=>r.kind==='idea');
    assert.equal(ideas.length,1);assert.equal(ideas[0].strike,24950);
    assert.equal(send(611,{terminal:true}).at(-1).coverage.refusals.lowerRank,2);
  }
  {
    const {send}=fixture();
    const bad=[null,{},news('failedLow',600,'PE')];
    const conflict=i=>[news('failedLow',i),news('failedHigh',i,'PE')];
    const out=send(600,{both:true,external:[...bad,...conflict(600)],events:[null,{},branch()]});
    assert.equal(out.filter(r=>r.kind==='idea'&&r.conflict).length,2);
    assert.equal(out.filter(r=>r.kind==='idea'&&r.book==='srPaper').length,1);
    assert.ok(!send(601,{both:true,external:conflict(601)}).some(r=>r.kind==='idea'));
    const e=news('failedLow',602);
    assert.ok(send(602,{external:[e,e]}).some(r=>r.kind==='idea'&&r.eligible));
    assert.ok(!send(603,{external:[news('failedLow',603)]}).some(r=>r.kind==='idea'));
    send(604,{external:[news('cover',604)],flow:0});
    send(605,{external:[news('cover',605)],spread:2.2});
    send(606,{external:[news('cover',606)],id:4});
    const cov=send(607,{terminal:true}).at(-1).coverage;
    assert.equal(cov.failures,5);
    assert.equal(cov.external.seen,13);assert.equal(cov.external.accepted,1);
    assert.deepEqual(cov.external.refused,{invalid:3,conflict:4,duplicate:1,cooldown:1,flow:1,spread:1,token:1});
  }
}
function farProbes(){
  {
    const {send,rows}=fixture();
    send(600,{events:[branch()]});
    assert.equal(send(601,{gap:true}).find(r=>r.kind==='path').reason,'interrupted');
    send(602);assert.ok(!rows.some(r=>r.kind==='funded'));
  }
  for(const kind of ['regular','missing','token','thin','stamp']){
    const {send,rows}=fixture();
    send(600,{events:[branch()]});
    for(let i=601;i<=2405;i++){
      const due=i-601;
      const o=kind==='missing'&&[6,301].includes(due)?{gap:true}:
        kind==='token'&&due===220?{id:12}:
        kind==='thin'&&due>300&&due<=303?{qty:974}:
        kind==='stamp'&&due>300&&due<=303?{stamp:due-300}:{};
      send(i,o);
    }
    const path=rows.find(r=>r.kind==='path'),buy=rows.find(r=>r.kind==='funded');
    assert.equal(path.reason,'complete');
    assert.equal(path.marks.length,kind==='missing'?35:36);
    const m=rows.filter(r=>r.kind==='horizon');
    assert.deepEqual(m.map(r=>r.grid),kind==='regular'?[60,120,360]:kind==='token'?[]:[120,360]);
    for(const x of m){
      const due=buy.fill+x.grid*5;
      assert.ok(due<x.quote&&due<x.depth&&x.t===due+1&&x.at===x.t);
      assert.equal(x.net,money(x.price*buy.qty-buy.debit-charge(buy.qty,x.price,false)));
      assert.equal(x.offer,null);
    }
  }
  {
    const {send,rows}=fixture();
    const events=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap',
      'labExpansion','labContinuation','labProtection'].map(k=>branch(k));
    for(let i=600;i<=1210;i++)send(i,{events:(i-600)%200<4?events:[]});
    const cov=send(1211,{terminal:true}).at(-1).coverage;
    assert.equal(cov.capacity,32);assert.equal(cov.extendedCapacity,24);
    assert.equal(rows.filter(r=>r.kind==='path'&&r.reason==='capacity').length,32);
    assert.equal(rows.filter(r=>r.kind==='funded').length,96);
  }
}
function futurePlan(){
  const broad={action:'avoid',lower:-40},specific={action:'prefer',lower:8};
  const cells={cover:broad,'cover/unknown':broad,'cover/unknown/CE/regular':specific};
  const p=progress(cells);
  assert.equal(api.choose(cells,'cover','unknown','CE',false),null);
  assert.equal(api.choose(api.policy(p,day,method),'cover','unknown','CE',true),broad);
  assert.equal(api.choose(api.policy(p,day,method),'cover','unknown','PE',false),broad);
  assert.equal(api.choose(api.policy(p,day,method),'cover','unknown','CE',false),specific);
  const {send}=fixture(p);
  const veto=send(600,{both:true,external:[news('cover',600,'PE')]}).find(r=>r.kind==='idea');
  assert.equal(veto.eligible,false);
  const allowed=send(601,{both:true,external:[news('failedHigh',601,'PE')]}).find(r=>r.kind==='idea');
  assert.equal(allowed.eligible,true,'veto may not suppress a subsequent eligible idea');
  for(const [mode,good,bad] of [
    ['confirm',{}, {stocks:-4}],['premium',{}, {agg:0}],['premium',{}, {spread:1.1}],
    ['structure',{structure:10},{structure:10,stocks:0}],['anchor',{confirmed:true},{confirmed:true,flow:0}]]){
    for(const [ok,opt] of [[true,good],[false,bad]]){
      const {send}=fixture(progress(cells,{srPaper:mode}));
      const out=send(600,{events:[branch()],external:[news('cover',600)],...opt});
      assert.ok(out.some(r=>r.kind==='account_signal'&&r.book==='srPaper_base'));
      assert.equal(out.some(r=>r.kind==='account_signal'&&r.book==='srPaper_test'),ok,mode);
      const idle=out.find(r=>r.kind==='idea'&&r.book==='idle');
      if(opt.flow!==0)assert.deepEqual(idle.forecast,specific);
    }
  }
}
if(process.argv.includes('--json'))console.log(JSON.stringify(journal(process.argv.includes('--lead'))));
else{
  const idle=journal(),lead=journal(true);
  detectors();learned();sampling();tradeDayGaps();farProbes();futurePlan();
  console.log(JSON.stringify({cases,steps,idle:idle.rows.length,lead:lead.rows.length,detectors:10}));
}
