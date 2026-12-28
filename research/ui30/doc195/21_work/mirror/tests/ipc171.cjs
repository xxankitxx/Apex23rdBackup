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
  new Function('require','module','__dirname','process',src)(load,m,path.dirname(script),{pid:1,env:{APEX_OBSERVER_NS:'123'}});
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
test('first regressive input after restart cannot replace newer evidence',()=>{
  send(12,0);start();send(10,-1,{},.1);
  assert.equal(read().at,base);send(14,1);
  const p=read();assert.equal(p.analysis.counts.n,2);assert.equal(p.health.starts,2);
  assert.equal(p.health.gaps,0);assert.equal(p.health.reordered,1);
});
test('an invalid date cannot consume a pending same-day restore',()=>{
  send(12,0);start();send(14,1,{now:'2026-99-99 10:00:01'});
  assert.equal(read().day,day);send(16,2);
  assert.equal(read().analysis.counts.n,2);assert.equal(read().health.starts,2);
});
test('old lower sequence cannot manufacture a gap or reset',()=>{
  send(12,0);send(4,-1,{},.2);send(14,1);
  const h=read().health;
  assert.equal(h.gaps,0);assert.equal(h.reordered,1);assert.equal(h.seqResets,0);
  send(2,2);assert.equal(read().health.seqResets,1);
});
test('duplicate sequence cannot freshen evidence',()=>{
  send(12,0);send(12,1);assert.equal(read().at,base);
});
test('stale publication excluded independently of an unseen sequence',()=>{
  send(12,0);send(16,1,{},5);send(18,6);
  const h=read().health;assert.equal(h.gaps,1);assert.equal(h.ageRejected,1);assert.equal(h.skipped,2);
  assert.equal(read().analysis.counts.missing,45*60+5); // starts at 09:15 IST
});
test('rename failure preserves file and avoids duplicate detail on same-second retry',()=>{
  send(2,0);refuse=true;send(4,1);assert.equal(read().at,base);
  refuse=false;send(6,1.2);assert.equal(read().at,base+1.2);
  assert.equal(rows().length,2);assert.equal(read().health.snapshotFailures,1);
});
test('unreadable prior log keeps daily byte limit closed until stat succeeds',()=>{
  statFail=true;send(2,0);send(4,1);assert.equal(logs,'');
  assert.equal(read().health.detailFailures,2);
  statFail=false;send(6,2);assert.equal(rows().length,1);
  assert.equal(read().health.bytes,Buffer.byteLength(logs));
});
test('same-second pause retained, attributed separately from recorder loss',()=>{
  send(2,0);send(4,.1,{blackout:{on:true,why:'feed not live',gaps_today:1},
    health:{lag_s:.2,rec_dropped:7,packet_errors:2,rec_backlog:3}});
  assert.equal(rows().length,2);assert.equal(rows()[1].guard,'feed not live');
  assert.equal(rows()[1].sequence,4);assert.equal(rows()[1].recorder.dropped,7);assert.equal(rows()[1].skipped,0);
});
test('transient lock and detail failure preserve snapshot',()=>{
  denials=2;failDisk=true;send(2,0);
  assert.equal(read().at,base);assert.equal(read().health.detailFailures,1);
  assert.equal(read().health.failures,1);assert.equal(read().health.snapshotFailures,0);
});
test('wrong-day counters and missing seconds cannot leak into next session',()=>{
  send(2,0);send(10,1);send(12,86400);assert.equal(read().health.gaps,0);
  assert.equal(read().analysis.counts.n,1);assert.equal(read().day,'2026-12-24');
});
test('generation tag ends the snapshot and pause/recovery bypass the one-second throttle',()=>{
  send(2,0);send(4,.1,{conductor:{inputs:{paused:true}}});
  assert.equal(read().analysis.paused,true);send(6,.2);
  assert.equal(read().at,base+.2);assert.equal(rows().length,3);
  assert(stored.get(snap).endsWith(',"worker":"123"}'));
});
test('partially restored analytics cannot strand the observer',()=>{
  send(2,0);
  const broken=read();delete broken.analysis.counts.byReference.CE;
  stored.set(snap,JSON.stringify(broken));start();send(4,1);send(6,2);
  assert.equal(read().at,base+2);assert.equal(read().analysis.counts.n,2);
  assert.equal(read().health.starts,2);assert.equal(read().health.restoreFailures,1);
});
test('malformed line or wrong clock is observed, not a missing sequence',()=>{
  send(2,0);pipe.emit('line','4\t{"mode":');send(6,1,{now:'2026-99-99 10:00:01'});send(8,2);
  const h=read().health;
  assert.equal(h.gaps,0);assert.equal(h.skipped,2);assert.equal(h.inputRejected,2);
});
test('same-second recovery from invalid lag gets a fresh account of availability',()=>{
  send(2,0,{health:{lag_s:null}});assert.equal(read().analysis.paused,true);
  send(4,.2);assert.equal(read().at,base+.2);assert(!read().analysis.paused);
});
test('restarted observer does not double log an unchanged transaction in the same second',()=>{
  send(2,0);start();send(4,.2);
  assert.equal(read().at,base+.2);assert.equal(rows().length,1);assert.equal(read().health.starts,2);
});
test('near-cap stat failure never reopens a full log',()=>{
  priorBytes=128*1024*1024-1;statFail=true;send(2,0);statFail=false;send(4,1);
  assert.equal(logs,'');assert.equal(read().health.bytes,priorBytes);assert(read().health.capped);
  start();send(6,2);assert.equal(logs,'');assert.equal(read().at,base+2);
});
test('position, stale mark and resolution changes are retained at one ATM',()=>{
  const pos={key:'NIFTY|OPT|2026-12-24|25000|CE',t_in:base+.1,trigger_t:base,
    rr:'CE',strike:25000,src:'test',qty:65,entry:100};
  send(2,0);send(4,.1,{pos});send(6,.2,{pos:{...pos,mark_stale:true}});
  send(8,.3,{pos:{...pos,mark_stale:true,unresolved:true}});
  assert.equal(read().analysis.paused,true);send(10,.4,{pos});send(12,.5,{atm:25050});
  assert.equal(rows().length,6);assert.equal(read().analysis.counts.n,1);
  assert.equal(read().analysis.counts.flatStrikes.length,2);
});
test('future timestamp and old build are never restored',()=>{
  send(2,0);const p=read();p.at=base+60;stored.set(snap,JSON.stringify(p));
  start();send(4,1);assert.equal(read().at,base+1);assert.equal(read().health.starts,1);
  stored.set(snap,JSON.stringify({...read(),build:'old'}));
  start();send(6,2);assert.equal(read().health.starts,1);assert.equal(read().analysis.counts.n,1);
});
Date.now=realNow;pipe?.emit('close');
console.log({passed,failed});if(failed)process.exitCode=1;
