'use strict';
// A few hand-built observations in a NEW temporary directory. Inject only
// the S/R factor. Exercise the actual rank lists, quote checks, account and
// journal writers and read the very same bytes in the Python report test.
const {rig,day,base}=require('./observer187.cjs');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function generate(dir,settings){
  const env={APEX_SR_PAPER:JSON.stringify(settings)};
  const structure=s=>{
    const [value,quality]=s.testScore;
    const row={id:'structure',budget:15,value,quality,points:15*quality*value/100};
    return {side:'CE',at:s.published_s,rows:[null,null,null,null,row]};
  };
  const disk=path.join(dir,'evidence');
  fs.mkdirSync(disk);
  const r=rig({env,disk,structure});
  let n=0;
  function send(i,value,quality,bid=99,close=false){
    const t=base+i,ask=bid+1,qty=4000;
    const depth={stamp:t-.1,received:t-.1,bids:[[bid,qty]],asks:[[ask,qty]]};
    const anchors={day,expiry:day,generation:0,made:t-.05,context:{depth:{'25000|CE':depth}}};
    r.pipe.emit('line','anchors\t'+JSON.stringify({day,made:t-.05,anchors}));
    r.send(n+=2,i,{testScore:[value,quality],phase:close?'CLOSED':'CTS',feed:close?'DONE':'LIVE',
      w0:day,lot_size:65,slice_limit:1755,fut_ltp:25000+i,fut_age:.1,fut_trade_stamp_s:t-.1,
      fut_trade_age_s:.1,spot:24980,spot_range:{age:.1},book:{capital_exact:100000},
      heroes:[{strike:25000,rr:'CE',id:2,bid,ask,bqty:qty,aqty:qty,age_s:.1,depth_age_s:.1,depth_bid:bid,depth_bqty:qty}]});
  }
  try{
    send(-2700,0,.5);
    for(let i=0;i<5;i++)send(i-6,65-i,.5);
    send(0,50,.90);
    assert.equal(r.read().srPaper.arm,null);
    assert.equal(r.read().srPaperWeighted.arm.points,6.75);
    send(1,50,.9,102);
    send(2,50,.9,104);
    assert.equal(r.read().srPaperWeighted.pos.qty,910);
    send(3,50,.9,133);
    send(4,50,.9,132);
    send(5,95,.2);
    assert.equal(r.read().srPaperWeighted.arm,null);
    assert.equal(r.read().srPaper.arm.score,95);
    send(6,95,.2,102);
    send(7,95,.2,104);
    send(8,95,.2,90);
    send(9,95,.2,89);
    send(20700,0,.5,90,true);
    const pack=r.read();
    assert.equal(pack.srObserver.gapCount,2);
    assert.equal(pack.srObserver.publications,n/2);
    assert.equal(pack.srObserver.rankReadings,15);
    assert.equal(pack.srObserver.lastRankAt,base+9);
    assert.equal(pack.srPaper.losses,1);
    assert.equal(pack.srPaperWeighted.wins,1);
    assert.equal(pack.srPaper.ended&&pack.srPaperWeighted.ended,true);
    assert.equal(pack.analysis.counts.last,base+9);
    assert.equal(pack.health.failures,0);
    return {day,raw:pack.srPaper,weighted:pack.srPaperWeighted};
  }finally{r.stop();}
}
module.exports={generate};
