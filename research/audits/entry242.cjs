'use strict';
// Generated 4 Hz timestamps at accelerated delivery. One fresh Node per fill.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const sha=()=>require('node:crypto').createHash('sha256');
const [base,disk,src]=process.argv.slice(2);
const text=fs.readFileSync(path.join(__dirname,'observer_trace235.cjs'),'utf8');
const inject=new Function('assert',text.slice(text.indexOf('function inject(text)'),text.indexOf('async function measure'))+'return inject;')(assert);
const script=path.join(disk,'timed.cjs');
fs.writeFileSync(script,inject(fs.readFileSync(path.join(base,'apex/session_evidence.cjs'),'utf8').replace(/\r\n/g,'\n')));
const r=require(path.join(base,'tests/observer187.cjs')).rig({script,disk,env:{APEX_SR_PAPER:process.env.APEX_SR_PAPER},hrtime:process.hrtime.bigint});
const data=JSON.parse(fs.readFileSync(src,'utf8')),logs=sha(),account=sha(),snap=sha(),phase={};
let last,elapsed;
global.__phase=k=>{const now=performance.now();phase[k]=now-last;last=now;};
try{
  for(const [seq,p,a] of data.packets){
    r.now=JSON.parse(p).published_s+.2;
    if(a)r.pipe.emit('line','anchors\t'+a);
    if(seq===28)for(const k in phase)delete phase[k];
    const line=seq+'\t'+p,begin=last=performance.now();
    r.pipe.emit('line',line);
    if(seq===28){
      elapsed=performance.now()-begin;
      break;
    }
  }
  const s=r.read();
  assert.equal(s.at,r.now-.2);
  for(const k of data.books){
    assert.equal(s[k].at,s.at);
    assert(!s[k].disabled);
    account.update(JSON.stringify(s[k]));
  }
  assert.equal(s.srObserver.publications,14);
  for(const k of ['gapCount','publicationGaps','guardCount','rejected'])assert.equal(s.srObserver[k],0);
  for(const k of ['gaps','ageRejected','inputRejected','reordered','seqResets','failures','snapshotFailures','detailFailures'])assert.equal(s.health[k],0);
  snap.update(fs.readFileSync(r.snap));
}finally{r.stop();}
const build=sha();
for(const k of ['levels','stocks','flows','model','research'])
  build.update(k+'\0'+fs.readFileSync(path.join(base,'apex/static/insight-'+k+'.js'),'utf8').replace(/\r\n/g,'\n')+'\0');
const version=build.digest('hex').slice(0,24);
const rows=fs.readFileSync(path.join(disk,data.day+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
const stages=rows.flatMap(x=>(x.vectors||[]).filter(y=>!y.missing).map(y=>y.stage));
for(const k of ['before','signal','fill'])assert(stages.includes(k),k);
for(const row of rows){
  assert.equal(row.scoreBuild,version);
  delete row.scoreBuild;
  logs.update(JSON.stringify(row)+'\n');
}
const report=r.err.find(s=>s.includes('work over'));
const compact=v=>+v.toFixed(4);
console.log(JSON.stringify({elapsed:compact(elapsed),phase:Object.fromEntries(Object.entries(phase).map(([k,v])=>[k,compact(v)])),
  report:report.slice(report.indexOf('work over')),version,proof:{logs:logs.digest('hex'),account:account.digest('hex'),snapshot:snap.digest('hex'),stages}}));
