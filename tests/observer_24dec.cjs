'use strict';
// 23 Dec, the ideas observer made cheaper with the same output, and the LIVE call kept with its readings.
// Constructed publications only; the pipe, the clock and the disk are in memory.   node tests/observer_24dec.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function helpers(file,stop,names){
  const js=fs.readFileSync(path.join(__dirname,file+'.cjs'),'utf8'),at=js.indexOf(stop);
  assert.ok(at>0);
  return new Function('require','__dirname',js.slice(0,at)+';return {'+names+'}')(require,__dirname);
}
const {rig,day1,pos,closed,base,day}=helpers('observer187','let passed=0','rig,day1,pos,closed,base,day');
const D=helpers('dashboard_169',"test('AVWAP timing",'model,data,pos');
const apex=path.join(__dirname,'..','apex'),{encoder}=require(path.join(apex,'session_evidence.cjs'));
const plain=x=>JSON.parse(JSON.stringify(x));
let passed=0,failed=0;const realNow=Date.now;
function test(name,fn){
  try{fn();passed++;console.log('PASS',name);}
  catch(e){failed++;console.error('FAIL',name,e.stack);}
  finally{Date.now=realNow;}
}
let seed=11;const rnd=()=>(seed=(seed*1103515245+12345)&0x7fffffff)/0x7fffffff;

test('the quick rounding is the number toFixed gives, in every file that has it',()=>{
  const values=[0,-0,.005,-.005,.015,1.005,2.675,-1.005,1e-9,-1e-9,1e11,1e13,1e21,NaN,Infinity,-Infinity,99.995,.0005,8.345];
  for(let i=0;i<60000;i++){const m=10**Math.floor(rnd()*10-4);values.push((rnd()-.5)*m,Math.round((rnd()-.5)*2e5)/2000);}
  for(const file of ['model','levels','stocks']){
    const js=fs.readFileSync(path.join(apex,'static','insight-'+file+'.js'),'utf8');
    const text=/const P10=[\s\S]*?\n {2}\};\r?\n/.exec(js);assert.ok(text,file);
    const near=new Function(text[0]+'return near;')();
    for(const x of values)for(const d of [1,2,3,4]){
      const want=Number(x.toFixed(d)),got=near(x,d);
      if(!Object.is(got,want))assert.fail(file+' '+x+' to '+d+': '+got+' for '+want);
    }
  }
  const js=fs.readFileSync(path.join(apex,'static','insight-research.js'),'utf8');
  const price=new Function('ok','return '+/const price=(x=>\{[\s\S]*?\n {2}\});/.exec(js)[1])(Number.isFinite);
  for(const x of values)assert.ok(Object.is(price(x),Number.isFinite(x)?+x.toFixed(3):null),'research '+x);
});

