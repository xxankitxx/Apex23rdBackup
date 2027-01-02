'use strict';
// docs/187 (23 Dec): the ideas observer's own log, the snapshot swap, the open day record and
// the snapshot interval. Generated publications only; the pipe, the clock and (except in the
// one real-disk case, which uses the temp folder) the disk are simulated in memory.
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs'),os=require('node:os');
const {EventEmitter}=require('node:events');
const current=path.join(__dirname,'..','apex','session_evidence.cjs');
const before=path.join(__dirname,'..','research','live23dec','pre','apex_session_evidence.cjs');
const apex=path.dirname(current);
const day='2026-12-23',base=Date.parse(day+'T10:00:00+05:30')/1000;
const clock=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
const realNow=Date.now;
function rig({script=current,env={},timers=false,hrtime=null,disk=null,structure=null,suffix='_42006'}={}){
  const r={now:base,stored:new Map(),logs:'',denials:0,code:'EBUSY',err:[],queue:[],pipe:null,appendCalls:0};
  const fake={
    statSync(p){
      if(path.extname(p)==='.jsonl')return {size:Buffer.byteLength(r.logs)};
      return {size:r.stored.has(p)?Buffer.byteLength(r.stored.get(p)):Infinity};
    },
    readFileSync:(p,...args)=>p===script||path.dirname(p)===path.join(apex,'static')?fs.readFileSync(p,...args):r.stored.get(p),
    writeFileSync:(p,data)=>r.stored.set(p,String(data)),
    appendFileSync(p,data){r.appendCalls++;r.logs+=data;},
    renameSync(p,to){
      if(r.denials-->0)throw Object.assign(Error('locked'),{code:r.code});
      r.stored.set(to,r.stored.get(p));r.stored.delete(p);
    },
    unlinkSync:p=>r.stored.delete(p)
  };
  r.dir=disk||'generated';r.snap=path.join(r.dir,'current.json');
  r.read=()=>JSON.parse(disk?fs.readFileSync(r.snap,'utf8'):r.stored.get(r.snap));
  r.rows=()=>(disk?fs.readFileSync(path.join(disk,day+'.jsonl'),'utf8'):r.logs).trim().split('\n').filter(Boolean).map(JSON.parse);
  const proc={pid:1,version:'vTEST',env:{APEX_OBSERVER_NS:'123',APEX_GATEWAY_BUILD_ID:'abcd1234',...env},
    stderr:{write:x=>{r.err.push(String(x));return true;}}};
  if(hrtime)proc.hrtime={bigint:hrtime};
  const tm=timers?{set:(fn,ms)=>{const h={fn,ms,off:false};r.queue.push(h);return h;},clear:h=>{h.off=true;},every:()=>null}:null;
  // Run the retries that are still wanted, earliest first, as the real timers would between publications.
  r.runTimers=(limit=Infinity)=>{
    for(const h of r.queue.splice(0).sort((a,b)=>a.ms-b.ms))if(!h.off&&h.ms<=limit)h.fn();
  };
  r.start=()=>{
    r.pipe?.emit('close');r.pipe=new EventEmitter();
    const m={exports:{}};
    const real={...fs,appendFileSync(...a){r.appendCalls++;return fs.appendFileSync(...a);}};
    const load=id=>{
      if(id==='node:fs')return disk?real:fake;
      if(id==='node:readline')return {createInterface:()=>r.pipe};
      if(id==='node:path')return path;
      delete require.cache[require.resolve(id)];
      const library=require(id);
      if(structure&&path.basename(id)==='sr-history.js'){
        const history=global.window.ApexSRHistory;
        global.window.ApexSRHistory={...history,create(){
          const instance=history.create();
          return {...instance,observe:s=>instance.observe(s,structure(s))};
        }};
      }
      return library;
    };
    Date.now=()=>r.now*1000;
    new Function('require','module','__dirname','process','__filename',fs.readFileSync(script,'utf8'))(load,m,apex,proc,script);
    m.exports.main(r.dir,r.dir,suffix,tm);
  };
  r.send=(sequence,offset,extra={},received=offset)=>{
    r.now=base+received;
    const t=base+offset;
    const s={mode:'live',now:clock(t),published_s:t,atm:25000,w0:'2026-12-24',reconnects:0,
      feed:'LIVE',health:{lag_s:.1},blackout:{on:false,gaps_today:0},heroes:[],trades:[],
      champion:'conductor',conductor:{features:[]},pos:null,...extra};
    Date.now=()=>r.now*1000;
    r.pipe.emit('line',sequence+'\t'+JSON.stringify(s));
  };
  r.stop=()=>{r.pipe?.emit('close');r.pipe=null;Date.now=realNow;};
  r.start();
  return r;
}
const pos={key:'NIFTY|OPT|2026-12-24|25000|CE',t_in:base+3.1,trigger_t:base+3,rr:'CE',strike:25000,src:'test',qty:65,entry:100};
const closed={...pos,t_out:base+7.2,exit_trigger_t:base+7,exit:104,pnl_rs:260,why:'TEST exit'};
// Flat, a fill, held seconds with two publications a second, an exit, flat again, the session's end.
function day1(r){
  let seq=0;
  const pub=(offset,extra)=>r.send(seq+=2,offset,extra);
  for(const t of [0,.5,1,1.5,2,2.5])pub(t);
  for(const t of [3.2,3.7,4.2,4.7,5.2,5.7,6.2,6.7])pub(t,{pos});
  pub(7.3,{trades:[closed]});pub(7.8,{trades:[closed]});
  for(const t of [8.2,9.2,10.2,11.2])pub(t,{trades:[closed]});
  pub(12.2,{trades:[closed],phase:'CLOSED',feed:'DONE'});
}
let passed=0,failed=0;
if(require.main!==module){module.exports={rig,day,base};return;}
function test(name,fn){
  try{fn();passed++;console.log('PASS',name);}
  catch(e){failed++;console.error('FAIL',name,e.message);}
  finally{Date.now=realNow;}
}

