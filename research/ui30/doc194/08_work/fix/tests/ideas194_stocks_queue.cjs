'use strict';
// docs/194 ideas 2 and 3. Constructed publications only.  STATIC=dir node ideas194_stocks_queue.cjs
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
test('49 of 50 without HDFC Bank names it on the card with the weight seen',()=>{
  const r=stocks((n,s)=>n==='HDFCBANK'?null:move(()=>.05)(n,s),'CE');assert.equal(r.face,'HDFCBANK missing · 85% of Nifty seen');assert.ok(words(r.face)<=8);});
test('three names carrying the row are called out, helping a put when they fall',()=>{
  const p=move(n=>['HDFCBANK','ICICIBANK','RELIANCE'].includes(n)?-.1:0);
  assert.match(String(stocks(p,'PE').face),/^Three stocks help/);assert.match(String(stocks(p,'CE').face),/^Three stocks hurt/);});
const T=1798000020,day='2026-12-23';
function flow(change,side='PE'){w.ApexFlows.reset();let s;
  for(let i=0;i<=10;i++){const heroes=[-100,-50,0,50,100].flatMap(n=>['CE','PE'].map(rr=>{const k=25400+n;
      const h={rr,strike:k,id:2*k+Number(rr==='CE'),ttq:100000,age_s:.2,depth_age_s:.2,bid:100,depth_bid:100,ask:100.2,bqty:900,aqty:900,depth_bqty:900,
        sb:10000,ss:10000,sbo:40,sso:40,imb_q:0,imb_o:0,agg_b:0,agg_s:0,cls_b:'HOLDING',cls_s:'HOLDING',cls_bo:'HOLDING',cls_so:'HOLDING'};
      return i===10&&n===0&&rr===side?{...h,...change}:h;}));
    s={now:day+' 10:00:00',mode:'live',feed:'LIVE',published_s:T+i,atm:25400,w0:'2026-12-29',heroes,reconnects:0,health:{lag_s:.1},blackout:{on:false,gaps_today:0},fut_age:.1,fut_bid:25400,fut_ask:25401};
    if(i<10)w.ApexFlows.prepare(s);}
  return w.ApexFlows(s,side,{qty:650}).flow;}
const vanish={bid:99.5,depth_bid:99.5,ask:99.7,sb:6500,imb_q:-.212,sbo:26,imb_o:-.212,agg_b:0,agg_s:3,cls_b:'DRAIN-FAST'};
test('a third of the bids vanish, one lot trades: cancelled, no points, not selling',()=>{
  const f=flow({...vanish,ttq:100065});assert.equal(f.facts.record.own_class,'withdrawal');assert.equal(f.facts.record.own_response,0);assert.equal(f.face,'Orders cancelled, not traded');});
test('the same fall with 3,500 traded stays selling',()=>{
  const f=flow({...vanish,ttq:103500,agg_s:200});assert.equal(f.facts.record.own_class,'aggression');assert.ok(f.facts.record.own_response<0);assert.equal(f.face,'Sellers hitting the bid');});
test('a queue the engine calls PULLED earns nothing',()=>assert.equal(flow({...vanish,ttq:103500,agg_s:200,cls_b:'PULLED'}).facts.record.own_class,'withdrawal'));
test('every queue line is eight words or fewer',()=>{const s=fs.readFileSync(path.join(dir,'insight-flows.js'),'utf8');const i=s.indexOf('const face='),b=s.slice(i,s.indexOf('const why',i)).match(/'[A-Z][^']+'/g);assert.ok(b.length>=11);for(const t of b)assert.ok(words(t.slice(1,-1))<=8,t);});
console.log(bad?bad+' FAILED':'PASS');process.exitCode=bad?1:0;
