const P={key:pos.key,t_in:pos.t_in,trigger_t:pos.trigger_t,rr:'CE',strike:25000,src:'test',qty:65,entry:100};
const say=(...a)=>console.log('   ',...a);
test('O2 failed (non-retryable) rename then same-second retry: seconds and rows',()=>{
  refuse=true;send(2,.2,{pos});
  say('after refused rename: snapshot exists',stored.has(snap),'rows',rows().length);
  refuse=false;send(4,.6,{pos});
  const p=read();say('counts.n',p.analysis.counts.n,'held.n',p.analysis.counts.byReference.held.n,'rows',rows().length,'snapshotFailures',p.health.snapshotFailures,'stages in journal',p.journal.stages.length,'stage rows logged',rows().filter(r=>r.stages).length);
});
test('O3 append fails on the last held second, then only terminal publications',()=>{
  send(2,.2,{pos,fo_close:'10:01'});
  failDisk=true;send(4,59,{pos:{...pos,pending:{since:base+58.5,reason:'guard'}},fo_close:'10:01'});failDisk=false;
  const end={fo_close:'10:01',phase:'CLOSED',feed:'DONE',trades:[{...pos,t_out:base+59.6,exit_trigger_t:base+58.5}]};
  send(6,60,end);send(8,61,end);send(10,62,end);
  const st=read().journal.stages[0][1];
  say('snapshot stages',Object.keys(st),'| jsonl rows',rows().length,'| stage kinds in jsonl',JSON.stringify(rows().filter(r=>r.stages).map(r=>Object.keys(r.stages[0][1]))),'detailLogged',read().health.detailLogged);
});
test('O3b append fails, same-second second publication succeeds?',()=>{
  failDisk=true;send(2,.2,{pos});failDisk=false;send(4,.6,{pos});
  say('rows after same-second good publication',logs?rows().length:0);
  send(6,1.2,{pos});say('rows after next second',rows().length,'fill seq',rows()[0].stages?.[0][1].fill.sequence,'row seq',rows()[0].sequence);
});
test('O4 duplicate sequence with a newer clock',()=>{
  send(2,.2,{pos});send(2,1.2,{pos});send(2,2.2,{pos:{...pos,pending:{since:base+2,reason:'x'}}});
  const p=read();say('at',p.at-base,'reordered',p.health.reordered,'skipped',p.health.skipped,'rows',rows().length,'decision',!!p.journal.stages[0][1].decision);
});
test('O5 worker generation change mid-trade then decision',()=>{
  send(2,.2,{pos});send(4,1.2,{pos});
  // restart as a different worker
  pipe?.emit('close');pipe=new EventEmitter();
  {const src=fs.readFileSync(script,'utf8'),m={exports:{}};
   const load=id=>id==='node:fs'?disk:id==='node:readline'?{createInterface:()=>pipe}:id==='node:path'?path:(delete require.cache[require.resolve(id)],require(id));
   new Function('require','module','__dirname','process',src)(load,m,path.dirname(script),{pid:2,env:{APEX_OBSERVER_NS:'456',APEX_GATEWAY_BUILD_ID:'abcd1234'}});
   m.exports.main(dir,'generated','_42006');}
  send(6,2.2,{pos:{...pos,pending:{since:base+1.5,reason:'guard'}}});
  send(8,3.2,{trades:[{...pos,t_out:base+2.6,exit_trigger_t:base+1.5}]});
  const st=read().journal.stages[0][1];
  say('fill worker',st.fill.worker,'decision',JSON.stringify(st.decision.gap?{gap:1,note:st.decision.note}:{at:st.decision.at-base,worker:st.decision.worker}),'close',JSON.stringify(st.close.gap?{gap:1,note:st.close.note}:{at:st.close.at-base,worker:st.close.worker}));
  say('row workers',rows().map(r=>r.worker).join(','),'stage rows',rows().filter(r=>r.stages).length);
});
test('O9 crash after append, before replace (snapshot one second behind)',()=>{
  send(2,.2,{pos});send(4,1.2,{pos});
  const before=stored.get(snap);
  send(6,2.2,{pos:{...pos,pending:{since:base+1.5,reason:'guard'}}});   // decision row appended + snapshot
  stored.set(snap,before);                                               // pretend the replace never happened
  start();send(8,2.6,{pos:{...pos,pending:{since:base+1.5,reason:'guard'}}});
  const all=rows();
  say('rows',all.length,'decisions in jsonl',JSON.stringify(all.filter(r=>r.stages?.[0][1].decision).map(r=>[r.sequence,r.stages[0][1].decision.gap?'GAP '+r.stages[0][1].decision.note:'reading@'+(r.stages[0][1].decision.at-base).toFixed(1)])));
  say('snapshot decision',JSON.stringify(read().journal.stages[0][1].decision.gap?'GAP':'reading'),'counts.n',read().analysis.counts.n);
});
test('O10 detail file deleted, restart: are restored stages ever re-logged?',()=>{
  send(2,.2,{pos});send(4,1.2,{pos});
  logs='';start();send(6,2.2,{pos});send(8,3.2,{pos});
  say('rows in new file',rows().length,'rows with stages',rows().filter(r=>r.stages).length,'snapshot has fill',!!read().journal.stages[0]?.[1].fill);
});
test('O7 cap reached mid-trade',()=>{
  send(2,.2,{pos});priorBytes=128*1024*1024-Buffer.byteLength(logs)-10;
  send(4,1.2,{pos:{...pos,pending:{since:base+1,reason:'guard'}}});
  send(6,2.2,{trades:[{...pos,t_out:base+1.6,exit_trigger_t:base+1}]});
  const p=read();say('capped',p.health.capped,'detailLogged',p.health.detailLogged,'jsonl stage kinds',JSON.stringify(rows().filter(r=>r.stages).map(r=>Object.keys(r.stages[0][1]))),'snapshot kinds',Object.keys(p.journal.stages[0][1]));
});
test('SIZE bytes per held row',()=>{
  send(2,.2,{pos});for(let i=1;i<=20;i++)send(2+2*i,.2+i,{pos});
  const L=logs.trim().split('\n').map(Buffer.byteLength);say('held row bytes min/median/max',Math.min(...L),L.sort((a,b)=>a-b)[L.length>>1],Math.max(...L),'snapshot bytes',Buffer.byteLength(stored.get(snap)));
  const flat=[];logs='';for(let i=21;i<=40;i++)send(2+2*i,.2+i,{});say('flat row bytes',logs.trim().split('\n').map(Buffer.byteLength).join(','));
});
