'use strict';
// Only generated data. Full observer, real calculations and disposable journals.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {rig,day,base}=require('./observer187.cjs');
const {settings,input}=require('./premium232.cjs');
const {input:turn}=require('./discovery234.cjs');
function run(dir,kind,rr){
  const r=rig({disk:dir,env:{APEX_SR_PAPER:JSON.stringify(settings)}});
  let seq=0;
  function send(i,price=100,f=i*.4,extra={}){
    const {s,packet}=input(i,{price,f,rr,extra});
    if(kind==='alias'&&i>=360&&i<=364)s.heroes[0].id=99;
    if(kind==='absent'&&i>=360&&i<=364)s.heroes=[];
    if(kind==='ahead'&&i===330){
      s.fut_trade_stamp_s=s.published_s+1;
      s.fut_trade_age_s=null;
    }
    if(kind==='rotation'||kind==='covering'){
      const row=turn(i,rr,kind==='covering');
      // Move the generated pressure case to this fixture's session clock.
      const shift=s.published_s-row.published_s;
      if(row.chain_stamp_s){s.chain_stamp_s=row.chain_stamp_s+shift;s.chain=row.chain;s.chain_expiry=day;s.pressure=row.pressure;}
      s.heroes=row.heroes;s.fut_ltp=row.fut_ltp;
      packet.anchors.context.depth={};
      for(const h of s.heroes){
        packet.anchors.context.depth[h.strike+'|'+h.rr]={stamp:s.published_s-.1,received:s.published_s-.1,
          bids:[[h.bid,h.bqty]],asks:[[h.ask,h.aqty]]};
      }
    }
    r.pipe.emit('line','anchors\t'+JSON.stringify(packet));
    r.send(seq+=2,i,s);
  }
  try{
    if(['rotation','covering'].includes(kind)){
      for(let i=0;i<=156;i+=2)send(i);
      send(157,100,1,{phase:'CLOSED',feed:'DONE'});
    }else{
      for(let i=0;i<300;i+=2)send(i,100,i<240?i*.4:96-.1*(i-240));
      send(300);send(301,101);send(302,102);
      if(kind==='restartActive')r.start();
      send(303,103);send(304,100);
      send(305,115,140);send(306,106,121);send(307,105,120);
      send(308,kind==='recovery'?126:90,119);send(309,kind==='recovery'?127:89,118);
      if(kind==='interrupted')seq+=2;
      if(kind==='restart')r.start();
      // late: from here every futures print is old, while the option keeps quoting.
      // lost: the same, and the feed itself drops for one publication.
      for(let i=310;i<=486;i+=2){
        if(kind==='restartAfter60'&&i===370)r.start();
        const t=base+i,old=kind==='late'||kind==='lost'?{fut_trade_stamp_s:t-9,fut_trade_age_s:9,fut_age:9}:{};
        send(i,kind==='recovery'?125:92,117,kind==='lost'&&i===330?{...old,feed:'STALE'}:old);
      }
      send(487,90,118,{phase:'CLOSED',feed:'DONE'});
    }
    const x=r.read();
    assert.ok(x.opportunity?.ended,JSON.stringify(r.err));
    assert.equal(x.health.failures,0);
    assert.equal(x.opportunity.day,day);
    assert.equal(x.opportunity.active,0);
    const file=path.join(dir,'opportunity-'+day+'.jsonl');
    const events=fs.readFileSync(file,'utf8').trim().split('\n').map(JSON.parse);
    events.forEach((e,i)=>assert.equal(e.seq,i+1));
    assert.equal(events.at(-1).kind,'finish');
    if(kind==='rotation'||kind==='covering'){
      assert.ok(events.some(e=>e.kind==='signal'&&e.pattern===kind),JSON.stringify(events.slice(0,2)));
      assert.ok(events.some(e=>e.kind==='entry'));
    }else{
      const entry=events.find(e=>e.kind==='entry'&&e.at===base+301);
      assert.ok(Number.isFinite(entry?.model?.expected),JSON.stringify(entry));
      assert.equal(entry.qty,975);
      if(kind==='late'){
        // 1 Jan 2027: 0 of 138 results were ever read, because a late futures print threw the waiting ones away.
        assert.equal(events.filter(e=>e.kind==='reset').length,0);
        for(const h of [60,180])assert.ok(events.some(e=>e.kind==='outcome'&&e.h===h&&Number.isFinite(e.net)&&e.id===entry.id),h+'s result');
        assert.ok(!events.some(e=>e.kind==='signal'&&e.at>=base+310),'no new signal on a late print');
        assert.ok(x.opportunity.pauses>50);
        assert.ok(x.opportunity.pauseChecks.oldPrint>50);
        assert.equal(x.opportunity.gapMarks,3); // both entries, one mark already measured
        assert.equal(x.opportunity.marked180,2);
        assert.ok(events.filter(e=>e.kind==='outcome'&&e.at>base+310).every(e=>e.gap&&e.failed.includes('oldPrint')));
      }
      if(kind==='ahead'){
        const marks=events.filter(e=>e.kind==='outcome'&&e.id===entry.id);
        assert.equal(marks.length,2);
        assert.ok(marks.every(e=>Number.isFinite(e.net)&&e.gap&&e.failed.includes('ahead')));
        assert.ok(x.opportunity.lastPause.print>x.opportunity.lastPause.published);
      }
      if(kind==='alias'||kind==='absent'){
        const marks=events.filter(e=>e.kind==='outcome'&&e.id===entry.id);
        assert.equal(marks.length,2);
        assert.equal(marks[0].net,null,'never price another instrument');
        assert.equal(marks[0].due,entry.at+60);
        assert.ok(Number.isFinite(marks[1].net));
      }
      if(kind.startsWith('restart')){
        assert.equal(events.filter(e=>e.kind==='start').length,2);
        const marks=events.filter(e=>e.kind==='outcome'&&e.id===entry.id);
        assert.deepEqual(marks.map(e=>e.h),[60,180]);
        const cut=kind==='restartAfter60'?1:0;
        assert.equal(x.opportunity.restarts,1);
        assert.equal(x.opportunity.quoted,2);
        assert.equal(x.opportunity.marked,1+cut);
        assert.equal(x.opportunity.missing,cut?1:3);
        assert.ok(marks.slice(cut).every(e=>e.net===null&&e.why==='Worker restart'&&e.gap));
      }
      if(kind==='lost'){
        assert.ok(events.some(e=>e.kind==='reset'));
        const lost=events.filter(e=>e.kind==='outcome'&&e.id===entry.id);
        assert.equal(lost.length,2);
        assert.ok(lost.every(e=>e.net===null&&e.gap),'a lost feed still voids the result');
        assert.ok(events.some(e=>e.kind==='reset'&&e.checks.includes('feed')&&e.failed.includes('oldPrint')));
      }
      if(kind==='interrupted')assert.ok(events.some(e=>e.kind==='reset'));
      if(kind==='fade'||kind==='recovery'){
        for(const ev of ['exit_pair','limit_pair','execution_pair'])
          assert.ok(events.some(e=>e.kind===ev&&e.state==='matched'&&e.t_in===base+302),ev+JSON.stringify(events.filter(e=>e.kind===ev)));
      }
    }
    return events;
  }finally{r.stop();}
}
if(process.argv[2])run(process.argv[2],process.argv[3],process.argv[4]||'CE');
else{
  for(const kind of ['fade','recovery','rotation','covering','interrupted','restart','restartAfter60','late','lost','alias','ahead','absent'])for(const rr of ['CE','PE']){
    const dir=fs.mkdtempSync(path.join(os.tmpdir(),'forward234-'));
    try{const out=run(dir,kind,rr);console.log('PASS',kind,rr,out.length,'events');}
    finally{fs.rmSync(dir,{recursive:true,force:true});}
  }
}
