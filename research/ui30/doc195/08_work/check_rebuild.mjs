// Is the chart-by-chart rebuild (chart.mjs, charts run alone on observe()) the same as the page's whole row?
// The unmodified page files, repair on, one publication a second with the future and the eight option marks, score row taken from assess().
// node check_rebuild.mjs <data folder> <day> <from hour> <hours>
import fs from 'node:fs'; import path from 'node:path'; import {load,ist} from './rig.mjs';
const [,,W,day,h0,hrs]=process.argv, w=load(true), dd=day.slice(-2);
const meta=JSON.parse(fs.readFileSync(path.join(W,`px_${day}.json`))), buf=fs.readFileSync(path.join(W,`px_${day}.f32`));
const A=new Float32Array(buf.buffer,buf.byteOffset,buf.length/4), N=meta.n, at=(k,f,i)=>A[(k*2+f)*N+i], spotK=meta.keys.indexOf('NIFTY|SPOT');
const sig=JSON.parse(fs.readFileSync(path.join(W,`sigma_${day}.json`)));
const P=fs.readFileSync(path.join(W,`fut_${day}.jsonl`),'utf8').split('\n').filter(l=>l.startsWith('["p"')).map(JSON.parse);
const want=new Map(); for(const f of [`c_${dd}_FUT_1_base`,`c_${dd}_o1`,`c_${dd}_o2`,`c_${dd}_o3`]) for(const l of fs.readFileSync(path.join(W,f+'.jsonl'),'utf8').split('\n')){ if(!l)continue; const r=JSON.parse(l), x=want.get(r[0])||[0,0]; x[0]+=r[1]; x[1]+=r[2]; want.set(r[0],x); }
const open=Date.parse(day+'T09:15:00+05:30')/1000, a=open, b=open+(+h0+ +hrs)*3600, cmpFrom=open+ +h0*3600;
let i=0,h=null,recv=0,si=0,sigma=null, n=0,same=0,worst=0,sum=0; const gaps=[];
for(let t=a+2;t<b;t++){ const p=t+.5;
  for(;i<P.length&&P[i][1]<=p;i++){ const e=P[i]; if(e[6]<open)continue; const ok=!h||!(e[6]<h.ltt-2); recv=e[1];
    if(ok)h={ltp:e[2],hi:e[3],lo:e[4],ltt:e[6],prev:e[7],ttq:Math.max(e[5],h?.ttq||0)}; else h.ttq=Math.max(h.ttq,e[5]); }
  while(si<sig.length&&sig[si][0]<=t+1){sigma=sig[si][1];si++;}
  if(!h||t-recv>60)continue;
  const k=t-meta.base, atm=Math.round(h.ltp/50)*50, marks={}, lag=p-h.ltt;
  for(const rr of ['CE','PE'])for(const st of [0,1,2,-1]){ const id=(atm+(rr==='CE'?-50:50)*st)+'|'+rr, x=meta.keys.indexOf(id); if(x<0)continue; const px=at(x,0,k), ag=at(x,1,k); if(px>0&&ag>=0&&ag<=5)marks[id]=[+px.toFixed(2),t-ag]; }
  const s={mode:'live',feed:'LIVE',now:ist(t),published_s:p,w0:'2026-12-29',reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},atm,eq:[],fo_close:'15:30',
    fut_ltp:h.ltp,fut_hi:h.hi||undefined,fut_lo:h.lo||undefined,fut_prev:h.prev,fut:h.ltp,fut_age:Math.max(0,p-recv),fut_trade_stamp_s:h.ltt,fut_trade_age_s:lag<0?null:lag,fut_book:{ttq:h.ttq},spot:at(spotK,0,k)||undefined,domino:sigma?{sigma15:sigma}:undefined};
  w.niftyBreadth=[{day,made:p-.1,stocks:Array(50).fill({}),anchors:{day,made:p-.1,generation:0,expiry:'2026-12-29',previous:'2026-12-23'<day?'2026-12-23':'2026-12-22',second:'2026-12-21',marks,options:{},future:{}}}];
  const r=w.ApexEvidence.assess({structure:w.ApexLevels(s,'CE',{}).structure},false,true).rows[4];
  if(t<cmpFrom)continue; const q=want.get(t)||[0,0]; n++; const g=Math.abs(r.points-q[0]); gaps.push(g); if(g<.005)same++; worst=Math.max(worst,g); sum+=Math.abs(r.budget*r.quality-q[1]);
}
gaps.sort((x,y)=>x-y); console.log(day,'seconds compared',n,'| page row = rebuilt sum to 0.005 points in',(100*same/n).toFixed(1)+'%','| gap p50/90/99/max',[.5,.9,.99,1].map(q=>gaps[Math.min(n-1,Math.floor(q*n))].toFixed(3)).join(' / '),'| mean gap of covered',(sum/n).toFixed(3));
