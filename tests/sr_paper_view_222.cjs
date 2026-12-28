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
const s={v:1,day:'2026-12-28',at,start:100000,cash:100300.45,fees:99.55,
  closed:1,wins:1,losses:0,signals:2,skipped:0,why:'Confirm separately',warning:'',
  trades:[{t_in:at-80,t_out:at-30,qty:650,rr:'CE',strike:25000,expiry:'2026-12-29',
    net:300.45,fees:99.55,entry:130,exit:131,score:62.34,peak:405,reason:'<stop>'}]};
const p={strike:25100,rr:'PE',expiry:'2026-12-29',score:-66.55,t_in:at-10,
  entry:103.2,qty:910,markAt:at-1,net:-302.2,peak:600,peakAt:at-9,
  quality:.045,trigger:at-15,confirmation:at-11};
render(null,at);
assert.match(field('state').textContent,/Awaiting/);
host.kids[0].open=true;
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
assert.equal(host.kids.length,1);
assert.equal(host.kids[0].open,true);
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
console.log('PASS shadow paper display, accounting labels, disclosure stability, freshness, rollover and safe text');
