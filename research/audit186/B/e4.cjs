const fs=require('fs');const {model,held,closedRow,flatWith,data,pos}=require('./h.cjs');
const NEW=fs.readFileSync('D:/ApexOptions/apex/static/insight-model.js','utf8'),OLD=fs.readFileSync(__dirname+'/model_received_184.js','utf8');
const mk=js=>{const w=model();new Function('window',js)(w);return w.ApexEvidence.create();};
const close=()=>flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:103.7})]);
for(const [k,js] of [['received 184',OLD],['current 185',NEW]]){
  // W1: plain rewind, no interruption
  let m=mk(js);for(const s of [held(102),held(104),close()])m.next(s,'CE');
  let f=m.next(held(103),'CE');console.log(k,'| W1 rewind 105->103: close stage still shown =',!!f.reviews[0].stages?.close,'| hard',m.recovery().hard,m.recovery().why);
  // W2: interruption, then rewind
  m=mk(js);for(const s of [held(102),held(104),close()])m.next(s,'CE');m.interrupt('page pause');
  f=m.next(held(103),'CE');console.log(k,'| W2 interrupt then rewind: close stage still shown =',!!f.reviews[0].stages?.close,'| hard',m.recovery().hard,m.recovery().why);
  // W3: paused publication carries the rewind (blackout on), then a normal one
  m=mk(js);for(const s of [held(102),held(104),close()])m.next(s,'CE');
  m.next({...held(102.5),blackout:{on:true,gaps_today:0}},'CE');f=m.next(held(103),'CE');
  console.log(k,'| W3 rewind inside a blackout: close stage still shown =',!!f.reviews[0].stages?.close,'| hard',m.recovery().hard);
  // W4: page-style reset() with no reason, then rewind
  m=mk(js);for(const s of [held(102),held(104),close()])m.next(s,'CE');m.reset();
  f=m.next(held(103),'CE');console.log(k,'| W4 reset() then rewind: close stage still shown =',!!f.reviews[0].stages?.close,'| hard',m.recovery().hard,JSON.stringify(m.recovery().why));
  // W5: rewind, then would the future held reading explain a decision? (held history)
  m=mk(js);for(const s of [held(102),held(104)])m.next(s,'CE');m.interrupt('x');
  m.next(held(103),'CE');f=m.next(held(104.4,{pending:{since:104.2,reason:'r'}}),'CE');
  const d=f.reviews[0].stages?.decision;console.log(k,'| W5 decision 104.2 after rewind uses reading at',d?.gap?'GAP '+d.note:d?.at,'(the first-pass 104 reading is from the abandoned timeline)');
}
