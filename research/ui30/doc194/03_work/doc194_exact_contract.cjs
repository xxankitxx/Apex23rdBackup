'use strict';
// docs/194 section 3.2 rows 3 and 4. Constructed publications through the page's own exported functions.
// Copy to tests/ as doc194_exact_contract.cjs. Usage: node tests/doc194_exact_contract.cjs [root]
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=process.argv[2]||path.join(__dirname,'..'),w={};
new Function('window',fs.readFileSync(path.join(root,'apex/static/insight-model.js'),'utf8'))(w);
const E=w.ApexEvidence;let bad=0,n=0;
const test=(name,fn)=>{n++;try{fn();console.log('ok  ',name);}catch(e){bad++;console.log('FAIL',name,'·',String(e.message).replace(/\s+/g,' ').slice(0,150));}};
const W0='2026-12-29',t=1798090000;
const flat=(rows,extra={},more={})=>({mode:'live',now:'2026-12-24 10:56:40',published_s:t,w0:W0,pos:null,
  forecast:{expiry:W0,t:t-1,rows,...extra},voice:{now:{side:'PE',score:3}},...more});
const a={side:'PE',strike:25400,coverage:25,net:0},row=(strike,tag='exe',side='PE')=>({side,strike,tag,up:.5,down:.1});
const x=(s,r=a)=>E.callTotal(s,r,{}).rows.find(r=>r.id==='forecast').x;

test('flat: the forecast of 25100 is not used for 25400, and the call has too few readings',()=>{
  assert.equal(x(flat([row(25100)])),null);
  assert.equal(E.callTotal(flat([row(25100)]),a,{}).badge,'NOT ENOUGH READINGS');
});
test('flat: one strike away is still another contract',()=>assert.equal(x(flat([row(25350)])),null));
test('flat: the exact strike counts, as "exe", as "held" by a book, or from the near list',()=>{
  assert.equal(x(flat([row(25400)])),1);assert.equal(x(flat([row(25350),row(25400,'held')])),1);
  assert.equal(x(flat([row(25350)],{near:[row(25400,'near')]})),1);
});
test('another expiry is not used, flat or held',()=>{
  assert.equal(x(flat([row(25400)],{expiry:'2027-01-05'})),null);
  assert.equal(x({...flat([row(25400,'held')],{expiry:'2027-01-05'}),pos:{}}),null);
});
test('a forecast older than 5 seconds is not used',()=>assert.equal(x(flat([row(25400)],{t:t-6})),null));
test('the other side is not used',()=>assert.equal(x(flat([row(25400,'exe','CE')])),null));

const books=['apex_edge','spot_orb45'];
function pair(expected,members=books,src='apex_edge',policy='pair'){
  const key='NIFTY|OPT|'+W0+'|25400|CE',pos={rr:'CE',key,strike:25400,expiry:W0,t_in:t-2,src};
  return {mode:'live',feed:'LIVE',health:{lag_s:0},champion:'conductor',published_s:t,w0:W0,now:'2026-12-24 10:56:40',pos,
    conductor:{policy,members:members&&members.map(book=>({book})),features:[],src,
      alignment:{src,rr:'CE',key,t_in:pos.t_in,source_instance:src,expected,
        rows:(expected||['spot_orb45']).map(book=>({book,instance:book,state:'against',rr:'PE',strike:25400}))}}};
}
const state=(...z)=>E.peerView(pair(...z)).state;
test('pair: the genuine other book is accepted, both ways round',()=>{
  assert.equal(state(['spot_orb45']),'complete');assert.equal(state(['apex_edge'],books,'spot_orb45'),'complete');
});
test('pair: a declared book that is not a member is refused',()=>assert.equal(state(['noise_brk']),'unavailable'));
test('pair: a declared extra book is refused',()=>assert.equal(state(['spot_orb45','noise_brk']),'unavailable'));
test('pair: a source that is not a member is refused',()=>assert.equal(state(['spot_orb45'],books,'noise_brk'),'unavailable'));
test('pair: one, three or repeated members are refused',()=>{
  for(const m of [['apex_edge'],[...books,'noise_brk'],['apex_edge','apex_edge']])assert.equal(state(['spot_orb45'],m),'unavailable');
});
test('pair: a wrong list no longer reaches the total as "Books on this side"',()=>{
  const s=pair(['noise_brk']),v=E.peerView(s);
  const r=E.callTotal(s,{side:'CE',strike:25400,context:{peers:v}},{}).rows.find(r=>r.id==='books').x;
  assert.equal(r,null);
});
test('option price held up and side watch: another expiry is not used, and an old minute file is not used',()=>{
  const s={...flat([]),voice:{}},get=(id,x)=>E.callTotal(s,a,x).rows.find(r=>r.id===id).x;
  const hold=z=>({hold:{ok:true,day:'2026-12-24',expiry:W0,t:'10:55',events:[{active:true,side:'PE'}],...z}});
  const side=z=>({side:{ok:true,day:'2026-12-24',expiry:W0,made:t,calls:'away',puts:'clear',...z}});
  assert.deepEqual([get('premium',hold({})),get('sidewatch',side({}))],[.5,1]);
  assert.equal(get('premium',hold({expiry:'2027-01-05'})),null);
  assert.equal(get('premium',hold({t:'10:20'})),null);
  assert.equal(get('sidewatch',side({expiry:'2027-01-05'})),null);
});
test('the pair label names the account\u2019s own members',()=>{
  const app=fs.readFileSync(path.join(root,'apex/static/app.js'),'utf8').replace(/\r/g,'');
  const cut=(x,y)=>app.slice(app.indexOf(x),app.indexOf(y,app.indexOf(x)));
  const label=new Function(/const REF_BOOK =[\s\S]*?};/.exec(app)[0]+cut('function summitLabel(','function renderSummitLive(')+'return summitLabel;')();
  const m=(...b)=>label({policy:'pair',members:b.map(book=>({book}))});
  assert.equal(m('apex_edge','spot_orb45'),'Pair · Pullback first, Opening range second');
  assert.equal(m('apex_edge','noise_brk'),'Pair · Pullback, then Breakout');
  assert.equal(m(),'Pair · member list missing');
});
console.log((n-bad)+' of '+n+' pass');process.exitCode=bad?1:0;