test('202 · sampled and unsampled flat seconds retain both signed AVWAP setups and held retains its own',()=>{
  const r=rig();
  const send=(sec,n,held=false)=>{
    const now=base+sec+0.1;
    const a={day,expiry:'2026-12-24',generation:0,previous:'2026-12-22',second:'2026-12-21',
      made:now,options:{},marks:{FUT:[25015,now]},swings:{through:'10:00',rows:{},days:{}},
      future:{expiry:'2026-12-29',today:25010,previous:25000,second:24980,earlier:[],pivots:[]}};
    // 09:30–09:45 below, then 09:50–09:55 bounce. Through 10:00 is the last allowed minute.
    for(const k of [24900,24950,25000,25050,25100])for(const side of ['CE','PE']){
      const key=k+'|'+side,up=side==='CE';
      a.options[key]=up?[101,100,99]:[99,100,101];a.marks[key]=[up?105:95,now];
      const stages={at:'10:00',span:45,run:up?0:30,bounce:false,c5:false};
      if(up)stages.c5={t:'09:55',ref:'prior',held:true,follow:true,looks:300,one:60};
      else Object.assign(stages,{since:'09:30',chart:true,c15:[['10:00',900,60],['09:45',900,60]]});
      a.swings.days[key]={bars:45,holes:0,seen:45,breaks:0,wicks:0,first:'09:15',sig:[],sig_at:'10:00',stages};
      a.swings.rows[key]={minutes:45,pivots:[]};
    }
    r.pipe.emit('line','anchors\t'+JSON.stringify({day,made:now,stream:'cash',anchors:a}));
    r.send(n,sec+.1,{fut_age:.1,fut_trade_age_s:.1,book:{capital:100000},lot_size:65,pos:held?pos:null});
  };
  try{
    send(0,2);send(1,4);send(2,6);send(3,8);send(4,10,true);
    const rows=r.rows(),flat=rows.filter(x=>x.other);
    assert.ok(flat.some(x=>x.votes)&&flat.some(x=>!x.votes));assert.ok(rows.some(x=>x.trade));
    for(const x of rows){
      assert.equal(x.proof.avwap.state,'confirmed',JSON.stringify(x.proof.avwap));
      assert.equal(x.proof.avwap.qualified,true);assert.equal(x.proof.avwap.prior15,'09:45');
      if(x.other){
        assert.equal(x.otherProof.avwap.state,'opposite');
        assert.equal(x.otherProof.avwap.qualified,false);
        assert.equal(x.otherProof.avwap.reverse5,'09:55');
      }
    }
  }finally{r.stop();}
});

