'use strict';
const {model,OLDMODEL,SCR}=require('./lib.cjs');
const shapes=require('./shapes.json');
const W0='2026-12-24', ALL=['ts_c20_9y','spot_orb45','apex_edge','noise_brk','spot_pb45'];
function state(pos,top={}){
  const s={now:'2026-12-23 10:30:00',mode:'live',champion:'conductor',published_s:pos?pos.t_in+300:1798000000,w0:W0,pos:null,atm:25000,
    health:{lag_s:.2},feed:'LIVE',blackout:{on:false},trades:[],book:{capital:100000},lot_size:65,
    heroes:['CE','PE'].flatMap(rr=>[24900,24950,25000,25050,25100].map(strike=>({rr,strike,ask:100,depth:1000}))),
    conductor:{policy:'summit',features:['entry','plan','pressure'],members:ALL.map(book=>({book}))},...top};
  if(pos){
    const p={...pos,trigger_t:pos.t_in-.2,true_fill:true,fill_entry:100.17,source_instance:pos.src};
    s.pos=p; const others=ALL.filter(b=>b!==p.src);
    s.conductor.src=p.src;
    s.conductor.alignment={src:p.src,rr:p.rr,key:p.key,t_in:p.t_in,trigger_t:p.trigger_t,source_instance:p.src,expected:others,
      rows:others.map((book,i)=>i===0?{book,instance:book,state:'against',rr:'PE',strike:24950,pending:false}:{book,instance:book,state:'neutral',rr:null,strike:null,pending:false})};
  }
  return s;
}
const versions={'pre-184 (doc 182)':SCR+'old/apex/static/insight-model.js','184 as received':OLDMODEL,'185 current':undefined};
const lead=(file,s)=>{const w=model(file);const f=w.ApexEvidence.create().next(s,'CE');return f.current.text.split('\n')[0];};
const tail=t=>(t.match(/(The exit is managed under.*|The exit controller.*|[A-Za-z ]+’s own exit rules remain.*)$/)||[t])[0];
console.log('== C. last sentence of the LIVE paragraph for each publisher shape (185 current | 184 received) ==');
for(const [name,pos] of Object.entries(shapes)){
  const s=state(pos);
  console.log('\n# '+name);
  console.log('  185: '+tail(lead(undefined,s)));
  console.log('  184: '+tail(lead(OLDMODEL,s)));
}
console.log('\n== G. paragraph length (characters / words) ==');
const typical={
  'flat':state(null),
  'order pending':state(null,{pos_pending:{key:'NIFTY|OPT|'+W0+'|25050|PE',time:'10:29:58',why:'x',book:'ts_c20_9y'}}),
  'held Leader (council rules)':state(shapes['Leader (source, council rules)']),
  'held premium plan':state(shapes['Pullback impulse, normal day (premium plan)']),
  'held structure plan':state(shapes['Filler impulse, expiry day (structure plan)']),
  'held Leader + exit pending':(()=>{const s=state(shapes['Leader (source, council rules)']);s.pos.pending={since:s.published_s-1.2,reason:'COUNCIL STOP'};return s;})(),
};
for(const [name,s] of Object.entries(typical)){
  const row=[];let full='';
  for(const [v,file] of Object.entries(versions)){const t=lead(file,s);row.push(v+': '+t.length+' ch / '+t.split(/\s+/).length+' w');if(v==='185 current')full=t;}
  console.log('\n# '+name+'\n  '+row.join('   |   ')+'\n  185 text: '+full);
}
// whole commentary block (all lines of a.text) in the current version
for(const [name,s] of Object.entries(typical)){const w=model();const t=w.ApexEvidence.create().next(s,'CE').current.text;console.log('whole commentary block,',name,':',t.length,'characters in',t.split('\n').length,'paragraphs');}
