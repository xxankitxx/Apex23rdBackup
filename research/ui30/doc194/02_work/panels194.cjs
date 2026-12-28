'use strict';
// docs/194 section 2: panels keep their places, one state list, and the health check verifies the call it reports.
// Constructed publications only.   node tests/panels194.cjs        (APEX_STATIC=<folder> tests a copy)
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const TESTS=fs.existsSync(path.join(__dirname,'dashboard_169.cjs'))?__dirname:path.join(__dirname,'../../../../tests');
const ST=process.env.APEX_STATIC||path.join(TESTS,'../apex/static');
function helpers(file,stop,names){
  const js=fs.readFileSync(path.join(TESTS,file+'.cjs'),'utf8')
    .replace(/const source=n=>[^\n]+/,"const source=n=>fs.readFileSync(path.join("+JSON.stringify(ST)+",n),'utf8').replace(/\\r\\n/g,'\\n');");
  assert.ok(js.indexOf(stop)>0);
  return new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {'+names+'}')(require,TESTS);
}
const {model,fakeDOM,data,pos,panel,source}=helpers('dashboard_169',"test('AVWAP timing",'model,fakeDOM,data,pos,panel,source');
let ok=0,bad=0;
const test=(name,fn)=>{try{fn();ok++;console.log('ok  ',name);}catch(e){bad++;console.log('FAIL',name,'·',String(e.message).split('\n')[0]);}};

// ---- the health check, six rows folded away (the page as it opens)
function health(sellers){
  const dom=fakeDOM(),w=model(),T=data(102,pos);
  if(sellers){const f=w.ApexFlows;w.ApexFlows=(...a)=>({...f(...a),sellers});}
  Object.assign(w,{addEventListener(){},ApexPeers:{matches:()=>true},ApexInsights:{show(){}},syncTradePanels(){},SessionPanel:{},showHeldEvidence(){},innerWidth:1000,innerHeight:800});
  class Clock extends Date{static now(){return Date.parse('2026-12-23T10:03:22+05:30');}}
  new Function('window','document','requestAnimationFrame','sessionStorage','Date',source('dashboard-health.js'))(w,dom.document,f=>f(),{getItem:()=>null,setItem(){}},Clock);
  const {get}=dom,node=t=>({textContent:t,hidden:false,closest:()=>null,checkVisibility(){return !this.hidden;},getBoundingClientRect:()=>({width:90,height:20,top:100,bottom:120,left:10,right:100})});
  for(const id of ['insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers'])get(id).querySelector=()=>node('');
  get('insReadout').querySelector=()=>null;get('insDetails').open=false;get('peerBooks').dataset.state='partial';get('peerBooks').querySelectorAll=()=>[];
  const frame=w.ApexEvidence.create().next(T,'CE');
  get('heldcard').querySelectorAll=()=>frame.current.rows.map(r=>{const n=node(r.id!=='sellers'?w.ApexEvidence.sig(r.points):!r.quality?'no data':Math.abs(r.value)<.005?'quiet':w.ApexEvidence.sig(r.points));n.parentElement={querySelector:q=>node(q==='small'?r.label:'—')};return n;});
  const box=get('insCall'),parts={};
  box.querySelector=q=>parts[q];box.getBoundingClientRect=node('').getBoundingClientRect;
  const draw=(badge,total,count,leg)=>Object.assign(parts,{'.ins-call-badge':node(badge),'.ins-call-total b':node(total),'.ins-call-count b':node(count),'.ins-call-count small':node(leg)});
  const report=c=>{w.DashboardHealth.report(T,frame,'',false,{value:c});return get('proofStatus').textContent+'\n'+get('proofBody').textContent;};
  return {draw,report,parts};
}
const call={bucket:'take',badge:'HOLD',total:31.4,n:7,of:9,holding:true};
const good=['HOLD','+31','7 of 9','25000 Call · held'];
test('the right call, fully drawn, is confirmed',()=>{const h=health();h.draw(...good);assert.match(h.report(call),/total and call shown/);});
for(const [what,args] of [['another badge',['STAY AWAY · exit rules decide','+31','7 of 9','25000 Call · held']],['an old total',['HOLD','−24','7 of 9','25000 Call · held']],
  ['another strike',['HOLD','+31','7 of 9','25100 Put · held']],['a flat candidate while holding',['HOLD','+31','7 of 9','25000 Call · candidate · not bought']],['an empty badge',['','','','']]])
  test('a folded panel showing '+what+' is not counted as painted',()=>{const h=health();h.draw(...args);assert.doesNotMatch(h.report(call),/total and call shown/);});
