'use strict';
// Offline observer integration. Only generated events and disposable private directories.
const assert=require('node:assert/strict');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const {rig,base,day}=require('./observer187.cjs');
const {settings,input}=require('./premium232.cjs');
const receipt=JSON.parse(execFileSync(process.execPath,[path.join(__dirname,'exit253.cjs'),'--json']));
const closed=receipt.trades[0];
const {t_out,exit_trigger_t,fill_exit,fill_out,unpriced,fees_rs,net_rs,capital_after,...held}=closed;
const environment={APEX_SR_PAPER:JSON.stringify(settings)};
function session(task){
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'apex-253-'));
  const r=rig({disk,env:environment});
  const file=path.join(disk,'decisions-'+day+'.jsonl');
  let seq=0;
  function send(i,opts={}){
    const {s,packet}=input(i,{f:opts.f??0,price:opts.price??100,extra:opts.extra||{}});
    if(opts.bids){
      packet.anchors.context.depth['25000|CE'].bids=opts.bids;
      s.heroes[0].bqty=s.heroes[0].depth_bqty=opts.bids[0][1];
    }
    r.pipe.emit('line','anchors\t'+JSON.stringify(packet));
    r.send(seq+=opts.skip?4:2,i,s);
  }
  try{return task({r,send,file,read:()=>fs.readFileSync(file,'utf8').trim().split('\n').map(JSON.parse)});}
  finally{r.stop();fs.rmSync(disk,{recursive:true,force:true});}
}
function exercise(mode){
  return session(({r,send,read,file})=>{
    if(mode==='damaged')fs.writeFileSync(file,'{"partial":true}');
    send(-1);
    const pos={pos:held};
    send(0,{extra:pos});
    send(1,{extra:pos,price:115,f:30});
    if(mode==='restart')r.start();
    send(2,{extra:pos,price:108,f:8,skip:mode==='gap'});
    send(3,{extra:pos,price:105,f:4,bids:[[105,130],[104,500],[103,600]]});
    send(4,{extra:pos,price:117,f:12});
    send(5,{extra:{trades:[closed]},price:94,f:12});
    send(5.5,{extra:{trades:[closed],phase:'CAS-ENTRY'},price:94,f:12});   // the real day passes through the auction
    send(6,{extra:{trades:[closed],phase:'CLOSED',feed:'DONE'}});
    const v=r.read();
    assert.ok(v.opportunity?.ended,JSON.stringify(r.err));
    assert.equal(v.health.failures,0);
    for(const key of ['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion','labContinuation','labProtection']){
      assert.ok(v[key]?.ended&&!v[key].disabled,key+' '+JSON.stringify(r.err));
    }
    if(mode==='damaged'){
      assert.equal(v.studies?.disabled,true);
      assert.equal(fs.readFileSync(file,'utf8'),'{"partial":true}');
      return;
    }
    const rows=read(),x=v.studies;
    assert.ok(x?.ended,JSON.stringify(r.err));
    assert.equal(x.trial,false);
    assert.equal(x.exit.opened,1);
    assert.equal(x.exit.matched,mode==='clean'?1:0);
    assert.equal(x.exit.unknown,mode==='clean'?0:1);
    assert.equal(x.partial,mode==='restart');
    assert.equal(x.broken,mode==='gap'?1:0);
    assert.equal(rows[0].kind,'start');
    assert.equal(rows.at(-1).kind,'finish');
    rows.forEach((row,i)=>assert.equal(row.seq,i+1));
    assert.equal(rows.filter(z=>z.kind==='protect_open').length,1);
    assert.equal(rows.filter(z=>z.kind==='protect_end').length,1);
    if(mode==='clean'){
      assert.equal(rows.filter(z=>z.kind==='fbBreak').length,0);
      assert.equal(rows.find(z=>z.kind==='protect_end').altNet,3155.7);
      assert.equal(rows.find(z=>z.kind==='pair_wait').books[0].state,'waiting');
    }
    r.start();send(7,{extra:{phase:'CLOSED',feed:'DONE'}});
    assert.equal(read().length,rows.length);
    assert.equal(r.read().studies.exit.opened,1);
    return {mode,publications:v.srObserver.publications,rows:rows.length,matched:x.exit.matched,unknown:x.exit.unknown};
  });
}
function gateChecks(){
  return session(({r})=>{
    const method='b'.repeat(24);
    const gate={policy:'observations-253-v1',method,cash:100000,proof:'2027-01-04',enrolled:7};
    const d='2027-01-05',t=Date.parse(d+'T10:00:00+05:30')/1000;
    function assess(progress){
      const lab=window.ApexStudies253.create(settings,d,'build',null,progress,false,method);
      const {s}=input(0,{extra:{published_s:t,now:d+' 10:00:00',w0:d,champion:'conductor',
        fut_trade_stamp_s:t-.1}});
      const {x,rows}=lab.step(s,{},false,false);
      assert.equal(rows[0].trial,x.entry.trial);
      assert.equal(rows[0].trial,x.trial);
      return x;
    }
    const latest={day:gate.proof,studyGate:gate};
    assert.equal(assess(latest).trial,true);
    assert.equal(assess(latest).prior,7);
    for(const bad of [null,{}, {...latest,day:d},{...latest,round:{review_pending:true}},
      ...[{cash:50000},{proof:null},{proof:d},{policy:'other'},{method:'unknown'}]
        .map(p=>({...latest,studyGate:{...gate,...p}}))]){
      assert.equal(assess(bad).trial,false);
    }
    return true;
  });
}
function auctionChecks(){
  return session(()=>{
    function run({skip=false,offset=0,hold=null,after=null,lag=.1}={}){
      const lab=window.ApexStudies253.create(settings,day,'build',null,null,false,'a'.repeat(24));
      const step=(i,phase,extra,terminal=false,drop=false)=>{
        const {s}=input(19800+offset+i,{extra:{phase,champion:'conductor',...extra}});
        return lab.step(s,{},terminal,drop);
      };
      step(-1,'CTS');
      const closing=step(0,'CAS-ENTRY',{health:{lag_s:lag},...hold},false,skip);
      step(15,'CAS-MATCH',after);
      const end=step(900,'CLOSED',{},true,true);
      return {...end.rows.at(-1).summary,broke:closing.rows.some(r=>r.kind==='fbBreak')};
    }
    const clean=run();
    assert.equal(clean.broken,0,'Gaps after all studies finished at the auction');
    assert.equal(clean.afterCloseGaps,2);
    assert.equal(clean.finalizedAt,base+19800);
    assert.equal(clean.firstAfterCloseGap,base+19815);
    assert.equal(clean.broke,false);
    for(const opts of [{skip:true},{lag:6},{offset:-20},{hold:{pos_pending:true}},
      {hold:{pos:held}},{after:{pos_pending:true}},{after:{pos:held}}]){
      const x=run(opts);
      assert.ok(x.broken>0,JSON.stringify(opts));
      if(opts.skip||opts.lag)assert.equal(x.broke,true);
    }
    return true;
  });
}
function speed(width,study){
  return session(({r,send})=>{
    const rows=Array.from({length:width},(_,i)=>({strike:25000+Math.floor(i/2)*50,rr:i%2?'PE':'CE',id:i+2,
      bid:100,ask:100.25,ltp:100,age_s:.1,aqty:3000,bqty:3000,depth_age_s:.1,depth_bid:100,depth_bqty:3000}));
    const eq=Array.from({length:14},(_,i)=>({sym:'S'+i,id:200+i,age_s:.3,wn:1,ltp:150+i}));
    const times=[],inside=[];
    const real=window.ApexStudies253;
    if(!study)delete window.ApexStudies253;
    else window.ApexStudies253={create(...args){
      const x=real.create(...args);
      return {step(...args){
        const t=performance.now(),v=x.step(...args);
        inside.push(performance.now()-t);return v;
      }};
    }};
    for(let i=0;i<100;i++){
      const t=performance.now();
      send(i,{extra:{heroes:rows,eq,pos:i>=40?{...held,t_in:base+40,trigger_t:base+39.5}:null}});
      if(i>=10)times.push(performance.now()-t);
    }
    const v=r.read(),h=v.health;
    assert.equal(v.srObserver.publications,100);
    assert.equal(h.gaps,0);assert.equal(h.failures,0);assert.equal(h.skipped,0);
    if(study){assert.equal(inside.length,100);assert.equal(v.studies.exit.opened,1);}
    const stats=arr=>{arr.sort((a,b)=>a-b);return [.5,.95,1].map(p=>+arr[Math.ceil(p*arr.length)-1].toFixed(4));};
    return {width,study,accepted:v.srObserver.publications,gaps:h.gaps,skipped:h.skipped,
      endToEndMs:stats(times),studyMs:study?stats(inside.slice(10)):null};
  });
}
if(process.argv.includes('--timing')){
  const results=[];
  for(const width of [8,150])for(const on of [false,true,true,false])results.push(speed(width,on));
  console.log(JSON.stringify(results));
}else{
  const out=['clean','gap','restart','damaged'].map(exercise);
  console.log(JSON.stringify({runs:out.filter(Boolean),damagedWithheld:true,allEightClosed:true,gateChecks:gateChecks(),auctionChecks:auctionChecks()}));
}
