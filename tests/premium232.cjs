'use strict';
// Generated prices, clocks and depth, never a market tape. All fills, costs and
// recovery use production observer code. Explicit factor fixtures in unit cases.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {rig,base,day}=require('./observer187.cjs');
const settings={start:100000,stop:10,target:20,hold:1800,entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'};
function input(i,{rr='CE',price=100,f=i*.4,peer=i,iv=15,spread=.25,qty=4000,age=.1,ga=.1,extra={}}={}){
  const t=base+i,bid=price,ask=bid+spread,d=rr==='CE'?1:-1;
  const depth={stamp:t-age,received:t-age,bids:[[bid,qty]],asks:[[ask,qty]]};
  const markets=peer==null?{}:{'BANKNIFTY|FUT':[55000+d*peer,t-.1]};
  const anchors={day,expiry:day,generation:0,made:t-.05,context:{depth:{['25000|'+rr]:depth},markets}};
  const packet={day,made:t-.05,anchors};
  const s={mode:'live',now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),published_s:t,
    phase:'CTS',feed:'LIVE',health:{lag_s:.1},reconnects:0,blackout:{on:false,gaps_today:0},conductor:{policy:'pair'},
    voice:{buys_until:'14:45',books:[{book:'apex_edge',state:'waiting',text:'Watching a pullback'}]},
    w0:day,atm:25000,lot_size:65,slice_limit:1755,fut_ltp:25000+d*f,fut_age:.1,fut_trade_stamp_s:t-.1,
    fut_trade_age_s:.1,spot:24980+d*f,spot_range:{age:.1},book:{capital_exact:100000},greek_age_s:ga,
    heroes:[{strike:25000,rr,id:2,bid,ask,bqty:qty,aqty:qty,age_s:age,depth_age_s:age,depth_bid:bid,
      depth_bqty:qty,iv,delta:d*.55,vega:4,gamma:.001,theta:-.2}],...extra};
  return {s,packet};
}
function generate(dir,restart=true){
  const disk=path.join(dir,'evidence');fs.mkdirSync(disk);
  const r=rig({env:{APEX_SR_PAPER:JSON.stringify(settings)},disk});
  let n=0;
  function send(i,opt){
    const {s,packet}=input(i,opt);
    r.pipe.emit('line','anchors\t'+JSON.stringify(packet));
    r.send(n+=2,i,s);
  }
  try{
    for(let i=0;i<=180;i+=2)send(i);
    const a=r.read();
    assert.equal(a.premium?.breaks,1,JSON.stringify(r.err));
    assert.ok(a.labExpansion.arm,JSON.stringify(a.premium.latest));
    assert.equal(a.labContinuation.skipped,1,'no invented confirmation on sparse data');
    send(181,{price:101});send(182,{price:102});
    assert.equal(r.read().labExpansion.pos?.qty,975,JSON.stringify(r.read().labExpansion));
    send(183,{price:126});send(184,{price:125});
    assert.equal(r.read().labExpansion.closed,1,JSON.stringify(r.read().labExpansion));
    if(restart){
      r.start();send(185,{price:125});
      assert.equal(r.read().labExpansion.closed,1,'restart keeps the sale');
      assert.ok(r.read().premium.warning.includes('Restart'));
      send(186,{extra:{phase:'CLOSED',feed:'DONE'}});
    }else{
      for(let i=186;i<=362;i+=2)send(i,{price:i>300?96:125});
      send(363,{extra:{phase:'CLOSED',feed:'DONE'}});
    }
    assert.ok(r.read().labExpansion.ended);
    assert.doesNotMatch(r.err.join(' '),/failed|unavailable|exception|stopped/i);
  }finally{r.stop();}
}
function fixture(rr='CE',opts={}){
  const {ApexPremiumLab,ApexSRPaper}=global.window,lab=ApexPremiumLab.create(settings);
  lab.reset(day);
  const accounts=ApexPremiumLab.modes.map(name=>ApexSRPaper.createResearch(settings,lab.strategy(name)));
  accounts.forEach(a=>a.reset(day));
  const data=[],logs=[[],[],[]];
  function send(i,opt={}){
    const {s,packet}=input(i,{rr,...opts,...opt});
    global.window.niftyBreadth=[packet];
    const rows=['stocks','flow','structure'].map(id=>({id,value:opt[id]??40,quality:1}));
    const factor={side:rr,at:s.published_s,strike:25000,rows};
    const f=opt.rolled?{candidates:new Map([['NIFTY|OPT|'+day+'|25000|'+rr,factor]])}:{current:factor};
    lab.advance(s,f,!!opt.end);
    data.push(...lab.events());lab.logged();
    accounts.forEach((a,j)=>{a.observe(s,null,!!opt.end);logs[j].push(...a.events());a.logged();});
    return accounts.map(a=>structuredClone(a.snapshot()));
  }
  for(let i=0;i<180;i+=2)send(i,opts.warm?.(i));
  return {send,data,logs,lab};
}
function splitExit(finalBid){
  const {send}=fixture();
  send(180);send(181,{price:101});send(182,{price:102});
  for(let i=183;i<=199;i++)send(i,{price:109});
  send(200,{price:105,flow:-50,f:70});
  send(201,{price:104,f:69});
  send(202,{price:finalBid,f:68});
  const a=send(203,{price:finalBid,f:67});
  assert.ok(a.every(x=>x.closed===1&&!x.pos&&!x.pending));
  return a.map(x=>{
    const t=x.trades[0];return {name:x.ranking,entry:t.entry,qty:t.qty,exit:t.exit,
      peak:t.peak,fees:t.fees,net:t.net,reason:t.reason};
  });
}
function units(){
  for(const rr of ['CE','PE']){
    const {send,data,lab}=fixture(rr);
    assert.ok(send(180).every(a=>a.arm&&a.arm.test.econ.mid>0));
    assert.equal(lab.snapshot().latest.confirm.peer,30);
    assert.ok(send(181,{price:101}).every(a=>a.pending?.action==='buy'&&!a.pos));
    assert.ok(send(182,{price:102}).every(a=>a.pos?.qty===975&&a.pos.entry===102.25));
    for(let i=183;i<=198;i++)send(i,{price:109});
    const hold=send(199,{price:105,flow:-50});
    assert.ok(hold.every(a=>a.pos&&!a.pending),'favorable futures still running');
    const fade=send(200,{price:105,flow:-50,f:70});
    assert.ok(fade[2].pos.peak<10000&&fade[2].pos.net>0);
    assert.match(fade[2].pending.reason,/protect net peak/);
    assert.ok(!fade[0].pending&&!fade[1].pending);
    const sale=send(201,{price:104,f:69})[2];
    assert.equal(sale.trades[0].exit,104);
    assert.ok(sale.cash>100000&&sale.trades[0].fees>0&&sale.trades[0].sellDepth>sale.trades[0].sellTrigger);
    for(let i=202;i<=361;i++)send(i,{price:110});
    const marks=data.filter(x=>x.kind==='mark'&&x.signal===base+180);
    assert.deepEqual(marks.map(m=>m.horizon),[60,180]);
    assert.ok(marks.every(m=>m.net>0&&m.at>=m.signal+m.horizon&&m.qty===975));
  }
  for(const [opt,reason] of [[{spread:10},/costs/],[{ga:null},/Greeks/],[{qty:65},/depth/],
      [{extra:{pos_pending:{}}},/occupied/]]){
    const a=fixture().send(180,opt);
    assert.ok(a.every(r=>r.skipped===1&&reason.test(r.why)),a[0].why);
  }
  for(const opt of [{stocks:-5},{flow:0},{structure:-30},{peer:null},{peer:50}]){
    const a=fixture().send(180,opt);
    assert.ok(a[0].arm&&!a[1].arm&&!a[2].arm&&a[2].lastSkip);
  }
  {
    const {send,lab}=fixture('CE',{warm:i=>({f:i<120?i*.4:i<=150?50-(i-120)*.2:44+(i-150)*.2})});
    const a=send(180,{f:55});
    assert.ok(lab.snapshot().latest.confirm.previous<0);
    assert.match(a[1].lastSkip,/Recovery or reversal/);
  }
  {
    const {send}=fixture();
    send(180);send(181,{price:101});
    const bad=send(182,{price:102,spread:10});
    assert.ok(bad.every(a=>a.skipped===1&&!a.pos&&a.cash===100000));
  }
  {
    const {send}=fixture();send(180);
    assert.ok(send(181,{price:101,qty:65}).every(a=>a.arm&&!a.pending),'thin top bid cannot confirm');
    assert.ok(send(182,{price:102}).every(a=>a.pending));
    assert.ok(send(183,{price:100}).every(a=>!a.pos&&a.lastSkip.includes('faded')));
  }
  {
    const {send,lab}=fixture('CE',{warm:i=>({iv:40-i*.06})});
    const stressed=send(180,{iv:29.2}),e=lab.snapshot().latest.econ;
    assert.ok(e.stableIV>0&&e.mid<0&&stressed[0].lastSkip.includes('costs'),
      'declining IV can erase a favorable directional move');
  }
  {
    const {send}=fixture();send(180);
    const back=send(181,{price:103,f:65});
    assert.ok(back.every(a=>!a.arm&&!a.pending&&a.skipped===1));
  }
  {
    const {send,data}=fixture();send(180);send(181,{price:102});
    assert.ok(send(182,{price:103,age:1.5}).every(a=>a.pending&&!a.pos));
    assert.ok(send(190,{price:105}).every(a=>!a.pos&&!a.pending));
    assert.ok(data.filter(e=>e.kind==='mark').every(e=>e.net===null));
    assert.equal(data.filter(e=>e.kind==='mark').length,2);
  }
  {
    const {send,lab}=fixture();
    send(180,{extra:{fut_trade_age_s:null}});assert.equal(lab.snapshot().breaks,0);
    send(181);assert.equal(lab.snapshot().ready,true);
    assert.equal(lab.snapshot().breaks,1);
  }
  {
    const {send,lab}=fixture();
    send(179,{f:72});send(179.5,{f:80});send(180,{f:76});
    assert.equal(lab.snapshot().breaks,0,'earlier intrasecond high remains in the range');
    send(180.5,{f:81});assert.equal(lab.snapshot().breaks,1);
    send(180.8,{f:78});send(180.9,{f:83});
    assert.equal(lab.snapshot().breaks,2,'intrasecond reversal re-arms the next break');
    send(181,{end:true});lab.reset(day,lab.snapshot());
    lab.advance(input(182).s,null,true);assert.equal(lab.events().length,0);
  }
  {
    const {send,lab}=fixture();send(180);send(181,{price:101});
    assert.ok(send(182,{price:102,extra:{atm:25050},rolled:true}).every(a=>a.pos?.strike===25000));
    const strategy=lab.strategy('continuation');
    assert.equal(strategy.until({champion:'conductor',conductor:{policy:'pair'},entry_window:'09:25-15:30'}),'14:45');
    assert.equal(strategy.until({conductor:{buys_until:'12:30'}}),'12:30');
    assert.equal(strategy.until({} ),null);
  }
  const down=splitExit(90),up=splitExit(125);
  assert.ok(down[1].net<0&&down[2].net>0&&up[1].net>up[2].net);
  assert.equal(down[2].net,up[2].net,'earlier decision cannot depend on the later path');
  console.log('PASS CE and PE scenarios, continuation, depth, held profit protection, later fills, overlap, gaps and marks');
  console.log(JSON.stringify({generatedOnly:true,down,up}));
}
module.exports={input,settings};
if(require.main===module){
  if(process.argv[2])generate(process.argv[2],process.argv[3]!=='complete');
  else{
    const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'premium232-'));
    try{generate(tmp);units();}finally{fs.rmSync(tmp,{recursive:true,force:true});}
  }
}
