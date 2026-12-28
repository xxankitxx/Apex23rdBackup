// Changes an hour of the level row on a recorded day: agent 8's words against mine on top. Same feed as 08_work/flicker_card.mjs (recorded NIFTY future packets, one publication a second, repair on).
// node flicker18.mjs <fut_day.jsonl> <day> [repair on=1]
import fs from 'node:fs'; import {load,ist} from '../08_work/rig.mjs';
const [,,file,day,rp='1']=process.argv, A8='D:/ApexOptions/research/ui30/doc195/08_work/fix_card/', ME='D:/ApexOptions/research/ui30/doc195/18_work/fix/', rep=rp==='1';
const world=dir=>{const w=load(rep); w.ApexSwitches={...w.ApexSwitches,LEVEL_HISTORY_REPAIR:rep}; new Function('window',fs.readFileSync(dir+'insight-levels.js','utf8'))(w); return w;}; const W=[world(A8),world(ME)];
const ev=fs.readFileSync(file,'utf8').split('\n').filter(l=>l.startsWith('["p"')).map(JSON.parse), open=Date.parse(day+'T09:15:00+05:30')/1000, end=open+6.25*3600, t0=Date.now();
const C=[0,0],B=[0,0],L={},runs={CE:null,PE:null},len=[],res={held:0,other:0}; let i=0,h=null,recv=0,n=0,on=0; const cost=[0,0];
for(let t=open+2;t<end;t++){
  for(;i<ev.length&&ev[i][1]<=t;i++){const e=ev[i];if(e[6]<open)continue;const ok=!h||!(e[6]<h.ltt-2);recv=e[1]; if(ok)h={ltp:e[2],hi:e[3],lo:e[4],ltt:e[6],prev:e[7],ttq:Math.max(e[5],h?.ttq||0)};else h.ttq=Math.max(h.ttq,e[5]);}
  if(!h||t-recv>60)continue; const a=t-h.ltt; n++;
  const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},fut_ltp:h.ltp,fut_hi:h.hi,fut_lo:h.lo,fut_prev:h.prev,fut_age:Math.max(0,t-recv),fut_trade_stamp_s:h.ltt,fut_trade_age_s:a<0?null:a,fut_book:{ttq:h.ttq},atm:Math.round(h.ltp/50)*50,eq:[],fut:h.ltp,fo_close:'15:30'};
  for(const side of ['CE','PE'])for(const k of [0,1]){ const q=process.hrtime.bigint(), x=W[k].ApexLevels(s,side,{}).structure; cost[k]+=Number(process.hrtime.bigint()-q)/1e6; const f=x.face||'', big=f.split(' · ')[0], id=k+side; if(L[id]!==undefined&&L[id]!==f)C[k]+=.5; if(L[id+'b']!==undefined&&L[id+'b']!==big)B[k]+=.5; L[id]=f; L[id+'b']=big;
    if(k){ const now=f.includes('even odds'); if(now)on++; const r=runs[side]; if(now&&!r)runs[side]={t,big}; if(!now&&r){len.push(t-r.t); const m=f.match(/held (\d+) of (\d+) · tested just now/); res[big===r.big&&m&&+m[1]>0?'held':'other']++; runs[side]=null;} } }
}
len.sort((a,b)=>a-b); console.log(day,'repair',rep?'on':'off','seconds',n,'| whole row, changes an hour:',Math.round(C[0]/n*3600),'before,',Math.round(C[1]/n*3600),'after | level itself:',Math.round(B[0]/n*3600),'before,',Math.round(B[1]/n*3600),'after | says "even odds"',(50*on/n).toFixed(1)+' % of the time, in',len.length,'tests, middle length',len[len.length>>1],'s, longest',len.at(-1),'s | turned back',res.held,', went through or stalled',res.other,'| ms a call',(cost[0]/n/2).toFixed(3),(cost[1]/n/2).toFixed(3),'|',((Date.now()-t0)/1000).toFixed(0)+' s');
