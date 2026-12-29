'use strict';
// UI contract snapshots only. No application, broker, replay, browser or disk state.
const assert=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path');
let writes=0;
const nodes=[];
function createElement(tag){
  let label='';
  const el={tag,hidden:false,dataset:{},kids:[],appendChild(n){this.kids.push(n);},
    set textContent(v){writes++;label=v;},get textContent(){return label;},
    set innerHTML(v){throw Error('Unsafe insertion '+v);}};
  nodes.push(el);return el;
}
const host=createElement('section'),scope={document:{createElement,getElementById:id=>id==='srPaper'?host:null}};
new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/sr-paper-view.js'),'utf8'))(scope);
const {render}=scope.ApexSRPaperView;
const field=name=>nodes.find(n=>n.className==='sp-'+name);
const at=Date.parse('2026-12-28T12:00:00+05:30')/1000;
const s={v:1,day:'2026-12-28',at,stream:'0/0',start:100000,cash:100300.45,fees:99.55,
  closed:1,wins:1,losses:0,signals:2,skipped:0,why:'Confirm separately',warning:'',
  trades:[{t_in:at-80,t_out:at-30,qty:650,rr:'CE',strike:25000,expiry:'2026-12-29',
    net:300.45,fees:99.55,entry:130,exit:131,score:62.34,peak:405,reason:'<stop>'}]};
const p={strike:25100,rr:'PE',expiry:'2026-12-29',score:-66.55,t_in:at-10,
  entry:103.2,qty:910,markAt:at-1,net:-302.2,peak:600,peakAt:at-9,
  quality:.045,trigger:at-15,confirmation:at-11};
render(null,at);
assert.match(field('state').textContent,/Awaiting/);
const folds=nodes.filter(n=>n.tag==='details');
assert.equal(folds.length,2);
folds[0].open=true;
render({...s,arm:{...p,at,fut:25064}},at);
assert.match(field('state').textContent,/Watching · 25100 PUT · S\/R −66.55/);
render({...s,pending:{...p,at,action:'buy'}},at);
assert.match(field('state').textContent,/Buy pending/);
const snap={...s,pos:p,warning:'<em>gap</em>'};
render(snap,at);
assert.equal(field('booked').textContent,'Booked +₹300.45');
assert.equal(field('open').textContent,'Open est. −₹302.20');
assert.match(field('current').textContent,/Signal 11:59:45 · 4.5% covered · Confirmed 11:59:49/);
assert.match(field('current').textContent,/Best open estimate \+₹600.00 at 11:59:51/);
assert.equal(field('asof').textContent,'12:00:00 IST');
assert.equal(field('warning').textContent,'<em>gap</em>');
assert.equal(field('list').kids.filter(n=>!n.hidden).length,1);
const before=writes;
render(snap,at+1);
render(JSON.parse(JSON.stringify(snap)),at+1);
assert.equal(writes,before);
assert.equal(nodes.filter(n=>n.tag==='details').length,2);
assert.equal(folds[0].open,true);
assert.equal(folds[1].open,undefined);
render({...snap,disabled:true},at);
assert.match(field('state').textContent,/Stopped · unresolved/);
assert.equal(field('booked').textContent,'Booked unavailable');
assert.equal(field('open').textContent,'Open estimate unavailable');
render(snap,at+2.1);
assert.equal(field('open').textContent,'Open estimate unavailable');
render({...snap,pending:{...p,at,action:'sell'}},at);
assert.match(field('state').textContent,/Exit pending/);
render(snap,at+7);
assert.match(field('state').textContent,/Stale/);
render(snap,at+10,true);
assert.match(field('state').textContent,/unresolved/);
render(s,at,true);
assert.equal(field('state').textContent,'Session ended');
assert.equal(field('open').textContent,'1 closed');
for(const now of [at-1,at+86400,NaN]){
  render(s,now);
  assert.match(field('state').textContent,/Awaiting/);
  assert.equal(field('booked').textContent,'');
  assert(field('list').kids.every(n=>n.hidden&&n.kids.every(el=>el.textContent==='')));
}
const right=name=>nodes.filter(n=>n.className==='sp-'+name)[1];
const delta=()=>field('compare').textContent;
const rules=[100000,10,20,1800,'09:25','14:45','15:00','15:40'];
const raw={...s,ranking:'raw',policy:JSON.stringify(rules)};
const weighted={...s,cash:99900.12,wins:0,losses:1,ranking:'weighted',policy:JSON.stringify([...rules,'weighted']),
  trades:[{...s.trades[0],score:73.8,points:8.85,net:-99.88}]};