test('the snapshot encoder writes exactly the bytes of JSON.stringify, again and again',()=>{
  const from=new WeakMap(),encode=encoder(p=>from.get(p));
  const text=['','a','₹ ’ ·','"q"\\\n\u2028','\ud800'];
  const any=n=>{const k=Math.floor(rnd()*(n?9:7));
    return k===0?null:k===1?undefined:k===2?rnd()*1e3:k===3?-0:k===4?NaN:k===5?rnd()<.5:k===6?text[Math.floor(rnd()*5)]:
      k===7?Array.from({length:Math.floor(rnd()*4)},()=>any(n-1)):Object.fromEntries(['a','2','1','ü','rows'].slice(Math.floor(rnd()*5)).map(k=>[k,any(n-1)]));};
  const entries=[],stages=[],events=[],series=[];
  for(let i=0;i<120;i++){
    if(i%9===0)entries.push(['t'+i,{at:i,text:text[2],x:any(2)}]);
    if(i%15===0)stages.push(['t'+i,{fill:{at:i,call:{v:2,x:{a:null}}}}]);
    if(i%15===5&&stages.length)stages.at(-1)[1].close={gap:true,note:'x'};
    if(i%4===0)events.push({at:i,k:'25000|CE',size:-65,words:'₹',from:i%8?null:3});
    if(i%2)series.push({t:i,v:any(1)});series.length&&(series.at(-1).v=any(1));     // the last point still moves
    const pulses=events.slice(-6).map(e=>{const p={...e,response:rnd(),age:i-e.at,state:'gone',now:any(0)};from.set(p,e);return p;});
    const shared=[any(3),any(3),{b:any(2)}].map(x=>x&&typeof x==='object'?x:{x});
    const reading=k=>({rows:[0,1,2].map(j=>({id:'r'+j,facts:j?undefined:shared[2],breakdown:shared[0],items:[k],reactions:shared[1]})),text:k?'t'+k:undefined,side:'CE'});
    const same=reading(0);
    const pack={version:1,day,at:i,journal:{scope:'s',entries:[...entries],stages:[...stages]},
      analysis:i%17===3?null:{books:[{k:1,pulses,pulse:pulses[0]??null,strongest:pulses.at(-1)??null},{k:2,pulses:[],pulse:null}],
        queue:i%5?{events:pulses,strongest:pulses[0]??null,strongestAny:{plain:1}}:undefined,series:[...series],other:any(3)},
      held:i%3?null:reading(1),candidates:[['a',same],['b',reading(2)],['c',same]],health:any(2),worker:'w'};
    const got=encode(pack);
    assert.equal(got.toString(),JSON.stringify(pack),'pack '+i);
  }
  // larger than the first buffer
  const big={version:1,text:'₹'.repeat(700000),worker:'w'};
  assert.ok(encode(big).equals(Buffer.from(JSON.stringify(big))));
});

test('a reading the observer throws away leaves the next trade the same record and the same words',()=>{
  const run=brief=>{
    const w=D.model(true),flows=w.ApexFlows,asked=[];
    w.ApexFlows=(s,rr,x)=>{asked.push(!!x.brief);const f=flows(s,rr,x);
      return {...f,position:{...f.position,facts:{record:{oi_changed:4,oi_confirmed:0,oi_half:3,oi_set_aside:1}}}};};
    const m=w.ApexEvidence.create();
    m.next(D.data(100),'CE');assert.equal(m.idle(),true);
    m.next(D.data(100.75),'CE',null,4,'w',brief);                       // the frame the trade is pinned to
    const s=D.data(102,{...D.pos});
    s.conductor.alignment={key:D.pos.key,t_in:D.pos.t_in,trigger_t:D.pos.trigger_t,rr:D.pos.rr,src:D.pos.src,source_instance:D.pos.src,expected:[],rows:[]};
    const f=m.next(s,'CE');
    assert.equal(m.idle(),false);
    return {asked,journal:plain(m.journal()),current:plain(f.current)};
  };
  const full=run(false),brief=run(true);
  assert.ok(brief.asked.includes(true)&&!full.asked.includes(true));
  assert.equal(full.journal.entries.length,1);
  assert.match(full.journal.entries[0][1].text,/No OI change has both premium and IV confirmation/);
  assert.deepEqual(brief.journal,full.journal);assert.deepEqual(brief.current,full.current);
});

// ------------------------------------------------------------ the page's side files, read by the observer
const LIVE=n=>path.join('generated',n+'_42006.json');
const minute='10:00',trade={key:pos.key,name:pos.key,t_in:pos.t_in,rr:'CE',side:'CE',strike:25000,book:'test',open:true};
const files=()=>({
  side_watch:{ok:true,day,made:base,t:minute,calls:'clear',puts:'away'},
  premium_hold:{ok:true,day,t:minute,events:[{active:true,side:'CE'}]},
  agree:{ok:true,day,made:base+3.15,trade,agree:[{held:true},{held:true},{held:true}],disagree:[{held:true}]},
  trade_card:{ok:true,held:true,ready:true,made:base+3.15,trade,desks:[{readings:[{verdict:'fewer'},{verdict:'fewer'},{verdict:'more'}]}]},
  forecast_lab:{ok:true,day,t:base+3,path:[{h:120,mu:2,sd:10}]}});
