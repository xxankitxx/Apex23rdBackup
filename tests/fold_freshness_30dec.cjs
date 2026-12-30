'use strict';
// Offline DOM fixtures. No file polling, market input, timers or browser process.
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const read=f=>fs.readFileSync(path.join(__dirname,'../apex/static',f),'utf8');
const day='2026-12-30', expiry='2027-01-05', start=Date.parse(day+'T09:16:01+05:30')/1000;
let now=start;
const local=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
const ids={},all=[],handlers={};
function createElement(tag){
  const el={tag,dataset:{},kids:[],attrs:{},className:'',classList:{remove(){}},textContent:'',innerHTML:'',hidden:false,
    querySelector:()=>null,appendChild(q){this.kids.push(q);},prepend(q){this.kids.unshift(q);},
    setAttribute(k,v){this.attrs[k]=v;},getAttribute(k){return this.attrs[k];},
    addEventListener(k,fn){this['on'+k]=fn;}};
  all.push(el);return el;
}
const get=k=>ids[k]??=createElement(k);
const document={readyState:'loading',getElementById:get,createElement,querySelector:()=>null,
  querySelectorAll:s=>[get(s)],addEventListener(k,f){handlers[k]=f;}};
const w={document},Date1=class extends Date{static now(){return now*1000;}};
new Function('window','document','performance',read('panel-state.js'))(w,document,{now:()=>now*1000});
const panels=read('panels.js').replace('function start() {','window.run={renderInd,renderMoney,renderShadow}; function start() {');
new Function('window','document','location','Date',panels)(w,document,{port:'8780'},Date1);
const {renderInd,renderMoney,renderShadow}=w.run;
const sync=(w0=expiry,t=now)=>w.syncTradePanels({mode:'live',feed:'LIVE',now:local(t),published_s:t,w0},false);
const label=k=>get('[data-glance="'+k+'"]').textContent;
const state=(id,x)=>A.equal(get(id).dataset.pstate,x,id);
const common={ok:true,day,t:'09:16',made:start};
const ind={...common,nb:1,hist:{bull:[72],side:[24],bear:[5]},count:{bull:72,side:24,bear:5,n:101,off:0}};
const sh={...common,total:{up:76,down:60},rows:[]};
const mm={ok:true,day,t:'09:16',expiry,F:25400,call:{},put:{},chain_age:7,rows:[],
  cwall:{k:26000},pwall:{k:24000}};
const checks=[['ind',renderInd,ind,'indc','indcbody',/72 up/],
  ['shadow',renderShadow,sh,'shadow','shbody',/76 up/],
  ['money',renderMoney,mm,'mmap','mmapbody',/calls 26,000.*puts 24,000/]];
sync();
for(const [fold,show,v,id,body,ok] of checks){
  show({...v,day:'2026-12-29',made:start-86400,expiry:'2026-12-29'});
  state(id,'waiting');A.match(label(fold),/Waiting/);A.doesNotMatch(get(body).innerHTML,/26000|76 books|72 up/);
  show(v);state(id,'live');A.match(label(fold),ok);
  const initial=get(body).innerHTML;
  show(null);state(id,'old');A.match(label(fold),/^Old · 09:16:0[01] IST$/);
  A.equal(get(body).innerHTML,initial);
  if(fold==='shadow'){
    handlers.click({target:{closest:()=>({dataset:{f:'all'}})}});
    state(id,'old');A.match(label(fold),/^Old/);
  }
  show(v);state(id,'live');A.match(label(fold),ok);
}
state('indb','live');
renderInd({...ind,nb:3});state('indb','old');state('indc','old');A.match(label('ind'),/^Old/);
renderInd({...ind,count:{side:74}});state('indc','old');
renderInd(ind);
renderShadow({...sh,total:{}});state('shadow','old');A.doesNotMatch(label('shadow'),/0 up/);
renderShadow({...sh,total:{up:0,down:0}});state('shadow','live');A.equal(label('shadow'),'0 up · 0 down');
renderShadow(sh);
renderMoney({...mm,expiry:'2027-01-12'});state('mmap','waiting');A.doesNotMatch(get('mmapbody').innerHTML,/26,?000/);
renderMoney({...mm,expiry:'2026-12-29'});state('mmap','waiting');
renderMoney(mm);sync('2027-01-12');state('mmap','waiting');A.equal(get('mmaphint').textContent,'');
sync();renderMoney(mm);state('mmap','live');
renderMoney({...mm,put:null});state('mmap','old');A.match(label('money'),/^Old/);
renderMoney({...mm,chain_age:null});state('mmap','old');
renderMoney({...mm,cwall:{k:-1}});state('mmap','old');
renderMoney({...mm,chain_age:305});state('mmap','old');A.match(label('money'),/^Old/);
renderMoney(mm);state('mmap','live');
now=start+61;sync();state('shadow','old');A.match(label('shadow'),/^Old/);state('indc','live');
now=start+201;sync();state('indc','old');state('indb','old');state('mmap','live');
renderInd({...ind,made:now});state('indc','old');state('indb','old');
renderShadow({...sh,t:'09:19:21',made:now});state('shadow','live');
renderShadow(sh);state('shadow','old');A.match(label('shadow'),/09:19:21/);
now=start+295;sync();state('mmap','old');A.match(label('money'),/^Old/);
now=start+86400;sync();
for(const [fold,show,v,id,body] of checks){
  state(id,'waiting');A.match(label(fold),/Waiting/);
  show(null);state(id,'waiting');A.doesNotMatch(get(body).innerHTML,/26,?000|76 books|72 up/);
  show(v);state(id,'waiting');
  show({...v,day:'2026-12-31',made:now});state(id,'live');
}
console.log('PASS prior-day rejection, expiry changes, same-day retention, failed refresh, shadow clicks, recovery and aging all three folds');

