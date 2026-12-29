'use strict';
// Controlled observer comparison. Generated input only, no engine, market data,
// live files or browser. Each run has its own private real disk and a fresh
// instance of the same observer187 line harness. Earlier sources are read from
// the specific local commit or its equivalent public release without checkout.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {execFileSync}=require('node:child_process'),{createHash}=require('node:crypto');
const {input,settings}=require('../../tests/premium232.cjs'),{base,day}=require('../../tests/observer187.cjs');
const root=path.resolve(__dirname,'../..');
const git=(...args)=>execFileSync('git',args,{cwd:root,stdio:['ignore','pipe','pipe']});
const old=['6769ee83aa50e77064617dc89036b2a0f89df501','a52ed77cd8bc9f926b9f0053c37a579e32d0d3bc']
  .find(h=>{try{git('cat-file','-e',h+'^{commit}');return true;}catch{return false;}});
assert.ok(old,'Need the 29 Dec release commit locally');
const keys=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion','labContinuation','labProtection'];
const logs=['sr-paper','sr-paper-weighted','sr-level','sr-agree','sr-trap','premium-expansion','premium-continuation','premium-protection'];
const scripts=['insight-levels','insight-stocks','insight-flows','insight-model','insight-research','insight-extremes',
  'sr-history','sr-paper','sr-level-books','premium-lab'];