function fillWith(change){
  const r=rig(),f=files();change?.(f);
  for(const [k,v] of Object.entries(f))if(v!==null)r.stored.set(LIVE(k),typeof v==='string'?v:JSON.stringify(v));
  r.send(2,0);r.send(4,1);r.send(6,3.2,{pos});
  const st=r.read().journal.stages;
  r.stop();
  assert.equal(st.length,1);
  return st[0][1].fill.call;
}
test('the call kept with a fill has its version and every reading, side files included',()=>{
  const c=fillWith();
  assert.deepEqual(Object.keys(c),['v',...(global.window.ApexEvidence.turned().length?['sw']:[]),'b','total','n','of','x']);   // sw: the switches turned, when any is
  assert.equal(c.v,5);assert.equal(c.of,9);
  assert.deepEqual(Object.keys(c.x),['evidence','winchance','reach','forecast','conditions','sidenow','books','sidewatch','premium','desks','lab']);
  assert.deepEqual([c.x.books,c.x.sidewatch,c.x.premium,c.x.desks,c.x.lab],[.5,1,.5,.333,.5]);
  assert.deepEqual([c.x.winchance,c.x.reach],[null,null]);
  assert.equal(c.n,Object.entries(c.x).filter(([k,v])=>v!==null&&k!=='winchance'&&k!=='reach').length);
});
test('missing, half-written, old, or about another fill: the reading is missing, never zero',()=>{
  const none=c=>[c.x.books,c.x.sidewatch,c.x.premium,c.x.desks,c.x.lab];
  assert.deepEqual(none(fillWith(f=>{for(const k in f)f[k]=null;})),[null,null,null,null,null]);
  assert.deepEqual(none(fillWith(f=>{for(const k in f)f[k]=JSON.stringify(f[k]).slice(0,-9);})),[null,null,null,null,null]);
  assert.deepEqual(none(fillWith(f=>{for(const k in f)f[k]=[7,'null','[]','{"ok":true}','""'][Object.keys(f).indexOf(k)]+'';})),[null,null,null,null,null]);
  assert.deepEqual(none(fillWith(f=>{f.side_watch.made-=300;f.premium_hold.t='09:50';f.agree.day='2026-12-22';
    f.trade_card.made-=1;f.forecast_lab.t-=60;})),[null,null,null,null,null]);
  assert.deepEqual(none(fillWith(f=>{f.agree.trade={...trade,t_in:pos.t_in-60};f.trade_card.trade={...trade,book:'another'};})),[null,1,.5,null,.5]);
  assert.deepEqual(none(fillWith(f=>{f.agree.trade={...trade,open:false};f.trade_card.held=false;f.forecast_lab.day='2026-12-22';})),[null,1,.5,null,null]);
});
// Until 25 Dec the recorder asked for `date` (only the forecaster's "stopped" message has it) and for a copy under 10 s old,
// while the copy on disk is renewed every 15 s: not one of the eleven totals kept on 24 Dec had this reading.
test('the forecaster\'s file as it is written live: its `day`, and a disk copy up to 22 s old; older, stopped or yesterday\'s is missing',()=>{
  const lab=change=>fillWith(f=>change(f.forecast_lab)).x.lab,lean=global.window.ApexEvidence.CALL.full.lean;
  for(const old of [0,9,15.8,21])assert.equal(lab(l=>{l.t=base+3.2-old;}),lean,old+' s old');
  assert.equal(lab(l=>{l.t=base+3.2-25;}),null);
  assert.equal(lab(l=>{l.day='2026-12-22';}),null);
  assert.equal(lab(l=>{delete l.day;l.date=day;l.ok=false;}),null);
});
test('while flat the files about a trade are never opened (docs/194: the two about the market are, for the record); held, only when a trade opens or a file changed',()=>{
  const r=rig(),reads={},get=r.stored.get.bind(r.stored);
  r.stored.get=p=>{const k=path.basename(String(p));reads[k]=(reads[k]||0)+1;return get(p);};
  for(const [k,v] of Object.entries(files()))r.stored.set(LIVE(k),JSON.stringify(v));
  for(let i=0;i<4;i++)r.send(2+2*i,i*.75);
  for(const k of ['agree','trade_card'])assert.equal(reads[k+'_42006.json'],undefined,k);
  assert.ok(reads['premium_hold_42006.json']>0&&reads['forecast_lab_42006.json']>0);
  r.send(10,3.2,{pos});assert.ok(reads['agree_42006.json']>0);
  const at={...reads};r.send(12,3.7,{pos});                             // the same second: not even looked at
  for(const k of ['premium_hold','agree','trade_card','forecast_lab'])assert.equal(reads[k+'_42006.json'],at[k+'_42006.json'],k);
  r.stop();
  // a real file: parsed once until it changes
  const js=fs.readFileSync(path.join(apex,'session_evidence.cjs'),'utf8'),body=/ {2}const sideFiles=new Map\(\);\n {2}function side\(name\)\{[\s\S]*?\n {2}\}\n/.exec(js.replace(/\r/g,''))[0];
  let mtimeMs=1,parsed=0,text='{"ok":true}';
  const side=new Function('fs','path','live','suffix',body+'return side;')(
    {statSync:()=>({size:text.length,mtimeMs,ctimeMs:mtimeMs}),readFileSync:()=>{parsed++;return text;}},path,'x','');
  side('a');side('a');side('a');assert.equal(parsed,1);
  mtimeMs=2;text='{"ok":';assert.equal(side('a'),null);assert.equal(side('a'),null);assert.equal(parsed,3);   // tried again
  text='{"ok":true}';assert.deepEqual(side('a'),{ok:true});
});
test('the call record keeps versions apart; a record without one is version 1',()=>{
  const E=D.model().ApexEvidence,mk=(i,b,money,v)=>({held:false,trade:{key:'K'+i,t_in:i,pnl_rs:money},stages:{fill:{call:{...(v===undefined?{}:{v}),b,total:1,n:3,of:9}}}});
  const r=E.callRecord([mk(1,'take',5),mk(2,'take',-5),mk(3,'take',5,2),mk(4,'away',-5,2),mk(5,'take',5,4),mk(6,'take',5,'2'),mk(7,'away',-5,5)]);
  assert.deepEqual(plain(r.versions),{1:{take:[1,2],cheaper:[0,0],away:[0,0],none:[0,0]},
    2:{take:[1,1],cheaper:[0,0],away:[0,1],none:[0,0]},4:{take:[1,1],cheaper:[0,0],away:[0,0],none:[0,0]},
    5:{take:[0,0],cheaper:[0,0],away:[0,1],none:[0,0]}});
  assert.deepEqual(plain(r.counts),plain(r.versions[5]));
  assert.deepEqual(r.rows.map(x=>x.id),['K7@7']);
});
test('after a restart both the old and the larger call come back whole, and a full day stays inside the limits',()=>{
  const first=rig();for(const [k,v] of Object.entries(files()))first.stored.set(LIVE(k),JSON.stringify(v));
  day1(first);
  const saved=first.read(),snap=saved.journal.stages[0][1];
  assert.equal(snap.fill.call.v,5);assert.ok(snap.close.call);
  first.stop();
  for(const old of [false,true]){
    const r=rig(),pack=plain(saved);
    if(old)for(const k of ['fill','decision','close'])if(pack.journal.stages[0][1][k]?.call)pack.journal.stages[0][1][k].call={b:'take',total:31.5,n:6,of:11};
    r.stop();r.stored.set(r.snap,JSON.stringify(pack));r.start();
    r.send(100,14.2,{trades:[closed]});
    assert.deepEqual(r.read().journal.stages,pack.journal.stages);assert.equal(r.read().health.restoreFailures,0);
    r.stop();
  }
  // 32 trades (the most kept), four stages each: what the larger call adds to the snapshot
  const call=Buffer.byteLength(JSON.stringify(snap.fill.call));
  assert.ok(call<330,'one call is '+call+' bytes');assert.ok(32*4*call<45000);
});
console.log({passed,failed});
process.exitCode=failed?1:0;
