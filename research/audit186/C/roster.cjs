'use strict';
// Hand-derived expectations. Nothing here calls the classifier to produce an expectation.
const {model,strip,OLDAPP,OLDMODEL}=require('./lib.cjs');
const W0='2026-12-24', W1='2026-12-31';
const key=(k,rr,exp=W0)=>'NIFTY|OPT|'+exp+'|'+k+'|'+rr;
const ALL=['ts_c20_9y','spot_orb45','apex_edge','noise_brk','spot_pb45'];
function state({src='ts_c20_9y',clock=false,rows,pos={},align={},cd={},top={}}){
  const p={key:key(25000,'CE'),t_in:101.2,trigger_t:101,rr:'CE',strike:25000,src,qty:975,entry:97,exit_plan:'source',...pos};
  const others=ALL.filter(b=>b!==src);
  const inst=b=>b==='apex_edge'&&clock?'edge_clock':b;
  const a={src:p.src,rr:p.rr,key:p.key,t_in:p.t_in,trigger_t:p.trigger_t,source_instance:inst(src),expected:others,rows,...align};
  return {now:'2026-12-23 10:03:22',mode:'live',champion:'conductor',published_s:103,w0:W0,pos:p,atm:25000,
    health:{lag_s:.2},feed:'LIVE',blackout:{on:false},trades:[],book:{capital:100000},lot_size:65,
    heroes:['CE','PE'].flatMap(rr=>[24900,24950,25000,25050,25100].map(strike=>({rr,strike,ask:100,depth:1000}))),
    conductor:{policy:'summit',features:['entry','plan','pressure',...(clock?['clock']:[])],members:ALL.map(book=>({book})),alignment:a,...cd},...top};
}
const R=(book,rr,strike,extra={})=>({book,instance:book,state:rr?null:'neutral',rr:rr||null,strike:rr?strike:null,pending:false,...extra});
const hold=(book,rr,strike,accountSide='CE',extra={})=>({...R(book,rr,strike),state:rr===accountSide?'for':'against',...extra});
const flat=(book,extra={})=>R(book,null,null,extra);
let fail=0,n=0;
function check(name,s,exp){
  const w=model(), st=strip(w), out=st.show(s);
  let para='';
  try{ const c=w.ApexEvidence.context(s); para=w.ApexEvidence.brief({context:c,rows:[],strike:s.pos?.strike,side:s.pos?.rr,qty:s.pos?.qty}); }catch(e){para='THROW '+e.message;}
  const peersSentence=(para.match(/(Other books’ positions.*?not a new signal\.|The other books’ current positions are unavailable for this publication\.)/)||[''])[0];
  const wo=model(OLDMODEL), so=strip(wo,OLDAPP), old=so.show(s);
  const problems=[];
  n++;
  if(exp.state!==out.state)problems.push('strip state '+out.state+' expected '+exp.state);
  for(const t of exp.strip||[]) if(!out.text.includes(t))problems.push('strip lacks "'+t+'"');
  for(const t of exp.notStrip||[]) if(out.text.includes(t))problems.push('strip has "'+t+'"');
  for(const t of exp.para||[]) if(!peersSentence.includes(t))problems.push('para lacks "'+t+'"');
  for(const t of exp.notPara||[]) if(peersSentence.includes(t))problems.push('para has "'+t+'"');
  if(old.state!==out.state||old.text!==out.text)problems.push('OLD STRIP DIFFERS: '+old.state+' :: '+old.text);
  if(problems.length)fail++;
  console.log((problems.length?'XX ':'OK ')+name);
  console.log('   strip['+out.state+(out.hidden?',hidden':'')+']: '+out.text);
  console.log('   para : '+peersSentence);
  for(const p of problems)console.log('   !! '+p);
}
const L='ts_c20_9y',O='spot_orb45',P='apex_edge',B='noise_brk',F='spot_pb45';
// 1 baseline, account via Leader 25000 CE
check('1 baseline',state({rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F,{pending:true})]}),
 {state:'complete',strip:['4/4 verified','Source · Leader 25000 CE','In favour · 1: Opening range · 25050 CE','Against · 1: Pullback · 24950 PE','Neutral · 2: Breakout / Filler · pending'],
  para:['against Pullback (24950 PE)','with it Opening range (25050 CE)','flat Breakout, Filler (order pending)','4 of 4 verified'],notPara:['unknown']});
