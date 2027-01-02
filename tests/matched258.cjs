'use strict';
// Within-frame comparison. Two sets of modules and separate output folders.
// Alternate first mover by frame and logical second. The short interval
// between the two callbacks reduces bias from oscillating host performance.
// The two workers share a V8 process in this diagnostic, including its GC.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {setImmediate:idle}=require('node:timers/promises');
const {packets,settings,books,stats,now,ms,fixed,day,root,control,enter,sell,enriched}=require('./latency258.cjs');
const rawNow=Date.now;
function open(folder,build,disk){
  const {rig}=require(path.join(folder,'tests/observer187.cjs'));
  fs.mkdirSync(disk);
  const r=rig({disk,env:{APEX_SR_PAPER:JSON.stringify(settings)},hrtime:()=>process.hrtime.bigint()});
  const win=global.window,clock=Date.now;
  const real=win.ApexLearning254;
  let n=0;
  win.ApexLearning254={...real,create(...args){
    const x=real.create(...args);
    return {...x,step(...a){const rows=x.step(...a);n++;return rows;}};
  }};
  const activate=()=>{global.window=win;Date.now=clock;};
  return {build,disk,r,activate,steps:()=>n};
}
async function trial(width,hz,seconds,reverse){
  const frames=packets(width,hz,seconds);
  const temp=fs.mkdtempSync(path.join(os.tmpdir(),'matched258-'));
  const both=[];
  try{
    for(const [folder,name] of [[control,'before'],[root,'after']]){
      Date.now=rawNow;both.push(open(folder,name,path.join(temp,name)));
    }
    const rows=[];let changes=0,heldUpdates=0,prev;
    for(let i=0;i<frames.length;i++){
      if(i%16===0)await idle();
      const p=frames[i],j=((i+(hz%2===0?Math.floor(i/hz):0))&1)^Number(reverse);
      const item={i,first:both[j].build};
      for(const x of [both[j],both[1-j]]){
        x.activate();x.r.now=p.at;
        const pre=fixed(),a=now();
        x.r.pipe.emit('line',p.side);x.r.pipe.emit('line',p.line);
        const msHere=ms(now()-a),post=fixed();
        item[x.build]=msHere;item[x.build+'Probe']=[pre,post];
      }
      const [a,b]=both.map(x=>fs.readFileSync(x.r.snap));
      assert.ok(a.equals(b),'Snapshot bytes differ at packet '+i);
      if(!prev||!b.equals(prev)){
        changes++;prev=b;
        const v=JSON.parse(b);
        assert.equal(v.health.sequence,2*(i+1));
        if(i>=enter*hz&&i<sell*hz){
          heldUpdates++;assert.equal(v.held.qty,975);
        }
      }
      rows.push(item);
    }
    const end=both.map(x=>{
      x.activate();x.r.stop();
      const v=x.r.read(),h=v.health;
      assert.equal(x.steps(),frames.length);
      assert.equal(v.srObserver.publications,frames.length);
      for(const k of ['gaps','failures','skipped','ageRejected','reordered','inputRejected','snapshotFailures'])assert.equal(h[k],0);
      for(const b of [...books,'opportunity','studies'])assert.ok(v[b].ended&&!v[b].disabled,b);
      assert.doesNotMatch(x.r.err.join(' '),/encoder differs|encoder stopped|observation failed/i);
      const journal=fs.readFileSync(path.join(x.disk,'evolution-'+day+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
      journal.forEach((r,i)=>assert.equal(r.seq,i+1));
      const last=journal.at(-1);
      assert.equal(last.kind,'finish');assert.equal(last.publications,frames.length);
      assert.equal(last.breaks,0);assert.equal(last.coverage.missingBook,0);
      assert.ok(last.accounts.ended&&!last.accounts.partial&&last.branches.apex_edge.ended);
      const lead=journal.find(e=>e.kind==='idea'&&e.book==='lead'&&e.branch);
      assert.deepEqual(journal.find(e=>e.kind==='path'&&e.id===lead.id).marks.map(m=>m.grid),Array.from({length:36},(_,i)=>i+1));
      for(const b of ['A0','B','C','D','apex_edge_base','apex_edge_test']){
        const bought=journal.filter(r=>r.book===b&&r.kind==='account_buy');
        assert.equal(bought[0].qty,975);assert.equal(bought.length,1);
        assert.equal(journal.filter(r=>r.book===b&&r.kind==='account_sell').length,1);
      }
      // Fingerprint parity checked independently by parity258. All other
      // fields in every evolution receipt must agree, in order.
      return journal.map(({method,...rest})=>rest);
    });
    assert.deepStrictEqual(end[0],end[1]);
    const w=rows.slice(10*hz),before=stats(w.map(v=>v.before)),after=stats(w.map(v=>v.after));
    const diff=w.map(v=>v.after-v.before);
    console.log(width,hz,enriched?'depth':'original',JSON.stringify({before,after,matchedDelta:stats(diff).p50}));
    return {width,hz,enriched,reverse,accepted:rows.length,changes,heldUpdates,ledger:end[0].length,
      before,after,paired:stats(diff),faster:diff.filter(x=>x<0).length,rows};
  }finally{
    for(const x of both){x.activate();x.r.stop();}
    Date.now=rawNow;
    fs.rmSync(temp,{recursive:true,force:true});
  }
}
(async()=>{
  for(let i=0;i<80;i++)fixed();
  const workloads=process.argv.slice(4),runs=[];
  for(const spec of workloads){
    assert.equal(spec.endsWith('r'),enriched,'Group depth and minimal workloads separately');
    const [width,hz,reverse=0]=spec.replace(/r$/,'').split('@').map(Number);
    runs.push(await trial(width,hz,232,reverse));
  }
  const file=process.argv[3];assert.match(file,/^[a-z0-9_-]+$/);
  fs.mkdirSync(path.join(root,'docs/evidence258'),{recursive:true});
  fs.writeFileSync(path.join(root,'docs/evidence258',file+'.json'),JSON.stringify({node:process.version,workloads,runs})+'\n');
})().catch(e=>{console.error(e);process.exitCode=1;});
