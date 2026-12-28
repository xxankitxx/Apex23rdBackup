'use strict';
// docs/195 step 1 (25 Dec): each time a price chart loses its history or starts again, the day's record says why, when,
// how long it had been watched and what was lost. Constructed publications only.   node tests/resets195_25dec.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.join(__dirname,'observer187.cjs'),'utf8');
const {rig,pos,base,day}=new Function('require','__dirname',js.slice(0,js.indexOf('let passed=0'))+';return {rig,pos,base,day}')(require,__dirname);
let passed=0,failed=0;const realNow=Date.now;
function test(name,fn){
  try{fn();passed++;console.log('PASS',name);}
  catch(e){failed++;console.error('FAIL',name,'|',e.message.slice(0,500));}
  finally{Date.now=realNow;}
}
const FILE=path.join('generated','nifty_breadth_42006.json');
// One publication with a futures price. `stamp` is the exchange second of the last trade, `quote` the age of the last quote.
const fut=(t,px,{stamp=Math.floor(base+t),quote=.2,...more}={})=>{
  const age=base+t-stamp;
  return {fut_ltp:px,fut:px,fut_hi:25060,fut_lo:24940,fut_prev:25200,fut_age:quote,fut_trade_stamp_s:stamp,fut_trade_age_s:age<0?null:age,...more};
};
// A departure, a visit and an escape: after these five seconds 25,000 is a tested support.
const HELD=[25010,25010,25001,25010,25010];
const rows=r=>r.rows(),entries=x=>x.flatMap(o=>o.resets||[]),sums=x=>x.flatMap(o=>o.resetSums||[]);
const off=a=>a.map(v=>v===null?null:+(v-base).toFixed(2));
function start(on=false){
  const r=rig();r.seq=0;r.pub=(t,extra,received)=>r.send(r.seq+=2,t,extra,received);
  if(on)global.window.ApexSwitches={...global.window.ApexSwitches,LEVEL_HISTORY_REPAIR:true};
  return r;
}
const walk=(r,path=HELD,from=0)=>path.forEach((px,i)=>r.pub(from+i+.4,fut(from+i+.4,px)));
const last=x=>x.filter(o=>o.votes).at(-1).votes[4];

