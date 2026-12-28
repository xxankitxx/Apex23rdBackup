'use strict';
// docs/195 step 3: the held option and the other side of its strike on the live card. The page hands the pair over, the card prints it.
//   node tests/held_card_195.cjs     (in the project's tests folder: it uses the rigs of live187_panel.cjs and live_card_25dec_states.js)
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),S=path.join(__dirname,'..','apex','static');
let bad=0,n=0;const test=(s,f)=>{n++;try{f();console.log('ok  ',s);}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,6).join(' | '));}};
const w={performance:{now:()=>0}},g={};for(const f of ['score-trail.js','live-card.js'])new Function('window',fs.readFileSync(path.join(S,f),'utf8'))(w);
new Function('window',fs.readFileSync(path.join(__dirname,'live_card_25dec_states.js'),'utf8'))(g);const {STATES,RIG}=g;
w.ApexBooks={name:c=>c,short:c=>c};const card=(levels,q='for')=>w.ApexLiveCard.control({store:{getItem:()=>null,setItem(){}},clock:()=>0,wall:()=>1766554614}).step({...STATES[q][0],levels},STATES[q][1]).m.small[1];
const lv=STATES.for[0].levels,z=(at,held,here=false)=>({at,here,tested:held>0,held,failed:0}),pair={own:{strike:25500,side:'PE',price:104.3,age:0,above:z(110,0),below:z(100,2)},other:{strike:25500,side:'CE',price:96.2,age:0,above:z(100,1),below:z(90,0)}};
test('held: one line under the futures levels, own option first; solid = has held before, hollow = has not',()=>{
  const q=card({...lv,pair});A.equal(q.more,'PUT 104 ▲110○ ▼100● · CALL 96 ▲100● ▼90○');A.equal(q.long,true);A.ok(q.more.length<=48);A.equal(q.text,card(lv).text);A.match(q.tip,/● has held before, ○ has not/);
});
test('an old price says its age, a missing one says why, and the line never goes away',()=>{
  const why={strike:25500,side:'CE',price:null,age:null,above:null,below:null,why:'waiting for a price'};
  A.equal(card({...lv,pair:{own:{...pair.own,age:12},other:why}}).more,'PUT 104 ▲110○ ▼100● (12 s) · CALL waiting for a price');
  const q=card({price:null,above:null,below:null,line:'',ageMs:null,pair});A.deepEqual([q.label,q.text,q.more.slice(0,7)],['FUTURES LEVELS','Waiting for the levels','PUT 104']);
});
test('the price stands at a level: "at" instead of the arrow, and paise for both within a rupee',()=>{
  const line=own=>card({...lv,pair:{...pair,own:{...pair.own,...own}}}).more.split(' · ')[0];
  A.equal(line({price:100.3,above:z(110,0),below:z(100,2,true)}),'PUT 100.3 ▲110○ at 100●');
  A.equal(line({price:150.6,above:z(150,1,true),below:z(140,0)}),'PUT 150.6 at 150● ▼140○');
  A.equal(line({price:12.4,above:z(15,0),below:null}),'PUT 12.4 ▲15○');
});
test('without the pair, without a trade and after the close the card is the one of before',()=>{
  const q=card(lv);A.deepEqual([q.more,q.long],['',false]);for(const s of ['flat','closed']){const x=card({...(STATES[s][0]?.levels||lv),pair},s);A.ok(!/▲110/.test(x.more),s);}
});
test('the page: while a trade is held its pair is in `levels`, own side first; flat there is none; the shape of the view is unchanged',()=>{
  const js=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8'),stop="test('fold closed: word",log=console.log;console.log=()=>{};let r;
  try{r=new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {page,memory,data,pos,heldState,sideFiles}')(require,__dirname);}finally{console.log=log;}
  const real=q=>{new Function('window',fs.readFileSync(path.join(S,'insight-levels.js'),'utf8'))(q.w);q.w.apexPanelData=r.sideFiles();return q;};      // the rig has a stand-in for the level file
  const q=real(r.page(r.memory(),false)),s=r.heldState();q.w.ApexInsights.update(s);const v=q.view();
  A.ok(v.held);A.deepEqual([v.levels?.pair?.own?.strike,v.levels?.pair?.own?.side,v.levels?.pair?.other?.side],[s.pos.strike,s.pos.rr,s.pos.rr==='CE'?'PE':'CE']);A.equal('pair' in v,false);
  const f=real(r.page(r.memory(),false));f.w.ApexInsights.update(r.data(102));A.equal(f.view().levels?.pair,undefined);
});
console.log(n-bad+' of '+n+' passed');process.exit(bad?1:0);
