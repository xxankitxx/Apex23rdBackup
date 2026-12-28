'use strict';
// docs/194 ideas 2 and 3. Constructed publications only.  STATIC=dir node tests/stocks_queue_25dec.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const dir=process.env.STATIC||path.join(__dirname,'../apex/static');
const w={sessionStorage:{getItem:()=>null,setItem(){}},ApexLevels:{cross:()=>null,source:()=>null}};
for(const f of ['stocks','flows','research'])new Function('window',fs.readFileSync(path.join(dir,'insight-'+f+'.js'),'utf8'))(w);
const csv=process.env.ROSTER||path.join(__dirname,'../apex/rules/nifty50_20261125.csv');
const R=fs.readFileSync(csv,'utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(',')).map(([s,,x,g])=>[s,Number(x),g]);
let bad=0;const test=(n,f)=>{try{f();console.log('ok',n);}catch(e){bad++;console.log('FAIL',n,'|',e.message.split('\n')[0]);}};
const words=t=>t.replace(/[·,+]/g,' ').trim().split(/\s+/).length;
function stocks(px,side){w.ApexStocks.reset();let out;
  for(let s=0;s<=60;s+=5){const t=1798000020+s;w.niftyBreadth=[{day:'2026-12-23',made:t,stream:'g',status:'Streaming',asof:'2026-11-25',verified:'2026-12-21',resolved:50,
    stocks:R.map(([n,x,g])=>{const p=px(n,s);return p==null?[n,x,g,null,null]:[n,x,g,t-.5,p];})}];
    out=w.ApexStocks({now:'2026-12-23 10:00:00',mode:'live',published_s:t,reconnects:0,blackout:{on:false,gaps_today:0},eq:[]},side);}
  return out;}
const move=pc=>(n,s)=>100*(1+(s<60?0:pc(n))/100);
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,a+' '+b);
test('put is the exact mirror of the call',()=>{const p=move(n=>n<'H'?.05:-.03);near(stocks(p,'CE').value,-stocks(p,'PE').value);});
test('a missing heavyweight takes nothing from the others and only shrinks the points',()=>{
  const full=stocks(move(()=>.05),'CE'),part=stocks((n,s)=>n==='HDFCBANK'?null:move(()=>.05)(n,s),'CE');
  near(full.value,part.value);near(part.quality,.6*(100-10.87)/100);assert.equal(part.scope,'49/50 scored');});
// The card's line in figures: index weight for and against THIS option, from the stocks and net votes that make the points.
// Expected values are worked out here from the weight file, never read back from the module.
const W=Object.fromEntries(R.map(r=>[r[0],r[1]])),sum=ns=>ns.reduce((n,x)=>n+W[x],0),ALL=R.map(r=>r[0]),TOP=R.slice().sort((a,b)=>b[1]-a[1]).map(r=>r[0]);
const without=(gone,f)=>(n,s)=>gone.includes(n)?null:f(n,s);
const said=t=>{const m=/^(\d+)% of Nifty for it · (\d+)% against(?: · (\d+)% seen)?(?: · (.+) missing)?$/.exec(t);assert.ok(m,t);return {f:+m[1],a:+m[2],seen:m[3]&&+m[3],gone:m[4]};};
test('the line is index weight for and against this option, and the put mirrors the call',()=>{
  const up=ALL.filter(n=>n<'H'),p=move(n=>n<'H'?.05:-.03),F=Math.round(sum(up)),A=100-F;
  assert.equal(stocks(p,'CE').face,`${F}% of Nifty for it · ${A}% against`);assert.equal(stocks(p,'PE').face,`${A}% of Nifty for it · ${F}% against`);
  assert.ok(words(stocks(p,'CE').face)<=8);});
test('stocks that did not move are in neither figure, and a few names doing it all is still told in the detail',()=>{
  const p=move(n=>['HDFCBANK','ICICIBANK','RELIANCE'].includes(n)?-.1:0),pe=stocks(p,'PE'),ce=stocks(p,'CE');
  assert.equal(pe.face,'28% of Nifty for it · 0% against');assert.equal(ce.face,'0% of Nifty for it · 28% against');
  assert.match(pe.detail,/Three names account for/);});
test('it follows the vote over fifteen minutes that makes the points, not the last minute alone',()=>{
  // HDFC Bank fell for a long time and ticks up in the last minute: its net vote, and so its weight, stays against a call.
  w.ApexStocks.reset();let r;const px=(n,s)=>n!=='HDFCBANK'?100:s<=900?100-s/900:99.02;
  for(let s=0;s<=960;s+=5){const t=1798000020+s;w.niftyBreadth=[{day:'2026-12-23',made:t,stream:'g',status:'Streaming',asof:'2026-11-25',verified:'2026-12-21',resolved:50,stocks:R.map(([n,x,g])=>[n,x,g,t-.5,px(n,s)])}];
    r=w.ApexStocks({now:'2026-12-23 10:00:00',mode:'live',published_s:t,reconnects:0,blackout:{on:false,gaps_today:0},eq:[]},'CE');}
  const h=r.attribution.find(x=>x.sym==='HDFCBANK');assert.ok(h.bp>0,'the last minute is up');
  assert.equal(r.face,h.net>0?'11% of Nifty for it · 0% against':'0% of Nifty for it · 11% against');assert.ok(h.net<0,'the fixture must tell the two apart: '+h.net);});