test('rows, journal and snapshot are the same as before the change for the same publications',()=>{
  if(!fs.existsSync(before)){console.log('     (skipped: the pre-change copy is not on this disk)');return;}
  // One after the other: the page modules read the one global window of the observer that loaded last.
  const a=rig({script:before});day1(a);
  const b=rig();day1(b);
  // Validate newer fields separately, retaining the full legacy projection byte for byte.
  const added=['rules','call','pause','input','vectors','proof','otherProof','gradeVersion','quoteClock','scoreBuild','srMarket'],strip=r=>Object.fromEntries(Object.entries(r).filter(([k])=>!added.includes(k)));
  const ra=a.rows(),full=b.rows(),rb=full.map(strip);
  assert.ok(full.every(r=>/^[a-f0-9]{24}$/.test(r.scoreBuild) && r.scoreBuild===full[0].scoreBuild));
  assert.ok(full.every(r=>!r.srMarket || r.srMarket.length===2 && r.srMarket.every(x=>x===null||x>0)));
  assert.ok(full.every(r=>r.gradeVersion===2 && r.quoteClock?.lag===.1 && r.quoteClock.feed===(r.at>=base+12?'DONE':'LIVE')));
  assert.ok(full.every(r=>!r.heldExit||r.trade&&r.heldExit.units===pos.qty&&r.heldExit.paperEntry===pos.entry));
  assert.ok(full.every(r=>r.proof?.v===1 && r.proof.overlap.length===6 && r.proof.range.length===2 &&
    (!r.other || r.otherProof?.v===1)),'Doc 198 diagnostics are additive on each side');
  assert.ok(ra.length>=12,'the stream produced '+ra.length+' rows');
  assert.equal(rb.length,ra.length);
  for(let i=0;i<ra.length;i++){
    assert.deepEqual(Object.keys(rb[i]),Object.keys(ra[i]),'row '+i+' fields and their order');
    for(const k of Object.keys(ra[i]))assert.deepEqual(rb[i][k],ra[i][k],'row '+i+' field '+k);
  }
  assert.equal(rb.map(r=>JSON.stringify(r)+'\n').join(''),a.logs);                                   // byte for byte
  assert.ok(rb.some(r=>r.stages),'a trade stage was written');
  assert.ok(rb.every(r=>r.evidenceSchema===185));
  const sa=a.read(),sb=b.read();
  assert.ok(sb.journal.stages.length>=1&&sb.journal.stages[0][1].fill&&sb.journal.stages[0][1].close,'fill and close stages');
  assert.deepEqual(sb.journal,sa.journal);
  const size=x=>x.replace(/"bytes":\d+/,'"bytes":0');         // the count of the day's file is larger, nothing else
  // Project out only the two additive summaries. All pre-existing bytes still match.
  const projected=JSON.parse(b.stored.get(b.snap));
  assert.ok(Object.hasOwn(projected,'extremes'));
  assert.ok(Object.hasOwn(projected,'srHistory'));
  delete projected.extremes;
  delete projected.srHistory;
  assert.equal(size(JSON.stringify(projected)),size(a.stored.get(a.snap)));
  a.stop();b.stop();
});

test('worker log: start, session, a failure with its place, the end; never a publication',()=>{
  const r=rig();
  r.send(2,0);
  assert.match(r.err[0],/^2026-12-23 10:00:00\.000 observer started · process 1 · node vTEST · no usable snapshot on disk\n$/);
  assert.match(r.err[1],/observer session 2026-12-23 · clean start\n$/);
  r.denials=1;r.code='ENOSPC';r.send(4,1,{secret:'DO-NOT-LOG'});
  assert.match(r.err[2],/^2026-12-23 10:00:01\.000 observer failure 1 writing the snapshot · Error: locked · at /);
  assert.equal(r.read().at,base);
  r.send(6,2);assert.equal(r.read().health.snapshotFailures,1);
  r.pipe.emit('close');r.pipe=null;
  assert.match(r.err.at(-1),/observer input closed by the gateway after 3 publications/);
  assert.ok(r.err.some(l=>/observer work over \d+ s: 3 publications, 3 rows · elapsed ms a second: parse /.test(l)));
  assert.ok(r.err.every(l=>!l.includes('DO-NOT-LOG')&&!l.includes('published_s')&&l.length<420&&l.endsWith('\n')));
  r.stop();
});

