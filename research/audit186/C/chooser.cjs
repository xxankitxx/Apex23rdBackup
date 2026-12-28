'use strict';
const {read,ROOT,SCR}=require('./lib.cjs');
function fakeDOM(){
  const map=new Map(),events={};
  const get=id=>{
    if(!map.has(id))map.set(id,{hidden:false,open:true,parentElement:{open:true,addEventListener(){}},
      innerHTML:'',textContent:'',dataset:{},classList:{remove(){}},lastElementChild:{},
      addEventListener(k,fn){events[id+k]=fn;},querySelector(){return get(id+' mark');},
      closest(){return this.hidden?this:null;},checkVisibility(){return !this.hidden;}});
    return map.get(id);
  };
  return {get,events,document:{hidden:false,getElementById:get,addEventListener(k,fn){events[k]=fn;},querySelector(){return {sheet:{}};}}};
}
const assert=require('node:assert/strict');
const W0='2026-12-24';
const data=(time,held=null,size=1000)=>({now:'2026-12-23 10:03:22',mode:'live',champion:'conductor',
  published_s:time,w0:W0,pos:held,atm:25000,health:{lag_s:.2},feed:'LIVE',blackout:{on:false,gaps_today:0},reconnects:0,
  conductor:{policy:'summit',features:['entry','plan','pressure']},trades:[],book:{capital:100000},
  lot_size:65,heroes:['CE','PE'].flatMap(rr=>[24900,24950,25000,25050,25100].map(strike=>({rr,strike,ask:100,depth:size})))});
function model(isObserver,over={}){
  const w={evidenceObserver:isObserver},factor={quality:1,value:85,detail:'known input',pending:false};
  const facts={badges:[{text:'detail',tone:'plus'}],tables:[],record:{n:1}};
  const F=(id)=>({...factor,facts,...(over[id]||{})});
  w.ApexStocks=()=>F('stocks');
  w.ApexLevels=(_s,rr)=>({structure:F('structure'),anchor:{...F('anchor'),forStrike:(k,display)=>({...F('anchor'),matrix:display?{selected:k+' '+rr,rows:[],swings:{}}:undefined})}});
  w.ApexFlows=(s,rr,{strike,qty})=>({position:F('position'),sellers:F('sellers'),
    flow:{...F('flow'),ready:true,bidQty:s.heroes[0].depth,essential:s.heroes[0].depth>=qty,strike}});
  new Function('window',read(ROOT+'insight-model.js'))(w);return w;
}
function panel(w,file){
  const js=read(file).replace('window.SessionPanel={','window.inject=p=>{saved=p;};window.tx=identity;window.SessionPanel={');
  new Function('window','document',js)(w,fakeDOM().document);return w.SessionPanel;
}
const packet=(w,m,s,f)=>JSON.parse(JSON.stringify({day:s.now.slice(0,10),version:1,at:s.published_s,tx:w.tx(s),journal:m.journal(),
  analysis:{counts:{}},candidates:f.candidates?[...f.candidates]:[],held:s.pos?f.current:null,build:'171.1'}));
const NEW=ROOT+'session-panel.js', OLD=SCR+'sp_new.js';
function trial(file,tabOver,obsOver,side='CE',k=25050,sTab=data(102),sObs=sTab){
  const tw=model(false,tabOver),ui=panel(tw,file),tab=tw.ApexEvidence.create(),f=tab.next(sTab,side,k);
  const ow=model(true,obsOver),obs=ow.ApexEvidence.create(),g=obs.next(sObs,side,null);
  tw.inject(packet(tw,obs,sObs,g));
  const c=ui.choose(sTab,f,tab);
  return c.current===f.current?(c.pack?'TAB detail kept':'TAB (observer ignored)'):c.current.detailMissing?'OBSERVER compact shown, detail said absent':'OBSERVER shown as full';
}
const b=[15,20,30,12,15,8];
console.log('== E1. doc-185 counterexample: stocks 85->80, queue +3 1/3 (same totals) ==');
const obs185={stocks:{value:80},flow:{value:85+5*b[1]/b[2]}};
console.log('  184 chooser:',trial(OLD,{},obs185),' | 185 chooser:',trial(NEW,{},obs185));
console.log('== E2. every strike of the owner\'s eight (ATM, 2 ITM, 1 OTM per side) and the test\'s eight ==');
for(const side of ['CE','PE'])for(const k of [24900,24950,25000,25050,25100]){
  const owner=side==='CE'?[25000,24950,24900,25050].includes(k):[25000,25050,25100,24950].includes(k);
  const test=k!==25000;
  console.log('  '+side+' '+k+(owner?' [owner 8]':'          ')+(test?' [tested 8]':'           ')+' equal numbers -> '+trial(NEW,{},{},side,k)+' ; offsetting difference -> '+trial(NEW,{},obs185,side,k)+' (184: '+trial(OLD,{},obs185,side,k)+')');
}
console.log('== E3. attacks on the 185 comparison ==');
const A=(name,tabOver,obsOver,exp)=>console.log('  '+name+' -> '+trial(NEW,tabOver,obsOver)+'   [184: '+trial(OLD,tabOver,obsOver)+']'+(exp?'   expected: '+exp:''));
A('identical rows, tab facts differ from what observer would have had',{stocks:{facts:{badges:[{text:'TAB ONLY',tone:'minus'}],tables:[],record:{n:99}}}},{},'tab kept (observer carries no facts to compare)');
A('differ only in reason/detail text',{},{stocks:{detail:'a different story',reason:'other reason'}},'?');
A('differ only in pending flag on AVWAP',{},{anchor:{pending:true}},'observer');
A('value differs by 5e-7',{},{stocks:{value:85+5e-7}},'tab kept (inside tolerance)');
A('value differs by 2e-6',{},{stocks:{value:85+2e-6}},'observer');
A('value differs by 1e-4 (one float-noise-sized step)',{},{stocks:{value:85.0001}},'observer');
A('quality offset: stocks q .9, queue value up to compensate net',{},{stocks:{quality:.9},flow:{value:85+ (85*20*.1)/30}},'observer');
A('overlap differs only (same points)',{},{stocks:{overlap:1}},'observer');
A('opposite offsets on S/R and OI',{},{structure:{value:80},position:{value:85+5*15/12}},'observer');
A('anchor confirmation flips to counter',{},{anchor:{confirmation:-1}},'observer');
console.log('  observer newer than tab (p.at 102.5 vs tab 102) -> '+trial(NEW,{},obs185,'CE',25050,data(102),data(102.5)));
console.log('  observer older than tab (p.at 101.5 vs tab 102) -> '+trial(NEW,{},obs185,'CE',25050,data(102),data(101.5)));
console.log('  observer 3 s older                              -> '+trial(NEW,{},obs185,'CE',25050,data(105),data(102)));
