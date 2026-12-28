// Each option chart's own share of the Support & resistance row, second by second, with the page's own level code (copy of 25 Dec 10:10).
// Usage: node eight.mjs exact 23 | node eight.mjs px 2026-10-19 ...   exact = agent 11's rebuild with the real futures and all inputs;
// px = the quote archive, Nifty's price standing in for the futures chart. A call trade throughout: for a put every sign turns over.
import os from 'node:os'; if(!process.env.NORMAL)os.setPriority(process.pid,os.constants.priority.PRIORITY_BELOW_NORMAL);
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
import {load,ist,at} from '../11_work/lib.mjs'; import {Day} from '../11_work/day.mjs'; import {npz} from './npz.mjs';
const HERE=path.dirname(fileURLToPath(import.meta.url)), FILE=path.join(HERE,'orig','insight-levels.js');
export const PROBES=[['if(scored){matched++;account(a,rr===side?1:-1,.05);}','if(scored){matched++;const q=pos-neg;account(a,rr===side?1:-1,.05);window.__c[key]=.15*(pos-neg-q);}'],
  ['account(d,direction,.6);','account(d,direction,.6);window.__c.FUT=.15*(pos-neg);'],
  ['levels.source=source;',"levels.source=source; levels.__light=(s,side)=>{window.__c={};const now=clock(s.now.slice(11,16))+Number(s.now.slice(-2));return structure(s,side,now,source(s).a,{});};"]];
