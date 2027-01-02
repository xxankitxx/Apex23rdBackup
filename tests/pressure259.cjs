'use strict';
// Generated input only. Keep the two independent module graphs for byte parity.
// --same runs two copies of the frozen control. --load adds one test-only CPU
// thread. Alternate first mover even when the logical second has even width.
// No synthetic clock, busy loop or hook is installed on the live worker.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const assert=require('node:assert/strict'),crypto=require('node:crypto');
const {PerformanceObserver}=require('node:perf_hooks');
const {Worker}=require('node:worker_threads');
const {once}=require('node:events');
const {setImmediate:idle}=require('node:timers/promises');
const {packets,settings,books,stats,now,ms,fixed,day,root,control,enter,sell,enriched}=require('./latency258.cjs');
const rawNow=Date.now,same=process.argv.includes('--same'),load=process.argv.includes('--load');
const dir=path.join(root,'docs/evidence259'),packed=process.argv.includes('--packed');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
function open(folder,name,disk){
  fs.mkdirSync(disk);
  const code=fs.readFileSync(path.join(folder,'apex/session_evidence.cjs'),'utf8');
  const marker='win.observerInputs=null;account(tm,line);';
  assert.equal(code.split(marker).length,2);
  const script=path.join(disk,'private.cjs');
  fs.writeFileSync(script,code.replace(marker,marker+'global.__at259=tm;'));
  const {rig}=require(path.join(folder,'tests/observer187.cjs'));
  const r=rig({script,disk,env:{APEX_SR_PAPER:JSON.stringify(settings)},hrtime:()=>process.hrtime.bigint()});
  const win=global.window,clock=Date.now;
  return {name,disk,r,activate(){global.window=win;Date.now=clock;}};
}
function send(x,p){
  x.activate();x.r.now=p.at;global.__at259=null;
  const pre=fixed(),cpu=process.threadCpuUsage?.(),a=now();
  x.r.pipe.emit('line',p.side);x.r.pipe.emit('line',p.line);
  const b=now(),used=process.threadCpuUsage?.(cpu),post=fixed(),t=global.__at259;
  assert.ok(t&&t[2]);
  const span=(a,b)=>a&&b?ms(b-a):null,part=(a,b)=>span(t[a],t[b]);
  return {elapsed:ms(b-a),pre,post,cpu:used?(used.user+used.system)/1000:null,
    parse:part(0,1),files:part(1,2),calc:part(2,3),sample:part(3,4),row:part(4,5),snapshot:part(5,6),
    scores:span(t.scoreStart,t.scoreEnd),books:span(t.scoreEnd,t.booksEnd),learn:span(t.learnStart,t.learnEnd),
    record:span(t.booksEnd,t.recordEnd),pack:span(t[7],t.packEnd),serialize:span(t.packEnd,t[8]),
    write:part(8,9),swap:part(9,10),a,b};
}
async function trial(spec){
  const [width,hz,reverse=0]=spec.replace(/r$/,'').split('@').map(Number);
  assert.equal(spec.endsWith('r'),enriched);
  const frames=packets(width,hz,232);
  // The generated text alone can occupy tens of MB in a 96 MB old
  // generation. Keep those future lines outside V8 in the sensitivity test.
  // No collection, pacing, omission or yield is inserted inside a callback.
  let heap;
  if(packed){
    assert.ok(global.gc,'use --expose-gc --packed');
    global.gc();
    const start=process.memoryUsage().heapUsed;
    for(let n=0;n<frames.length;n++){
      const p=frames[n],side=Buffer.from(p.side),line=Buffer.from(p.line);
      assert.equal(side.toString(),p.side);assert.equal(line.toString(),p.line);
      frames[n]={at:p.at,side,line};
    }
    global.gc();
    heap={withStrings:start,withBuffers:process.memoryUsage().heapUsed};
  }
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'pressure259-'));
  const both=[],rows=[],events=[];
  const gc=new PerformanceObserver(list=>{
    for(const e of list.getEntries())events.push([e.startTime,e.startTime+e.duration]);
  });
  let previous,changes=0,held=0;
  try{
    for(const [folder,name] of [[control,'before'],[same?control:root,'after']]){
      Date.now=rawNow;both.push(open(folder,name,path.join(disk,name)));
    }
    gc.observe({entryTypes:['gc']});
    for(let i=0;i<frames.length;i++){
      if(i%16===0)await idle();
      const j=((i+(hz%2===0?Math.floor(i/hz):0))&1)^reverse;
      const item={i,first:both[j].name};
      const raw=frames[i],p=packed?{at:raw.at,side:raw.side.toString(),line:raw.line.toString()}:raw;
      for(const x of [both[j],both[1-j]])item[x.name]=send(x,p);
      const [a,b]=both.map(x=>fs.readFileSync(x.r.snap));
      assert.ok(a.equals(b),'Snapshot mismatch at '+i);
      if(!previous||!b.equals(previous)){
        changes++;previous=b;
        const v=JSON.parse(b);
        assert.equal(v.health.sequence,2*(i+1));
        if(i>=enter*hz&&i<sell*hz){held++;assert.equal(v.held.qty,975);}
      }
      rows.push(item);
    }
    await idle();await idle();
    for(const row of rows)for(const x of [row.before,row.after]){
      x.gc=ms(events.reduce((acc,[a,b])=>acc+Math.max(0,Math.min(b,x.b)-Math.max(a,x.a)),0));
      delete x.a;delete x.b;
    }
    const methods=[],ledgers=both.map(x=>{
      x.activate();x.r.stop();
      const v=x.r.read(),h=v.health;
      assert.equal(v.srObserver.publications,frames.length);
      for(const k of ['gaps','skipped','failures','ageRejected','reordered','inputRejected','snapshotFailures','detailFailures'])assert.equal(h[k],0,k);
      for(const b of [...books,'opportunity','studies'])assert.ok(v[b].ended&&!v[b].disabled,b);
      assert.doesNotMatch(x.r.err.join(' '),/encoder differs|encoder stopped|observation failed/i);
      const events=fs.readFileSync(path.join(x.disk,'evolution-'+day+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
      events.forEach((e,i)=>assert.equal(e.seq,i+1));
      methods.push(events[0].method);
      const last=events.at(-1);
      assert.equal(last.kind,'finish');assert.equal(last.publications,frames.length);
      assert.equal(last.breaks,0);assert.equal(last.coverage.missingBook,0);
      assert.ok(last.accounts.ended&&!last.accounts.partial&&last.branches.apex_edge.ended);
      const lead=events.find(e=>e.kind==='idea'&&e.book==='lead'&&e.branch);
      assert.deepEqual(events.find(e=>e.kind==='path'&&e.id===lead.id).marks.map(m=>m.grid),Array.from({length:36},(_,i)=>i+1));
      for(const b of ['A0','B','C','D','apex_edge_base','apex_edge_test']){
        const buys=events.filter(r=>r.book===b&&r.kind==='account_buy');
        assert.equal(buys.length,1);assert.equal(buys[0].qty,975);
        assert.equal(events.filter(r=>r.book===b&&r.kind==='account_sell').length,1);
      }
      return events.map(({method,...rest})=>rest);
    });
    assert.deepStrictEqual(ledgers[0],ledgers[1]);
    if(same)assert.equal(methods[0],methods[1]);
    const v={spec,width,hz,reverse,enriched,heap,accepted:rows.length,changes,held,ledger:ledgers[0].length,
      methods,hash:sha(JSON.stringify(ledgers[0]))};
    for(const build of ['before','after']){
      const warm=rows.slice(10*hz).map(r=>r[build].elapsed);
      const peak=warm.indexOf(Math.max(...warm))+10*hz;
      v[build]={...stats(warm),peak};
    }
    console.log(spec,'ms p95, max, index',...[v.before,v.after].map(r=>[r.p95,r.max,r.peak]));
    return {...v,rows};
  }finally{
    gc.disconnect();
    for(const x of both){x.activate();x.r.stop();}
    Date.now=rawNow;delete global.__at259;fs.rmSync(disk,{recursive:true,force:true});
  }
}
(async()=>{
  const name=process.argv[3];assert.match(name,/^[a-z0-9_-]+$/i);
  const stop=new Int32Array(new SharedArrayBuffer(4));
  let burner;
  const runs=[],utc=new Date().toISOString();
  try{
    if(load){
      burner=new Worker("const {parentPort,workerData}=require('node:worker_threads');"+
        "let a=123;parentPort.postMessage('ready');while(!Atomics.load(workerData,0)){"+
        "for(let j=0;j<16000;j++)a=Math.imul(a,1664525)+1013904223|0;}parentPort.postMessage(a);",
        {eval:true,workerData:stop});
      await once(burner,'message');
    }
    for(let j=0;j<80;j++)fixed();
    for(const spec of process.argv.slice(4).filter(v=>!v.startsWith('--'))){
      runs.push(await trial(spec));
      fs.mkdirSync(dir,{recursive:true});
      fs.writeFileSync(path.join(dir,name+'.json'),JSON.stringify({utc,node:process.version,flags:process.execArgv,same,load,packed,runs})+'\n');
    }
  }finally{
    if(burner){const end=once(burner,'exit');Atomics.store(stop,0,1);await end;}
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