test('"not enough readings" is reported as no call, not as a call',()=>{
  const h=health();h.draw('NOT ENOUGH READINGS','—','2 of 9','25000 Call · held');
  assert.doesNotMatch(h.report({bucket:'none',badge:'NOT ENOUGH READINGS',total:12,n:2,of:9,holding:true}),/total and call shown/);
});
test('six rows behind the closed fold never count as six numbers on screen',()=>{const h=health();h.draw(...good);assert.match(h.report(call),/six numeric 0\/1/);});

for(const [word,row] of [['quiet',{quality:1,value:0,detail:'known input',pending:false}],['no data',{quality:0,value:null,detail:'',pending:true}]])
  test('a held strip that says "'+word+'" for seller pressure is a good strip, not a missing one',()=>{const h=health(row);h.draw(...good);assert.doesNotMatch(h.report(call),/held changes unavailable/);});

// ---- five research panels
const FIVE=['sessionRoom','sessionZones','sessionBreadth','sessionQueue','sessionRisk'];
function session(){
  const dom=fakeDOM(),w=model(),get=dom.get;
  for(const id of [...FIVE,'sessionHealth','sessionEvidence']){get(id).open=false;get(id).lastElementChild={innerHTML:''};get(id).prepend=()=>{};get(id).querySelector=()=>null;}
  dom.document.createElement=()=>({textContent:'',title:'',isConnected:true});
  if(fs.existsSync(path.join(ST,'panel-state.js')))new Function('window','document','performance',source('panel-state.js'))(w,dom.document,{now:()=>0});
  return {w,get,ui:panel(w,dom.document)};
}
test('five research panels keep their places on a pause, on a missing snapshot and at a fill',()=>{
  const {w,get,ui}=session();
  ui.clear();assert.deepEqual(FIVE.filter(i=>get(i).hidden),[]);
  const s=data(102);ui.paint(s,w.ApexEvidence.create().next(s,'CE',null));
  assert.deepEqual(FIVE.filter(i=>get(i).hidden),[]);
  for(const i of FIVE)assert.ok(String(get(i).lastElementChild.innerHTML).length>10,i+' says why it is empty');
});

// ---- one list, one helper
test('six states, three words at most, and a picture never crosses a fill or outlives its limit',()=>{
  const w={};let now=0;
  new Function('window','document','performance',source('panel-state.js'))(w,{createElement:()=>({textContent:'',title:'',isConnected:true})},{now:()=>now});
  const p={dataset:{},hidden:true,prepend(s){this.s=s;},querySelector:()=>null},P=w.PanelState;
  assert.deepEqual([...P.list],['live','waiting','old','paused','none','failed']);
  for(const st of P.list)for(const o of [{},{at:1782187507,left:40,word:'cash market closed early today',id:'a'}]){P.set(p,st,o);assert.ok(p.s.textContent.split(' ').length<=3,p.s.textContent);assert.equal(p.hidden,false);}
  assert.equal(P.set(p,'live',{id:'fill A',at:1782187507}),true);
  assert.equal(P.set(p,'paused',{id:'fill A'}),true);assert.match(p.s.textContent,/^PAUSED \d\d:\d\d:\d\d$/);
  now=59000;assert.equal(P.set(p,'old',{id:'fill A',max:60}),true);
  now=61000;assert.equal(P.set(p,'old',{id:'fill A',max:60}),false);assert.equal(p.s.textContent,'WAITING');
  P.set(p,'live',{id:'fill A'});assert.equal(P.set(p,'paused',{id:'fill B'}),false);assert.equal(p.s.textContent,'PAUSED');
  assert.equal(P.set(p,'paused',{id:'fill A'}),false,'once wiped, an old fill never returns');
  P.set(p,'nonsense');assert.equal(p.s.textContent,'FAILED');
});
test('a pause and a purchase hide neither the scores nor the eight premiums, and no menu link is dead',()=>{
  const js=source('insights.js');
  assert.doesNotMatch(js,/el\('insBasket'\)\.hidden=(!!state\.pos|true)/);
  assert.doesNotMatch(js,/el\('insContent'\)\.hidden=!local/);
  assert.doesNotMatch(js,/o\.disabled=!target \|\|/);
  assert.doesNotMatch(source('insights.css'),/body\.stale[^{]*#insContent[^{]*\{ display:none/);
});
console.log(ok+' passed, '+bad+' failed');process.exitCode=bad?1:0;