export const PLACES=['CE0','CE1','CE2','CE-1','PE0','PE1','PE2','PE-1'];                      // strikes in the money
export const keysOf=atm=>PLACES.map(p=>{const rr=p.slice(0,2),n=+p.slice(2);return (atm+(rr==='CE'?-50:50)*n)+'|'+rr;});
export function fresh(){const p=load(FILE,{probes:PROBES,sw:process.env.REPAIR?{LEVEL_HISTORY_REPAIR:true}:{}}),row=p.L.__row;p.w.__c={};p.L.__row=(s,side)=>{p.w.__c={};return row(s,side);};return p;}
const STEP=15;
class Out{ // one line for each 15 seconds: t, atm, futures share, eight shares, futures 60 s move, eight 60 s moves (signed by side)
  constructor(){this.rows=[];this.same=0;this.n=0;this.tested=0;}
  add(t,atm,c,px,fpx){
    const ks=keysOf(atm), v=ks.map(k=>c[k]??NaN);
    const live=v.filter(x=>Number.isFinite(x)&&Math.abs(x)>.01); this.n++; this.tested+=v.filter(Number.isFinite).length;
    if(live.length>1&&(live.every(x=>x>0)||live.every(x=>x<0)))this.same++;
    if(Math.floor(t)%STEP)return;
    this.rows.push([Math.floor(t),atm,c.FUT??NaN,...v,fpx(t)-fpx(t-60),...ks.map((k,i)=>(px(k,t)-px(k,t-60))*(i<4?1:-1))]);
  }
  save(name,extra={}){
    const w=this.rows[0].length,a=new Float64Array(this.rows.length*w);this.rows.forEach((r,i)=>a.set(r,i*w));
    fs.mkdirSync(path.join(HERE,'eight'),{recursive:true});fs.writeFileSync(path.join(HERE,'eight',name+'.bin'),Buffer.from(new Float32Array(a.map((x,i)=>i%w===0?x-this.rows[0][0]:x)).buffer));
    fs.writeFileSync(path.join(HERE,'eight',name+'.json'),JSON.stringify({w,n:this.rows.length,t0:this.rows[0][0],seconds:this.n,same:this.same,tested:this.tested,...extra}));
  }
}
if(process.argv[1]===fileURLToPath(import.meta.url)){
  const [,,how,...days]=process.argv;
  for(const day of days){
    const t0=performance.now(), o=new Out();
    if(how==='exact'){
      const D=new Day(day), px=(k,t)=>{const q=D.price(k,t);return q&&q[2]<=10?q[0]:NaN;};
      const last=(a,x)=>{let i=0,j=a.length;while(i<j){const m=(i+j)>>1;if(a[m][0]<=x)i=m+1;else j=m;}return i-1;}, fpx=t=>{const j=last(D.st,t);return j<0?NaN:D.st[j][2];};
      let sec=0;D.play(()=>fresh(),(r,s,page,t)=>{if(!r||!s||Math.floor(t)===sec||t<at(D.day,'09:20:00')||t>at(D.day,'15:29:00'))return;sec=Math.floor(t);o.add(sec,s.atm,page.w.__c,px,fpx);});
      o.save((process.env.REPAIR?'exactR_':'exact_')+day);
    }else{
      const z=npz('D:/ApexOptions/research/books25dec/px/'+day+'.npz'), keys=z.keys.data, S=z.a.shape[1], W=z.a.shape[2], base=z.base.data[0], A=z.a.data, G=z.age.data;
      const spot=keys.indexOf('NIFTY|SPOT'), exp=[...new Set(keys.filter(k=>k.includes('|OPT|')).map(k=>k.split('|')[2]))].sort()[0], at_=new Map();
      keys.forEach((k,j)=>{const p=k.split('|');if(p[2]===exp)at_.set(p[3]+'|'+p[4],j);});
      const strikes=[...new Set([...at_.keys()].map(k=>+k.split('|')[0]))].filter(k=>at_.has(k+'|CE')&&at_.has(k+'|PE')).sort((a,b)=>a-b);
      const v=(j,i,f)=>i<0||i>=S?NaN:A[(j*S+i)*W+f], age=(j,i)=>G[j*S+i], mid=(j,i)=>age(j,i)<=10&&v(j,i,1)>0&&v(j,i,3)>0?(v(j,i,1)+v(j,i,3))/2:NaN;
      const open=at(day,'09:15:00'), page=fresh(), rng=[];let atm=null,no=0;
      const px=(k,t)=>{const j=at_.get(k),i=Math.floor(t)-base-1;return j===undefined||i<0||age(j,i)>10?NaN:v(j,i,0);}, fpx=t=>v(spot,Math.floor(t)-base-1,0);
      const moves=[];
      for(let t=open+5;t<=at(day,process.env.END||'15:29:00');t++){
        const i=t-base-1, sp=v(spot,i,0); if(!(sp>0)||age(spot,i)>5)continue;
        const two=strikes.filter(k=>Math.abs(k-sp)<=100).map(k=>[Math.abs(k-sp),k,k+mid(at_.get(k+'|CE'),i)-mid(at_.get(k+'|PE'),i)]).filter(x=>Number.isFinite(x[2])).sort((a,b)=>a[0]-b[0]).slice(0,2);
        if(two.length)atm=Math.round(two.reduce((a,x)=>a+x[2],0)/two.length/50)*50; if(!atm){no++;continue;}
        if((t-open)%15===0){const b=v(spot,i-15,0);if(b>0)moves.push(sp-b);if(moves.length>120)moves.shift();}
        const sd=moves.length>8?Math.sqrt(moves.reduce((a,x)=>a+x*x,0)/moves.length):undefined, made=t-.05, marks={};
        for(const k of keysOf(atm)){const j=at_.get(k);if(j===undefined||age(j,i)>4||!(v(j,i,0)>0))continue;const st=base+i+1-age(j,i)-.01;if(st>=open)marks[k]=[Math.round(v(j,i,0)*100)/100,Math.min(st,made)];}
        const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:exp,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},eq:[],fo_close:'15:45',pos:null,domino:{sigma15:sd},
          fut_ltp:sp,fut:sp,fut_age:age(spot,i),fut_trade_stamp_s:t-age(spot,i)-.01,fut_trade_age_s:age(spot,i)+.01,fut_book:{ttq:0},atm};
        page.w.niftyBreadth=[{day,made,stream:'cash',anchors:{day,made,generation:0,expiry:exp,previous:'2026-01-02',second:'2026-01-01',marks,options:{},context:{depth:{}},future:{expiry:exp,today:null,previous:null,second:null,pivots:[],earlier:[]}}}];
        page.L.__light(s,'CE'); if(t>=at(day,'09:20:00'))o.add(t,atm,page.w.__c,px,fpx);
      }
      o.save('px_'+day,{exp,no,strikes:strikes.length});
    }
    console.log(how,day,'lines',o.rows.length,'seconds',o.n,'tested charts each second',(o.tested/o.n).toFixed(2),'all one way',(100*o.same/o.n).toFixed(1)+'%',((performance.now()-t0)/1000).toFixed(1)+' s',(process.cpuUsage().user/1e6).toFixed(1)+' s of work');
  }
}