const extra=['discovery234','execution234','forward234'];
const dir=require.main===module?fs.mkdtempSync(path.join(os.tmpdir(),'apex-observer234-')):null;
const hash=()=>createHash('sha256');
const count=1201, warm=480;
function setup(variant){
  const folder=path.join(dir,variant);
  const files=['apex/session_evidence.cjs',...[...scripts,...(variant==='current'?extra:[])].map(n=>'apex/static/'+n+'.js')];
  const digest=hash();
  for(const f of [...files,'tests/observer187.cjs']){
    const data=variant==='base'&&f!=='tests/observer187.cjs'?git('show',old+':'+f):fs.readFileSync(path.join(root,f));
    const p=path.join(folder,f);
    fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,data);
    digest.update(f+'\0').update(data);
  }
  return {rig:require(path.join(folder,'tests/observer187.cjs')).rig,sha256:digest.digest('hex')};
}
function message(i,count){
  const off=i/4;
  // A sustained break followed by a retracement, including an all-in open and close.
  const f=off*.4-(off>240&&off<=270?24:0);
  const price=100+(off>=181?1:0)+(off>=182?1:0)+(off>=183?24:0)-(off>=184?1:0);
  const {s,packet}=input(off,{f,price});
  s.champion='conductor';s.trades=[];s.pos=null;
  const poll=Math.floor(off/90)*90;
  s.pressure={chain_age:off-poll,pair_skew_s:.25};
  s.chain_stamp_s=base+poll;s.chain_expiry=day;
  s.chain=Array.from({length:21},(_,k)=>[24500+50*k,100000+poll+k,110000+2*poll+k]);
  const seed=s.heroes[0],side=packet.anchors.context.depth['25000|CE'];
  for(let j=0;j<count;j++){
    const n=Math.floor(j/2),strike=25000+(n%2?-(n+1)/2:n/2)*50;
    const d=j%2?-1:1,rr=d===1?'CE':'PE';
    const bid=d===1?price:200-price;
    const h={...seed,id:2+j,strike,rr,delta:d*.55,bid,ask:bid+.25,depth_bid:bid,ttq:10000+i*65,
      sbo:100,sso:100,sb:20000,ss:20000,agg_b:50,agg_s:25,imb_o:d*Math.sin(i/25),imb_q:d*Math.sin(i/25)};
    s.heroes[j]=h;
    if(j<8)packet.anchors.context.depth[strike+'|'+rr]={...side,bids:[[h.bid,4000]],asks:[[h.ask,4000]],volume:h.ttq};
  }
  return [base+off,'anchors\t'+JSON.stringify(packet),2*(i+1)+'\t'+JSON.stringify(s)];
}
function stats(values){
  const a=values.slice().sort((x,y)=>x-y);
  const pct=q=>+a[Math.ceil(a.length*q)-1].toFixed(3);
  return {n:a.length,p50:pct(.5),p95:pct(.95),p99:pct(.99),max:pct(1),
    handler_per_s:+(1000*a.length/a.reduce((x,y)=>x+y,0)).toFixed(1)};
}
function measure(api,variant,width){
  const disk=fs.mkdtempSync(path.join(dir,'journals-'));
  const observer=api.rig({env:{APEX_SR_PAPER:JSON.stringify(settings)},disk});
  const totals=hash(),inputs=hash(),times=[],fast=[],full=[];
  let checkpoints=0,snap;
  try{
    for(let i=0;i<count;i++){
      const [t,anchors,payload]=message(i,width);
      inputs.update(anchors).update(payload);
      observer.now=t;
      // Excludes fixture generation, simulated clock advancement and verification.
      // Includes JSON parse, evidence and account code, serialization and temp I/O.
      const started=process.hrtime.bigint();
      observer.pipe.emit('line',anchors);
      observer.pipe.emit('line',payload);
      const elapsed=Number(process.hrtime.bigint()-started)/1e6;
      if(i>=warm){
        times.push(elapsed);
        (i%4?fast:full).push(elapsed);
      }
      if(i%4)continue;
      snap=observer.read();checkpoints++;
      assert.equal(snap.at,t);
      assert.equal(snap.srObserver.publications,i+1);
      assert.equal(snap.premium.seen,i+1);
      for(const field of ['gapCount','publicationGaps','guardCount','rejected'])assert.equal(snap.srObserver[field],0,field);
      for(const field of ['gaps','ageRejected','inputRejected','reordered','seqResets','failures','snapshotFailures','detailFailures'])
        assert.equal(snap.health[field],0,field);
      for(const key of keys){
        assert.equal(snap[key]?.at,t,key);assert.ok(!snap[key].disabled,key);
        totals.update(JSON.stringify(snap[key])+'\n');
      }
      totals.update(JSON.stringify(snap.srObserver)+'\n');
      if(variant==='current'){
        assert.equal(snap.opportunity?.publications,i+1,observer.err.join(' '));
        assert.equal(snap.opportunity.interruptions,0);
      }
    }
    assert.equal(observer.rows().length,checkpoints);
    assert.ok(snap.labExpansion.closed>=1,'active trade required');
    if(variant==='current')assert.ok(snap.opportunity.quoted>=1&&snap.opportunity.marked>=1);
  }finally{observer.stop();}
  for(const file of logs)totals.update(fs.readFileSync(path.join(disk,file+'-'+day+'.jsonl')));
  const proof={inputs:inputs.digest('hex'),accounts:totals.digest('hex'),checkpoints,publications:count,
    gaps:snap.srObserver.publicationGaps,closed:snap.labExpansion.closed};
  return {proof,times,fast,full,diagnostics:snap.opportunity&&{signals:snap.opportunity.opportunities,
    priced:snap.opportunity.quoted,marked:snap.opportunity.marked,projected:snap.opportunity.projected}};
}
// The break in the paired case precedes the model's fourth complete interval.
// Exercise the fully warm model separately. Quotes are acquired through the
// production all-in depth checks, outside the timed forecast call.
function measureForecast(width){
  global.window={evidenceObserver:true};
  for(const file of ['insight-levels','insight-flows','insight-research','forward234']){
    const where=path.join(root,'apex/static',file+'.js');
    delete require.cache[require.resolve(where)];require(where);
  }
  const {ApexResearch:R,ApexForward234:F}=window;
  const clock=base+700;
  const history=Array.from({length:690},(_,i)=>({
    t:clock-690+i,f:25100+i/4+3*Math.sin(i/20),
    book:{'25000CE':[112+i/50,15+.1*Math.cos(i/15)],'25000PE':[88-i/50,15+.1*Math.sin(i/13)]}
  }));
  const [,a,line]=message(2800,width),s=JSON.parse(line.split('\t')[1]);
  window.niftyBreadth=[JSON.parse(a.split('\t')[1])];
  const contracts=['CE','PE'].map(rr=>{
    const leg={key:'NIFTY|OPT|'+day+'|25000|'+rr,expiry:day,strike:25000,rr};
    const buy=R.shadowQuote(s,leg,clock-1,settings.start);
    assert.ok(buy.qty>0&&buy.qty%s.lot_size===0,buy.why);
    const bid=R.shadowQuote(s,{...leg,qty:buy.qty},clock-1,0);
    assert.equal(bid.qty,buy.qty);
    const fee=Math.round(100*R.fees(buy.qty,buy.qty*buy.price,true,s.slice_limit))/100;
    return {leg,buy,bid,fee};
  });
  const times=[];
  for(let i=0;i<2560;i++){
    const {leg,buy,bid,fee}=contracts[i%2];
    const start=process.hrtime.bigint(),m=F.forecast(s,history,leg,buy,bid,fee);
    const duration=Number(process.hrtime.bigint()-start)/1e6;
    assert.equal(m.blocks,10,m.why);assert.ok(Number.isFinite(m.expected)&&m.low<=m.expected&&m.expected<=m.high);
    if(i>=512)times.push(duration);
  }
  console.log(JSON.stringify({width,blocks:10,qty:contracts.map(x=>x.buy.qty),forecast_ms:stats(times)}));
}
if(require.main!==module){
  module.exports={message,keys,logs,scripts,extra,settings,count,warm,stats};
  return;
}
try{
  if(process.argv.includes('--forecast')){
    for(const width of [8,150])measureForecast(width);
    return;
  }
  const api={base:setup('base'),current:setup('current')};
  console.log(JSON.stringify({old,sourceHashes:[api.base.sha256,api.current.sha256],node:process.version,warm}));
  for(const width of [8,150]){
    let reference;
    const agg={base:{times:[],fast:[],full:[]},current:{times:[],fast:[],full:[]}};
    for(const variant of ['base','current','current','base']){
      const run=measure(api[variant],variant,width);
      reference??=run.proof;
      assert.deepEqual(run.proof,reference,'Existing eight books or publication receipt changed');
      for(const k of ['times','fast','full'])agg[variant][k].push(...run[k]);
      console.log(JSON.stringify({width,variant,elapsed_ms:stats(run.times),diagnostics:run.diagnostics}));
    }
    const summary={};
    for(const [name,groups] of Object.entries(agg))
      summary[name]={all_ms:stats(groups.times),repeats_ms:stats(groups.fast),whole_seconds_ms:stats(groups.full)};
    console.log(JSON.stringify({width,proof:reference,summary}));
  }
}finally{fs.rmSync(dir,{recursive:true,force:true});}
