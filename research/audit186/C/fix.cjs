const fs=require('fs'),{spawnSync}=require('child_process');
const S=__dirname.replace(/\\/g,'/');let t=fs.readFileSync('D:/ApexOptions/apex/static/insight-model.js','utf8');
const rep=(a,b)=>{if(!t.includes(a))throw Error('anchor '+a.slice(0,50));t=t.replace(a,b);};
// F1: a zero lock is no lock
rep("if(valid(p.lock_pct)) next.push('profit lock from +'","if(valid(p.lock_pct) && p.lock_pct>0) next.push('profit lock from +'");
// F2: a pending exit whose time cannot be verified is still said, without a clock
rep("      out.exitPending={since:pend.since,clock:stamp(s,pend.since),reason:typeof pend.reason==='string'?pend.reason.slice(0,60):null};",
    "      out.exitPending={since:pend.since,clock:stamp(s,pend.since),reason:typeof pend.reason==='string'?pend.reason.slice(0,60):null};\n    else if(pend) out.exitPending={since:null,clock:null,reason:typeof pend.reason==='string'?pend.reason.slice(0,60):null,unverified:true};");
rep("(c.exitPending ? ' · an exit is pending'+(c.exitPending.clock?' since '+c.exitPending.clock:'')+","(c.exitPending ? ' · an exit is pending'+(c.exitPending.unverified?' (time not verified)':'')+(c.exitPending.clock?' since '+c.exitPending.clock:'')+");
fs.writeFileSync(S+'/fixed_model.js',t);
const {model}=require('./lib.cjs');
for(const [name,file] of [['current',undefined],['patched copy',S+'/fixed_model.js']]){
  const w=model(file),A=w.ApexEvidence;
  const s=(pos)=>({now:'2026-12-23 10:03:24',published_s:104.9,champion:'conductor',pos:{rr:'CE',strike:25000,src:'apex_edge',exit_plan:'premium',...pos}});
  const next=A.context(s({premium_stop_pct:10,premium_target_pct:20,lock_pct:0,time_exit:'15:00'})).next.join(' · ');
  const c=A.context(s({exit_plan:'source',src:'ts_c20_9y',pending:{since:105.2,reason:'COUNCIL STOP'},pressure_at:104}));
  const para=A.brief({...A.assess({},false,true),side:'CE',strike:25000,qty:975,context:c}).match(/The exit is managed.*/)[0];
  console.log(name+':\n   premium plan next = '+next+'\n   future-dated pending = '+para);
}
for(const x of ['peer171','dashboard_169','ideas184_model','ideas182_model','ideas185_integrity','acceptance171']){
  const r=spawnSync('node',['-r',S+'/preload.cjs','D:/ApexOptions/tests/'+x+'.cjs'],{env:{...process.env,MUT_MODEL:S+'/fixed_model.js'},input:'',encoding:'utf8',timeout:90000});
  console.log('  existing test with the patched copy:',x,'exit',r.status);
}
