// The same comparison on every second a trade was held on 23 and 24 December (the readings agent 07 rebuilt from the records).
import path from 'node:path';import fs from 'node:fs';import {createRequire} from 'node:module';import {ROWS,total,printed,points,bucket} from '../oracle.mjs';
const require=createRequire(import.meta.url),R='D:/ApexOptions';globalThis.window={evidenceObserver:true};for(const n of ['levels','stocks','flows','model','research'])require(path.join(R,'apex/static','insight-'+n+'.js'));const E=window.ApexEvidence;
for(const f of ['totals.json','totals_minute.json']){const d=JSON.parse(fs.readFileSync(R+'/research/ui30/agents/07_work/'+f,'utf8'));
  for(const [k,rows] of Object.entries(d)){let n=0,bad=0,run=0,long=0;const ex=[];
    for(const [t,saved,m,x] of rows){const v=ROWS.map(([id])=>x[id]??null),T=total(v),p=printed(T);if(T===null)continue;n++;const mine=points(v,p.value),q=E.callShares({total:T,n:m,bucket:bucket(T,m),rows:ROWS.map(([id])=>({id,weight:1,x:x[id]??null}))}),page=ROWS.map(([id])=>q.by[id]??null);
      const d=q.total!==p.value&&q.total!==p.also||q.total===p.value&&JSON.stringify(page)!==JSON.stringify(mine);bad+=d;run=d?run+1:0;long=Math.max(long,run);if(d&&ex.length<2)ex.push(JSON.stringify([t,T,ROWS.map(([id])=>x[id]??null),page,mine]));}
    console.log(f,k,n,'seconds,',bad,'with two tiles a point apart, at most',long,'in a row',ex.join('\n    '));}}
