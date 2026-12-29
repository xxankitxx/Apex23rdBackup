'use strict';
// Isolated generated market publications. Each batch gets a new observer and separate real temporary journals.
// Optionally instrument a COPY for elapsed phase, heap and GC diagnostics. No app, tape, feed or live file.
const fs=require('node:fs'), os=require('node:os'), path=require('node:path'), assert=require('node:assert/strict');
const {performance, PerformanceObserver}=require('node:perf_hooks');
const {createHash}=require('node:crypto');
const {message,keys,logs,scripts,extra,settings,count,warm,stats}=require('./observer_compare234.cjs');
const {day}=require('../../tests/observer187.cjs');
const root=path.resolve(__dirname,'../..');
const sha=()=>createHash('sha256');
const files=['apex/session_evidence.cjs',...[...scripts,...extra].map(n=>'apex/static/'+n+'.js'),'tests/observer187.cjs'];
const profile=process.argv.includes('--trace');
const audit=process.argv.includes('--inspect236');
const round=n=>+n.toFixed(3);
const args=process.argv.slice(2).filter(x=>!x.startsWith('--'));
const width=Number(args[0]||8);
const variant=args[1]||'current';
const source=path.resolve(args[2]||root);
const updated=process.argv.includes('--later');
const testDay=updated?'2026-12-29':day;
const shift=(Date.parse(testDay)-Date.parse(day))/1000;
function inject(text){
  for(const [needle,tag] of [
    ['      tm[1]=mono();','decode'],['      tm[2]=mono();','files'],
    ['      panelData(s,sec);','panels'],["      const f=calc.next(s,'CE',null,seq,worker,repeat);",'scores'],
    ['      try{recentSR.observe(s,f.current);}catch(e){recordFault(e);}','ranks'],
    ['    // All books see the same publication before any journal I/O.','premium'],
    ['    if(premiumLab&&premiumLab.events().length)try{', 'accounts'],
    ['    forwardStep(s,f,terminal);','forward'],
    ['      tm[3]=mono();','record'],['      tm[4]=mono();','sample'],['      tm[5]=mono();','detail'],
    ['      cancelSwap();\n      fs.writeFileSync(tmp,bytes);','write'],
    ['      tm[6]=mono();','swap']
  ]){
    assert.equal(text.split(needle).length,2,'phase marker '+needle);
    if(tag==='accounts')text=text.replace(needle,"    global.__phase('accounts');\n"+needle);
    else if(tag==='forward')text=text.replace(needle,"    global.__phase('journals');\n"+needle+"global.__phase('forward');");
    else if(tag==='write')text=text.replace(needle,"      global.__phase('encode');\n"+needle+"global.__phase('write');");
    else text=text.replace(needle,needle+"\n      global.__phase('"+tag+"');");
  }
  return text;
}
async function measure(dir){
  // Optional matched trials. A parent alternates two independent workers
  // between blocks. Waiting is outside the measured handler interval.
  const gate=process.argv.includes('--matched')?require('node:readline')
    .createInterface({input:process.stdin,terminal:false})[Symbol.asyncIterator]():null;
  const digest=sha(), inputs=sha(), books=sha(), snaps=sha(), output=sha();
  for(const f of files){
    let data=fs.readFileSync(path.join(source,f));
    digest.update(f+'\0').update(data);
    if(profile&&f===files[0])data=inject(data.toString().replace(/\r\n/g,'\n'));
    fs.mkdirSync(path.dirname(path.join(dir,f)),{recursive:true});
    fs.writeFileSync(path.join(dir,f),data);
  }
  const sourceHash=digest.digest('hex');
  if(variant==='prior')assert.equal(sourceHash,require('../../docs/evidence234/observer.json').sourceHashes[1]);
  const disk=fs.mkdtempSync(path.join(dir,'generated-'));
  const {rig}=require(path.join(dir,files.at(-1)));
  const gc=[],listener=new PerformanceObserver(list=>{for(const it of list.getEntries())gc.push([it.startTime,it.duration,it.detail.kind]);});
  if(profile)listener.observe({entryTypes:['gc']});
  const observer=rig({env:{APEX_SR_PAPER:JSON.stringify(settings)},disk,hrtime:process.hrtime.bigint});
  let phase,last;
  if(profile)global.__phase=k=>{
    const t=performance.now();phase[k]=(phase[k]||0)+t-last;last=t;
  };
  const all=[],times=[],full=[],repeat=[];
  let snap,checkpoints=0;
  try{
    for(let i=0;i<count;i++){
      if(gate && i%24===0){
        process.stdout.write('ready '+i+'\n');
        assert.equal((await gate.next()).value,'continue');
      }
      let [t,a,p]=message(i,width);
      if(updated){
        // Same generated move, but exercise the newer date guards and a full
        // 5-level ladder with order counts. Only shift the fixture's clocks.
        const packet=JSON.parse(a.split('\t')[1]),s=JSON.parse(p.split('\t')[1]);
        packet.day=packet.anchors.day=packet.anchors.expiry=testDay;
        packet.made+=shift;packet.anchors.made+=shift;
        for(const depth of Object.values(packet.anchors.context.depth)){
          depth.stamp+=shift;depth.received+=shift;
          for(const k of ['bids','asks']){
            const start=depth[k][0][0],sign=k==='asks'?1:-1;
            depth[k]=Array.from({length:5},(_,j)=>[start+sign*j*0.25,j?1000:4000,(i+j)%8+12]);
          }
        }
        for(const market of Object.values(packet.anchors.context.markets))market[1]+=shift;
        s.now=s.now.replace(day,testDay);s.w0=s.chain_expiry=testDay;
        t+=shift;s.published_s=t;s.chain_stamp_s+=shift;s.fut_trade_stamp_s+=shift;
        a='anchors\t'+JSON.stringify(packet);p=2*(i+1)+'\t'+JSON.stringify(s);
      }
      inputs.update(a).update(p);
      observer.now=t;
      const begin=profile?performance.now():0;
      if(profile){phase={};last=begin;}
      const started=process.hrtime.bigint();
      observer.pipe.emit('line',a);observer.pipe.emit('line',p);
      const elapsed=Number(process.hrtime.bigint()-started)/1e6;
      if(i>=warm){
        times.push(elapsed);(i%4?repeat:full).push(elapsed);
        if(profile)all.push({i,ms:round(elapsed),phase,start:begin,heap:round(process.memoryUsage().heapUsed/1048576)});
      }
      if(i%4)continue;
      snap=observer.read();checkpoints++;
      assert.equal(snap.at,t,observer.err.join(' '));
      assert.equal(snap.premium.seen,i+1);
      assert.equal(snap.srObserver.publications,i+1);
      assert.equal(snap.opportunity?.publications,i+1,observer.err.join(' '));
      assert.equal(snap.opportunity.interruptions,0);
      for(const key of ['gapCount','publicationGaps','guardCount','rejected'])assert.equal(snap.srObserver[key],0,key);
      for(const key of ['gaps','ageRejected','inputRejected','reordered','seqResets','failures','snapshotFailures','detailFailures'])
        assert.equal(snap.health[key],0,key);
      for(const key of keys){
        assert.equal(snap[key]?.at,t,key);
        assert.ok(!snap[key].disabled,key);
        books.update(JSON.stringify(snap[key])+'\n');
      }
      books.update(JSON.stringify(snap.srObserver)+'\n');
      snaps.update(fs.readFileSync(observer.snap));
    }
    const rows=fs.readFileSync(path.join(disk,testDay+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
    assert.equal(rows.length,checkpoints);
    assert.ok(rows.every((row,i)=>row.day===testDay&&row.sequence===8*i+2));
    assert.ok(snap.labExpansion.closed>=1);
    assert.ok(snap.opportunity.quoted>=1&&snap.opportunity.marked>=1);
  }finally{observer.stop();delete global.__phase;if(gate)await gate.return();}
  for(const file of logs)books.update(fs.readFileSync(path.join(disk,file+'-'+testDay+'.jsonl')));
  for(const file of fs.readdirSync(disk).sort())output.update(file+'\0').update(fs.readFileSync(path.join(disk,file)));
  const proof={inputs:inputs.digest('hex'),accounts:books.digest('hex'),snapshots:snaps.digest('hex'),
    files:output.digest('hex'),checkpoints,publications:count,gaps:snap.srObserver.publicationGaps};
  if(audit){
    // Retain the raw digest. Independently verify and normalize *only* the
    // score-source stamp, which must change even for a pure optimization.
    const build=sha(),logical=sha();
    for(const k of ['levels','stocks','flows','model','research']){
      const bytes=fs.readFileSync(path.join(dir,'apex/static/insight-'+k+'.js'),'utf8');
      build.update(k+'\0'+bytes.replace(/\r\n/g,'\n')+'\0');
    }
    proof.scoreBuild=build.digest('hex').slice(0,24);
    for(const file of fs.readdirSync(disk).sort()){
      let data=fs.readFileSync(path.join(disk,file));
      if(file===testDay+'.jsonl'){
        let verified=0;
        data=data.toString('utf8').replace(/"scoreBuild":"([a-f0-9]{24})"/g,(_,value)=>{
          assert.equal(value,proof.scoreBuild);
          verified++;
          return '"scoreBuild":"verified"';
        });
        assert.equal(verified,checkpoints);
      }
      logical.update(file+'\0').update(data);
    }
    proof.normalizedFiles=logical.digest('hex');
  }
  const out={variant,sourceHash,width,testDay,node:process.version,profile,warm,proof,flags:process.execArgv,
    peakRSSMiB:round(process.resourceUsage().maxRSS/1024),
    timed:stats(times),whole:stats(full),repeats:stats(repeat)};
  if(profile){
    await new Promise(resolve=>setImmediate(()=>setImmediate(resolve)));
    listener.disconnect();
    const dist={};
    for(const row of all){
      for(const [k,t] of Object.entries(row.phase)){
        (dist[k]??=[]).push(t);row.phase[k]=round(t);
      }
      row.gc=round(gc.reduce((sum,[s,d])=>sum+Math.max(0,Math.min(row.start+row.ms,s+d)-Math.max(row.start,s)),0));
      delete row.start;
    }
    out.phase=Object.fromEntries(Object.entries(dist).map(([k,a])=>[k,stats(a)]));
    out.gc={events:gc.length,minor:gc.filter(g=>g[2]===1).length,major:gc.filter(g=>g[2]===4).length,
      overlap:stats(all.map(r=>r.gc)),heapMiB:stats(all.map(r=>r.heap))};
    if(audit)out.focus=all.filter(r=>[720,724,1068,1156].includes(r.i));
    out.slowest=all.sort((x,y)=>y.ms-x.ms).slice(0,12);
  }
  if(process.argv.includes('--samples'))out.times=times.map(round);
  return out;
}
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'apex-235-'));
measure(dir).then(out=>console.log(JSON.stringify(out))).finally(()=>fs.rmSync(dir,{recursive:true,force:true}));
