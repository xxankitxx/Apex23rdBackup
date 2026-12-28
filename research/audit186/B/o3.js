const say=(...a)=>console.log('   ',...a);
test('T1 the append of the close row fails on the last live second; only terminal publications follow',()=>{
  send(2,.2,{pos,fo_close:'10:01'});send(4,57,{pos,fo_close:'10:01'});
  const sold={fo_close:'10:01',trades:[{...pos,t_out:base+57.6,exit_trigger_t:base+57.5,reason:'x'}]};
  failDisk=true;send(6,58,sold);failDisk=false;               // decision+close stages are created here; the append is denied
  const end={...sold,phase:'CLOSED',feed:'DONE'};
  send(8,60,end);send(10,61,end);send(12,62,end);
  const p=read();say('snapshot stage kinds',Object.keys(p.journal.stages[0][1]).join('/'),'| health.detailLogged',p.health.detailLogged,'detailFailures',p.health.detailFailures);
  say('jsonl rows',rows().length,'| stage kinds ever written to the jsonl',JSON.stringify(rows().filter(r=>r.stages).map(r=>Object.keys(r.stages[0][1]).join('/'))));
});
