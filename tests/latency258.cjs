'use strict';
// Two complete worker versions, identical generated market packets, no historical inputs.
// Only the test copy of the worker gains a hook to capture existing stage timestamps.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {PerformanceObserver}=require('node:perf_hooks');
const {setImmediate:yieldLoop,setTimeout:wait}=require('node:timers/promises');
const {execFileSync}=require('node:child_process');
const rich=require('./rich258.cjs');
const enriched=process.argv[4]?.endsWith('r')??false;
const {base:oldBase,day:oldDay}=require('./observer187.cjs'),{settings,input}=require('./premium232.cjs');
const root=path.resolve(__dirname,'..'),control=path.resolve(process.argv[2]);
const out=process.argv[3],workloads=process.argv.slice(4);
assert.ok(out&&/^[a-z0-9_-]+$/i.test(out)&&workloads.length);
const receipt=JSON.parse(execFileSync(process.execPath,[path.join(__dirname,'exit253.cjs'),'--json'])).trades[0];
const base=oldBase+(enriched?rich.offset:0),day=enriched?rich.day:oldDay;
if(enriched){receipt.expiry=day;receipt.key=receipt.key.replace(oldDay,day);}
const {t_out,exit_trigger_t,fill_exit,fill_out,unpriced,fees_rs,net_rs,capital_after,...held}=receipt;
const begin=-2120,enter=40,sell=130;
const position={...held,t_in:base+begin+enter,trigger_t:base+begin+enter-.7};
const exit={...receipt,...position,t_out:base+begin+sell,exit_trigger_t:base+begin+sell-.01};
const books=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion','labContinuation','labProtection'];
const ms=x=>+x.toFixed(4), now=()=>performance.now();
const stats=values=>{
  const sorted=values.slice().sort((a,b)=>a-b),n=sorted.length;
  const p=q=>ms(sorted[Math.ceil(q*n)-1]);
  return n?{n,p50:p(.5),p95:p(.95),p99:p(.99),max:p(1),over20:values.filter(t=>t>20).length,
    over40:values.filter(t=>t>40).length,over100:values.filter(t=>t>100).length}:null;
};
let sink=17;
function fixed(){
  let x=sink;
  const start=now();
  for(let i=0;i<16000;i++)x=Math.imul(x,1664525)+1013904223|0;
  sink=x;
  return ms((now()-start)*1000);
}
function packets(width,hz,seconds){
  const eq=Array.from({length:50},(_,i)=>({sym:'S'+i,id:200+i,age_s:.3,wn:1,ltp:150+i}));
  const rest=Array.from({length:width-1},(_,i)=>({strike:25000+Math.floor((i+1)/2)*50,rr:i%2?'CE':'PE',id:i+3,
    bid:100,ask:100.25,ltp:100,age_s:.1,aqty:4000,bqty:4000,depth_age_s:.1,depth_bid:100,depth_bqty:4000}));
  return Array.from({length:seconds*hz},(_,i)=>{
    const v=i/hz,price=v>=sell?94:v>=110?109:v>=95?125:v>=72?106:100;
    const {s,packet}=input(begin+v,{price,f:v>=sell?-3:v>=110?7:v>=95?28:v>=72?12:0,
      extra:{eq,champion:'conductor',pos:v>=enter&&v<sell?position:null,trades:v>=sell?[exit]:[],
        ...(i===seconds*hz-1?{phase:'CLOSED',feed:'DONE'}:{})}});
    if(enriched)rich.enrich(s,packet,width,i,hz);else s.heroes.push(...rest);
    assert.equal(s.heroes.length,width);
    return {at:s.published_s,side:'anchors\t'+JSON.stringify(packet),line:(2*i+2)+'\t'+JSON.stringify(s)};
  });
}
async function run(build,width,hz,pace,frames,reference){
  const folder=build==='before'?control:root;
  const {rig}=require(path.join(folder,'tests/observer187.cjs'));
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'observer258-'));
  const script=path.join(disk,'instrumented.cjs');
  const source=fs.readFileSync(path.join(folder,'apex/session_evidence.cjs'),'utf8');
  const marker='win.observerInputs=null;account(tm,line);';
  assert.ok(source.includes(marker));
  fs.writeFileSync(script,source.replace(marker,marker+'global.__times258=tm;'));
  const gc=[],watch=new PerformanceObserver(events=>{
    for(const e of events.getEntries())gc.push([e.startTime,e.startTime+e.duration]);
  });
  watch.observe({entryTypes:['gc']});
  let r;
  try{
    r=rig({script,disk,env:{APEX_SR_PAPER:JSON.stringify(settings)},hrtime:()=>process.hrtime.bigint()});
    const framesMs=[];
    const real=window.ApexLearning254;
    let labMs=0,newRows=0,steps=0;
    window.ApexLearning254={...real,create(...args){
      const lab=real.create(...args);
      return {...lab,step(...args){
        const a=now(),rows=lab.step(...args);
        labMs=now()-a;newRows=rows.length;steps++;return rows;
      }};
    }};
    const start=now();
    for(let i=0;i<frames.length;i++){
      const packet=frames[i];
      if(pace){
        const delay=start+i*pace-now();
        if(delay>0)await wait(delay);
      }else if(i%32===0)await yieldLoop();
      const cpu=process.threadCpuUsage?.(),pre=fixed();
      r.now=packet.at;
      const a=now();
      r.pipe.emit('line',packet.side);
      r.pipe.emit('line',packet.line);
      const b=now(),tm=global.__times258;
      const post=fixed(),used=process.threadCpuUsage?.(cpu);
      const delta=(j,k)=>tm[j]&&tm[k]?ms(tm[k]-tm[j]):0;
      framesMs.push({i,at:a,until:b,elapsed:ms(b-a),lag:pace?ms(Math.max(0,b-start-i*pace)):null,
        pre,post,thread:used?(used.user+used.system)/1000:null,
        parse:delta(0,1),files:delta(1,2),calc:delta(2,3),sample:delta(3,4),row:delta(4,5),
        encode:delta(7,8),write:delta(8,9),swap:delta(9,10),lab:ms(labMs),newRows,
        pack:tm.packEnd?ms(tm.packEnd-tm[7]):null,serialize:tm.packEnd?ms(tm[8]-tm.packEnd):null,
        scores:tm.scoreEnd?ms(tm.scoreEnd-tm.scoreStart):null,books:tm.booksEnd?ms(tm.booksEnd-tm.scoreEnd):null,
        record:tm.recordEnd?ms(tm.recordEnd-tm.booksEnd):null});
    }
    await yieldLoop();await yieldLoop();
    const snap=r.read(),h=snap.health;
    r.stop();
    if(build==='after'&&width>=100){
      assert.match(r.err.join(' '),/books include learning [0-9.]+ ms/);
      assert.match(r.err.join(' '),/pack\/serialize [0-9.]+\/[0-9.]+/);
    }
    assert.equal(steps,frames.length);
    assert.equal(snap.srObserver.publications,frames.length);
    for(const k of ['skipped','failures','gaps','ageRejected','inputRejected','reordered'])assert.equal(h[k],0,k);
    for(const k of [...books,'opportunity','studies'])assert.ok(snap[k].ended&&!snap[k].disabled,k);
    assert.doesNotMatch(r.err.join(' '),/snapshot encoder (differs|stopped)|Evolution observation failed/);
    const journal=fs.readFileSync(path.join(disk,'evolution-'+day+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
    journal.forEach((e,i)=>assert.equal(e.seq,i+1));
    const last=journal.at(-1);
    assert.equal(last.kind,'finish');
    assert.equal(last.publications,frames.length);
    for(const book of ['A0','B','C','D','apex_edge_base','apex_edge_test']){
      const buys=journal.filter(e=>e.book===book&&e.kind==='account_buy');
      assert.equal(buys.length,1);assert.equal(buys[0].qty,975);
      assert.equal(journal.filter(e=>e.book===book&&e.kind==='account_sell').length,1);
    }
    assert.equal(journal[0].kind,'start');assert.equal(last.breaks,0);
    assert.equal(last.coverage.missingBook,0);assert.ok(last.coverage.samples>0);
    assert.ok(last.accounts.ended&&last.branches.apex_edge.ended);
    assert.equal(snap.studies.exit.opened,1);
    for(const book of Object.values({...last.accounts.books,...last.branches.apex_edge.books})){
      assert.ok(!book.invalid&&!book.holding&&!book.pending);assert.equal(book.trades,1);
    }
    const lead=journal.find(e=>e.kind==='idea'&&e.book==='lead'&&e.branch);
    const pathRow=journal.find(e=>e.kind==='path'&&e.id===lead.id);
    assert.equal(pathRow.reason,'complete');
    assert.deepEqual(pathRow.marks.map(m=>m.grid),Array.from({length:36},(_,i)=>i+1));
    assert.equal(last.accounts.gaps,0);assert.equal(last.accounts.partial,false);
    assert.equal(last.accounts.missingSource,0);
    const payload=Object.fromEntries(books.map(k=>[k,snap[k]]));
    payload.accounts=last.accounts;
    payload.branches=last.branches;
    if(reference)assert.deepStrictEqual(payload,reference);
    const warm=framesMs.slice(10*hz);
    for(const f of framesMs){
      f.gc=ms(gc.reduce((sum,[a,b])=>sum+Math.max(0,Math.min(b,f.until)-Math.max(a,f.at)),0));
      delete f.at;delete f.until;
    }
    const stages={};
    for(const key of ['parse','files','calc','sample','row','encode','pack','serialize','write','swap','scores','books','record','lab','pre','post','gc']){
      stages[key]=stats(warm.map(r=>r[key]).filter(x=>x!=null&&x>0));
    }
    const peak=warm.slice().sort((a,b)=>b.elapsed-a.elapsed);
    const result={build,width,hz,pace,enriched,accepted:steps,
      full:stats(warm.filter(f=>f.encode>0).map(f=>f.elapsed)),subsecond:stats(warm.filter(f=>!f.encode).map(f=>f.elapsed)),
      records:journal.length,marks:pathRow.marks.length,qty:975,coverage:last.coverage.samples,breaks:last.breaks,snapshots:framesMs.filter(x=>x.encode>0).length,failures:h.failures,gaps:h.gaps,skipped:h.skipped,
      first:framesMs[0],entry:framesMs[enter*hz],warm:stats(warm.map(r=>r.elapsed)),held:stats(framesMs.slice(enter*hz,sell*hz).map(r=>r.elapsed)),
      fixedProbeUs:stats(warm.flatMap(f=>[f.pre,f.post])),stages,worst:peak.slice(0,5),
      // Preserve matched frame diagnostics, even for a slow frame outside the top five.
      columns:Object.keys(framesMs[0]),frames:framesMs.map(f=>Object.values(f)),latency:framesMs.map(f=>f.elapsed),lag:pace?stats(warm.map(f=>f.lag)):null};
    return {payload,result};
  }finally{
    watch.disconnect();r?.stop();delete global.__times258;fs.rmSync(disk,{recursive:true,force:true});
  }
}
module.exports={packets,settings,books,stats,now,ms,fixed,day,root,control,enter,sell,enriched};
if(require.main===module)(async()=>{
  for(let j=0;j<80;j++)fixed();
  const child=process.env.APEX_258_BUILD;
  if(child==='before'||child==='after'){
    const [width,hz,pace=0,seconds=232]=workloads[0].replace(/r$/,'').split('@').map(Number);
    const results=await run(child,width,hz,pace,packets(width,hz,seconds));
    process.stdout.write(JSON.stringify(results));return;
  }
  const report={scope:'Generated publications only. Paired run on disk. No historical input or live engine.',
    node:process.version,flags:process.execArgv,utc:new Date().toISOString(),workloads,
    notes:['elapsed is incoming generated anchors plus already serialized state to end of observer callback',
      'All stage values in ms except fixed 16000 multiply probe pre/post in microseconds. Windows CPU accounting has coarse resolution.',
      'The first ten logical seconds are excluded from warm metrics and retained in latency. Stage quantiles use only positive observed durations.',
      'A fixed period in milliseconds between emissions is optional. When 0, no artificial delay. Real-time feed delivery is untested.'],runs:[]};
  for(const spec of workloads){
    let ref;
    const order=process.env.APEX_258_REVERSE?['after','before','before','after']:['before','after','after','before'];
    for(const build of order){
      const {payload,result}=JSON.parse(execFileSync(process.execPath,[...process.execArgv,__filename,control,out,spec],
        {env:{...process.env,APEX_258_BUILD:build},windowsHide:true,maxBuffer:8*1024*1024}));
      const {width,hz}=result;
      if(ref)assert.deepStrictEqual(payload,ref);else ref=payload;
      report.runs.push(result);
      console.log(width,hz,build,JSON.stringify(result.warm));
    }
  }
  const dir=path.join(root,'docs/evidence258');
  fs.mkdirSync(dir,{recursive:true});
  fs.writeFileSync(path.join(dir,out+'.json'),JSON.stringify(report,null,2)+'\n');
})().catch(e=>{console.error(e);process.exitCode=1;});
