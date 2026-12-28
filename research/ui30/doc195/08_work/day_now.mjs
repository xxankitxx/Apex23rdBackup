// doc194/09_work/day.mjs, unchanged in method (recorded NIFTY future packets, one publication every half second, the page's whole structure()),
// on today's files with the history repair off and on. Prints the points out of 15. No volatility reading, as in that script: zone half-width 3.
// node day_now.mjs <fut_day.jsonl> <day> <repair 0|1> <from hour> <to hour>   (levels are built from 09:15 on; only the hours asked for are counted)
import fs from 'node:fs'; import {load,ist} from './rig.mjs';
const [,,file,day,rep,h0,h1]=process.argv;
const ev=fs.readFileSync(file,'utf8').split('\n').filter(l=>l.startsWith('["p"')).map(JSON.parse), w=load(rep==='1');
const open=Date.parse(day+'T09:15:00+05:30')/1000,end=open+Math.min(6.25,+h1)*3600; let i=0,h=null,recv=0; const pts=[],cov=[]; let n=0,tested=0; const t0=Date.now();
for(let t=open+2;t<end;t+=.5){
  for(;i<ev.length&&ev[i][1]<=t;i++){const e=ev[i];if(e[6]<open)continue;const ok=!h||!(e[6]<h.ltt-2);recv=e[1];
    if(ok)h={ltp:e[2],hi:e[3],lo:e[4],ltt:e[6],prev:e[7],ttq:Math.max(e[5],h?.ttq||0)};else h.ttq=Math.max(h.ttq,e[5]);}
  if(!h||t-recv>60)continue; const a=t-h.ltt;
  const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},
    fut_ltp:h.ltp,fut_hi:h.hi,fut_lo:h.lo,fut_prev:h.prev,fut_age:Math.max(0,t-recv),fut_trade_stamp_s:h.ltt,fut_trade_age_s:a<0?null:a,fut_book:{ttq:h.ttq},atm:Math.round(h.ltp/50)*50,eq:[],fut:h.ltp,fo_close:'15:30'};
  const x=w.ApexLevels(s,'CE',{}).structure; if(t<open+h0*3600)continue; n++; const p=x.quality?.15*x.quality*x.value:0; pts.push(Math.abs(p)); cov.push(15*(x.quality||0)); if(x.quality)tested++;
}
fs.writeFileSync(process.argv[7]||'/dev/null',JSON.stringify({pts,cov})); const q=(a,p)=>{a=[...a].sort((x,y)=>x-y);return +(a[Math.min(a.length-1,Math.floor(p*a.length))]||0).toFixed(2);};
console.log(day,'repair',rep,'hours',h0,'-',h1,'publications',n,((Date.now()-t0)/1000).toFixed(0)+'s','| tested level',(100*tested/n).toFixed(1)+'%','| points p50/90/99/max',[.5,.9,.99,1].map(p=>q(pts,p)).join(' / '),'| covered p50/max',q(cov,.5),q(cov,1),'| 1 point or more',(100*pts.filter(x=>x>=1).length/n).toFixed(1)+'%','3 or more',(100*pts.filter(x=>x>=3).length/n).toFixed(2)+'%');
