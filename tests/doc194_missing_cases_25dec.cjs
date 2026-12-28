'use strict';
// Cases document 194 asks for that no file in tests/ has yet. Constructed readings only: no engine, no recording, no network.
// Run here:  node research/ui30/check/doc194_missing_cases_25dec.cjs     To keep it: copy to tests/ as it is.
// The number before each name is the finding in research/ui30/check/doc194_checks.csv.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const TESTS=fs.existsSync(path.join(__dirname,'live187_panel.cjs'))?__dirname:path.join(__dirname,'../../../tests');
const read=n=>fs.readFileSync(path.join(TESTS,'../apex/static',n),'utf8').replace(/\r\n/g,'\n');
// The helpers of an older test, without running its cases.
function part(file,stop,names){
  const js=fs.readFileSync(path.join(TESTS,file+'.cjs'),'utf8').replace(/\r\n/g,'\n'),i=js.indexOf(stop),log=console.log;
  assert.ok(i>0,file+': '+stop);console.log=()=>{};
  try{return new Function('require','__dirname',js.slice(0,i)+';return {'+names+'}')(require,TESTS);}finally{console.log=log;}
}
const {E,page,memory,data,pos,heldOf}=part('live187_panel',"test('fold closed: word",'E,page,memory,data,pos,heldOf');
let bad=0,n=0;
const test=(name,fn)=>{n++;try{fn();console.log('ok  ',name);}catch(e){bad++;console.log('FAIL',name,'|',String(e.message).split('\n')[0]);}};
const model=(name,to)=>{
  const src=read('insight-model.js'),turned=name?src.replace(new RegExp('^(    '+name+': )(true|false)','m'),'$1'+to):src;
  assert.ok(!name||turned.includes('    '+name+': '+to));
  const w={evidenceObserver:true};new Function('window',turned)(w);return w.ApexEvidence;
};
const six=x=>Object.fromEntries(['anchor','stocks','flow','position','structure','sellers'].map(id=>[id,{value:x,quality:1,detail:id,pending:false}]));

