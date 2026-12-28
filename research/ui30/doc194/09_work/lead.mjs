// Does the repaired futures level reading lean the way the future then goes? One look a minute, futures chart only.
import fs from 'node:fs';
for(const [f,day] of [['f23','2026-12-23'],['f24','2026-12-24']]){
 const ev=fs.readFileSync(process.argv[2]+'/'+f+'.jsonl','utf8').split('\n').filter(Boolean).map(JSON.parse).filter(r=>r[0]==='p');
 const w={niftyBreadth:[]};new Function('window',fs.readFileSync(process.argv[3],'utf8'))(w);
 const open=Date.parse(day+'T09:15:00+05:30')/1000,ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
 let i=0,h=null,recv=0;const px=[],sig=[];
 for(let k=0;k<22400;k++){const t=open+2+k;for(;i<ev.length&&ev[i][1]<=t;i++){const e=ev[i];if(e[6]<open)continue;recv=e[1];if(!h||!(e[6]<h.ltt-2))h={ltp:e[2],hi:e[3],lo:e[4],ltt:e[6],prev:e[7],ttq:e[5]};}
  if(!h){px.push(null);sig.push(0);continue;}const a=t-h.ltt;px.push(h.ltp);
  const x=w.ApexLevels({mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},fut_ltp:h.ltp,fut_hi:h.hi,fut_lo:h.lo,fut_prev:h.prev,fut_age:t-recv,fut_trade_stamp_s:h.ltt,fut_trade_age_s:a<0?null:a,fut_book:{ttq:h.ttq},atm:25400,eq:[],fut:h.ltp,fo_close:'15:30'},'CE',{}).structure;
  sig.push(x.value==null?0:.15*x.quality*x.value);}
 for(const H of [60,300]){let n=0,ok=0,m=0;for(let k=0;k+H<px.length;k+=60){const s=sig[k];if(Math.abs(s)<1||px[k]==null)continue;const d=(px[k+H]-px[k])*Math.sign(s);n++;ok+=d>0;m+=d;}console.log(day,'lean over 1 point,',H+'s later: right',ok,'of',n,'mean pts',(m/n).toFixed(2));}
}
