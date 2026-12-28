'use strict';
// Generated publications only. Simulate the pipe, disk and clock in memory.
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const {EventEmitter}=require('node:events');
const script=path.join(__dirname,'..','apex','session_evidence.cjs');
const day='2026-12-23',base=Date.parse(day+'T10:00:00+05:30')/1000;
const clock=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
let now,pipe,stored,logs,refuse,denials,failDisk,statFail,priorBytes;
const disk={
  statSync(p){
    if(path.extname(p)==='.jsonl'){
      if(statFail)throw Error('not readable');
      return {size:priorBytes+Buffer.byteLength(logs)};
    }
    return {size:stored.has(p)?Buffer.byteLength(stored.get(p)):Infinity};
  },
  existsSync:p=>path.extname(p)==='.jsonl'||stored.has(p),
  readFileSync:p=>stored.get(p),
  writeFileSync:(p,data)=>stored.set(p,String(data)),   // the observer writes bytes; the tests read text
  appendFileSync(p,data){if(failDisk)throw Error('denied');logs+=data;},
  renameSync(p,to){
    if(refuse||denials-->0)throw Object.assign(Error('locked'),{code:refuse?'ENOSPC':'EBUSY'});
    stored.set(to,stored.get(p));stored.delete(p);
  },
  unlinkSync:p=>stored.delete(p)
};
const dir='generated',snap=path.join(dir,'current.json');
const read=()=>JSON.parse(stored.get(snap));
const rows=()=>logs.trim().split('\n').map(JSON.parse);
function start(){
  pipe?.emit('close');pipe=new EventEmitter();
  const src=fs.readFileSync(script,'utf8'),m={exports:{}};
  const load=id=>{
    if(id==='node:fs')return disk;
    if(id==='node:readline')return {createInterface:()=>pipe};
    if(id==='node:path')return path;
    delete require.cache[require.resolve(id)];
    return require(id);
  };
  new Function('require','module','__dirname','process',src)(load,m,path.dirname(script),{pid:1,env:{APEX_OBSERVER_NS:'123',APEX_GATEWAY_BUILD_ID:'abcd1234'}});
  m.exports.main(dir,'generated','_42006');
}
function send(sequence,offset,extra={},received=offset){
  now=base+received;
  const t=base+offset;
  const s={mode:'live',now:clock(t),published_s:t,atm:25000,w0:'2026-12-24',reconnects:0,
    feed:'LIVE',health:{lag_s:.1},blackout:{on:false,gaps_today:0},heroes:[],trades:[],
    champion:'conductor',conductor:{features:[]},pos:null,...extra};
  pipe.emit('line',sequence+'\t'+JSON.stringify(s));
}
const realNow=Date.now;
Date.now=()=>now*1000;
let passed=0,failed=0;
function test(name,fn){
  try{
    now=base;stored=new Map();logs='';refuse=failDisk=statFail=false;denials=priorBytes=0;
    start();fn();passed++;console.log('PASS',name);
  }catch(e){failed++;console.error('FAIL',name,e.message);}
}
const pos={key:'NIFTY|OPT|2026-12-24|25000|CE',t_in:base+.1,trigger_t:base,
  rr:'CE',strike:25000,src:'test',qty:65,entry:100};
