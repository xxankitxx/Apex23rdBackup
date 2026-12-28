'use strict';
// Offline. Use real scoring, research counts and transport identity with an
// in-memory fetch and monotonic clock. No network, timers or file output.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const source=name=>fs.readFileSync(path.join(__dirname,'../apex/static',name+'.js'),'utf8');
const identity=new Function(source('session-panel').match(/function identity\(s\)\{[\s\S]*?\n\s*\}/)[0]+';return identity;')();
const build=source('dashboard-health').match(/const build='([^']+)'/)[1];
const day='2026-12-23', t=Date.parse(day+'T10:00:00+05:30')/1000;
const state=(delta=0)=>({mode:'live',now:new Date((t+delta+19800)*1000).toISOString().slice(0,19).replace('T',' '),
  published_s:t+delta,gateway_time_s:t+delta,feed:'LIVE',champion:'conductor',atm:25000,w0:'2026-12-24',
  reconnects:0,blackout:{gaps_today:0},health:{lag_s:.1},conductor:{policy:'summit'},trades:[],
  book:{capital:100000},lot_size:65,heroes:['CE','PE'].map(rr=>({rr,strike:25000,ask:100}))});
const w={evidenceObserver:true};
for(const name of ['model','research'])new Function('window',source('insight-'+name))(w);
function packet(s){
  const calc=w.ApexEvidence.create(), f=calc.next(s,'CE');
  return JSON.parse(JSON.stringify({version:1,build,day,at:s.published_s,tx:identity(s),journal:calc.journal(),
    analysis:w.ApexResearch.create().sample(s,f,null),held:s.pos?f.current:null,candidates:[...(f.candidates||[])],
    health:{starts:1,skipped:0,failures:0,capped:false,bytes:0,sequence:2}}));
}
function browser(){
  const reports=[],ready=[],calc=w.ApexEvidence.create(),mock={addEventListener(){},parentElement:{addEventListener(){}}};
  const win={ApexEvidence:w.ApexEvidence,DashboardHealth:{receive:(...args)=>reports.push(args)}};
  let ms=0,resolve;
  const fetch=()=>new Promise(done=>{resolve=done;});
  new Function('window','document','fetch','performance','setTimeout','clearTimeout',source('session-panel'))(
    win,{getElementById:()=>mock},fetch,{now:()=>ms},()=>1,()=>{});
  const panel=win.SessionPanel;
  return {reports,ready,panel,calc,
    async send(s,p,delay=10){
      ms+=1000;
      panel.load(s,calc,packet=>ready.push(packet));
      ms+=delay;
      resolve({ok:true,headers:{get:k=>k==='X-Apex-Build'?build:'running'},json:()=>p});
      await new Promise(done=>setImmediate(done));
      return reports.at(-1);
    }};
}
async function run(){
  const s=state(),p=packet(s),b=browser();
  const valid=async (client,st=s,data=p)=>{
    assert.equal((await client.send(st,data))[2],'');
    const f=client.calc.next(st,'CE');
    assert.equal(client.panel.choose(st,f,client.calc).sessionStamp,st.published_s);
  };
  await valid(b);
  const damage=[
    x=>x.day='2026-12-24',x=>x.at=t+600,x=>x.analysis.counts.n=true,
    x=>x.analysis.counts.last--,x=>x.analysis.counts.expected=0,
    x=>x.analysis.counts.byReference.PE.factors[5]=99,x=>x.analysis.warnings=null,
    x=>x.journal.scope+='x',x=>x.health=null,x=>x.analysis.counts=null
  ];
  for(const mutate of damage){
    const bad=structuredClone(p);mutate(bad);
    const before=b.ready.length;
    assert.ok((await b.send(s,bad))[2],String(mutate));
    assert.equal(before,b.ready.length);
    await valid(b);
  }
  assert.ok((await b.send(s,packet(state(60))))[2]);
  await valid(b);
  const delayed=browser();
  assert.ok((await delayed.send(s,p,2500))[2]);
  assert.equal(delayed.ready.length,0);
  await valid(delayed);
  const ahead=browser(),next=state(1),later=packet(next);
  assert.equal((await ahead.send(s,later,1050))[2],'');
  assert.equal(ahead.ready.length,0);
  const raw=ahead.calc.next(s,'CE');
  assert.equal(ahead.panel.choose(s,raw,ahead.calc),raw);
  await valid(ahead,next,later);
  const held={...state(),pos:{key:'NIFTY|OPT|2026-12-24|25000|CE',rr:'CE',strike:25000,qty:65,
    t_in:t-.5,trigger_t:t-1,entry:95,src:'spot_pb45',mark_stale:false}};
  const h=browser(),pack=packet(held);
  await valid(h,held,pack);
  const stale={...held,pos:{...held.pos,mark_stale:true}};
  const bad=browser();
  await bad.send(stale,packet(stale));
  const rawStale=bad.calc.next(stale,'CE');
  assert.equal(bad.panel.choose(stale,rawStale,bad.calc),rawStale);
  const away={...held,pos:{...held.pos,strike:24800,key:'NIFTY|OPT|2026-12-24|24800|CE'}};
  await valid(browser(),away,packet(away));
  const local=h.calc.next(held,'CE');
  for(const change of [{mark_stale:true},{unresolved:true},{adjustment:true},{rr:'PE'},{strike:24900},{expiry:day}]){
    const dirty={...held,pos:{...held.pos,...change}};
    for(const delta of [0,.75]){
      const current={...dirty,published_s:t+delta};
      assert.equal(h.panel.choose(current,local,h.calc),local,JSON.stringify(change));
    }
  }
  for(const change of [{conductor:{...held.conductor,inputs:{paused:true}}},{health:{lag_s:null}},{phase:'CLOSED'}])
    assert.equal(h.panel.choose({...held,...change},local,h.calc),local);
  await valid(h,held,pack);
  assert.ok((await ahead.send(next,p))[2]);
  await valid(ahead,next,later);
  console.log('PASS observer response, clock, counters, recovery and asynchronous ordering');
}
run().catch(e=>{console.error(e);process.exitCode=1;});
