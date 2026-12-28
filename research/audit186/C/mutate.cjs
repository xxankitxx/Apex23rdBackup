const fs=require('fs'),{execFileSync,spawnSync}=require('child_process');
const S=__dirname.replace(/\\/g,'/'),src=fs.readFileSync('D:/ApexOptions/apex/static/insight-model.js','utf8');
const muts={
 'M1 for/against swapped':[["(r.rr===p.rr?'for':'against')","(r.rr===p.rr?'against':'for')"],["if(r.state===direction &&","if("]],
 'M2 duplicate rows: last one wins':[["seen.set(r.book,seen.has(r.book)?null:r);","seen.set(r.book,r);"]],
 'M3 alias/instance not checked':[["if(alias===resolve(b) && !used.has(alias) && !used.has(b)) {","if(r) {"]],
 'M4 w0 expiry clause removed':[["(s.w0 && s.w0!==parts[2]) || ",""]],
 'M5 missing member counted flat':[["let state='unavailable';\n      if(alias","let state=r?'unavailable':'neutral';\n      if(alias"]],
 'M6 stale member row accepted':[["!r.unresolved && !r.stale &&","!r.unresolved &&"]],
 'M7 held-and-pending member accepted':[["(direction==='neutral' || !r.pending && Number.isSafeInteger","(direction==='neutral' || Number.isSafeInteger"]],
 'M8 alignment for another fill accepted':[["a.key!==p.key || a.t_in!==p.t_in || ","a.key!==p.key || "]],
 'M9 row state label not cross-checked':[["if(r.state===direction && !r.unresolved","if(!r.unresolved"]],
 'M10 roster not checked against members':[["if(!expected.size || expected.size!==names.length || expected.has(p.src) || names.some(b=>!known(b))) return none;",""]],
 'M11 alignment source/side mismatch accepted':[["a.rr!==p.rr || a.src!==p.src || ",""]],
 'M12 trigger identity not checked':[["a.stale || a.trigger_t!==undefined && a.trigger_t!==p.trigger_t ||","a.stale ||"]],
 'M13 pending flag of a flat book dropped':[["pending:state==='neutral'&&!!r.pending","pending:false"]],
 'M14 strike of a peer always the account strike':[["strike:live?r.strike:null","strike:live?p.strike:null"]],
};
const tests=['peer171','dashboard_169','ideas184_model','ideas182_model','ideas185_integrity','acceptance171'];
for(const [name,reps] of Object.entries(muts)){
  let t=src;for(const [a,b] of reps){if(!t.includes(a)){console.log(name,'ANCHOR MISSING',a.slice(0,40));t=null;break;}t=t.replace(a,b);}
  if(!t)continue;
  const f=S+'/mut_model.js';fs.writeFileSync(f,t);
  const res=tests.map(x=>{const r=spawnSync('node',['-r',S+'/preload.cjs','D:/ApexOptions/tests/'+x+'.cjs'],{env:{...process.env,MUT_MODEL:f},input:'',encoding:'utf8',timeout:90000});
    let detail='';if(r.status!==0){const m=(r.stdout+r.stderr).match(/(H-0\d[^\n]{0,60}|not ok \d+ - [^\n]{0,60}|^[a-z][^\n]{0,50}(?=\n\s+at )|AssertionError[^\n]{0,80})/m);detail=m?' ['+m[0].trim().slice(0,70)+']':'';}
    return r.status===0?null:x+detail;}).filter(Boolean);
  console.log(name.padEnd(42),res.length?'CAUGHT by '+res.join('; '):'NOT CAUGHT by any of the six files');
}
