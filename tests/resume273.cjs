'use strict';
// Generated publications, private journals. The worker, account and price logic are real.
const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {rig,day,base}=require('./observer187.cjs');
const {input,settings}=require('./premium232.cjs');
function exercise(mode){
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'apex-resume273-'));
  const env={APEX_SR_PAPER:JSON.stringify(settings)};
  let ctx=rig({disk,env});
  const file=path.join(disk,'evolution-'+day+'.jsonl');
  const rows=()=>fs.readFileSync(file,'utf8').trim().split('\n').map(JSON.parse);
  const lead=i=>({key:'NIFTY|OPT|'+day+'|25000|CE',rr:'CE',expiry:day,strike:25000,src:'apex_edge',
    qty:975,lots:15,id:2,entry:100.25,t_in:base+i,trigger_t:base+i-.25});
  let seq=0;
  const trades=[];
  function send(i,pos=null,price=100,close=false){
    const {s,packet}=input(i,{price,extra:{pos,trades,...(close?{phase:'CLOSED',feed:'DONE'}:{})}});
    ctx.pipe.emit('line','anchors\t'+JSON.stringify(packet));ctx.send(seq+=2,i,s);
  }
  try{
    const p=lead(1);
    send(0);send(1,p);
    if(mode==='pending'){
      ctx.start();send(3,p);send(4,p);send(5,null,100,true);
      const log=rows();
      assert.ok(log.some(r=>r.kind==='account_miss'&&r.book==='A0'&&r.outcome==='unknown'));
      assert.ok(!log.some(r=>r.kind==='account_buy'||r.kind==='account_sell'));
      assert.equal(log.at(-1).accounts.books.A0.cash,settings.start);
      assert.equal(log.at(-1).accounts.books.A0.missed,1);
      return log;
    }
    send(2,p);
    assert.ok(rows().some(x=>x.kind==='account_buy'&&x.book==='A0'));
    const open=mode==='held';
    if(!open){
      // Both the source and the independent branch exit on the same publication.
      const px=mode==='loss'?75:125;
      send(3,{...p,pending:{since:base+3}},px);
      trades.push({...p,t_out:base+4,exit_trigger_t:base+3,exit:px+1,why:'test'});
      send(4,null,px+1);
    }
    const cash=open?settings.start:rows().find(x=>x.kind==='account_sell'&&x.book==='A0').cashAfter;
    if(mode==='torn')fs.appendFileSync(file,'{"seq":');
    if(mode==='corrupt'){
      const list=rows();list.at(-1).seq+=3;
      fs.writeFileSync(file,list.map(x=>JSON.stringify(x)).join('\n')+'\n');
    }
    const before=fs.readFileSync(file);
    if(mode==='foreign'){
      ctx.stop();
      ctx=rig({disk,env:{...env,APEX_GATEWAY_BUILD_ID:'deadbeef'}});
    }else ctx.start();
    send(9,open?p:null);
    if(['torn','corrupt','foreign'].includes(mode)){
      assert.deepEqual(fs.readFileSync(file),before);
      assert.ok(ctx.err.some(x=>x.includes('Evolution')));
      return;
    }
    const first=rows().find(r=>r.kind==='resumed');
    assert.ok(first,'worker abandoned the unfinished Evolution journal');
    assert.equal(first.previous,base+(open?2:4));
    assert.equal(first.at,base+9);
    assert.equal(first.seconds,open?7:5);
    assert.equal(first.unknown,1);
    const unknown=rows().filter(r=>r.kind==='path'&&r.reason==='interrupted');
    assert.equal(unknown.length,1);assert.deepEqual(unknown[0].marks,[]);
    assert.equal(unknown[0].outcome,'unknown');
    assert.ok(!rows().some(r=>r.at===base+9&&['account_buy','account_sell','funded'].includes(r.kind)));
    if(open){
      assert.ok(rows().some(r=>r.kind==='account_fault'&&r.book==='A0'&&r.outcome==='unknown'));
      assert.equal(rows().filter(r=>r.kind==='idea'&&r.book==='lead').length,1);
    }else{
      const next=lead(10);
      send(10,next);send(11,next);
      const order=rows().find(r=>r.kind==='account_buy'&&r.book==='A0'&&r.at===base+11);
      assert.ok(order);assert.equal(order.cash,cash);
      assert.ok(mode==='loss'?order.qty<975:order.qty>975,'do not reset to opening cash after a sale');
      ctx.start();send(15,next);
    }
    send(16,null,100,true);
    const log=rows(),end=log.at(-1);
    assert.equal(end.kind,'finish');
    assert.equal(log.filter(r=>r.kind==='start').length,1);
    assert.equal(log.filter(r=>r.kind==='resumed').length,open?1:2);
    assert.equal(end.accounts.books.A0.cash,cash);
    assert.equal(end.accounts.books.A0.invalid,true);
    assert.equal(end.accounts.books.A0.trades,open?0:1);
    assert.equal(end.branches.apex_edge.books.apex_edge_base.cash,cash);
    assert.deepEqual(log.map(r=>r.seq),log.map((_,i)=>i+1));
    assert.equal(new Set(log.filter(r=>r.kind==='idea').map(r=>r.id)).size,open?1:2);
    assert.equal(log.filter(r=>r.kind==='account_sell'&&r.book==='A0').length,open?0:1);
    const bytes=fs.readFileSync(file);ctx.start();send(17,null,100,true);
    assert.deepEqual(fs.readFileSync(file),bytes);
    return log;
  }finally{
    ctx.stop();fs.rmSync(disk,{recursive:true,force:true});
  }
}
if(process.argv.includes('--json'))console.log(JSON.stringify(exercise('cash')));
else {for(const mode of ['cash','loss','pending','held','torn','corrupt','foreign'])exercise(mode);console.log('7 restart cases passed');}