test('a late print that erases the futures chart: reason, both sets of clocks, watched time, tested levels lost',()=>{
  const r=start();walk(r);
  r.pub(5.4,fut(5.4,25010,{stamp:base+3}));          // stamped a second before the last one (base+4)
  const x=rows(r);r.stop();
  const a=entries(x);
  assert.deepEqual(a.map(e=>[e.chart,e.why,e.kind]),[['FUT','recorder started','started'],['FUT','late print','erased']]);
  assert.deepEqual([a[1].by,a[1].watched,a[1].lost],[1,4,1]);
  assert.deepEqual(off(a[1].old),[4.4,4,4.2],'old publication, trade, quote');
  assert.deepEqual(off(a[1].new),[5.4,3,5.2],'new publication, trade, quote');
  assert.equal(x[4].votes,undefined);assert.equal(last(x).sup_level,null,'and the row shows the level is gone');
});
test('the same late print with the repair switch on: nothing erased, nothing written but the count, the level stays',()=>{
  const r=start(true);walk(r);
  r.pub(5.4,fut(5.4,25010,{stamp:base+3}));r.pub(60.4,fut(60.4,25010));
  const x=rows(r);r.stop();
  assert.deepEqual(entries(x).filter(e=>e.why==='late print'),[]);
  assert.equal(last(x.slice(0,6)).sup_level,25000);
  assert.equal(sums(x)[0].keptLate,1,'one late print met and survived');
});
test('no trade for some seconds: started again, tested levels kept, the open visit left undecided',()=>{
  const r=start();walk(r,[25010,25010,25001,25010,25001]);           // the second visit is open
  for(const t of [5.4,6.4,7.4,8.4,9.4,10.4])r.pub(t,fut(t,25001,{stamp:base+4}));
  r.pub(15.4,fut(15.4,25010,{stamp:base+15}));                        // away again: the unseen test must not count as held
  const x=rows(r);r.stop();const e=entries(x).at(-1);
  assert.equal(e.kind,'restarted');assert.equal(e.lost,0);assert.equal(e.kept,1);assert.equal(e.undecided,1);
  assert.deepEqual([last(x).sup_level,last(x).sup_held],[25000,1]);
  assert.deepEqual([off(e.old)[1],off(e.new)[1]],[4,15]);
});
test('the silence names itself: no trade, exchange stamp ahead of the laptop clock, quote silent',()=>{
  const seen=[];
  for(const bad of [t=>fut(t,25010,{stamp:base-1}),t=>fut(t,25010,{stamp:Math.ceil(base+t)}),t=>fut(t,25010,{quote:6.2})]){
    const r=start();walk(r);
    r.pub(5.4,bad(5.4));r.pub(6.4,fut(6.4,25010));
    const e=entries(rows(r)).at(-1);r.stop();seen.push([e.why,e.by,e.kind]);
  }
  assert.deepEqual(seen,[['no trade',6.4,'restarted'],['stamp ahead',.6,'restarted'],['quote silent',6.2,'restarted']]);
});
test('a quote that landed while the engine was reading its table is never called silence, switch off or on',()=>{
  // The engine then publishes no quote age at all (dashboard_evidence.py): the quote is the newest there is, not an old one.
  // With part 10's first patch in and the repair on, the quote before it covers that look, so nothing is lost.
  const covered=/const late = repair\(\)/.test(fs.readFileSync(path.join(__dirname,'../apex/static/insight-levels.js'),'utf8'));
  for(const on of [false,true]){
    const r=start(on);walk(r);
    r.pub(5.4,fut(5.4,25010,{quote:null}));r.pub(6.4,fut(6.4,25010));
    const e=entries(rows(r)).filter(v=>v.chart==='FUT').slice(1).map(v=>[v.why,v.by??null,v.kind,v.kept]);
    r.pub(61.4,fut(61.4,25010));
    const m=sums(rows(r))[0];r.stop();
    assert.deepEqual(e,covered&&on?[]:[['no quote age',null,'restarted',1]],'switch '+on);
    assert.deepEqual(m.noFuture,{'no quote age':1},'switch '+on);
  }
});
test('a futures price without any trade time says just that, with no invented number of seconds',()=>{
  const r=start();walk(r);
  r.pub(5.4,fut(5.4,25010,{fut_trade_stamp_s:null,fut_trade_age_s:null}));r.pub(6.4,fut(6.4,25010));
  const e=entries(rows(r)).at(-1);r.stop();
  assert.deepEqual([e.why,e.by??null,e.kind],['no trade time',null,'restarted']);
});
test('a break of the whole feed carries its cause in words: reconnect, no publication, paused',()=>{
  let r=start();walk(r);r.pub(5.4,fut(5.4,25010,{reconnects:1}));
  let e=entries(rows(r)).at(-1);r.stop();
  assert.deepEqual([e.why,e.cause,e.kind,e.kept],['reconnect','0 reconnects, 0 gaps became 1 reconnects, 0 gaps','restarted',1]);
  r=start();walk(r);r.pub(11.4,fut(11.4,25010));
  e=entries(rows(r)).at(-1);r.stop();
  assert.deepEqual([e.why,e.cause],['no publication','nothing arrived for 7 s']);
  r=start();walk(r);r.pub(5.4,fut(5.4,25010,{health:{lag_s:-6.2}}));r.pub(6.4,fut(6.4,25010));
  e=entries(rows(r)).at(-1);r.stop();
  assert.deepEqual([e.why,e.cause],['paused','Feed delay outside range']);
});
test('another expiry inherits nothing, and the record says what it lost',()=>{
  const r=start();walk(r);r.pub(5.4,fut(5.4,25010,{w0:'2026-12-31'}));
  const x=rows(r),e=entries(x).at(-1);r.stop();
  assert.deepEqual([e.chart,e.why,e.kind,e.lost,e.watched],['FUT','expiry changed','erased',1,4]);
  assert.deepEqual(off(e.old),[4.4,4,4.2]);
  assert.equal(last(x).sup_level,null);assert.equal(last(x).gaps,0);
});
test('a level found clearly through after a break counts as broken unseen, and the record says so',()=>{
  const r=start();walk(r);r.pub(5.4,fut(5.4,24990,{reconnects:1}));
  const x=rows(r),e=entries(x).at(-1);r.stop();
  assert.equal(e.unseen,1);assert.equal(last(x).sup_level,null);
});
test('many in one minute: the list is short, the sum is complete',()=>{
  const r=start();let late=0;
  for(let i=1;i<60;i++){
    r.pub(i+.2,fut(i+.2,25010));
    if(i>1){r.pub(i+.7,fut(i+.7,25010,{stamp:base+i-1}));late++;}
  }
  r.pub(60.2,fut(60.2,25010));
  const x=rows(r);r.stop();const a=entries(x),s=sums(x);
  assert.equal(s.length,1);assert.equal(s[0].minute,'10:00');
  assert.equal(s[0].FUT['late print'],late);
  assert.equal(s[0].all,late,'the start is not a loss');
  assert.ok(a.filter(e=>e.why==='late print').length===20,'listed '+a.length);
  assert.equal(s[0].listed,a.filter(e=>e.kind!=='started').length);
  assert.ok(Buffer.byteLength(JSON.stringify(s[0]))<400);
  assert.ok(a.every(e=>Buffer.byteLength(JSON.stringify(e))<330));
});
test('seconds without a usable futures price are counted by cause, once per publication',()=>{
  const r=start();
  for(let i=0;i<20;i++)r.pub(i+.4,fut(i+.4,25010,i%2?{stamp:Math.ceil(base+i+.4)}:{}));
  r.pub(60.4,fut(60.4,25010));
  const s=sums(rows(r));r.stop();
  assert.equal(s[0].publications,20);assert.deepEqual(s[0].noFuture,{'stamp ahead':10});
});
test('nothing happened in a minute: nothing is written',()=>{
  const r=start();
  for(let i=0;i<130;i+=1)r.pub(i+.4,fut(i+.4,25010));
  const x=rows(r);r.stop();
  assert.deepEqual(entries(x).map(e=>e.kind),['started']);assert.deepEqual(sums(x),[]);
});
test('premium charts: the held contract is listed as the futures are, the others are mostly summed, the wider market only summed',()=>{
  const r=start(),made=t=>{
    const marks={};
    for(const k of [24850,24900,24950,25000,25050,25100,25150])for(const rr of ['CE','PE'])marks[k+'|'+rr]=[100,base+Math.floor(t)];
    r.stored.set(FILE,JSON.stringify({day,made:base+t,stream:'cash',anchors:{day,expiry:'2026-12-24',generation:0,previous:'2026-12-22',second:'2026-12-21',
      made:base+t,marks,options:{},future:{today:25030,previous:25075,second:24950,expiry:'2026-12-24',pivots:[]}}}));
  };
  const p={...pos,strike:25150,key:'NIFTY|OPT|2026-12-24|25150|CE'};
  for(const t of [0,1,2]){made(t+.3);r.pub(t+.4,fut(t+.4,25010,{pos:p}));}
  made(3.3);r.pub(3.4,fut(3.4,25010,{pos:p,health:{lag_s:-6.2}}));     // paused: every chart starts again after it
  made(4.3);r.pub(4.4,fut(4.4,25010,{pos:p}));
  for(let t=5;t<=60;t++){made(t+.3);r.pub(t+.4,fut(t+.4,25010,{pos:p}));}
  const x=rows(r);r.stop();const a=entries(x).filter(e=>e.why==='paused'),s=sums(x)[0];
  assert.ok(a.some(e=>e.chart==='FUT'));assert.ok(a.some(e=>e.chart==='25150|CE'));
  assert.equal(a.filter(e=>!['FUT','25150|CE'].includes(e.chart)).length,4);
  assert.deepEqual([s.FUT,s.held,s.options],[{paused:1},{paused:1},{paused:8}]);
  assert.equal(s.all,10);assert.equal(s.listed,6);
  const first=entries(x).filter(e=>e.kind==='started').map(e=>e.chart);
  assert.deepEqual(first,['FUT','25150|CE'],'why a held premium has no tested level yet: its chart began now');
});
test('a failed append keeps the entries for the next row; each is written once',()=>{
  const r=start();walk(r);
  let fail=true,text=r.logs;
  Object.defineProperty(r,'logs',{configurable:true,get:()=>text,set:v=>{if(fail)throw Error('disk');text=v;}});
  r.pub(5.4,fut(5.4,25010,{stamp:base+3}));
  assert.equal(entries(rows(r)).length,1);
  fail=false;r.pub(6.4,fut(6.4,25010));r.pub(7.4,fut(7.4,25010));
  const a=entries(rows(r));r.stop();
  assert.deepEqual(a.map(e=>e.why),['recorder started','late print']);assert.deepEqual(off(a[1].new),[5.4,3,5.2]);
});
test('a disk that refuses for half an hour cannot make the waiting list grow; the counts stay right',()=>{
  const r=start();walk(r);
  let fail=true,text=r.logs,late=0;
  Object.defineProperty(r,'logs',{configurable:true,get:()=>text,set:v=>{if(fail)throw Error('disk');text=v;}});
  for(let i=6;i<1800;i+=4){r.pub(i+.2,fut(i+.2,25010));r.pub(i+.7,fut(i+.7,25010,{stamp:base+i-1}));late++;}
  fail=false;r.pub(1800.2,fut(1800.2,25010));
  const x=rows(r),o=x.at(-1);r.stop();
  assert.ok(o.resets.length<=200,'waiting '+o.resets.length);
  assert.equal(o.resetSums.length,30);assert.equal(o.resetSums.reduce((n,s)=>n+(s.FUT?.['late print']||0),0),late);
});
test('listening changes no reading: the same publications with and without it give the same rows and snapshot',()=>{
  const got=[];
  for(const listen of [true,false]){
    const r=start();if(!listen)global.window.ApexLevels.heard=undefined;
    walk(r);let seed=7;
    for(let i=5;i<140;i++){
      seed=seed*1103515245+12345&0x7fffffff;const px=25000+(seed%41)-20,k=seed%13;
      r.pub(i+.2,fut(i+.2,px,k===0?{stamp:base+i-2}:k===1?{stamp:base+i+1}:k===2?{quote:7}:k===3?{health:{lag_s:9}}:{}));
      if(i>20)r.pub(i+.7,fut(i+.7,px+1,{pos:i>60&&i<90?{...pos,t_in:base+60}:null}));
    }
    const snap=r.read();assert.ok(snap.health.bytes>0);delete snap.health.bytes;      // the size of the day's file itself
    got.push([rows(r).map(({resets,resetSums,...o})=>o),snap,entries(rows(r)).length]);r.stop();
  }
  assert.deepEqual(got[0][0],got[1][0]);assert.deepEqual(got[0][1],got[1][1]);
  assert.ok(got[0][2]>5);assert.equal(got[1][2],0);
});
test('the page has no listener, and nothing is collected there',()=>{
  const w={niftyBreadth:[]};
  new Function('window',fs.readFileSync(path.join(__dirname,'..','apex','static','insight-levels.js'),'utf8'))(w);
  assert.equal(w.ApexLevels.heard,undefined);
  const s=(t,px,more)=>({mode:'live',now:new Date((base+t+19800)*1000).toISOString().slice(0,19).replace('T',' '),published_s:base+t,w0:'2026-12-24',feed:'LIVE',
    reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},atm:25000,eq:[],fo_close:'15:30',...fut(t,px,more)});
  for(const [t,px,more] of [[.4,25010],[1.4,25010,{stamp:base-1}],[2.4,25010],[3.4,25010,{stamp:base+4}],[4.4,25010]])
    assert.ok(w.ApexLevels(s(t,px,more),'CE',{}).structure);
});
test('a listener that fails cannot stop a reading, a row or the snapshot; nothing of it is in the snapshot',()=>{
  const r=start();global.window.ApexLevels.heard=()=>{throw Error('broken');};
  walk(r);r.pub(5.4,fut(5.4,25010,{stamp:base+3}));
  assert.equal(rows(r).length,6);assert.equal(r.read().at,base+5.4);assert.equal(r.read().health.failures,0);r.stop();
  const q=start();walk(q);q.pub(5.4,fut(5.4,25010,{stamp:base+3}));
  assert.ok(entries(rows(q)).length>1);assert.doesNotMatch(q.stored.get(q.snap),/resets|late print/);q.stop();
});
test('a new observer process says that it began again',()=>{
  const r=start();walk(r);r.start();r.pub(5.4,fut(5.4,25010));r.pub(6.4,fut(6.4,25010));
  const a=entries(rows(r));r.stop();
  assert.deepEqual(a.map(e=>[e.why,off(e.new)[0]]),[['recorder started',.4],['recorder started',5.4]]);
});
console.log({passed,failed});process.exitCode=failed?1:0;
