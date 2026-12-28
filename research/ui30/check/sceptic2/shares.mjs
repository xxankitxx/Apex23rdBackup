// The nine whole points: the calculator against the page being built and against the agreed text of agents/05, on made-up readings with many equal remainders.
import path from 'node:path';import fs from 'node:fs';import {createRequire} from 'node:module';import {total,printed,points,bucket} from '../oracle.mjs';
const require=createRequire(import.meta.url),R='D:/ApexOptions';globalThis.window={evidenceObserver:true};for(const n of ['levels','stocks','flows','model','research'])require(path.join(R,'apex/static','insight-'+n+'.js'));const E=window.ApexEvidence,CALL=E.CALL;
const agreed=new Function('CALL',fs.readFileSync(R+'/research/ui30/agents/05_work/paste.js','utf8').split('\n').slice(0,12).join('\n')+'\nreturn callShares;')(CALL);
let z=31337;const rnd=()=>(z=(z*1103515245+12345)%2147483648)/2147483648,STEP=[.05,.1,.2,.25,1/3,.5,1,.001];let n=0,a=0,b=0,sum=0,sign=0;const ex=[];
for(let k=0;k<200000;k++){const g=STEP[Math.floor(rnd()*STEP.length)],v=CALL.rows?CALL.rows.map(()=>0):Array(9).fill(0),x=Array.from({length:9},()=>rnd()<.2?null:Math.max(-1,Math.min(1,Math.round((rnd()*2-1)/g)*g)));
  const t=total(x),got=x.filter(y=>y!==null).length;if(got<3)continue;n++;const p=printed(t),mine=points(x,p.value),c={total:t,n:got,bucket:bucket(t,got),rows:x.map((y,i)=>({id:'r'+i,weight:1,x:y}))},q=E.callShares(c),w=agreed(c),row=o=>x.map((_,i)=>o.by['r'+i]??null);
  const okT=q.total===p.value||q.total===p.also;if(!okT||q.total===p.value&&JSON.stringify(row(q))!==JSON.stringify(mine)){a++;if(ex.length<4)ex.push(JSON.stringify({x,t,page:[q.total,row(q)],mine:[p.value,mine]}));}
  if(w.total===p.value&&JSON.stringify(row(w))!==JSON.stringify(mine))b++;
  if(mine.reduce((s,y)=>s+(y??0),0)!==p.value)sum++;if(x.some((y,i)=>y!==null&&y*mine[i]<0))sign++;}
console.log(n,'sets; unlike the page being built',a,'; unlike the agreed text',b,'; points not adding up',sum,'; a point against its reading',sign);console.log(ex.join('\n'));
