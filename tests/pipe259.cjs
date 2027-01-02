'use strict';
// Real process, stdin, timers, health checks and private disk. Date.now has
// one constant offset per worker. It keeps advancing when the child stalls.
// No network, market tapes, application settings or live account access.
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),assert=require('node:assert/strict');
const {spawn,execFileSync}=require('node:child_process'),{once}=require('node:events');
const {setTimeout:delay}=require('node:timers/promises');
const {base,day:oldDay}=require('./observer187.cjs'),{input,settings}=require('./premium232.cjs');
const {day,offset,enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..');
const control=path.resolve(process.argv[2]);
const sale=JSON.parse(execFileSync(process.execPath,[path.join(__dirname,'exit253.cjs'),'--json'])).trades[0];
const {t_out,exit_trigger_t,fill_exit,fill_out,unpriced,fees_rs,net_rs,capital_after,...buy}=sale;
const hz=5,n=211,enter=73,exit=164;
const t0=base+offset;
const pos={...buy,key:buy.key.replace(oldDay,day),expiry:day,t_in:t0+enter/hz,trigger_t:t0+(enter-3)/hz};
const sold={...sale,...pos,t_out:t0+exit/hz,exit_trigger_t:t0+exit/hz-.01};
function emit(i){
  const ended=i===n-1;
  const {s,packet}=input(i/hz,{price:i>=exit?94:i>=135?125:i>=113?107:100,f:0,
    extra:{champion:'conductor',pos:i>=enter&&i<exit?pos:null,trades:i>=exit?[sold]:[],
      ...(ended?{phase:'CLOSED',feed:'DONE'}:{})}});
  enrich(s,packet,150,i,hz);
  return 'anchors\t'+JSON.stringify(packet)+'\n'+(2+2*i)+'\t'+JSON.stringify(s)+'\n';
}
const lines=Array.from({length:n},(_,i)=>emit(i));
const books=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion','labContinuation','labProtection'];
// Test-only preload in the isolated receiver. Account for synchronous
// appends separately from replacement. Do not log publications or file names.
function trace(){
  const fs=require('node:fs'),rl=require('node:readline'),create=rl.createInterface;
  const rows=[];
  let current;
  for(const key of ['renameSync','appendFileSync','writeFileSync']){
    const real=fs[key];
    fs[key]=function(...args){
      if(!current)return real.apply(this,args);
      const t=performance.now(),field=key==='renameSync'?'swap':key==='appendFileSync'?'append':'write';
      // appendFileSync may itself call writeFileSync.
      const r=current;
      current=null;
      try{return real.apply(this,args);}
      finally{current=r;r[field]+=performance.now()-t;if(field==='append')r.appends++;}
    };
  }
  rl.createInterface=function(...args){
    const v=create.apply(this,args),emit=v.emit;
    v.emit=function(key,line,...extra){
      if(key!=='line'||line.startsWith('anchors\t'))return emit.call(this,key,line,...extra);
      const seq=Number(line.slice(0,line.indexOf('\t')));
      const t=performance.now();
      current={seq,append:0,appends:0,write:0,swap:0,started:Date.now()};
      try{return emit.call(this,key,line,...extra);}
      finally{current.ms=performance.now()-t;rows.push(current);current=null;}
    };
    return v;
  };
  process.on('exit',()=>fs.writeFileSync('trace.json',JSON.stringify(rows)));
}
async function run(build,dir){
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'pipe259-'));
  let child,done;
  try{
    const clock=path.join(disk,'time.cjs');
    const start=Date.now()+2600;
    fs.writeFileSync(clock,'const now=Date.now; Date.now=()=>now()+'+(t0*1000-start)+';\n('+trace.toString()+')();\n');
    const env={APEX_OBSERVER_NS:'123',APEX_GATEWAY_BUILD_ID:'abcd1234',APEX_SR_PAPER:JSON.stringify(settings)};
    for(const k of ['SystemRoot','WINDIR','TEMP','TMP','PATH'])if(process.env[k])env[k]=process.env[k];
    const script=path.join(dir,'apex/session_evidence.cjs');
    let log='',out='',err;
    child=spawn(process.execPath,['--max-old-space-size=96','--max-semi-space-size=16','-r',clock,script,disk,disk],
      {cwd:disk,windowsHide:true,env});
    done=once(child,'close');
    child.stdout.on('data',v=>out+=v);child.stderr.on('data',v=>log+=v);
    child.stdin.on('error',e=>err=e);
    console.log(build,'worker PID',child.pid);
    const late=[];let pressure=0;
    for(let i=0;i<n;i++){
      const scheduled=start+i*1000/hz;
      while(scheduled>Date.now())await delay(scheduled-Date.now());
      late.push(Date.now()-scheduled);
      if(err||child.exitCode!==null)throw err||Error('early exit '+log);
      if(!child.stdin.write(lines[i])){pressure++;await once(child.stdin,'drain');}
    }
    child.stdin.end();
    assert.equal((await done)[0],0,log);
    assert.equal(out,'');assert.ifError(err);
    const final=JSON.parse(fs.readFileSync(path.join(disk,'current.json'))),h=final.health;
    const ledger=fs.readFileSync(path.join(disk,'evolution-'+day+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
    const last=ledger.at(-1);
    assert.doesNotMatch(log,/observer failure|observation failed|encoder differs|encoder stopped|snapshot unavailable/i);
    assert.equal(h.sequence,2*n);
    assert.equal(last.kind,'finish');assert.equal(last.publications,n);assert.equal(last.breaks,0);
    assert.equal(final.srObserver.publications,n);
    for(const key of ['gaps','skipped','failures','ageRejected','inputRejected','reordered','detailFailures','snapshotFailures'])
      assert.equal(h[key],0,key);
    for(const b of books)assert.ok(final[b].ended&&!final[b].disabled,b);
    ledger.forEach((r,i)=>assert.equal(r.seq,i+1));
    const fills=[];
    for(const b of ['A0','B','C','D','apex_edge_base','apex_edge_test']){
      const rows=ledger.filter(r=>r.book===b&&r.kind==='account_buy');
      assert.equal(rows[0].qty,975);
      assert.ok(ledger.some(r=>r.book===b&&r.kind==='account_sell'));
      fills.push([b,rows.length,rows[0].qty]);
    }
    const summary=log.split('\n').find(x=>x.includes('work over'));
    assert.ok(summary,log);
    const traceRows=JSON.parse(fs.readFileSync(path.join(disk,'trace.json')));
    assert.equal(traceRows.length,n);
    traceRows.forEach((r,i)=>{
      assert.equal(r.seq,2*i+2);
      r.lag=r.started-t0*1000-i*1000/hz;
      r.publisher=late[i];delete r.started;
    });
    return {build,trace:traceRows,sent:n,accepted:last.publications,health:h,streams:books.length,pressure,
      peakPublisherLatenessMs:Math.max(...late),journalRows:ledger.length,fills,summary:summary.slice(summary.indexOf('work over'))};
  }finally{
    if(child&&child.exitCode===null){child.stdin.destroy();child.kill();await done.catch(()=>{});}
    fs.rmSync(disk,{recursive:true,force:true});
  }
}
(async()=>{
  const reports=[];
  const order=[['before',control],['after',root]];
  if(process.argv.includes('--reverse'))order.reverse();
  for(const [build,dir] of order){
    const v=await run(build,dir);reports.push(v);
    console.log(build,v.summary);
  }
  assert.deepStrictEqual(reports[0].fills,reports[1].fills);
  const dest=path.join(root,'docs/evidence259');
  fs.mkdirSync(dest,{recursive:true});
  fs.writeFileSync(path.join(dest,process.argv.includes('--reverse')?'pipe-reverse.json':'pipe.json'),JSON.stringify(reports,null,2)+'\n',{flag:'wx'});
})().catch(e=>{console.error(e);process.exitCode=1;});
