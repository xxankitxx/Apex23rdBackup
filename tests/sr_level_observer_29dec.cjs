'use strict';
// 29 Dec: the three level books inside the real observer (apex/session_evidence.cjs), on a NEW
// temporary directory. Only the S/R factor is injected; quotes, accounts, journals and the
// snapshot are the observer's own. Loading observer187.cjs runs its own cases first.
const {rig,day,base}=require('./observer187.cjs');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'apex-sr-level-'));
const env={APEX_SR_PAPER:JSON.stringify({start:100000,stop:10,target:20,hold:1800,
  entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'})};
const expiry='2026-12-24';
const structure=s=>{
  const [value,quality,level,strength]=s.testScore;
  const row={id:'structure',budget:15,value,quality,points:15*quality*value/100,
    reactions:{FUT:{support:level?{level,strength,count:2}:null,resistance:null}}};
  return {side:'CE',at:s.published_s,rows:[null,null,null,null,row]};
};
const r=rig({env,disk:dir,structure});
let n=0;
function send(i,fut,value,bid=100,{level=25000,strength=70,close=false}={}){
  const t=base+i,ask=bid+1,qty=4000;
  const depth={stamp:t-.1,received:t-.1,bids:[[bid,qty]],asks:[[ask,qty]]};
  const anchors={day,expiry,generation:0,made:t-.05,context:{depth:{'25000|CE':depth}}};
  r.pipe.emit('line','anchors\t'+JSON.stringify({day,made:t-.05,anchors}));
  r.send(n+=2,i,{testScore:[value,.6,level,strength],phase:close?'CLOSED':'CTS',feed:close?'DONE':'LIVE',
    w0:expiry,lot_size:65,slice_limit:1755,fut_ltp:fut,fut_age:.1,fut_trade_stamp_s:t-.1,
    fut_trade_age_s:.1,spot:24980,spot_range:{age:.1},book:{capital_exact:100000},
    heroes:[{strike:25000,rr:'CE',id:2,bid,ask,bqty:qty,aqty:qty,age_s:.1,depth_age_s:.1,depth_bid:bid,depth_bqty:qty}]});
  return r.read();
}
const journal=name=>fs.readFileSync(path.join(dir,name+day+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
try{
  let pack=send(0,25010,-30);                       // the score points the other way: book 2 will refuse
  for(const k of ['srLevel','srAgree','srTrap','srPaper','srPaperWeighted'])assert.equal(pack[k].start,100000,k+' reaches the snapshot');
  assert.deepEqual([pack.srLevel.book,pack.srAgree.book,pack.srTrap.book],['srLevel','srAgree','srTrap']);
  assert.deepEqual(pack.srLevel.watch,{level:25000,side:'support',strength:70,state:'ready'});
  // An opening line in each journal tells an idle book from a missing one.
  for(const p of ['sr-level-','sr-agree-','sr-trap-','sr-paper-','sr-paper-weighted-'])assert.equal(journal(p).length,1,p);
  pack=send(1,25002,-30);
  assert.equal(pack.srLevel.pending.action,'buy');
  assert.match(pack.srAgree.why,/Score does not agree/);
  assert.equal(pack.srTrap.signals,0);
  pack=send(2,25002,-30);
  assert.equal(pack.srLevel.pos.qty,975);assert.equal(pack.srLevel.pos.entry,101);
  // A restart while holding: the position comes back from its own journal, marked incomplete.
  r.start();
  pack=send(3,25003,-30,105);
  assert.equal(pack.srLevel.pos.qty,975);
  assert.match(pack.srLevel.warning,/restarted during holding/);
  assert.equal(pack.srObserver.restarts,1);
  pack=send(4,25003,-30,124);
  assert.equal(pack.srLevel.pending.reason,'Net target');
  pack=send(5,25003,-30,124);
  assert.equal(pack.srLevel.closed,1);assert.equal(pack.srLevel.wins,1);
  assert.ok(pack.srLevel.cash>119000);
  // The other accounts never moved.
  assert.deepEqual([pack.srAgree.cash,pack.srAgree.skipped,pack.srTrap.cash,pack.srPaper.cash,pack.srPaperWeighted.cash],
    [100000,1,100000,100000,100000]);
  // Book 3: the support breaks by six, price is back within five minutes.
  send(6,25004,-30);send(7,24993,-30,100,{level:null});send(8,24991,-30,100,{level:null});
  pack=send(9,25001,-30);
  assert.equal(pack.srTrap.pending.rr,'CE');assert.equal(pack.srTrap.pending.extreme,24991);
  pack=send(10,25001,-30);
  assert.equal(pack.srTrap.pos.qty,975);
  pack=send(11,24990,-30,100,{level:null});
  assert.equal(pack.srTrap.pending.reason,'Break low or high passed');
  pack=send(12,24990,-30,96,{level:null});
  assert.equal(pack.srTrap.closed,1);assert.equal(pack.srTrap.losses,1);
  const kinds=name=>journal(name).flatMap(l=>l.events.map(e=>e.kind));
  assert.deepEqual(kinds('sr-agree-'),['skipped']);
  // A torn level journal stops that one book only.
  fs.appendFileSync(path.join(dir,'sr-agree-'+day+'.jsonl'),'{torn');
  r.start();
  pack=send(13,25004,-30);
  assert.equal(pack.srAgree.disabled,true);
  assert.ok(!pack.srLevel.disabled&&!pack.srTrap.disabled&&!pack.srPaper.disabled&&!pack.srPaperWeighted.disabled);
  assert.equal(pack.srLevel.closed,1);assert.equal(pack.srTrap.closed,1);
  pack=send(20700,25000,0,96,{close:true});
  for(const k of ['srLevel','srTrap','srPaper'])assert.equal(pack[k].ended,true,k);
  assert.equal(pack.health.failures,0);
  assert.deepEqual(kinds('sr-level-'),['signal','bought','sell trigger','sold','end']);
  assert.deepEqual(kinds('sr-trap-'),['signal','bought','sell trigger','sold','end']);
  const sold=journal('sr-level-').flatMap(l=>l.events).find(e=>e.kind==='sold').trade;
  assert.deepEqual([sold.level,sold.strength,sold.side,sold.score,sold.quality,sold.fut,sold.reason],
    [25000,70,'support',-30,.6,25002,'Net target']);
  assert.equal(journal('sr-level-').at(-1).account.cash,pack.srLevel.cash);
  console.log('PASS level books in the observer · snapshot fields, own journals, restart while holding, failed break, session end, one torn journal');
}finally{r.stop();fs.rmSync(dir,{recursive:true,force:true});}