test('a publication that takes over a second is logged once with where the time went',()=>{
  let t=0n,step=0n;
  const r=rig({hrtime:()=>(t+=step)});
  r.send(2,0);
  assert.equal(r.err.filter(l=>l.includes('slow publication')).length,0);
  step=300000000n;                                  // every look at the clock is 300 ms later
  r.send(4,1);
  const slow=r.err.filter(l=>l.includes('slow publication'));
  assert.equal(slow.length,1);
  assert.match(slow[0],/^2026-12-23 10:00:01\.000 observer slow publication \d{4} ms · parse 300, files 300, calc 300, sample 300, row 300, snapshot 300 · sequence 4 · \d+ KB/);
  // The first ten are each listed, then one a minute with the number held back.
  for(let i=0;i<14;i++)r.send(6+2*i,2+i);
  assert.equal(r.err.filter(l=>l.includes('slow publication')).length,10);
  step=0n;t+=61000000000n;r.send(40,20);step=300000000n;r.send(42,21);
  assert.match(r.err.filter(l=>l.includes('slow publication')).at(-1),/· 5 more not listed/);
  r.stop();
});

test('a reader holding the snapshot delays the swap, it does not fail it',()=>{
  const r=rig({timers:true});
  r.send(2,0);assert.equal(r.read().at,base);
  r.denials=5;r.send(4,1);                           // three quick tries refused
  assert.equal(r.read().at,base);assert.equal(r.denials,2);
  r.runTimers();                                    // two more refusals, then the reader lets go
  assert.equal(r.read().at,base+1);
  r.send(6,2);
  assert.equal(r.read().at,base+2);
  assert.equal(r.read().health.snapshotFailures,0);assert.equal(r.read().health.failures,0);
  assert.equal(r.rows().length,3);
  assert.ok(!r.err.some(l=>l.includes('failure')));
  r.stop();
});

test('the next publication replaces a swap that is still waiting, with one row a second',()=>{
  const r=rig({timers:true});
  r.send(2,0);
  r.denials=3;r.send(4,1);assert.equal(r.read().at,base);
  r.send(6,1.5);                                    // same second, the reader has gone
  assert.equal(r.read().at,base+1.5);
  r.runTimers();assert.equal(r.read().at,base+1.5);  // the cancelled retries do nothing
  assert.equal(r.rows().length,2);assert.equal(r.read().health.snapshotFailures,0);
  r.stop();
});

test('refused for a whole second, or for another reason, is still a counted failure',()=>{
  let t=0n;
  const r=rig({timers:true,hrtime:()=>t});
  r.send(2,0);
  r.denials=1e9;
  r.send(4,1);t+=500000000n;r.send(6,1.5);
  assert.equal(r.err.filter(l=>l.includes('failure')).length,0);
  t+=500000000n;r.send(8,2);                         // one second after the first refusal
  assert.equal(r.err.filter(l=>/failure 1 writing the snapshot · Error: locked/.test(l)).length,1);
  r.denials=0;t+=500000000n;r.send(10,2.5);
  assert.equal(r.read().at,base+2.5);
  assert.equal(r.read().health.snapshotFailures,1);assert.equal(r.read().health.failures,1);
  // The last retry of a waiting swap refused with nothing after it: counted there.
  r.denials=1e9;t+=5000000000n;r.send(12,8);r.runTimers();
  assert.ok(r.err.some(l=>l.includes('snapshot not placed · Error: locked')));
  r.denials=0;r.send(14,9);
  assert.equal(r.read().health.snapshotFailures,2);
  // Not a lock: no waiting at all.
  r.denials=1;r.code='ENOSPC';r.send(16,10);
  r.send(18,11);assert.equal(r.read().health.snapshotFailures,3);
  r.stop();
});

test('a swap still waiting when the input closes gets a last try',()=>{
  const r=rig({timers:true});
  r.send(2,0);r.denials=3;r.send(4,1);
  assert.equal(r.read().at,base);
  r.pipe.emit('close');r.pipe=null;
  assert.equal(r.read().at,base+1);
  r.stop();
});

