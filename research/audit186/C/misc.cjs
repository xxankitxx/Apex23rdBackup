'use strict';
const {model,strip,OLDAPP,OLDMODEL}=require('./lib.cjs');
const W0='2026-12-24', ALL=['ts_c20_9y','spot_orb45','apex_edge','noise_brk','spot_pb45'];
function base(posX={},members=ALL){
  const p={key:'NIFTY|OPT|'+W0+'|25000|CE',t_in:101.2,trigger_t:101,rr:'CE',strike:25000,src:'ts_c20_9y',qty:975,entry:97,exit_plan:'source',...posX};
  const others=members.filter(b=>b!==p.src);
  return {now:'2026-12-23 10:03:24',mode:'live',champion:'conductor',published_s:104.9,w0:W0,pos:p,atm:25000,health:{lag_s:.2},feed:'LIVE',blackout:{on:false},
    conductor:{policy:'summit',features:['entry','plan','pressure'],members:members.map(book=>({book})),
      alignment:{src:p.src,rr:p.rr,key:p.key,t_in:p.t_in,trigger_t:p.trigger_t,source_instance:p.src,expected:others,
        rows:others.map(book=>({book,instance:book,state:'neutral',rr:null,strike:null,pending:false}))}}};
}
const w=model(), st=strip(w);
const para=s=>{const A=w.ApexEvidence;return A.brief({...A.assess({},false,true),side:'CE',strike:25000,qty:975,bidQty:null,context:A.context(s)});};
const last=t=>(t.match(/(The exit is managed under.*|The exit controller.*)$/)||[t])[0];
console.log('== roster of six (c20_9y added to the pool) ==');
let o=st.show(base({},[...ALL,'c20_9y'])); console.log('  strip:',o.state,'|',o.text);
o=st.show({...base(),conductor:{...base().conductor,members:[...ALL,'c20_9y'].map(book=>({book}))}}); console.log('  strip (members 6, alignment expects 4):',o.state,'|',o.text);
console.log('  flatStatus with six members:',JSON.stringify(w.ApexPeers.flatStatus({...base({},[...ALL,'c20_9y']),pos:null})));
console.log('== pending exit whose time is in the future: paragraph vs context band vs engine wording ==');
{ const s=base({pending:{since:105.2,reason:'COUNCIL STOP'},pressure_at:104.0});
  console.log('  paragraph :',last(para(s)));
  const band=(s.pos.pending?'exit pending':s.pos.pressure_at!=null?'Pressure exit armed':'');
  console.log('  band (insights.js 339 logic): Holding · Leader · source book’s exit rules · '+band);
  const s2=base({pending:{reason:'COUNCIL STOP'}});
  console.log('  pending without a numeric since -> paragraph:',last(para(s2)),' | band: exit pending'); }
console.log('== council clock via time_exit under a Plan override (publisher sends rules.flat_at whatever the plan) ==');
{ const s=base({src:'apex_edge',exit_plan:'premium',rules:{book:'council',sl_px:86.5,flat_at:'15:20',hold_s:900,clock_left_s:100},time_exit:'15:20',premium_stop_pct:10,premium_target_pct:20,lock_pct:0});
  console.log('  ',last(para(s))); }
console.log('== exit_plan absent (manager treats a missing plan as source: pos.get("exit_plan","source")) ==');
{ const s=base({rules:{book:'council',sl_px:86.5,flat_at:'15:20',hold_s:900,clock_left_s:100},time_exit:'15:20'}); delete s.pos.exit_plan; console.log('  ',last(para(s))); }
console.log('== council holding clock edge values ==');
for(const left of [600,0,-3,901,NaN,undefined,0.004]){const s=base({rules:{book:'council',hold_s:900,clock_left_s:left},time_exit:'15:20'});console.log('  clock_left_s',left,'->',last(para(s)));}
console.log('== council stop already crossed: last 86 below stop 88 ==');
{ const s=base({last:86,rules:{book:'council',sl_px:88,flat_at:'15:20'},time_exit:'15:20'}); console.log('  ',last(para(s))); }
console.log('== premium trail vs forward trail ==');
{ const s=base({rules:{book:'council',sl_px:88,trail_px:24990,pt_armed:true,pt_trail_px:116.8,floor_px:113.4,flat_at:'15:20'},time_exit:'15:20'}); console.log('  ',last(para(s))); }
