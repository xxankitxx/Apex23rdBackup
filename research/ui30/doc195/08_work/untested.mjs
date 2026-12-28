// How often does the ruler of today's page call a level "untested" (hollow dot) although the page's own record says it was tested and did not hold?
// Recorded NIFTY future packets, one publication a second, repair on and off, futures chart alone. node untested.mjs <fut_day.jsonl> <day> <repair 0|1>
import fs from 'node:fs'; import {load,ist} from './rig.mjs';
const [,,file,day,rep]=process.argv, w=load(rep==='1'), ev=fs.readFileSync(file,'utf8').split('\n').filter(l=>l.startsWith('["p"')).map(JSON.parse), open=Date.parse(day+'T09:15:00+05:30')/1000, end=open+6.25*3600;
let i=0,h=null,recv=0,n=0,any=0,ahead=0,L=0,hollow=0,wrong=0;
for(let t=open+2;t<end;t++){
  for(;i<ev.length&&ev[i][1]<=t;i++){const e=ev[i];if(e[6]<open)continue;const ok=!h||!(e[6]<h.ltt-2);recv=e[1]; if(ok)h={ltp:e[2],hi:e[3],lo:e[4],ltt:e[6],prev:e[7],ttq:Math.max(e[5],h?.ttq||0)};else h.ttq=Math.max(h.ttq,e[5]);}
  if(!h||t-recv>60)continue; const a=t-h.ltt;
  const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},fut_ltp:h.ltp,fut_hi:h.hi,fut_lo:h.lo,fut_prev:h.prev,fut_age:Math.max(0,t-recv),fut_trade_stamp_s:h.ltt,fut_trade_age_s:a<0?null:a,fut_book:{ttq:h.ttq},atm:Math.round(h.ltp/50)*50,eq:[],fut:h.ltp,fo_close:'15:30'};
  const r=w.ApexLevels(s,'CE',{}).structure.facts.ruler; if(!r)continue; n++; const bad=v=>v&&!v.tested&&v.failed>0; let k=0; for(const v of [r.above,r.below]){if(v){L++;if(!v.tested)hollow++;if(bad(v)){k++;wrong++;}}} if(k)any++; if(bad(r.above))ahead++;
}
console.log(day,'repair',rep,'seconds with a ruler',n,'| a "untested" label on a level that was tested and did not hold:',any,(100*any/n).toFixed(1)+' % of seconds','| of the hollow dots',(100*wrong/hollow).toFixed(1)+' %','| hollow dots',(100*hollow/L).toFixed(1)+' % of dots');
