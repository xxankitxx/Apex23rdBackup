// The same measurement as "eight.mjs px", without building the page's texts and tables: the page's own chart routine observe() is called
// directly and each side's share is .5 x .05 x depth x strength (futures .6), as structure() counts it. Checked against eight.mjs on 24 Dec.
import os from 'node:os'; if(!process.env.NORMAL)os.setPriority(process.pid,os.constants.priority.PRIORITY_BELOW_NORMAL);
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
import {ist,at} from '../11_work/lib.mjs'; import {npz} from './npz.mjs';
const HERE=path.dirname(fileURLToPath(import.meta.url)), OUT=path.join(HERE,'eight'), STEP=15, W=20;
let code=fs.readFileSync(path.join(HERE,'orig','insight-levels.js'),'utf8'); const n=code.split('levels.interrupt = pause;').length-1; if(n!==1)throw Error('probe');
code=code.replace('levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks; levels.__observe=observe;');
const make=()=>{const w={niftyBreadth:[],ApexSwitches:{}};new Function('window',code)(w);return w.ApexLevels;};
const share=(d,sign,weight)=>.15*.5*weight*sign*((d.sup?d.sup.depth*d.sup.strength:0)-(d.res?d.res.depth*d.res.strength:0));
function run(day){
  const t0=performance.now(), z=npz('D:/ApexOptions/research/books25dec/px/'+day+'.npz'), keys=z.keys.data, S=z.a.shape[1], F=z.a.shape[2], base=z.base.data[0], A=z.a.data, G=z.age.data;
  const spot=keys.indexOf('NIFTY|SPOT'), exp=[...new Set(keys.filter(k=>k.includes('|OPT|')).map(k=>k.split('|')[2]))].sort()[0], J=new Map();
  keys.forEach((k,j)=>{const p=k.split('|');if(p[2]===exp)J.set(p[3]+'|'+p[4],j);});
  const strikes=[...new Set([...J.keys()].map(k=>+k.split('|')[0]))].filter(k=>J.has(k+'|CE')&&J.has(k+'|PE')).sort((a,b)=>a-b);
  const JC=strikes.map(k=>J.get(k+'|CE')),JP=strikes.map(k=>J.get(k+'|PE'));
  const v=(j,i,f)=>i<0||i>=S?NaN:A[(j*S+i)*F+f], age=(j,i)=>G[j*S+i], mid=(j,i)=>age(j,i)<=10&&v(j,i,1)>0&&v(j,i,3)>0?(v(j,i,1)+v(j,i,3))/2:NaN;
  const open=at(day,'09:15:00'), L=make(), desks=L.__desks, sod=33300, moves=[], rows=[];
  let atm=null,no=0,secs=0,same=0,tested=0,both=0;
  const last=(j,i)=>i<0||j===undefined||age(j,i)>10?NaN:v(j,i,0);
  for(let t=open+5;t<=at(day,process.env.END||'15:29:00');t++){
    const i=t-base-1, sp=v(spot,i,0); if(!(sp>0)||age(spot,i)>5)continue;
    let d1=101,d2=101,f1=NaN,f2=NaN; for(let q=0;q<strikes.length;q++){const k=strikes[q],g=Math.abs(k-sp);if(g>100||g>=d2)continue;const f=k+mid(JC[q],i)-mid(JP[q],i);if(!(f>0))continue;if(g<d1){d2=d1;f2=f1;d1=g;f1=f;}else{d2=g;f2=f;}}
    if(f1>0)atm=Math.round((f2>0?(f1+f2)/2:f1)/50)*50; if(!atm){no++;continue;}
    if((t-open)%15===0){const b=v(spot,i-15,0);if(b>0)moves.push(sp-b);if(moves.length>120)moves.shift();}
    const sd=moves.length>8?Math.sqrt(moves.reduce((a,x)=>a+x*x,0)/moves.length):undefined, now=t-open+sod, active=new Set(['FUT']);
    const s={mode:'live',now:day+' 10:00:00',published_s:t,w0:exp,reconnects:0,blackout:{on:false,gaps_today:0},domino:{sigma15:sd},fut:sp,fut_book:{ttq:0}};
    const f=share(L.__observe(s,now-Math.floor(t)+Math.floor(t-age(spot,i)-.01),sp,'FUT',{heard:false}),1,.6), c=[], ks=[];
    for(let p=0;p<8;p++){
      const ce=p<4, k=(atm+(ce?-50:50)*[0,1,2,-1][p%4])+(ce?'|CE':'|PE'), j=J.get(k); ks.push(j); c.push(NaN);
      if(j===undefined||age(j,i)>4||!(v(j,i,0)>0))continue; const st=Math.min(t-age(j,i)-.01,t-.05); if(st<open)continue;
      active.add(k); const d=L.__observe(s,now-t+Math.floor(st),Math.round(v(j,i,0)*100)/100,k); if(!d.sup&&!d.res)continue;
      c[p]=share(d,ce?1:-1,.05); if(d.sup&&d.res)both++;
    }
    for(const [k,x] of desks) if(!active.has(k)&&(now-x.t>2700||desks.size>40))desks.delete(k);
    if(now<sod+300)continue; secs++; tested+=c.filter(Number.isFinite).length;
    const live=c.filter(x=>Math.abs(x)>.01); if(live.length>1&&(live.every(x=>x>0)||live.every(x=>x<0)))same++;
    if(t%STEP===0)rows.push([t,atm,f,...c,sp-v(spot,i-60,0),...ks.map((j,p)=>(last(j,i)-last(j,i-60))*(p<4?1:-1))]);
  }
  const a=new Float32Array(rows.length*W); rows.forEach((r,i)=>a.set([r[0]-rows[0][0],...r.slice(1)],i*W)); fs.mkdirSync(OUT,{recursive:true});
  fs.writeFileSync(path.join(OUT,'n_'+day+'.bin'),Buffer.from(a.buffer));
  fs.writeFileSync(path.join(OUT,'n_'+day+'.json'),JSON.stringify({w:W,n:rows.length,t0:rows[0][0],seconds:secs,same,tested,both,exp,no,strikes:strikes.length}));
  console.log(day,'lines',rows.length,'tested charts each second',(tested/secs).toFixed(2),'all one way',(100*same/secs).toFixed(1)+'%',((performance.now()-t0)/1000).toFixed(0)+' s,',(process.cpuUsage().user/1e6).toFixed(1)+' s of work so far');
}
for(const day of process.argv.slice(2)) run(day);
