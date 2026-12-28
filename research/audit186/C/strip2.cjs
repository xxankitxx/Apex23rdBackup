'use strict';
const {model,strip,OLDAPP,OLDMODEL,read,ROOT}=require('./lib.cjs');
const W0='2026-12-24';
const ALL=['ts_c20_9y','spot_orb45','apex_edge','noise_brk','spot_pb45'];
function base(){
  const p={key:'NIFTY|OPT|'+W0+'|25000|CE',t_in:101.2,trigger_t:101,rr:'CE',strike:25000,src:'ts_c20_9y',qty:975,entry:97,exit_plan:'source'};
  const others=ALL.slice(1);
  const rows=[{book:'spot_orb45',instance:'spot_orb45',state:'for',rr:'CE',strike:25050,pending:false},
    {book:'apex_edge',instance:'apex_edge',state:'against',rr:'PE',strike:24950,pending:false},
    {book:'noise_brk',instance:'noise_brk',state:'neutral',rr:null,strike:null,pending:false},
    {book:'spot_pb45',instance:'spot_pb45',state:'neutral',rr:null,strike:null,pending:true}];
  return {now:'2026-12-23 10:03:22',mode:'live',champion:'conductor',published_s:103,w0:W0,pos:p,atm:25000,health:{lag_s:.2},feed:'LIVE',blackout:{on:false},
    conductor:{policy:'summit',features:['entry','plan','pressure'],members:ALL.map(book=>({book})),
      alignment:{src:p.src,rr:p.rr,key:p.key,t_in:p.t_in,trigger_t:p.trigger_t,source_instance:p.src,expected:others,rows}}};
}
console.log('== B. module failure ==');
{ // model file missing entirely
  const w={}, st=strip(w); let o=st.show(base()); console.log('model missing, held conductor  ->',o.state,o.hidden?'hidden':'shown','|',o.text);
  o=st.show({...base(),pos:null}); console.log('model missing, flat            ->',o.state,o.hidden?'hidden':'shown');
  o=st.show({...base(),champion:'trial_entry'}); console.log('model missing, other champion  ->',o.state,o.hidden?'hidden':'shown');
  const s=base(); s.pos.stale=true; o=st.show(s); console.log('model missing, pos.stale       ->',o.state,o.hidden?'hidden':'shown','(old strip: hidden)');
}
{ // model present, then removed after a complete render: stale content?
  const w=model(), st=strip(w); let o=st.show(base()); console.log('good render ->',o.state);
  w.ApexEvidence=undefined; o=st.show({...base(),published_s:104}); console.log('then model vanishes ->',o.state,'|',o.text);
}
{ // peerView throws
  const w=model(), st=strip(w); const s=base(); Object.defineProperty(s.conductor.alignment,'rows',{get(){throw Error('boom');}});
  let o=st.show(s); console.log('alignment getter throws ->',o.state,'|',o.text);
  w.ApexEvidence={peerView(){throw Error('x');}}; o=st.show(base()); console.log('peerView itself throws (unwrapped) ->',o.state,'|',o.text);
  w.ApexEvidence={peerView(){return {state:'complete',rows:null};}}; o=st.show(base()); console.log('peerView returns malformed ->',o.state,'|',o.text);
  w.ApexEvidence={}; o=st.show(base()); console.log('ApexEvidence without peerView (older model file) ->',o.state,'|',o.text);
}
console.log('\n== D. stamp ==');
{
  const wn=model(), wo=model(OLDMODEL);
  const ctx=(w,now,pub,since)=>w.ApexEvidence.context({now:'2026-12-23 '+now,published_s:pub,champion:'conductor',pos:{rr:'CE',strike:25000,pending:{since,reason:'x'},exit_plan:'source',src:'ts_c20_9y'}}).exitPending;
  const E=1798000000; // any epoch offset
  for(const [now,pub,since,exp] of [
    ['10:03:24',E+104.9,E+104.1,'10:03:24'],   // 185's example: same whole second
    ['10:03:24',E+104.0,E+103.999,'10:03:23'],
    ['10:00:00',E+3600.2,E+3599.9,'09:59:59'], // across the hour
    ['10:01:00',E+60.9,E+59.95,'10:00:59'],    // across the minute
    ['10:03:24',E+104.2,E+101.7,'10:03:21'],
    ['00:00:01',E+1.5,E-0.5,null],             // before midnight -> negative -> null
    ['10:03:24',E+104.9,E+105.1,'(rejected: future)'],
    ['10:03:24',E+104.9,NaN,'(rejected)'],
    ['10:03:24',E+104.9,-5,'(rejected)'],
    ['10:03:24',E+104.9,0,'(rejected)']]){
    const n=ctx(wn,now,pub,since), o=ctx(wo,now,pub,since);
    console.log('now',now,'pub',(pub-E).toFixed(3),'since',Number.isFinite(since)?(since-E).toFixed(3):since,'expect',exp,'| new',n?n.clock:'(none)','| old',o?o.clock:'(none)');
  }
}
console.log('\n== F. cost per call ==');
{
  const w=model(), st=strip(w), wo={}, so=strip(wo,OLDAPP);
  const s=base(); const N=20000;
  const bench=(f)=>{const r=[];for(let k=0;k<9;k++){const t=process.hrtime.bigint();for(let i=0;i<N;i++)f(i);r.push(Number(process.hrtime.bigint()-t)/N/1000);}r.sort((a,b)=>a-b);return r[4];};
  // identical publication object repeated (html unchanged)
  console.log('new strip, same content      µs/call',bench(()=>st.show(s)).toFixed(2));
  console.log('old strip, same content      µs/call',bench(()=>so.show(s)).toFixed(2));
  const states=[0,1,2,3].map(i=>{const x=base();x.conductor.alignment.rows[0].strike=25050+50*i;x.published_s=103+i;return x;});
  console.log('new strip, changing content  µs/call',bench(i=>st.show(states[i&3])).toFixed(2));
  console.log('old strip, changing content  µs/call',bench(i=>so.show(states[i&3])).toFixed(2));
  console.log('peerView alone               µs/call',bench(()=>w.ApexEvidence.peerView(s)).toFixed(2));
  // the classifier now runs TWICE per held publication on the page (strip + context()), plus once more in the journal shot?
  console.log('context() alone              µs/call',bench(()=>w.ApexEvidence.context(s)).toFixed(2));
}
