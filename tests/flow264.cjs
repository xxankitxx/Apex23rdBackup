'use strict';
// Generated observer publications only. An optional frozen root supplies
// the original flow code. Both sides use the same depth implementation.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich,day}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function rig(dir){
  const w={ApexLevels:{source:()=>({a:w.anchors}),cross:()=>null}},stats={labels:0,windows:new Set()};
  for(const name of ['flows','research']){
    const file=path.join(name==='flows'?dir:reference,'apex/static/insight-'+name+'.js');
    const src=fs.readFileSync(file,'utf8')
      .replace('const id = r.strike + r.rr;','stats.labels++;$&')
      .replace('const path=wings ?','stats.windows.add(polls);$&');
    new Function('window','stats',src)(w,stats);
  }
  const pending=[];
  function next(raw,i){
    const {s,packet}=JSON.parse(raw);
    w.anchors=packet.anchors;
    const frame=w.observerInputs={state:s};
    const read=w.ApexFlows.prepare(s),rows=w.ApexFlows.heroRows(s);
    assert.equal(rows,w.ApexFlows.heroRows(s));
    if(rows.size>11)assert.deepEqual([...frame.heroActive],[...rows].filter(([,r])=>r!==null));
    const checks=['CE','PE'].map(side=>read(side,{strike:25000,qty:975}));
    checks.push(read('PE',{strike:25250,qty:975,slim:true}));
    if([10,49,88,122].includes(i)){
      // Keep an unevaluated reader across eviction, chain loss or expiry.
      const late=w.ApexFlows.prepare(s);
      pending.push(()=>late('CE',{strike:25000,qty:975}));
    }
    if([60,92,128,148].includes(i))checks.push(pending.shift()());
    return {rows:[...rows],checks};
  }
  return {next,work:()=>({labels:stats.labels,windows:stats.windows.size})};
}
const old=rig(reference),current=rig(root);
let matched=0,views=0,full=0,sold=0;
for(let i=0;i<150;i++){
  const {s,packet}=input(i,{price:100+i%10/4,f:i*.2});
  enrich(s,packet,150,i,1);
  const first=s.heroes[0],last=s.heroes.at(-1);
  const trade={id:first.id,key:first.key,rr:first.rr,strike:first.strike,qty:975,expiry:day,t_in:s.published_s-i+3};
  if(i>=3&&i<8)s.pos=trade;
  if(i>=8){s.trades=[{...trade,t_out:s.published_s-i+8}];sold++;}
  if(i<55){
    s.pressure.chain_age=.1;s.chain_stamp_s=s.published_s-.1;
    s.chain[10][1]+=i*65;
  }
  if(i>=60&&i<80)for(const h of s.heroes){delete h.key;delete h.expiry;}
  if(i>=125){
    const expiry='2027-01-12';
    s.w0=s.chain_expiry=packet.anchors.expiry=expiry;
    for(const h of s.heroes){h.expiry=expiry;h.key=h.key.replace(day,expiry);}
  }
  switch(i){
    case 14:first.depth_age_s=null;break;
    case 15:first.bid=null;break;
    case 25:first.iv=null;break;
    case 35:s.chain[10][1]=null;break;
    case 42:s.atm+=150;break;
    case 43:s.atm=null;break;
    case 67:last.id=first.id;break;
    case 70:delete first.id;break;
    case 72:s.heroes.reverse();break;
    case 76:delete s.heroes[25];break;
    case 82:last.key=first.key;break;
    case 84:last.strike=first.strike;last.rr=first.rr;last.key=first.key;break;
    case 86:first.expiry='2026-12-01';break;
    case 90:s.chain=null;break;
    case 93:s.heroes.length=8;break;
    case 99:s.reconnects++;break;
    case 105:s.pos={...trade,mark_stale:true};break;
    case 115:s.heroes.push({...first});break;
    case 120:s.chain_stamp_s=s.published_s+1;break;
    case 137:s.heroes=[];break;
    case 139:s.heroes=null;break;
  }
  const raw=JSON.stringify({s,packet}),a=old.next(raw,i),b=current.next(raw,i);
  assert.deepStrictEqual(b,a,'publication '+i);
  assert.equal(JSON.stringify(b),JSON.stringify(a),'ordered JSON '+i);
  if(b.checks[0].position.facts.record.oi_polls===48)full++;
  if([67,82,84,86].includes(i))assert.equal(new Map(b.rows).get('25000CE'),null);
  if(i===60)assert.equal(b.checks.at(-1).position.facts.record.oi_polls,11);
  matched++;views+=b.checks.length;
}
const a=old.work(),b=current.work();
assert.ok(full&&b.labels>0&&b.labels<60*150&&b.windows>0&&b.windows<100);
if(process.argv[2])assert.ok(b.labels<a.labels&&b.windows<a.windows);
console.log({matched,views,sold,full,reference:process.argv[2]?a:null,current:b});
