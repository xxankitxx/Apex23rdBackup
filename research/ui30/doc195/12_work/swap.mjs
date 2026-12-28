// What the switch HELD_KEEPS_PLACE would have done to the row's points on the trades whose strike left the eight: held chart's share minus the
// share of the chart it replaces (same kind, farthest from it). The page's own chart routine, forward ATM each second, 45 minutes of run-up.
//   node swap.mjs FROM TO     (place in the list of trades that left the group)
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
import {at} from '../11_work/lib.mjs'; import {npz} from './npz.mjs';
const HERE=path.dirname(fileURLToPath(import.meta.url)); let code=fs.readFileSync(path.join(HERE,'orig','insight-levels.js'),'utf8');
code=code.replace('levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks; levels.__observe=observe;');
const make=()=>{const w={niftyBreadth:[],ApexSwitches:{}};new Function('window',code)(w);return w.ApexLevels;};
const share=(d,sign)=>!d?0:.15*.5*.05*sign*((d.sup?d.sup.depth*d.sup.strength:0)-(d.res?d.res.depth*d.res.strength:0));
const [head,...lines]=fs.readFileSync(path.join(HERE,'out_all.csv'),'utf8').trim().split(/\r?\n/), H=head.split(',');
const all=lines.map(l=>Object.fromEntries(l.split(',').map((x,i)=>[H[i],x]))).filter(r=>+r.fwd_out_s>0&&r.same_expiry==='True').sort((a,b)=>a.id<b.id?-1:1);
const [from,to]=process.argv.slice(2).map(Number); let zday='',z;
function run(r){
  const day=r.day,p=r.id.split('|'),tin=Math.floor(+p[6]),tout=Math.floor(+p[7]),K=+r.strike,rr=r.rr,sg=rr==='CE'?-50:50; if(zday!==day){z=npz('D:/ApexOptions/research/books25dec/px/'+day+'.npz');zday=day;}
  const keys=z.keys.data,S=z.a.shape[1],F=z.a.shape[2],base=z.base.data[0],A=z.a.data,G=z.age.data,spot=keys.indexOf('NIFTY|SPOT'),exp=[...new Set(keys.filter(k=>k.includes('|OPT|')).map(k=>k.split('|')[2]))].sort()[0],J=new Map();
  keys.forEach((k,j)=>{const q=k.split('|');if(q[2]===exp)J.set(q[3]+'|'+q[4],j);});
  const strikes=[...new Set([...J.keys()].map(k=>+k.split('|')[0]))].filter(k=>J.has(k+'|CE')&&J.has(k+'|PE')).sort((a,b)=>a-b),JC=strikes.map(k=>J.get(k+'|CE')),JP=strikes.map(k=>J.get(k+'|PE'));
  const v=(j,i,f)=>A[(j*S+i)*F+f],age=(j,i)=>G[j*S+i],mid=(j,i)=>age(j,i)<=10&&v(j,i,1)>0&&v(j,i,3)>0?(v(j,i,1)+v(j,i,3))/2:NaN;
  const open=at(day,'09:15:00'),L=make(),desks=L.__desks,o={id:r.id,who:r.who,rr,strike:K,pct:+r.pct,held:0,out:0,sumAbs:0,sum:0,max:0,tenth:0,quarter:0,heldTested:0,heldPriced:0,oppOut:0,oppPriced:0,oppTested:0,shareIn:0,nIn:0}; let atm=null;
  for(let t=Math.max(open+5,tin-2700);t<=tout;t++){
    const i=t-base-1,sp=v(spot,i,0); if(!(sp>0))continue; let d1=101,d2=101,f1=NaN,f2=NaN;
    for(let q=0;q<strikes.length;q++){const k=strikes[q],g=Math.abs(k-sp);if(g>100||g>=d2)continue;const f=k+mid(JC[q],i)-mid(JP[q],i);if(!(f>0))continue;if(g<d1){d2=d1;f2=f1;d1=g;f1=f;}else{d2=g;f2=f;}}
    if(f1>0)atm=Math.round((f2>0?(f1+f2)/2:f1)/50)*50; if(!atm)continue;
    const s={mode:'live',now:day+' 10:00:00',published_s:t,w0:exp,reconnects:0,blackout:{on:false,gaps_today:0},domino:{},fut_book:{}},active=new Set();
    const see=k=>{const j=J.get(k);if(j===undefined||age(j,i)>4||!(v(j,i,0)>0))return null;const st=Math.min(t-age(j,i)-.01,t-.05);if(st<open)return null;active.add(k);return L.__observe(s,33300+Math.floor(st)-open,Math.round(v(j,i,0)*100)/100,k);};
    const g=(rr==='CE'?atm-K:K-atm)/50,inG=g<=2&&g>=-1,live=t>=tin, D={}; for(const n of [0,1,2,-1]){const k=(atm+sg*n)+'|'+rr;D[k]=see(k);}
    const me=K+'|'+rr,mine=me in D?D[me]:live?see(me):null, ot=rr==='CE'?'PE':'CE',og=-g,oIn=og<=2&&og>=-1, opp=(oIn||live)?see(K+'|'+ot):null;
    for(const [k,x] of desks) if(!active.has(k)&&33300+t-open-x.t>2700)desks.delete(k);
    if(!live)continue; o.held++;
    if(inG){o.nIn++;o.shareIn+=Math.abs(share(mine,1));}
    else{const far=(atm+sg*(g>2?-1:2))+'|'+rr,d=share(mine,1)-share(D[far],1);o.out++;o.sumAbs+=Math.abs(d);o.sum+=d;o.max=Math.max(o.max,Math.abs(d));if(Math.abs(d)>=.1)o.tenth++;if(Math.abs(d)>=.25)o.quarter++;if(mine)o.heldPriced++;if(mine&&(mine.sup||mine.res))o.heldTested++;}
    if(!oIn){o.oppOut++;if(opp)o.oppPriced++;if(opp&&(opp.sup||opp.res))o.oppTested++;}
  }
  return o;
}
const res=all.slice(from,to).map(run); fs.mkdirSync(path.join(HERE,'swap'),{recursive:true}); fs.writeFileSync(path.join(HERE,'swap',`${from}.json`),JSON.stringify(res));
console.log(from,to,'of',all.length,'trades; seconds outside',res.reduce((a,o)=>a+o.out,0),(process.cpuUsage().user/1e6).toFixed(1)+' s of work');