test('restart in the session carries on; the next morning starts clean with yesterday\'s files present',()=>{
  const r=rig();
  day1(r);
  const rows=r.rows().length,journal=r.read().journal;
  r.start();                                        // the gateway restarted the worker
  r.send(100,14.2,{trades:[closed]});
  assert.match(r.err.find(l=>l.includes('carried on')),/observer session 2026-12-23 · carried on from 10:00:11 · start 2/);
  assert.equal(r.read().health.starts,2);assert.deepEqual(r.read().journal,journal);
  r.start();                                        // 24 Dec, the same folder
  r.send(2,86400);r.send(4,86401);
  assert.match(r.err.at(-1),/observer session 2026-12-24 · clean start · the snapshot on disk is from 2026-12-23/);
  const s=r.read();
  assert.equal(s.day,'2026-12-24');assert.equal(s.health.starts,1);assert.equal(s.health.failures,0);
  assert.equal(s.journal.entries.length,0);assert.equal(s.analysis.counts.n,2);
  assert.equal(r.rows().length,rows+3);             // one after the restart, two the next morning
  assert.ok(!r.err.some(l=>l.includes('failure')||l.includes('uncaught')));
  r.stop();
});

test('the snapshot interval: one second unless set; set, the row is still every second and a trade is never delayed',()=>{
  const plain=rig();
  for(let i=0;i<4;i++)plain.send(2+2*i,i);
  assert.equal(plain.read().at,base+3);plain.stop();
  const r=rig({env:{APEX_OBSERVER_SNAPSHOT_S:'5'}});
  for(let i=0;i<5;i++){r.send(2+2*i,i);assert.equal(r.read().at,base);}
  assert.equal(r.rows().length,5);
  r.send(12,5);assert.equal(r.read().at,base+5);    // five seconds on
  r.send(14,6);assert.equal(r.read().at,base+5);
  const held={...pos,t_in:base+6.9,trigger_t:base+6.8};
  r.send(16,7,{pos:held});assert.equal(r.read().at,base+7);       // a fill: at once
  r.send(18,8,{pos:held});assert.equal(r.read().at,base+8);       // held: every second
  r.send(20,9,{trades:[{...closed,...held,t_out:base+8.9,exit_trigger_t:base+8.8}]});
  assert.equal(r.read().at,base+9);                               // the sale: at once
  assert.equal(r.rows().length,10);
  assert.deepEqual(r.rows().map(x=>Math.floor(x.at-base)),[0,1,2,3,4,5,6,7,8,9]);
  for(const bad of ['0','11','2.5','x'])assert.equal((q=>{q.send(2,0);q.send(4,1);const at=q.read().at;q.stop();return at;})(rig({env:{APEX_OBSERVER_SNAPSHOT_S:bad}})),base+1);
  r.stop();
});