function seed(){
  send(2,0);send(4,.1,{pos});send(6,1,{pos});
  return read();
}
test('same-second restore retains measured log size and the next write checks actual capacity',()=>{
  send(2,0);
  const bytes=Buffer.byteLength(logs);
  start();send(4,.1);
  assert.equal(read().health.detailLogged,true);assert.equal(read().health.bytes,bytes);
  assert.equal(rows().length,1);
  priorBytes=128*1024*1024-bytes;
  send(6,1);assert.equal(read().health.capped,true);assert.equal(rows().length,1);
});
test('restart stat denial exposes missing detail without doubling an existing row',()=>{
  send(2,0);start();statFail=true;send(4,.1);
  const p=read();
  assert.equal(p.health.detailLogged,false);assert.equal(p.health.detailFailures,1);
  assert.equal(p.health.bytes,null);assert.equal(rows().length,1);
  statFail=false;send(6,1);
  assert.equal(rows().length,2);assert.equal(read().health.bytes,Buffer.byteLength(logs));
});
test('a missing detail file after restart can be recreated in the same second',()=>{
  send(2,0);logs='';start();send(4,.2);
  assert.equal(rows().length,1);assert.equal(read().health.bytes,Buffer.byteLength(logs));
  assert.equal(read().health.detailLogged,true);
});
test('warm pause, changed strike and reconnected references survive repeated restoration',()=>{
  send(2,0,{health:{lag_s:null}});start();send(4,1,{atm:25050});
  start();send(6,1.2,{atm:25000});send(8,2,{reconnects:1});
  start();send(10,6,{reconnects:1});
  const p=read(),c=p.analysis.counts;
  assert.equal(p.health.restoreFailures,0);assert.equal(p.health.starts,4);
  assert.equal(c.n,4);assert.equal(c.paused,1);assert.equal(c.flatStrikes.length,3);
  assert.equal(c.byReference.CE.n,4);assert.equal(c.byReference.PE.n,4);
});
test('same-day policy changes reset the historical group',()=>{
  const prev=seed();start();send(8,2,{conductor:{policy:'other',features:[]}});
  const p=read();assert.notEqual(prev.journal.scope,p.journal.scope);
  assert.equal(p.analysis.counts.n,1);assert.equal(p.analysis.counts.byReference.held.n,0);
  assert.equal(p.analysis.counts.fill,null);assert.equal(p.health.restoreFailures,0);
});
test('warm restore retains independent flat and held counts, closing does not lose flat data',()=>{
  seed();start();send(8,1.2,{pos});send(10,1.3);send(12,3);
  const p=read(),c=p.analysis.counts;
  assert.equal(p.health.restoreFailures,0);assert.equal(c.n,3);
  assert.equal(c.byReference.CE.n,3);assert.equal(c.byReference.held.n,2);
  assert.equal(c.fill,null);assert.equal(c.flatStrikes[0].PE.n,3);
  assert.equal(rows().length,5);
});
for(const [name,damage] of Object.entries({
  'negative valid count':a=>a.counts.paused=77,
  'impossible reference':a=>a.counts.byReference.PE.factors[0]=77,
  'nonarray flat epochs':a=>a.counts.flatStrikes={},
  'missing nested CE':a=>delete a.counts.flatStrikes[0].CE,
  'missing nested fill denominator':a=>delete a.counts.fill.factors,
  'null in chart history':a=>a.series.unshift(null),
  'null in close ledger':a=>a.ledger.push(null),
  'invalid chronology':a=>a.counts.first=base+50
})){
  test(name+' cannot poison the rest of the session',()=>{
    const bad=seed();damage(bad.analysis);stored.set(snap,JSON.stringify(bad));
    start();send(8,2,{pos});send(10,3);send(12,4);
    const p=read();
    assert.equal(p.at,base+4);assert.equal(p.health.restoreFailures,1);
    assert.equal(p.health.failures,1);assert.equal(p.health.starts,2);
    assert.equal(p.analysis.counts.n,3);assert.equal(p.health.gaps,0);
    assert.equal(p.journal.scope,bad.journal.scope);
  });
}
test('a failed detail append is retried with the original evidence sequence',()=>{
  failDisk=true;send(2,.2,{pos});
  assert.equal(read().health.detailLogged,false);
  failDisk=false;send(4,1.1,{pos});
  assert.equal(rows().length,1);
  assert.equal(rows()[0].stages?.[0][1].fill.sequence,2);
  assert.equal(rows()[0].sequence,4);
  send(6,2,{pos});assert.equal(rows()[1].stages,undefined);
});
test('a same-second decision survives and does not count as another second',()=>{
  send(2,.2,{pos});send(4,.6,{pos:{...pos,pending:{since:base+.4,reason:'guard'}}});
  assert.equal(rows().length,2);
  assert.equal(rows()[1].stages[0][1].decision.sequence,2);
  assert.equal(read().analysis.counts.n,1);
  send(6,.8,{pos:{...pos,pending:{since:base+.4,reason:'guard'}}});
  assert.equal(rows().length,2);
});
test('terminal close is captured once at the session boundary',()=>{
  send(2,.2,{pos,fo_close:'10:01'});send(4,59,{pos,fo_close:'10:01'});
  const end={fo_close:'10:01',phase:'CLOSED',feed:'DONE',trades:[{...pos,t_out:base+59.6,exit_trigger_t:base+59.5}]};
  send(6,60,end);send(8,61,end);
  assert.equal(rows().length,3);
  assert.equal(rows()[2].stages[0][1].close.sequence,4);
  assert.equal(read().analysis.counts.n,2);
});
test('restart with a sale preserves the original fill and marks the missing live interval',()=>{
  send(2,.2,{pos});
  start();send(4,1.2,{trades:[{...pos,t_out:base+1,exit_trigger_t:base+.9}]});
  const out=rows().at(-1),st=out.stages[0][1];
  assert.equal(out.gatewayBuild,'abcd1234');assert.equal(out.worker,'123');
  assert.equal(out.evidenceSchema,185);
  assert.equal(st.fill.worker,'123');assert.equal(st.fill.sequence,2);
  assert.equal(st.decision.gap,true);assert.equal(st.close.gap,true);
  assert.equal(read().health.starts,2);
});
// docs/186 B4: the analysis is not reused; the journal and the launch count survive.
test('a different known gateway build cannot provide the next run’s analysis, the journal and health survive',()=>{
  const old=seed();old.gatewayBuild='fedc4321';stored.set(snap,JSON.stringify(old));
  start();send(8,2);
  assert.equal(read().health.starts,2);assert.equal(read().health.buildChanges,1);
  assert.equal(read().analysis.counts.n,1);
  assert.equal(read().journal.stages.length,1);
  assert.ok(read().journal.stages[0][1].fill);
  assert.equal(read().health.restoreFailures,0);
});
// docs/186 B5
test('a close whose append failed on the last live second is written on a terminal publication',()=>{
  send(2,.2,{pos,fo_close:'10:01'});send(4,57,{pos,fo_close:'10:01'});
  const sold={fo_close:'10:01',trades:[{...pos,t_out:base+57.6,exit_trigger_t:base+57.5,reason:'x'}]};
  failDisk=true;send(6,58,sold);failDisk=false;
  const end={...sold,phase:'CLOSED',feed:'DONE'};
  send(8,60,end);send(10,61,end);
  const kinds=rows().filter(r=>r.stages).flatMap(r=>Object.keys(r.stages[0][1]));
  assert.ok(kinds.includes('decision'));assert.ok(kinds.includes('close'));
  assert.equal(rows().filter(r=>r.stages?.[0][1].close).length,1);
});
Date.now=realNow;pipe?.emit('close');
console.log({passed,failed});if(failed)process.exitCode=1;
