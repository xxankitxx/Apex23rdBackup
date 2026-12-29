'use strict';
// Synthetic snapshots and account checkpoints. Optional reference is a Doc 239 source folder.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {encoder}=require('../apex/session_evidence.cjs');
const {rig,base,day}=require('./observer187.cjs');
const {settings}=require('./premium232.cjs');
const old=process.argv[2]?require(path.resolve(process.argv[2],'apex/session_evidence.cjs')):null;
const freeze=Object.freeze;
function point(i){
  return freeze({at:base+i,value:i,clock:'10:00',quality:.95,spot:24995+i,fut:25007+i,
    support:freeze({level:24992,strength:70}),resistance:freeze({level:25017,strength:67})});
}
const list=i=>freeze(Array.from({length:5},(_,j)=>point(i+j)));
const encode=encoder(),prior=old?.encoder();
const p={worker:'test',srHistory:{support:list(1),resistance:list(-10),supportPoints:list(7),resistancePoints:list(-15)}};
const writes=[];
const timings=[[],[]];
for(let i=0;i<120;i++){
  if(i===60)p.srHistory.support=list(13);
  p.srHistory.last=base+i;
  p.srHistory.rows=[point(i)];
  const truth=Buffer.from(JSON.stringify(p));
  assert.ok(encode(p).equals(truth));
  if(prior)assert.ok(prior(p).equals(truth));
  if(prior&&process.argv.includes('--times')){
    const versions=[prior,encode];
    for(let j=0;j<20;j++){
      const k=(j+i)%2,fn=versions[k],t=process.hrtime.bigint();
      const bytes=fn(p);
      const elapsed=Number(process.hrtime.bigint()-t)/1e3;
      assert.ok(bytes.equals(truth));
      if(i>=20)timings[k].push(elapsed);
    }
  }
}
if(timings[0].length)console.log('Rank slice only, 1000 each in microseconds p50 p95 p99 max',
  timings.map(a=>{a.sort((a,b)=>a-b);return [.5,.95,.99,1].map(x=>a[Math.ceil(a.length*x)-1]);}));
const nested={level:100},item=freeze({support:nested,resistance:null});
for(const v of [freeze([freeze({value:1,support:nested})]),freeze([item]),[{value:1,support:nested}]]){
  p.srHistory.support=v;
  for(let i=0;i<4;i++){
    nested.level++;
    assert.ok(encode(p).equals(Buffer.from(JSON.stringify(p))));
  }
}
function structure(s){
  const row={id:'structure',budget:15,value:45,quality:.8,points:5.4,
    reactions:{FUT:{support:{level:25000,strength:70,count:2},resistance:null}}};
  return {side:'CE',at:s.published_s,rows:[null,null,null,null,row]};
}
function run(script){
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'snap240-'));
  const r=rig({script,env:{APEX_SR_PAPER:JSON.stringify(settings)},disk,structure});
  const snapshots=[];
  try{
    for(const [i,[fut,bid]] of [[25010,100],[25002,100],[25002,100],[25003,124],[25003,123]].entries()){
      const t=base+i*.2,expiry='2026-12-24',qty=4000,ask=bid+1;
      const depth={stamp:t-.04,received:t-.04,bids:[[bid,qty]],asks:[[ask,qty]]};
      const anchors={day,expiry,generation:0,made:t-.02,context:{depth:{'25000|CE':depth}}};
      r.pipe.emit('line','anchors\t'+JSON.stringify({day,made:t-.02,anchors}));
      r.send(2*i+2,i*.2,{phase:'CTS',w0:expiry,lot_size:65,slice_limit:1755,fut_ltp:fut,fut_age:.04,
        fut_trade_stamp_s:t-.04,fut_trade_age_s:.04,spot:24980,spot_range:{age:.04},book:{capital_exact:100000},
        heroes:[{strike:25000,rr:'CE',id:2,bid,ask,bqty:qty,aqty:qty,age_s:.04,depth_age_s:.04,depth_bid:bid,depth_bqty:qty}]});
      assert.equal(r.read().at,t);
      snapshots.push(fs.readFileSync(r.snap,'utf8'));
    }
    assert.equal(r.read().srAgree.closed,1);
    assert.equal(r.read().srLevel.closed,1);
    const files=fs.readdirSync(disk).filter(x=>/^(sr-|premium-)/.test(x)&&x.endsWith('.jsonl'));
    let accounts=0;
    for(const name of files){
      const contents=fs.readFileSync(path.join(disk,name),'utf8');
      for(const line of contents.trimEnd().split('\n')){
        const v=JSON.parse(line);
        assert.equal(JSON.stringify(v),line);
        if(v.account)accounts++;
      }
      snapshots.push(name,contents);
    }
    assert.ok(accounts>=16);
    writes.push(accounts);
    return snapshots;
  }finally{r.stop();fs.rmSync(disk,{recursive:true,force:true});}
}
const current=run();
if(old)assert.deepEqual(current,run(path.resolve(process.argv[2],'apex/session_evidence.cjs')));
console.log('PASS 132 snapshots, five same-second updates, '+writes[0]+' journal lines'+(old?', byte identical to Doc 239':''));