test('a missing top-ten name stands at the end, two by name, then a count; a small one is not named',()=>{
  const up=move(()=>.05),one=gone=>said(stocks(without(gone,up),'CE').face),h=stocks(without(['HDFCBANK'],up),'CE');
  assert.equal(h.face,'89% of Nifty for it · 0% against · HDFCBANK missing');assert.deepEqual(h.gone,['HDFCBANK']);
  assert.equal(one(TOP.slice(1,2)).gone,TOP[1]);assert.equal(one(TOP.slice(4,6)).gone,TOP[4]+', '+TOP[5]);
  assert.equal(one(TOP.slice(4,7)).gone,TOP[4]+', '+TOP[5]+' +1');assert.equal(one(TOP.slice(4,9)).gone,TOP[4]+', '+TOP[5]+' +3');
  assert.equal(one(TOP.slice(49)).gone,undefined);});
test('the share seen is said only under 80 %',()=>{
  const up=move(()=>.05),gone=[];for(const n of TOP.slice(10)){gone.push(n);
    const left=Math.round(sum(ALL.filter(x=>!gone.includes(x)))),x=said(stocks(without(gone,up),'CE').face);
    assert.equal(x.seen,left<80?left:undefined,gone.length+' gone');assert.equal(x.f,left);assert.equal(x.a,0);}});
test('the two figures never add up to more than was seen, whichever way they round',()=>{
  let z=7,odd=0;const rnd=()=>(z=z*16807%2147483647)/2147483647;
  for(let i=0;i<120;i++){const gone=ALL.filter(()=>rnd()<.25),dir=Object.fromEntries(ALL.map(n=>[n,rnd()<.5?.05:i%3||rnd()<.8?-.04:0]));
    const r=stocks(without(gone,move(n=>dir[n])),i%2?'PE':'CE'),x=said(r.face),k=i%2?-1:1,here=ALL.filter(n=>!gone.includes(n));
    const f=sum(here.filter(n=>k*dir[n]>0)),a=sum(here.filter(n=>k*dir[n]<0)),seen=Math.round(sum(here));
    assert.ok(Math.abs(x.f-f)<=.5+1e-9&&Math.abs(x.a-a)<=1+1e-9,`${r.face} · ${f} ${a}`);assert.ok(x.f+x.a<=seen,`${r.face} · seen ${seen}`);
    if(Math.round(f)+Math.round(a)>seen)odd++;}
  assert.ok(odd>0,'no case where plain rounding would overshoot');});
const T=1798000020,day='2026-12-23';
function flow(change,side='PE',rule=true){w.ApexSwitches={CANCELLED_QUEUE_RULE:rule};w.ApexFlows.reset();let s;
  for(let i=0;i<=10;i++){const heroes=[-100,-50,0,50,100].flatMap(n=>['CE','PE'].map(rr=>{const k=25400+n;
      const h={rr,strike:k,id:2*k+Number(rr==='CE'),ttq:100000,age_s:.2,depth_age_s:.2,bid:100,depth_bid:100,ask:100.2,bqty:900,aqty:900,depth_bqty:900,
        sb:10000,ss:10000,sbo:40,sso:40,imb_q:0,imb_o:0,agg_b:0,agg_s:0,cls_b:'HOLDING',cls_s:'HOLDING',cls_bo:'HOLDING',cls_so:'HOLDING'};
      return i===10&&n===0&&rr===side?{...h,...change}:h;}));
    s={now:day+' 10:00:00',mode:'live',feed:'LIVE',published_s:T+i,atm:25400,w0:'2026-12-29',heroes,reconnects:0,health:{lag_s:.1},blackout:{on:false,gaps_today:0},fut_age:.1,fut_bid:25400,fut_ask:25401};
    if(i<10)w.ApexFlows.prepare(s);}
  return w.ApexFlows(s,side,{qty:650}).flow;}
const vanish={bid:99.5,depth_bid:99.5,ask:99.7,sb:6500,imb_q:-.212,sbo:26,imb_o:-.212,agg_b:0,agg_s:3,cls_b:'DRAIN-FAST'};
test('CANCELLED_QUEUE_RULE false: the same vanishing queue counts as before and is not called cancelled',()=>{
  const f=flow({...vanish,ttq:100065},'PE',false);assert.notEqual(f.facts.record.own_class,'withdrawal');assert.ok(f.facts.record.own_response<0);assert.notEqual(f.face,'Orders cancelled, not traded');});
test('a third of the bids vanish, one lot trades: cancelled, no points, not selling',()=>{
  const f=flow({...vanish,ttq:100065});assert.equal(f.facts.record.own_class,'withdrawal');assert.equal(f.facts.record.own_response,0);assert.equal(f.face,'Orders cancelled, not traded');});
test('the same fall with 3,500 traded stays selling',()=>{
  const f=flow({...vanish,ttq:103500,agg_s:200});assert.equal(f.facts.record.own_class,'aggression');assert.ok(f.facts.record.own_response<0);assert.equal(f.face,'Sellers hitting the bid');});
test('a queue the engine calls PULLED earns nothing',()=>assert.equal(flow({...vanish,ttq:103500,agg_s:200,cls_b:'PULLED'}).facts.record.own_class,'withdrawal'));
test('every queue line is eight words or fewer',()=>{const s=fs.readFileSync(path.join(dir,'insight-flows.js'),'utf8');const i=s.indexOf('const face='),b=s.slice(i,s.indexOf('const why',i)).match(/'[A-Z][^']+'/g);assert.ok(b.length>=11);for(const t of b)assert.ok(words(t.slice(1,-1))<=8,t);});
console.log(bad?bad+' FAILED':'PASS');process.exitCode=bad?1:0;