for(const id of ['srSupports','srResistances'])get(id).tBodies=[createElement('tbody')];
for(const file of ['sr-view.js','sr-paper-view.js'])new Function('window',read(file))(w);
const high={at:start,spot:null,fut:25527.7,value:31.28,quality:.2,points:.9384};
const data={rows:[high],support:[high],resistance:[],quality:.2,now:start,last:start,state:'live',
  supportPoints:[high],resistancePoints:[]};
w.ApexSRView.render(data);
A.match(get('srRankClock').textContent,/≥20% coverage.*no verified spot at capture/);
A.match(get('srResistancesWait').textContent,/negative score.*20% coverage/);
const find=(root,cls)=>root.kids.find(q=>q.className===cls);
const slot=get('srSupports').tBodies[0].kids[0];
A.equal(find(slot.kids[2],'sr-val').textContent,'—');
A.match(find(slot.kids[2],'sr-val').title,/no verified/i);
A.equal(find(slot.kids[3],'sr-val').textContent,'25,527.70');
get('srRankMode').onclick();A.equal(find(slot.kids[0],'sr-val').textContent,'+0.94');
w.ApexSRView.render({...data,now:start+6});A.match(get('srCoverage').textContent,/Last/);
const src=read('insights.js'), levels=src.slice(src.indexOf('let srLocal='),src.indexOf('function signalSummary('));
const localPair={first:start,last:start,high,low:{...high,value:-8,quality:.04}};
const side={ApexExtremes:{create:()=>({reset(){},snapshot:()=>localPair})}};
const daily=new Function('window','el','set','tag','esc','let paused=false;'+levels+';return dayLevels;')(
  side,get,(e,h)=>e.innerHTML=h,(_,s)=>s,String);
daily({mode:'live',now:local(start),w0:expiry,published_s:start,spot:25301});
A.match(get('srDay').innerHTML,/below 20% coverage.*no verified spot at capture/);
A.doesNotMatch(get('srDay').innerHTML,/25,?301/);
console.log('PASS ranking cutoff visible in both modes, daily extremes separated, missing historical spot explained without backfill');

const showLab=(time,lab=null,done=false)=>w.ApexSRPaperView.render(null,time,done,null,false,null,null,lab);
showLab(start-360);
const labs=()=>all.filter(n=>n.className==='lb-line'&&n.tag==='div').slice(-3).map(n=>n.textContent);
const status=()=>all.filter(n=>n.className==='pl-market').at(-1).textContent;
A.match(status(),/Before market open/);A.deepEqual(labs(),['','','']);
showLab(start);A.match(status(),/Waiting for this session/);A.equal(labs()[0],'Waiting for observer');
const lab={at:start,day,ready:true,breaks:0};
showLab(start,lab);A.equal(labs()[0],'Account missing from this update');
showLab(start+10,lab);A.equal(labs()[0],'Last snapshot is stale');
showLab(start,{...lab,disabled:true});A.equal(labs()[0],'Account stopped');
showLab(start,{...lab,expansion:{disabled:true,warning:'Accounting mismatch'}});A.equal(labs()[0],'Accounting mismatch');
showLab(start,null,true);A.equal(labs()[0],'No verified close');
console.log('PASS pre-open, missing publisher, incomplete update, stale, disabled, warning and close states');
