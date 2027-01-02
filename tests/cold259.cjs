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
const out=path.join(after,'docs/evidence259',process.argv[4]||'cold.json');
assert.equal(path.dirname(out),path.join(after,'docs/evidence259'));
assert.ok(!fs.existsSync(out)&&before!==after);
const eq=[],{s,packet}=input(0,{price:100,f:0,extra:{champion:'conductor',eq}});
enrich(s,packet,150,0,5);
const payload='anchors\t'+JSON.stringify(packet)+'\n2\t'+JSON.stringify(s)+'\n';
assert.equal(s.published_s,base+offset);
let expected,firstSnapshot;
const rows=[];
for(let n=0;n<batches;n++)for(const b of (n%2?['after','before','before','after']:['before','after','after','before'])){
  const temp=fs.mkdtempSync(path.join(os.tmpdir(),'apex-cold259-'));
  try{
    const script=path.join(b==='before'?before:after,'apex/session_evidence.cjs');
    const clock=path.join(temp,'shift.cjs');
    // A variable receipt decimal can change journal length and hence health.bytes.
    // Only the simulated market clock is fixed. Timings use monotonic clocks.
    fs.writeFileSync(clock,'Date.now=()=>'+s.published_s*1000+';');
    const env={APEX_OBSERVER_NS:'123',APEX_GATEWAY_BUILD_ID:'abcd1234',APEX_SR_PAPER:JSON.stringify(settings)};
    for(const k of ['SystemRoot','WINDIR','TEMP','TMP','PATH'])if(process.env[k])env[k]=process.env[k];
    const start=performance.now();
    const job=spawnSync(process.execPath,['--max-old-space-size=96','--max-semi-space-size=16','-r',clock,script,temp,temp],
      {cwd:temp,input:payload,env,windowsHide:true,encoding:'utf8',timeout:20000});
    const total=performance.now()-start;
    assert.equal(job.status,0,job.stderr);
    const match=/wide ([\d.]+) ms \(150 rows\) · peak seq 2 .*?scores\/books\/record ([\d.]+)\/([\d.]+)\/([\d.]+)/.exec(job.stderr);
    assert.ok(match,job.stderr);
    const buffer=fs.readFileSync(path.join(temp,'current.json'));
    const v=JSON.parse(buffer);
    assert.equal(v.health.sequence,2);
    assert.equal(v.srObserver.publications,1);
    assert.equal(v.health.bytes,fs.statSync(path.join(temp,s.now.slice(0,10)+'.jsonl')).size);
    assert.match(job.stderr,/8\/8 verified/);
    const hash=createHash('sha256').update(buffer).digest('hex');
    expected??=hash;
    firstSnapshot??=v;
    if(hash!==expected){
      function check(a,b,path){
        if(Object.is(a,b))return;
        if(a&&b&&typeof a==='object'&&typeof b==='object'){
          for(const k of new Set([...Object.keys(a),...Object.keys(b)]))check(a[k],b[k],path+'.'+k);
        }else console.log('different',path,a,b);
      }
      check(firstSnapshot,v,'snapshot');
    }
    assert.equal(hash,expected);
    rows.push({build:b,total,first:+match[1],scores:+match[2],books:+match[3],record:+match[4]});
  }finally{fs.rmSync(temp,{recursive:true,force:true});}
}
for(const b of ['before','after']){
  const data=rows.filter(x=>x.build===b);
  for(const k of ['first','total','scores','books']){
    const a=data.map(r=>r[k]).sort((a,b)=>a-b);
    console.log(b,k,a.length,a[Math.ceil(a.length/2)-1],a.at(-1));
  }
}
fs.writeFileSync(out,JSON.stringify({hash:expected,rows},null,2)+'\n',{flag:'wx'});
