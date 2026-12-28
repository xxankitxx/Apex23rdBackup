'use strict';
// 25 Dec: the page's own stream can run late (a busy laptop), so a good observer reply arrives 0.8 to 3.8 s AHEAD of the page.
// Such a reply is early, not wrong: it waits for the page's own publication of that second and is never used before.
// Constructed publications, in-memory fetch and clock.  STATIC=dir node tests/early_reply_25dec.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const dir=process.env.STATIC||path.join(__dirname,'../apex/static');
const {state,packet,w,build,t}=new Function('require','__dirname',
  fs.readFileSync(path.join(__dirname,'screen171.cjs'),'utf8').split('async function run()')[0]+'\nreturn {state,packet,w,build,t};')(require,__dirname);
const source=fs.readFileSync(path.join(dir,'session-panel.js'),'utf8');
const buy=(d,o={})=>({...state(d),pos:{key:'NIFTY|OPT|2026-12-24|25000|CE',rr:'CE',strike:25000,qty:65,t_in:t+1.5,trigger_t:t+1,entry:95,src:'spot_pb45',mark_stale:false,...o}});
function tab(){
  const reports=[],asked=[],calc=w.ApexEvidence.create(),mock={addEventListener(){},parentElement:{addEventListener(){}}};
  const win={ApexEvidence:w.ApexEvidence,DashboardHealth:{receive:(...a)=>reports.push(a)}};
  let ms=0,open=null;const timers=[];
  const fetch=(_,o)=>{asked.push(ms);return new Promise((yes,no)=>{open={yes,no};o.signal.addEventListener('abort',()=>no(Error('abort')));});};
  new Function('window','document','fetch','performance','setTimeout','clearTimeout',source)(win,{getElementById:()=>mock},fetch,{now:()=>ms},f=>{timers.push(f);return timers.length;},()=>{});
  const settled=()=>new Promise(done=>setImmediate(done));
  return {reports,asked,calc,
    // One publication reaching the page, `wait` ms after the last: ask, work out the tab's own reading, choose.
    page(s,wait=500){ms+=wait;win.SessionPanel.load(s,calc,()=>{});const own=calc.next(s,'CE'),f=win.SessionPanel.choose(s,own,calc);
      assert.ok(!f.pack||f.pack.at<=s.published_s,'a reading of a later second was used');return {own,f,stamp:f.sessionStamp??null,pack:f.pack?.at??null};},
    waiting:()=>!!open,
    async reply(p,delay=60,header=build){ms+=delay;const o=open;open=null;assert.ok(o,'nothing was asked');
      o.yes({ok:true,headers:{get:k=>k==='X-Apex-Build'?header:'running'},json:()=>p});await settled();return reports.at(-1)[2];},
    async lose(){const o=open;open=null;o.no(Error('down'));await settled();return reports.at(-1)[2];}};
}
const cases=[],test=(name,fn)=>cases.push({name,fn});
test('a reply 2 s ahead of a late page waits, is not used before its second, and is used exactly then',async()=>{
  const b=tab();b.page(state(0));assert.equal(await b.reply(packet(state(2))),'','it was called invalid');
  for(const d of [.5,1,1.5]){const x=b.page(state(d));assert.equal(x.stamp,null);assert.equal(x.pack,null);assert.equal(x.f,x.own);}
  assert.equal(b.asked.length,1,'asked again while one waits');
  const x=b.page(state(2));assert.equal(x.stamp,t+2);assert.equal(x.pack,t+2);assert.equal(b.asked.length,2,'the next one is asked for at once');
});
test('up to 5 s after its travel time is early; more is refused, and is not used later either',async()=>{
  for(const [d,good] of [[.5,true],[3.8,true],[5,true],[5.2,false],[30,false]]){
    const b=tab();b.page(state(0));const why=await b.reply(packet(state(d)),0);
    assert.equal(why===''||why===undefined,good,d+' s: '+why);
    const x=b.page(state(d));assert.equal(x.stamp,good?t+d:null,d+' s');
  }
});
test('while one waits, the reply before it stays in use with its own time',async()=>{
  const b=tab();b.page(state(0));await b.reply(packet(state(0)));
  b.page(state(1),1000);assert.equal(await b.reply(packet(state(3))),'');
  for(const d of [1.5,2,2.5])assert.equal(b.page(state(d)).pack,t);
  assert.equal(b.page(state(3)).stamp,t+3);
});
test('another day, account, build, count or a damaged reply is refused early or not, now and at its second',async()=>{
  const damage=[p=>{p.day='2026-12-24';},p=>{p.journal.scope+='x';},p=>{p.build='0';},p=>{p.analysis.counts.last--;},p=>{p.version=2;},
    p=>{p.candidates=null;},p=>{p.tx=null;},p=>{p.health=null;},p=>{p.at=null;}];
  for(const hurt of damage){const p=packet(state(2));hurt(p);
    const b=tab();b.page(state(0));assert.ok(await b.reply(p),String(hurt));
    for(const d of [1,2,2.5]){const x=b.page(state(d));assert.equal(x.pack,null,String(hurt));if(b.waiting())await b.lose();}}
  const b=tab();b.page(state(0));assert.ok(await b.reply(packet(state(2)),60,'170.0'));assert.equal(b.page(state(2)).stamp,null);
});
test('a trade the early reply does not know is refused at its second; the same purchase is used',async()=>{
  const b=tab();b.page(state(0));assert.equal(await b.reply(packet(state(2))),'');                     // flat in the reply
  assert.equal(b.page(buy(2)).stamp,null);assert.match(b.reports.at(-1)[2],/invalid/);                    // held on the page
  const c=tab();c.page(state(0));assert.equal(await c.reply(packet(buy(2))),'');                       // the reply already knows the purchase
  assert.equal(c.page(state(1)).pack,null);assert.equal(c.page(buy(2)).stamp,t+2);
  for(const other of [{qty:130},{strike:25050,key:'NIFTY|OPT|2026-12-24|25050|CE'},{t_in:t+1.7},{src:'orb45'}]){
    const d=tab();d.page(state(0));await d.reply(packet(buy(2)));assert.equal(d.page(buy(2,other)).stamp,null,JSON.stringify(other));
    const e=tab();e.page(state(0));await e.reply(packet(buy(2)));assert.equal(e.page(buy(3,other)).pack,null,JSON.stringify(other));  // its second was skipped
  }
});
test('a page that skips the very second uses it as an ordinary earlier reading, up to 4.5 s old',async()=>{
  const b=tab();b.page(state(0));await b.reply(packet(state(2)));b.page(state(1));
  let x=b.page(state(3));assert.equal(x.stamp,null);assert.equal(x.pack,t+2);
  const c=tab();c.page(state(0));await c.reply(packet(state(2)));assert.equal(c.page(state(7)).pack,null);
});
test('a page late by 2 s, or by 4, all the time still gets readings: the waiting one is never pushed out',async()=>{
  for(const late of [2,4]){const b=tab();let used=0,packs=0,n=0;
    for(let d=0;d<=40;d+=.5){const x=b.page(state(d),440);n++;if(x.stamp!=null)used++;if(x.pack!=null)packs++;
      if(b.waiting())assert.equal(await b.reply(packet(state(d+late)),60),'');}
    assert.ok(used>=Math.floor(38/(late+1)),late+' s late: used '+used);assert.ok(packs>=n-2*late-2,late+' s late: a reading in '+packs+' of '+n);}
});
test('a page that stops does not wait for ever, a failure drops the waiting one, and a clock going back is refused',async()=>{
  const b=tab();b.page(state(0));await b.reply(packet(state(4)));
  b.page(state(.5),3000);assert.equal(b.asked.length,1);b.page(state(1),3500);assert.equal(b.asked.length,2,'never asked again');
  assert.ok(await b.lose());assert.equal(b.page(state(4),500).stamp,null);
  const c=tab();c.page(state(0));await c.reply(packet(state(4)));c.page(state(1),7000);
  assert.match(await c.reply(packet(state(2))),/regressed/);assert.equal(c.page(state(4),10).pack,null);
  const d=tab();d.page(state(0));await d.reply(packet(state(4)));d.page(state(1),7000);
  assert.equal(await d.reply(packet(state(5))),'');assert.equal(d.page(state(4),10).pack,null);assert.equal(d.page(state(5)).stamp,t+5);  // one waits: the newest
});
(async()=>{let bad=0;for(const {name,fn} of cases){try{await fn();console.log('ok',name);}catch(e){bad++;console.log('FAIL',name,'|',e.message.split('\n')[0]);}}
  console.log(`${cases.length-bad} of ${cases.length} passed`);process.exitCode=bad?1:0;})();
