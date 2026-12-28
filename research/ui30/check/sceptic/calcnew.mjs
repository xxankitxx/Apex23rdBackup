// The calculator beside the NEW page's own score module (apex/static, as it stands now), on the same publication and files, at my seconds. Six-row score: what the real observer recorded in that second (flat: a made-up one, the same for both).
//   node calc.mjs sample.json|sample2.json|marks  [oracle file]
import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';import {pathToFileURL} from 'node:url';import {feed,clock,ROOT} from './feed.mjs';
const [what='sample.json',file='../oracle.mjs']=process.argv.slice(2),{expected}=await import(pathToFileURL(path.resolve(file)).href),require=createRequire(import.meta.url),STATIC=path.join(ROOT,'apex/static');
global.window=globalThis;for(const n of ['book-names','panel-state','insight-levels','insight-stocks','insight-flows','insight-model'])require(path.join(STATIC,n+'.js'));const E=window.ApexEvidence;
const M=JSON.parse(fs.readFileSync('marks_2026-12-24.json','utf8')),secs=new Map();for(const r of M.secs)secs.set(Math.floor(r[0])+'|'+r[1],r);
const TAPES={apex:['09:25:00','09:47:59'],orb:['09:47:00','10:28:59'],loss:['11:03:00','11:12:59'],ce:['11:52:00','12:17:59']};
const list=what==='marks'?M.marks.map(m=>{const c=clock(m.at),tape=Object.keys(TAPES).find(k=>TAPES[k][0]<=c&&c<=TAPES[k][1]&&(k!=='orb'||c>='09:48'));return {tape,t:Math.floor(m.at*2)/2,mark:m};}).filter(x=>x.tape):JSON.parse(fs.readFileSync(what,'utf8'));
const LEAN={'no lean':0,'slight lean up':.2,'slight lean down':-.2,'clear lean up':.6,'clear lean down':-.6};
let rows=0,diff=0,tot=0,totd=0,worst=0;const out=[];
for(const x of list){
  let r=null;for(const y of feed(x.tape,x.t,x.t+.01))r=y;if(!r){console.log('no publication',x);continue;}
  const {t,s,files}=r,p=s.pos,o=p&&(secs.get(Math.floor(t)+'|'+p.key)||secs.get(Math.floor(t)-1+'|'+p.key)),ev=x.mark?x.mark.call.x.evidence:null;
  const mine=v=>p&&v?.trade&&Math.abs(v.trade.t_in-p.t_in)<.001?v:null,lab=files.forecast_lab&&structuredClone(files.forecast_lab),way=lab?.plain?.rows?.[0]?.text,hit=Object.keys(LEAN).find(k=>way?.toLowerCase().includes(k));
  if(lab)lab.path=hit===undefined?[]:[{h:60,mu:9*-Math.sign(LEAN[hit]),sd:1},{h:120,mu:LEAN[hit]*3,sd:3}];           // 60 s says the opposite: the 120 s one must win
  for(const side of p?[p.rr]:['CE','PE']){
    const strike=p?p.strike:s.atm,net=ev!=null?ev*80:o?o[4][0]:side==='CE'?13:-21,coverage=ev!=null?80:o?o[4][1]:71,a={side,strike,net,coverage};
    const c=E.callTotal(s,a,{side:files.side_watch,hold:files.premium_hold,agree:mine(files.agree),card:mine(files.trade_card),lab});
    const six=p?{net,coverage,at:t,strike,side}:['CE','PE'].map(z=>({net:z==='CE'?13:-21,coverage:71,at:t,strike,side:z}));
    const e=expected(s,{...files,forecast_lab:lab,six,selected:{strike,side}},null,null),f=e.fields;
    if(e.status==='sold'){const op=e.options.find(z=>z.side===side),exact=(s.forecast?.rows||[]).some(z=>z.side===side&&z.strike===strike),g=op?Math.abs((c.total??0)-(op.total??0)):0;if(!op){out.push([x.tape,clock(t),'sold, no option worked out:',f.total.state,s.blackout?.on?s.blackout.why:'',s.feed,'booked',f.netRs.value]);continue;}out.push([x.tape,clock(t),'sold, option on offer',strike+side,'total',c.total?.toFixed(1),op.total?.toFixed(1),'n',c.n,op.answered,exact?(g>1e-6?'  DIFFERENT':''):'no forecast of this exact option','| booked',f.netRs.value]);if(exact){tot++;if(g>1e-6){totd++;worst=Math.max(worst,g);}}continue;}
    const old=Object.fromEntries(c.rows.map(z=>[z.id,z.x??null])),neu=Object.fromEntries(e.rows.map(z=>[z.id,z.value])),d=[];
    for(const id in neu){const u=old[id]===undefined?null:old[id],v=neu[id];rows++;if((u===null)!==(v===null)||u!==null&&Math.abs(u-v)>1e-9){diff++;d.push(`${id} original ${u} calculator ${v} (${e.rows.find(z=>z.id===id).state}: ${e.rows.find(z=>z.id===id).why})`);}}
    tot++;const g=Math.abs((c.total??0)-(f.total.value??0));if(g>1e-6){totd++;worst=Math.max(worst,g);}
    out.push([x.tape,clock(t),e.status,strike+side,'total',c.total?.toFixed(1),f.total.value?.toFixed(1),'n',c.n,f.answered.value,c.badge,'|',f.wordRaw.value,...(x.mark?['STORED',x.mark.stage,x.mark.call.total,'n',x.mark.call.n,'differs in',Object.keys(neu).filter(k=>{const u=x.mark.call.x[k],v=neu[k];return (u===null)!==(v===null)||u!==null&&Math.abs(u-v)>.0011;}).map(k=>`${k} ${x.mark.call.x[k]}>${neu[k]===null?null:+neu[k].toFixed(3)}`).join(', ')]:[]),...(d.length?['  DIFFERENT: '+d.join(' ; ')]:[]),...(e.checks.length?['  checks: '+e.checks.join(' ; ')]:[])]);
  }
}
for(const l of out)console.log(l.join(' '));
console.log('new page score version',E.CALL.version);console.log({seconds:list.length,readings:rows,different:diff,totals:tot,totalsDifferent:totd,worst:+worst.toFixed(2)});