render(raw,at,false,weighted);
assert.match(delta(),/weighted minus raw −₹400.33/);
assert.equal(right('booked').textContent,'Booked −₹99.88');
assert.match(right('list').kids[0].kids[2].textContent,/Weighted \+8.85 pts · Raw \+73.80/);
folds[1].open=true;
const prev=writes;
render(structuredClone(raw),at,false,structuredClone(weighted));
assert.equal(writes,prev);
render(raw,at,false,{...weighted,pos:{...p,points:-7.5}});
assert.match(right('state').textContent,/Weighted −7.50 pts/);
assert.match(delta(),/both books are flat/);
assert.equal(right('open').textContent,'Open est. −₹302.20');
for(const changed of [{warning:'gap'},{stream:'other'},{at:at-1},{ranking:'raw'},{policy:'other'},
                      {pending:{action:'buy'}},{disabled:true},{start:120000},{fees:-1},{wins:4}]){
  render(raw,at,false,{...weighted,...changed});
  assert.doesNotMatch(delta(),/₹/);
}
render(weighted,at,false,raw);
assert.equal(right('booked').textContent,'');
assert.equal(field('booked').textContent,'');
render(raw,at,false,weighted,true,{guardCount:2,gapCount:3,restarts:1});
assert.match(delta(),/Observed only · Booked/);
assert.match(field('coverage').textContent,/2 guard pauses · 3 stream breaks/);
render(raw,at,false,weighted,false,{rankReadings:0});
assert.match(field('label').textContent,/Waiting for eligible S\/R/);
render(raw,at,false,weighted,false,{rankReadings:831,lastRankAt:at,rejected:3});
assert.match(field('label').textContent,/831 eligible readings/);
assert.match(field('coverage').textContent,/3 rejected publications/);
const late=Date.parse(s.day+'T09:18:10+05:30')/1000;
render({...raw,ended:true},at,true,{...weighted,ended:true},false,
  {rankReadings:5,firstAt:late,lastAt:late+5,lastRankAt:late+4,close:'15:45'});
assert.match(field('coverage').textContent,/late start 09:18:10 · early end 09:18:15/);
assert.match(delta(),/Observed only/);
render(raw,at+6,false,weighted);
assert.doesNotMatch(delta(),/₹/);
render({...raw,ended:true},at+6,true,{...weighted,ended:true});
assert.match(delta(),/−₹400.33/);
render(raw,at);
assert(!right('booked').textContent&&folds.every(x=>x.open));
assert(right('list').kids.every(n=>n.hidden&&n.kids.every(el=>el.textContent==='')));
const panelSource=fs.readFileSync(path.join(__dirname,'../apex/static/session-panel.js'),'utf8');
const browser={};
new Function('window','document',panelSource.replace('window.SessionPanel={',
  'window.seed=p=>{saved=p;};window.SessionPanel={'))(browser,
   {getElementById:()=>({addEventListener(){},parentElement:{addEventListener(){}}})});
const state={mode:'live',champion:'conductor',now:s.day+' 12:00:00',published_s:at};
const saved={version:1,day:s.day,at,journal:{scope:'apex.evidence.v5.'+JSON.stringify(['live','conductor',s.day,null,[],false])},
  srPaper:raw,srPaperWeighted:weighted,srObserver:{lastAt:at}};
const {dayPaper,dayPaperWeighted,dayPaperCoverage}=browser.SessionPanel;
browser.seed(saved);
assert.equal(dayPaper(state),raw);
assert.equal(dayPaperWeighted(state),weighted);
assert.equal(dayPaperCoverage(state),saved.srObserver);
for(const fn of [dayPaper,dayPaperWeighted,dayPaperCoverage]){
  assert.equal(fn({...state,published_s:at-1}),null);
  assert.equal(fn({...state,champion:'other'}),null);
}
browser.seed({...saved,srPaper:s,srPaperWeighted:s,srObserver:{lastAt:at-1}});
assert.equal(dayPaper(state),s);
assert.equal(dayPaperWeighted(state),null);
assert.equal(dayPaperCoverage(state),null);
browser.seed({...saved,srPaper:weighted,srPaperWeighted:{...weighted,at:at-1}});
assert.equal(dayPaper(state),null);
assert.equal(dayPaperWeighted(state),null);
console.log('PASS raw and weighted shadow paper display, net comparison, guards, disclosure stability, freshness, rollover and safe text');
