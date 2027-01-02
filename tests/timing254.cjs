'use strict';
// Paired worker timing on generated packets. In-memory pipe and clock,
// production observer and journal writes in a disposable directory.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {execFileSync}=require('node:child_process');
const {rig,base,day}=require('./observer187.cjs');
const {settings,input}=require('./premium232.cjs');
const receipt=JSON.parse(execFileSync(process.execPath,[path.join(__dirname,'exit253.cjs'),'--json'])).trades[0];
const {t_out,exit_trigger_t,fill_exit,fill_out,unpriced,fees_rs,net_rs,capital_after,...held}=receipt;
const books=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion','labContinuation','labProtection'];
const research257=process.argv.includes('--doc257'),profile257=process.argv.includes('--profile257');
const hz=research257?Number(process.argv[process.argv.indexOf('--doc257')+1]):1;
assert.ok([1,2,5].includes(hz));
const begin=-2120,enter=40*hz,sell=130*hz,total=232*hz,warmup=10*hz;
const position={...held,t_in:base+begin+enter/hz,trigger_t:base+begin+enter/hz-.7};
const exit={...receipt,...position,t_out:base+begin+sell/hz,exit_trigger_t:base+begin+sell/hz-.01};
const ms=x=>+x.toFixed(4);
const stats=values=>{
  const sorted=values.slice().sort((a,b)=>a-b);
  const p=q=>ms(sorted[Math.ceil(q*sorted.length)-1]);
  return {n:values.length,p50:p(.5),p95:p(.95),p99:p(.99),max:p(1),maxIndex:values.indexOf(sorted.at(-1))};
};
function generate(width){
  const eq=Array.from({length:50},(_,i)=>({sym:'S'+i,id:200+i,age_s:.3,wn:1,ltp:150+i}));
  const rest=Array.from({length:width-1},(_,i)=>({strike:25000+Math.floor((i+1)/2)*50,rr:i%2?'CE':'PE',id:i+3,
    bid:100,ask:100.25,ltp:100,age_s:.1,aqty:4000,bqty:4000,depth_age_s:.1,depth_bid:100,depth_bqty:4000}));
  return Array.from({length:total},(_,i)=>{
    const price=i>=sell?94:i>=110*hz?109:i>=95*hz?125:i>=72*hz?106:100;
    const {s,packet}=input(begin+i/hz,{price,f:i>=sell?-3:i>=110*hz?7:i>=95*hz?28:i>=72*hz?12:0,
      extra:{eq,champion:'conductor',pos:i>=enter&&i<sell?position:null,trades:i>=sell?[exit]:[],
        ...(i===total-1?{phase:'CLOSED',feed:'DONE'}:{})}});
    s.heroes.push(...rest);
    assert.equal(s.heroes.length,width);
    return {s,packet};
  });
}
function exercise(width,enabled,packets,reference){
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'apex-timing254-'));
  const journal=path.join(disk,'evolution-'+day+'.jsonl');
  let r;
  try{
    r=rig({disk,hrtime:profile257?()=>process.hrtime.bigint():null,env:{APEX_SR_PAPER:JSON.stringify(settings)}});
    const real=window.ApexLearning254,worker=[],body=[];
    assert.equal(typeof real?.create,'function');
    if(!enabled)delete window.ApexLearning254;
    else window.ApexLearning254={...real,create(...args){
      const instance=real.create(...args);
      return {...instance,step(...args){
        const started=performance.now(),rows=instance.step(...args);
        body.push(performance.now()-started);
        return rows;
      }};
    }};
    packets.forEach(({s,packet},i)=>{
      const started=performance.now();
      r.pipe.emit('line','anchors\t'+JSON.stringify(packet));
      r.send((i+1)*2,begin+i/hz,s);
      worker.push(performance.now()-started);
    });
    const snap=r.read(),h=snap.health,accepted=snap.srObserver.publications;
    assert.equal(accepted,total,JSON.stringify(r.err));
    for(const key of ['gaps','skipped','failures'])assert.equal(h[key],0,key+' '+JSON.stringify(r.err));
    for(const key of [...books,'opportunity','studies']){
      assert.ok(snap[key]?.ended&&!snap[key].disabled,key+' '+JSON.stringify(r.err));
    }
    assert.equal(snap.studies.exit.opened,1);
    const original=Object.fromEntries([...books,'opportunity','studies'].map(k=>[k,snap[k]]));
    if(reference)assert.deepEqual(original,reference,'Legacy state changed');
    assert.equal(fs.existsSync(journal),enabled,JSON.stringify(r.err));
    let evidence=null;
    if(enabled){
      const rows=fs.readFileSync(journal,'utf8').trim().split('\n').map(JSON.parse),last=rows.at(-1);
      assert.equal(body.length,total);
      assert.equal(rows[0].kind,'start');
      assert.equal(last.kind,'finish');
      rows.forEach((row,i)=>assert.equal(row.seq,i+1));
      assert.equal(last.publications,total);
      assert.ok(last.coverage.samples>0);
      assert.equal(last.coverage.missingBook,0);
      assert.equal(last.breaks,0);
      assert.ok(!last.accounts.partial&&last.accounts.ended);
      assert.equal(last.accounts.gaps,0);
      assert.equal(last.accounts.missingSource,0);
      assert.ok(last.branches.apex_edge?.ended);
      for(const k of ['A0','B','C','D','apex_edge_base','apex_edge_test']){
        const b=last.accounts.books[k]||last.branches.apex_edge.books[k];
        assert.ok(!b.invalid&&!b.holding&&!b.pending,JSON.stringify(b));
        assert.equal(b.trades,1);
        const purchase=rows.filter(e=>e.kind==='account_buy'&&e.book===k);
        assert.equal(purchase.length,1);
        assert.equal(purchase[0].qty,975);
        assert.equal(rows.filter(e=>e.kind==='account_sell'&&e.book===k).length,1);
      }
      const lead=rows.find(e=>e.kind==='idea'&&e.book==='lead'&&e.branch);
      assert.ok(lead);
      const path=rows.find(e=>e.kind==='path'&&e.id===lead.id);
      assert.equal(path.reason,'complete');
      assert.deepEqual(path.marks.map(m=>m.grid),Array.from({length:36},(_,i)=>i+1));
      evidence={rows:rows.length,bytes:fs.statSync(journal).size,closedAccounts:4,allInUnits:975,
        branchKeys:Object.keys(last.branches),closedBranches:2,marks:path.marks.length,
        samples:last.coverage.samples,breaks:last.breaks,method:rows[0].method};
    }
    const profile=arr=>({firstMs:ms(arr[0]),allMs:stats(arr),warmMs:stats(arr.slice(warmup)),
      holdingMs:stats(arr.slice(enter,sell))});
    let phases;
    if(profile257){
      r.stop();
      const maxIndex=worker.indexOf(Math.max(...worker.slice(warmup)),warmup);
      phases={slowestWarmIndex:maxIndex,workerMs:ms(worker[maxIndex]),
        learningAtSameIndexMs:enabled?ms(body[maxIndex]):null,
        observerTiming:r.err.filter(msg=>msg.includes("slowest publication")).map(msg=>msg.slice(msg.indexOf('work over')).trim())};
    }
    return {original,result:{width,enabled,phases,accepted,gaps:h.gaps,skipped:h.skipped,failures:h.failures,
      legacyBooksClosed:books.length,unchangedVsControl:true,worker:profile(worker),learning254:enabled?profile(body):null,evidence}};
  }finally{
    r?.stop();
    fs.rmSync(disk,{recursive:true,force:true});
  }
}
const report={kind:'generated worker timing',utc:new Date().toISOString(),node:process.version,
  command:research257?'node tests/timing254.cjs --doc257 '+hz+(profile257?' --profile257':''):'node tests/timing254.cjs --write',hz,order:['off','on','on','off'],total,warmup,enter,sell,
  notes:[hz+' generated publications per second. Last publication is terminal. No exchange or engine ticks.',
    'Worker includes generated pipe delivery, JSON serialization and synchronous temporary-disk writes. Initialization excluded.',
    'Control removes ApexLearning254 after startup. Study measures its step only, excluding external journal writes.',
    'Times in milliseconds. Warm excludes first ten. Peak indices are zero-based within each slice.'],runs:[]};
for(const width of [8,150]){
  const packets=generate(width);
  let reference;
  for(const enabled of [false,true,true,false]){
    const {original,result}=exercise(width,enabled,packets,reference);
    reference??=original;
    report.runs.push(result);
    console.log('PASS',width,enabled?'enabled':'control',result.accepted,'worker p95/max',result.worker.warmMs.p95,
      result.worker.warmMs.max,'study p95/max',result.learning254?.warmMs.p95??'-',result.learning254?.warmMs.max??'-');
    if(process.env.CODEX_ACTIVITY_FILE){
      const file=process.env.CODEX_ACTIVITY_FILE;
      fs.writeFileSync(file+'.tmp',JSON.stringify({stage:'Generated observer checks',completed:report.runs.length,total:8}));
      fs.renameSync(file+'.tmp',file);
    }
  }
}
if(research257||process.argv.includes('--write')){
  const out=path.join(__dirname,research257?'../docs/evidence257':'../docs/evidence254');
  fs.mkdirSync(out,{recursive:true});
  fs.writeFileSync(path.join(out,profile257?'profile-'+hz+'hz.json':research257?'timing-'+hz+'hz.json':'timing.json'),JSON.stringify(report,null,2)+'\n');
}
