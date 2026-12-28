const fs=require('fs');const {model,held,closedRow,flatWith,data,pos,brief}=require('./h.cjs');
const V={'received 184':fs.readFileSync(__dirname+'/model_received_184.js','utf8'),'current 185':fs.readFileSync('D:/ApexOptions/apex/static/insight-model.js','utf8'),'proposed fix':fs.readFileSync(__dirname+'/fix/apex/static/insight-model.js','utf8')};
const mk=js=>{const w=model();new Function('window',js)(w);return w.ApexEvidence.create();};
const d=x=>!x?'none':x.gap?'GAP ('+x.note+')':'reading@'+x.at+' age '+x.age;
for(const [k,js] of Object.entries(V)){
  // S1: docs/183 acceptance case, but the publication that reports the pending exit has a stale held mark (quiet contract)
  let m=mk(js);for(const s of [held(102),held(103),held(103.5),held(104,{mark_stale:true,pending:{since:103.7,reason:'TEST stop'}})])m.next(s,'CE');
  const st=m.journal().stages[0][1];console.log(k.padEnd(13),'S1 decision 103.7, stale mark at 104 ->',d(st.decision));
  // S2: unusable publication BEFORE the decision must stay a gap
  m=mk(js);for(const s of [held(102),held(103.5,{mark_stale:true}),flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:103.7})])])m.next(s,'CE');
  const s2=m.journal().stages[0][1];console.log(k.padEnd(13),'S2 stale at 103.5 before decision 103.7 ->',d(s2.decision),'| close',d(s2.close));
  // S3: late closed row after a silence that began after the sale
  m=mk(js);for(const s of [held(103),held(104),flatWith(105,[]),flatWith(125,[closedRow({t_out:104.6,exit_trigger_t:104.3})])])m.next(s,'CE');
  const s3=m.journal().stages[0][1];console.log(k.padEnd(13),'S3 sale 104.6, flat seen 105, row at 125 -> close',d(s3.close));
}
