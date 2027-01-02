'use strict';
// First fully populated 150-row observation. Separate process and directory
// for every sample. Pin receipt time to publication, no launch timeout
// inferred from the input's age. Distinguish callback from boot and shutdown.
const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os');
const path=require('node:path'),{spawnSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const {base}=require('./observer187.cjs'),{input,settings}=require('./premium232.cjs');
const {offset,enrich}=require('./rich258.cjs');
const before=path.resolve(process.argv[2]),after=path.resolve(__dirname,'..'),batches=+process.argv[3]||6;
const out=path.join(after,'docs/evidence260',process.argv[4]||'cold.json');
assert.equal(path.dirname(out),path.join(after,'docs/evidence260'));
assert.ok(!fs.existsSync(out)&&before!==after);
const windows=process.argv.includes('--windows');
function generate(){
  if(!windows){
    const pair=input(0,{price:100,f:0,extra:{champion:'conductor',eq:[]}});
    enrich(pair.s,pair.packet,150,0,5);
    return pair;
  }
  const script="import json,sys;sys.path.insert(0,'research/audits');from observer_pipe235 import generated;_,s,a=generated(150,0,4);print(json.dumps(dict(s=json.loads(s),packet=json.loads(a))))";
  const p=spawnSync('py',['-3.13','-B','-c',script],{cwd:after,windowsHide:true,encoding:'utf8',timeout:20000});
  assert.equal(p.status,0,p.stderr);
  return JSON.parse(p.stdout);
}
const {s,packet}=generate();
const payload='anchors\t'+JSON.stringify(packet)+'\n2\t'+JSON.stringify(s)+'\n';
if(!windows)assert.equal(s.published_s,base+offset);
assert.equal(s.heroes.length,150);
assert.equal(Object.keys(packet.anchors.context.depth).length,windows?8:10);
// Both processes use the OS monotonic clock on this Windows host. Report
// launch to first atomic swap, so moving work outside the handler cannot hide it.
function instrumentation(){
  const fs=require('node:fs'),rl=require('node:readline');
  const t=()=>Number(process.hrtime.bigint()-BigInt(process.env.TEST_ORIGIN))/1e6;
  const clock={preload:t()},rename=fs.renameSync,create=rl.createInterface;
  fs.renameSync=function(...args){
    const v=rename.apply(this,args);
    if(String(args[1]).endsWith('current.json'))clock.placed=t();
    return v;
  };
  rl.createInterface=function(...args){
    clock.listener=t();
    const r=create.apply(this,args),emit=r.emit;
    r.emit=function(...args){
      if(args[0]!=='line')return emit.apply(this,args);
      const type=args[1].startsWith('anchors\t')?'anchor':'state';
      clock[type]=t();const result=emit.apply(this,args);
      clock[type+'Ms']=t()-clock[type];return result;
    };
    return r;
  };
  process.once('exit',()=>fs.writeFileSync('clocks.json',JSON.stringify(clock)));
}
const trial=process.argv.includes('--experiment'),prototype=process.argv.includes('--prototype');
const modes=prototype?['before','after','cache','both']:trial?['plain','cache','eager','both']:['before','after'];
const primed=process.argv.includes('--primed');
let prepMs;
const rows=[],progress=process.env.CODEX_ACTIVITY_FILE;
const box=fs.mkdtempSync(path.join(os.tmpdir(),'apex-cold260-'));
let expected;
try{
for(let n=0;n<batches;n++){
  let order=modes.slice();
  if(n%2)order.reverse();
  if(modes.length>2&&n%4>=2)order=order.slice(1).concat(order[0]);
  for(const b of order){
    const temp=fs.mkdtempSync(path.join(box,'instance-'));
    const script=path.join(b==='after'||(prototype&&b!=='before')?after:before,'apex/session_evidence.cjs');
    const clock=path.join(temp,'shift.cjs');
    fs.writeFileSync(clock,'Date.now=()=>'+s.published_s*1000+';('+instrumentation.toString()+')();');
    const env={APEX_OBSERVER_NS:'123',APEX_GATEWAY_BUILD_ID:'abcd1234',APEX_SR_PAPER:JSON.stringify(settings)};
    for(const k of ['SystemRoot','WINDIR','TEMP','TMP','PATH'])if(process.env[k])env[k]=process.env[k];
    if(b==='cache'||b==='both')env.NODE_COMPILE_CACHE=path.join(box,b);
    const flags=['--max-old-space-size=96','--max-semi-space-size=16'];
    if(b==='both'||b==='eager')flags.push('--no-lazy');
    if(primed&&b==='after'){
      flags.push('--no-lazy');
      env.NODE_COMPILE_CACHE=path.join(box,'prepared');
      if(prepMs===undefined){
        const start=performance.now(),dir=fs.mkdtempSync(path.join(box,'empty-'));
        const prep=spawnSync(process.execPath,[...flags,script,dir,dir],{cwd:dir,input:'',env,windowsHide:true,encoding:'utf8',timeout:30000});
        assert.equal(prep.status,0,prep.stderr);
        prepMs=performance.now()-start;
        assert.ok(!fs.existsSync(path.join(dir,'current.json')));
      }
    }
    env.TEST_ORIGIN=String(process.hrtime.bigint());
    const job=spawnSync(process.execPath,[...flags,'-r',clock,script,temp,temp],
      {cwd:temp,input:payload,env,windowsHide:true,encoding:'utf8',timeout:30000});
    const total=Number(process.hrtime.bigint()-BigInt(env.TEST_ORIGIN))/1e6;
    assert.equal(job.status,0,job.stderr);
    const tm=JSON.parse(fs.readFileSync(path.join(temp,'clocks.json')));
    assert.ok(tm.preload>0&&tm.listener>=tm.preload&&tm.anchor>=tm.listener&&tm.state>=tm.anchor&&tm.placed>tm.state&&total>=tm.placed);
    const match=/wide ([\d.]+) ms \(150 rows\) · peak seq 2 .*?scores\/books\/record ([\d.]+)\/([\d.]+)\/([\d.]+)/.exec(job.stderr);
    assert.ok(match,job.stderr);
    const buffer=fs.readFileSync(path.join(temp,'current.json'));
    const v=JSON.parse(buffer);
    assert.equal(v.health.sequence,2);
    assert.equal(v.srObserver.publications,1);
    assert.equal(v.health.bytes,fs.statSync(path.join(temp,s.now.slice(0,10)+'.jsonl')).size);
    assert.match(job.stderr,/8\/8 verified/);
    const hash=createHash('sha256').update(buffer).digest('hex');
    expected??=hash;assert.equal(hash,expected);
    rows.push({build:b,n,...tm,total,first:+match[1],scores:+match[2],books:+match[3],record:+match[4]});
  }
  if(progress){
    fs.writeFileSync(progress+'.tmp',JSON.stringify({stage:'Fresh worker processes',completed:rows.length,total:batches*modes.length}));
    fs.renameSync(progress+'.tmp',progress);
  }
}
for(const b of modes){
  const data=rows.filter(x=>x.build===b);
  for(const k of ['first','placed','listener','total']){
    const a=data.map(r=>r[k]).sort((a,b)=>a-b);
    console.log(b,k,a.length,...[.5,.95,1].map(f=>+a[Math.ceil(a.length*f)-1].toFixed(2)));
  }
}
fs.writeFileSync(out,JSON.stringify({hash:expected,node:process.version,windows,prepMs,rows},null,2)+'\n',{flag:'wx'});
}finally{fs.rmSync(box,{recursive:true,force:true});}