test('7 AVWAP blocks strict confirmation while evidence is graded separately',()=>{
  const now=model('ANCHOR_BLOCKS_GRADE',true),off=model('ANCHOR_BLOCKS_GRADE',false);
  const a=now.assess(six(50),true,true),b=off.assess(six(50),true,true);
  assert.deepEqual([a.strictGrade,b.strictGrade],['Mixed','Well supported']);assert.deepEqual([a.net,a.coverage],[b.net,b.coverage]);
  assert.deepEqual([a.grade,b.grade],['Well supported','Well supported']);assert.equal(a.pending,true);
  assert.equal(off.assess(six(-50),true,true).grade,'Poorly supported');assert.equal(now.assess(six(50),true,false).grade,'Well supported');
  assert.equal(model().SWITCH.ANCHOR_BLOCKS_GRADE,true);          // as it stands until the owner says otherwise
});
test('21 original view: the total follows the position, the next purchase and the sale; the old option stands nowhere',()=>{
  const store=memory();store.setItem('apex.marketEvidence.hidden','1');
  const q=page(store,false);let total=30;
  q.w.ApexEvidence.callTotal=s=>({total,n:5,of:9,holding:!!s.pos,rows:['evidence','forecast','conditions','sidenow','books'].map(id=>({id,label:id,weight:1,x:total/100})),...E.callState(total,5,!!s.pos)});
  const see=s=>{q.w.ApexInsights.update(s);return q.view();};
  let v=see(heldOf(102));assert.equal(q.get('liveEvidence').hidden,true);assert.deepEqual([v.held,v.shown,v.strike,v.side],[true,'+30',25000,'CE']);
  total=22;assert.equal(see(heldOf(103)).shown,'+22');
  v=see({...heldOf(104),pos:{...pos,key:pos.key.replace('|CE','|PE'),rr:'PE',t_in:103.6,trigger_t:103.5}});assert.deepEqual([v.held,v.side],[true,'PE']);
  v=see(data(105));assert.deepEqual([v.held,v.fill],[false,null]);
});
test('25 26 35 the comparison books of the same trade stay through a pause, dated; a sale takes them away',()=>{
  const q=page(memory(),false),box=q.get('peerBooks');
  q.w.ApexInsights.update(heldOf(102));assert.equal(box.hidden,false,'not drawn while live');
  q.w.ApexInsights.update({...heldOf(103),feed:'DOWN'});assert.equal(box.hidden,false,'hidden by the pause');assert.equal(box.dataset.state,'paused');
  q.w.ApexInsights.update({...heldOf(104)});q.w.ApexInsights.update(data(105));assert.equal(box.dataset.state,'inactive');assert.match(box.innerHTML,/^<span>Live books · (no trade on|waiting for data)<\/span>$/);      // rows 35, 105, 177 (mended 25 Dec): one line in the strip's place, nothing of the sold trade
});
test('25 26 35 no style rule hides a panel because the data is old',()=>{
  for(const f of ['insights.css','style.css','twins.css','live-card.css','session-panel.css','panel-state.css','score-trail.css'])
    for(const rule of read(f).split('}')) if(/body\.stale/.test(rule))assert.doesNotMatch(rule,/display\s*:\s*none|visibility\s*:\s*hidden/,f+': '+rule.trim().slice(0,60));
});
test('32 an observer snapshot 4.4 s old still gives the tables behind the total, 4.6 s old gives nothing; neither gives a score',()=>{
  const d=part('dashboard_169',"test('AVWAP timing",'model,fakeDOM,data,pos,panel,packet');
  const w=d.model(true),m=w.ApexEvidence.create(),ui=d.panel(w,d.fakeDOM().document),s=d.data(102,d.pos);
  const p=d.packet(w,m,s,m.next(s,'CE',null));w.inject(p);
  for(const [t,used] of [[106.4,true],[106.7,false]]){
    const now=d.data(t,d.pos),own=m.next(now,'CE'),v=ui.choose(now,own,m);
    assert.equal(v.pack===p,used,t-102+' s');assert.equal(v.current,own.current);assert.equal(v.sessionStamp,undefined);
  }
});
test('33 the eight premiums stay after a purchase, as they stood before it, and can no longer be chosen',()=>{
  const q=page(memory(),true),box=q.get('insBasket'),rows=q.get('insBasketRows'),button={disabled:false,dataset:{}};
  box.open=true;rows.contains=()=>false;rows.querySelectorAll=()=>[button];
  q.w.ApexInsights.update(data(101));const before=rows.innerHTML;
  assert.equal((before.match(/<th scope="row">/g)||[]).length,8);assert.equal(button.disabled,false);
  q.w.ApexInsights.update(heldOf(102));
  assert.equal(rows.innerHTML,before);assert.equal(box.hidden,false);assert.equal(button.disabled,true);
  q.w.ApexInsights.update(data(103));assert.equal(button.disabled,false);
});
test('77 78 a call first read late, and a trade without a call, are counted apart from the calls at the purchase',()=>{
  const row=(i,stages)=>({held:false,trade:{key:'K'+i,t_in:i,pnl_rs:5},stages}),call={v:E.CALL.version,b:'take',total:30,n:5,of:9};
  const r=E.callRecord([row(1,{fill:{call}}),row(2,{first:{call,lag:9}}),row(3,{})]);
  assert.deepEqual([r.rows.length,r.late.length,r.missing.length],[1,1,1]);assert.equal([].concat(...Object.values(r.counts)).filter((x,i)=>i%2).reduce((a,b)=>a+b,0),1);
  assert.equal(r.late[0].lag,9);assert.equal(r.late[0].money,5);
});
test('81 a total that has not reached a line never prints the line',()=>{
  const show=t=>E.callShares({rows:[1,2,3].map(id=>({id,weight:1,x:t/100})),total:t,n:3,of:9}).total;
  assert.deepEqual([19.4,19.6,19.99,20,-19.6,-20].map(show),[19,19,19,20,-19,-20]);
});
test('102 seller pressure: a rise at every strike says nothing, a lean does, old option figures give no reading, one missing wing halves it',()=>{
  const {make,run,read:flow,K}=part('ideas182_writers','\nconst expected=','make,run,read,K');
  const at=(px,edit=x=>x)=>{const cfg={polls:[-70,30],px};run(cfg,-70,60);return flow(edit(make(60,cfg)),'CE').sellers;};
  const all=(k,i)=>i>=30?{iv:17,bid:104}:null,upper=(k,i)=>i>=30&&+k.slice(0,-2)>K?{iv:17}:null;
  let r=at(all);assert.deepEqual([r.value,r.quality],[0,1]);
  r=at(upper);assert.ok(r.value>0);assert.equal(r.quality,1);
  r=at(upper,s=>({...s,greek_age_s:12}));assert.equal(r.value,null);
  r=at(upper,s=>({...s,heroes:s.heroes.filter(h=>h.strike!==K+100)}));assert.equal(r.quality,.5);
});
test('104 the entry review judges the reading at the purchase, never the result',()=>{
  const src=read('insights.js'),i=src.indexOf('  function entryVerdict(e){');assert.ok(i>0);
  const say=new Function(src.slice(i,src.indexOf('\n  }',i)+4)+'\nreturn entryVerdict;')();
  const G=[['Well supported',/^Supported at entry\..*loss does not change/],['Poorly supported',/^Opposed at entry\..*win does not/],['Mixed',/^No clear side/]];
  for(const [grade,want] of G)for(const pnl_rs of [900,-900]){
    const text=say({score:1,grade,trade:{pnl_rs}});assert.match(text,want);assert.equal(text,say({score:1,grade}));
  }
  assert.match(say({score:null,grade:'Well supported'}),/^Insufficient evidence/);
});
console.log(n-bad+' of '+n+' pass');process.exitCode=bad?1:0;