// 2 alias: clock feature, peer Pullback row must come from edge_clock
check('2a alias ok (clock, peer instance edge_clock)',state({clock:true,rows:[hold(O,'CE',25050),hold(P,'PE',24950,'CE',{instance:'edge_clock'}),flat(B),flat(F)]}),
 {state:'complete',strip:['4/4 verified','Against · 1: Pullback · 24950 PE'],para:['against Pullback (24950 PE)','4 of 4 verified']});
check('2b alias wrong (clock on, row instance apex_edge) -> Pullback unknown',state({clock:true,rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'partial',strip:['3/4 verified','Against · 0','Unavailable · 1: Pullback'],para:['against none','unknown Pullback','3 of 4 verified']});
check('2c alias wrong (clock off, row instance edge_clock) -> Pullback unknown',state({rows:[hold(O,'CE',25050),hold(P,'PE',24950,'CE',{instance:'edge_clock'}),flat(B),flat(F)]}),
 {state:'partial',strip:['3/4 verified','Unavailable · 1: Pullback'],para:['unknown Pullback','3 of 4 verified']});
check('2d account source = Pullback under clock; alignment source_instance edge_clock',state({src:P,clock:true,rows:[hold(L,'CE',25050),flat(O),flat(B),flat(F)]}),
 {state:'complete',strip:['4/4 verified','Source · Pullback 25000 CE','In favour · 1: Leader · 25050 CE'],para:['with it Leader (25050 CE)','4 of 4 verified']});
check('2e account source = Pullback under clock but alignment says apex_edge -> unavailable',state({src:P,clock:true,align:{source_instance:'apex_edge'},rows:[hold(L,'CE',25050),flat(O),flat(B),flat(F)]}),
 {state:'unavailable',strip:['Current positions unavailable'],para:['unavailable']});
// 3 missing expected member
check('3 missing Opening range row',state({rows:[hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'partial',strip:['3/4 verified','Unavailable · 1: Opening range','Against · 1: Pullback · 24950 PE'],para:['unknown Opening range','3 of 4 verified']});
// 4 extra unexpected members
check('4 extra rows c20_9y + trial_summit ignored',state({rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F),hold('c20_9y','PE',25000),hold('trial_summit','PE',25000)]}),
 {state:'complete',strip:['4/4 verified','Against · 1: Pullback · 24950 PE'],notStrip:['c20_9y','trial_summit'],para:['4 of 4 verified'],notPara:['c20_9y']});
// 5 duplicate
check('5 duplicate Opening range rows (for + against) -> unknown',state({rows:[hold(O,'CE',25050),hold(O,'PE',24950),hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'partial',strip:['3/4 verified','In favour · 0','Unavailable · 1: Opening range'],para:['unknown Opening range','with it none']});
// 5b the account's own source book appears as a peer row
check('5b own source (Leader) listed as peer row -> ignored',state({rows:[hold(L,'PE',25000),hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'complete',strip:['4/4 verified','Against · 1: Pullback'],notStrip:['Leader · 25000 PE'],para:['4 of 4 verified']});
// 6 expiry roll
check('6a account on next week, w0 this week',state({pos:{key:key(25000,'CE',W1)},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'unavailable',para:['unavailable']});
check('6b w0 not published ("")',state({top:{w0:''},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'complete',strip:['4/4 verified']});
check('6c pos.expiry disagrees with key',state({pos:{expiry:W1},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'unavailable'});
// 7 two opposing members
check('7 two against, one for',state({rows:[hold(O,'PE',24950),hold(P,'PE',24900),hold(B,'CE',25100),flat(F)]}),
 {state:'complete',strip:['In favour · 1: Breakout · 25100 CE','Against · 2: Opening range · 24950 PE / Pullback · 24900 PE','Neutral · 1: Filler'],
  para:['against Opening range (24950 PE), Pullback (24900 PE)','with it Breakout (25100 CE)','flat Filler']});
// 8 partial source metadata
check('8a alignment without trigger_t (older publisher)',state({align:{trigger_t:undefined},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),{state:'complete',strip:['4/4 verified']});
check('8b alignment missing source_instance',state({align:{source_instance:undefined},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),{state:'unavailable'});
check('8c pos without src',state({pos:{src:undefined},align:{src:undefined},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),{state:'unavailable'});
check('8d conductor.src disagrees',state({cd:{src:'spot_orb45'},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),{state:'unavailable'});
check('8e alignment t_in differs',state({align:{t_in:101.3},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),{state:'unavailable'});
check('8f no expected and no members',state({align:{expected:undefined},cd:{members:undefined},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),{state:'unavailable'});
// 9 stale member
check('9a member row stale flag',state({rows:[hold(O,'CE',25050,'CE',{stale:true}),hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'partial',strip:['In favour · 0','Unavailable · 1: Opening range'],para:['unknown Opening range']});
check('9b member row unavailable state (producer: stale/unresolved position)',state({rows:[R(O,null,null,{state:'unavailable'}),hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'partial',strip:['Unavailable · 1: Opening range'],para:['unknown Opening range']});
check('9c account mark_stale only (price stale) keeps comparison',state({pos:{mark_stale:true},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),{state:'complete',strip:['4/4 verified']});
check('9d account pos.stale -> hidden',state({pos:{stale:true},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),{state:'inactive',para:['unavailable']});
// 10 pending member
check('10a flat with pending entry',state({rows:[flat(O,{pending:true}),hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'complete',strip:['Neutral · 3: Opening range · pending / Breakout / Filler'],para:['flat Opening range (order pending), Breakout, Filler']});
check('10b held row that also says pending (contradiction) -> unknown',state({rows:[hold(O,'CE',25050,'CE',{pending:true}),hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'partial',strip:['Unavailable · 1: Opening range']});
// 11 all flat
check('11 all flat',state({rows:[flat(O),flat(P),flat(B),flat(F)]}),
 {state:'complete',strip:['In favour · 0','Against · 0','Neutral · 4: Opening range / Pullback / Breakout / Filler'],para:['against none','with it none','flat Opening range, Pullback, Breakout, Filler','4 of 4 verified']});
// 12 direction label contradicting rr
check('12 state says for but rr is PE',state({rows:[{...hold(O,'PE',24950),state:'for'},hold(P,'PE',24950),flat(B),flat(F)]}),
 {state:'partial',strip:['Unavailable · 1: Opening range']});
// 13 PE account
check('13 account PE; member CE is against',state({pos:{rr:'PE',key:key(25000,'PE')},rows:[hold(O,'CE',25050,'PE'),hold(P,'PE',24950,'PE'),flat(B),flat(F)]}),
 {state:'complete',strip:['Source · Leader 25000 PE','In favour · 1: Pullback · 24950 PE','Against · 1: Opening range · 25050 CE'],para:['against Opening range (25050 CE)','with it Pullback (24950 PE)']});
// 14 members list misses one book (4 members)
check('14 conductor.members has only 4 books',state({cd:{members:ALL.slice(0,4).map(book=>({book}))},rows:[hold(O,'CE',25050),hold(P,'PE',24950),flat(B),flat(F)]}),{state:'unavailable'});
console.log('\n'+n+' cases, '+fail+' with a mismatch against the hand-derived expectation or the old strip');