test('on a real disk the day record is one open file: every row whole, the counted size exact',()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'observer187-'));
  try{
    const r=rig({disk:dir});
    day1(r);
    const file=path.join(dir,day+'.jsonl');
    assert.equal(r.appendCalls,0);
    const rows=r.rows();
    assert.ok(rows.length>=12);
    assert.equal(r.read().health.bytes,fs.statSync(file).size);
    assert.equal(r.read().health.detailFailures,0);
    r.start();                                      // a restart appends to the same file
    r.send(100,14.2,{trades:[closed]});
    assert.equal(r.rows().length,rows.length+1);
    assert.equal(r.read().health.bytes,fs.statSync(file).size);
    r.stop();
    fs.rmSync(dir,{recursive:true});                // nothing is left open
    assert.ok(!fs.existsSync(dir));
  }finally{fs.rmSync(dir,{recursive:true,force:true});}
});
test('same-second close reaches both S/R cards and never adds another market sample',()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'apex-sr-close-'));
  const env={APEX_SR_PAPER:JSON.stringify({start:100000,stop:10,target:20,hold:1800,
    entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'})};
  const r=rig({env,disk:dir});
  try{
    r.send(2,0);r.send(4,.2,{phase:'CLOSED',feed:'DONE'});
    const last=r.read();
    assert.equal(last.srPaper.ended,true);
    assert.equal(last.srPaperWeighted.ended,true);
    assert.equal(last.srObserver.rankReadings,0);
    assert.equal(last.srObserver.publications,2);
    assert.equal(last.analysis.counts.n,1);
    assert.equal(r.rows().length,1);
  }finally{r.stop();fs.rmSync(dir,{recursive:true,force:true});}
});
test('weighted journal failure leaves raw account and evidence stream running',()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'apex-sr-weighted-'));
  const env={APEX_SR_PAPER:JSON.stringify({start:100000,stop:10,target:20,hold:1800,
    entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'})};
  const r=rig({env,disk:dir});
  try{
    r.send(2,0);
    r.start();r.send(4,1);
    assert.equal(r.read().srObserver.restarts,1);
    const pathW=path.join(dir,'sr-paper-weighted-'+day+'.jsonl');
    fs.appendFileSync(pathW,'{torn');
    r.start();r.send(6,2);
    r.send(10,3,{blackout:{on:true,gaps_today:1}});
    r.send(12,4,{phase:'CLOSED',feed:'DONE',blackout:{on:false,gaps_today:1}});
    const end=r.read();
    assert.equal(end.srObserver.publicationGaps,1);
    assert.equal(end.srObserver.guardCount,1);
    assert.equal(end.srObserver.gapCount,1);
    assert.equal(end.srObserver.restarts,2);
    assert.equal(end.srPaper.ended,true);
    assert.equal(end.srPaperWeighted.disabled,true);
    assert.ok(fs.readFileSync(pathW,'utf8').endsWith('{torn'));
    assert.equal(r.rows().length,4);
  }finally{r.stop();fs.rmSync(dir,{recursive:true,force:true});}
});
test('independent S/R paper observer writes its terminal checkpoint and fails closed on a damaged journal',()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'apex-sr-test-'));
  const env={APEX_SR_PAPER:JSON.stringify({start:100000,stop:10,target:20,hold:1800,
    entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'})};
  const r=rig({env,disk:dir});
  const log=path.join(dir,'sr-paper-'+day+'.jsonl'), weighted=path.join(dir,'sr-paper-weighted-'+day+'.jsonl');
  const saved=file=>fs.readFileSync(file,'utf8').trim().split('\n').map(JSON.parse);
  try{
    r.send(2,0);
    assert.equal(r.read().srPaper.start,100000);
    assert.equal(r.read().srPaperWeighted.start,100000);
    assert.equal(r.read().srPaperWeighted.ranking,'weighted');
    assert.equal(r.read().srPaper.ranking,'raw');
    assert.deepEqual(saved(log)[0].events,[]);
    assert.deepEqual(saved(log)[0].observer,saved(weighted)[0].observer);
    assert.deepEqual(r.read().srObserver,saved(weighted)[0].observer);
    r.send(4,1,{phase:'CLOSED',feed:'DONE'});
    // Show the closing receipt without inventing another second of market evidence.
    assert.equal(r.rows().length,1);
    assert.equal(r.read().analysis?.terminal,true);
    assert.equal(r.read().analysis.counts.last,base);
    assert.equal(r.read().srPaper.ended,true);
    assert.equal(r.read().srPaperWeighted.ended,true);
    const end=saved(log).at(-1), second=saved(weighted).at(-1);
    assert.deepEqual(end.observer,second.observer);
    assert.equal(end.observer.publications,2);
    assert.equal(second.events.at(-1).kind,'end');
    assert.equal(end.account.closed,0);
    assert.equal(end.events.at(-1).kind,'end');
    r.start();r.send(6,2,{phase:'CLOSED',feed:'DONE'});
    assert.equal(saved(log).length,2);
    assert.equal(saved(weighted).length,2);
    fs.appendFileSync(log,'{partial');
    r.start();r.send(8,3);
    assert.equal(r.read().srPaper.disabled,true);assert.ok(r.read().journal);
    assert.ok(!r.read().srPaperWeighted.disabled);
    assert.equal(r.read().srPaperWeighted.ended,true);
  }finally{r.stop();fs.rmSync(dir,{recursive:true,force:true});}
});

console.log({passed,failed});
process.exitCode=failed?1:0;
