'use strict';
// In-memory recorder only. Optional reference checkout for byte equivalence.
// Supply identical generated score readings, clocks and panels to both versions.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const latest=path.resolve(__dirname,'..'),ref=process.argv[2]&&path.resolve(process.argv[2]);
const model=fs.readFileSync(path.join(latest,'apex/static/insight-model.js'),'utf8');
const day='2026-12-30',base=Date.parse(day+'T10:00:00+05:30')/1000;
function load(root){
  const src=fs.readFileSync(path.join(root,'apex/session_evidence.cjs'),'utf8');
  const start=src.indexOf('const VECTOR_SCHEMA='),end=src.indexOf('// GC events',start);
  assert.ok(start>0&&end>start);
  return new Function('"use strict";'+src.slice(start,end)+'return recorder;')();
}
const current=load(latest),prior=ref&&load(ref);
function inspect(factory,rr,mode){
  const w={ApexResearch:{pauseCauses:s=>s.paused?['test pause']:[]}};
  new Function('window',model)(w);
  const E=w.ApexEvidence,score=E.callTotal;
  let calls=0,forecastReads=0,eventReads=0;
  E.callTotal=(...args)=>{calls++;return score(...args);};
  const record=factory(w,()=>({trade_card:'blocked'}));
  const id=side=>'NIFTY|OPT|'+day+'|25000|'+side;
  const p={rr,strike:25000,key:id(rr),src:'apex_edge',t_in:base+3.2,trigger_t:base+3,qty:65,entry:100,
    win_chance:{p_show:53.5},conviction:{chips_checked:{chips:[['a',.1],['b',20],['c',22.5]]}}};
  if(mode==='invalid')p.trigger_t=base+3.3;
  let sequence=0;
  const rows=[];
  const watch=(xs,forecast)=>new Proxy(xs,{get(target,key){
    if(typeof key==='string'&&/^\d+$/.test(key)){if(forecast)forecastReads++;else eventReads++;}
    return target[key];
  }});
  function send(t,pos=null,trades=[],delay=0,detail=true){
    const at=base+t,filled=pos!==null,empty=mode==='late'&&t<=3.25;
    const malformed=mode==='malformed';
    const row=i=>({side:i%2?'PE':'CE',strike:25000+50*(i>>1),tag:'held',up:.3,down:.2});
    const list=Array.from({length:150},(_,i)=>row(i));
    const s={published_s:at,mode:'live',now:day+' 10:00:00',feed:'LIVE',w0:day,pos,trades,
      health:{lag_s:.125},fut_age:.11,fut_trade_age_s:.22,greek_age_s:.1,chain_stamp_s:at-.2,
      paused:mode==='pause'&&t===3,heroes:list.map((r,i)=>({...r,rr:r.side,bid:100+t+i,ask:100+t+i+.25,age_s:.01,depth_age_s:.23})),
      forecast:empty?null:{t:at,rows:malformed?null:watch(list,true)},
      voice:empty?null:{t:at-.666,hold:{cond:{readings:[{dir:1},null,{dir:-1}]}},now:{side:'PE',score:1.2}}};
    const x=empty?{}:{side:{ok:true,day,calls:'clear',puts:'unsettled',made:at-.01,t:'10:00'},
      hold:{ok:true,t:'10:00',events:watch(list.map((r,i)=>({...r,active:i%3})),false)},
      agree:malformed?null:{made:at-.051,agree:[null,{held:true},{held:1}],disagree:[{held:false}]},
      card:{ready:true,made:at-2,t:'10:00',desks:[{readings:[{verdict:'more'}]}]},
      lab:{t:at-1,path:[null,{h:20},{h:60,mu:.1253,sd:.1252},{h:120,mu:-.933,sd:.01}]}};
    const reading=side=>({side,strike:25000,at,net:side==='CE'?45:-63,coverage:80,score:.341,
      essential:true,grade:'g',pending:false,qty:65,bidQty:100,sizeBasis:'top',exitVerdict:'sweep',
      rows:Array.from({length:6},(_,i)=>({id:String(i),budget:10,quality:i ? .74489 : 0,points:i*1.119,reason:'none'})),
      context:{peers:{rows:malformed?[null]:[{book:'a',state:'against'}]}}});
    const ce=reading('CE'),pe=reading('PE');
    const a=filled&&rr==='PE'?pe:ce;
    const candidates=filled?null:new Map([[id('CE'),ce],[id('PE'),pe]]);
    if(mode==='missing'&&t===3)candidates.delete(id(rr));
    const f={current:a,candidates};
    const b={made:at-.3,asof:'generated'};
    w.observerInputs={state:s,candidateRows:s.heroes.slice(0,16),
      heldCall:filled?{reading:a,panel:x,value:score(s,a,x)}:null};
    w.apexPanelData=x;w.niftyBreadth=[b];
    calls=forecastReads=eventReads=0;
    record.note(s,f,x,++sequence,at+delay,{hard:1,soft:0,why:'session'});
    const probes=[calls,forecastReads,eventReads];
    if(detail){
      const out=record.row(s,f,{paused:s.paused},b,Math.floor(at));
      rows.push(JSON.stringify(out));
      if(mode==='retry'&&t===3.25)assert.equal(record.owed(),true);
      else record.written();
    }
    return probes;
  }
  if(mode!=='restart'){
    send(mode==='old'?0:2.75);
    send(3,null,[],mode==='deadline' ? .001 : mode==='delayed'||mode==='old' ? .002 : 0,mode!=='unsampled');
  }
  const entry=send(mode==='lateFill'?5.25:3.25,p);
  send(5.5,p);send(5.75,null);
  send(6,null,[{...p,t_out:base+5.65,reason:'sold'}]);
  assert.equal(record.owed(),false);
  const stages=rows.flatMap(s=>JSON.parse(s).vectors??[]);
  assert.equal(stages.at(-1).stage,'sale');
  assert.equal(stages.at(-1).at,base+5.5);
  if(mode==='old')assert.match(stages[0].why,/3 s old/);
  if(mode==='late')assert.ok(stages.some(v=>v.stage==='late'));
  if(mode==='lateFill')assert.ok(stages.some(v=>v.stage==='first'));
  if(mode==='retry')assert.equal(stages.filter(v=>v.stage==='fill').length,2);
  if(mode==='deadline'||mode==='delayed'){
    assert.equal(stages[0].at,base+(mode==='deadline'?3:2.75));
    assert.equal(stages[1].at,base+3);
    assert.equal(stages[2].readings.forecast.from.rows.length,6);
    assert.equal(stages[2].readings.premium.from.active.length,8);
    assert.deepEqual(stages[2].readings.books.from.held,[1,0]);
  }
  return {rows,entry};
}
let count=0;
for(const side of ['CE','PE'])for(const mode of ['deadline','delayed','unsampled','missing','malformed',
  'invalid','pause','restart','late','lateFill','retry','old']){
  const after=inspect(current,side,mode),before=prior&&inspect(prior,side,mode);
  count+=after.rows.length;
  if(before)assert.deepEqual(after.rows,before.rows,side+' '+mode);
  if(side==='CE'&&['deadline','delayed'].includes(mode)){
    const captures=mode==='deadline'?2:3;
    assert.deepEqual(after.entry,[0,11*captures,12*captures]);
    console.log(mode,'entry calls/forecast row reads/premium event reads',before?.entry,'=>',after.entry);
  }
  if((side==='PE'&&mode==='deadline')||(side==='CE'&&mode==='unsampled'))assert.equal(after.entry[0],1);
}
console.log('PASS 24 generated recorder scenarios,',count,prior?'byte-identical detail rows':'detail rows');
