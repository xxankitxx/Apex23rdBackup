// How often does the closed level row change on a real day? Today's text against the text of 08_card.patch, both drawn by the page's own card loop.
// Recorded NIFTY future packets, one publication a second, 09:15 to 15:30, repair on, futures chart alone (half-width 3, as in doc194/09_work/day.mjs).
// node flicker_card.mjs <fut_day.jsonl> <day>
import fs from 'node:fs'; import {load,ist} from './rig.mjs';
const [,,file,day]=process.argv, H='D:/ApexOptions/research/ui30/doc195/08_work/', read=p=>fs.readFileSync(p,'utf8');
const drawer=dir=>{ const s=read(dir+'insights.js'), a=s.indexOf('    cards.forEach((c,i)=>{'), b=s.indexOf('\n    });\n',a)+9, f=new Function('cards','a','text','sig','tone','number','awaiting','figure','set','detail',s.slice(a,b));
  return (r,m)=>{ const n={}, el=k=>n[k]??={textContent:'',className:''}; f([{open:false,querySelector:q=>q==='.ins-fig'?null:el(q)}],{rows:[r]},(t,x)=>{t.textContent=x;},m.sig,v=>v>0?'plus':v<0?'minus':'quiet',x=>Number.isFinite(x)?Number(x.toFixed(1)):'—',()=>'waiting',()=>'',()=>{},()=>{}); return [n.b.textContent,n.b.className,n.small.textContent]; }; };
const old=drawer('D:/ApexOptions/apex/static/'), neu=drawer(H+'fix_card/'), w=load(true); new Function('window',read(H+'fix_card/insight-levels.js'))(w);
const ev=read(file).split('\n').filter(l=>l.startsWith('["p"')).map(JSON.parse), open=Date.parse(day+'T09:15:00+05:30')/1000, end=open+6.25*3600, t0=Date.now();
const C={}, L={}, seen={}, words=new Map(); let i=0,h=null,recv=0,n=0; const bump=(k,v,side)=>{const q=k+side; if(L[q]!==undefined&&L[q]!==v)C[k]=(C[k]||0)+.5; L[q]=v;};
for(let t=open+2;t<end;t++){
  for(;i<ev.length&&ev[i][1]<=t;i++){const e=ev[i];if(e[6]<open)continue;const ok=!h||!(e[6]<h.ltt-2);recv=e[1]; if(ok)h={ltp:e[2],hi:e[3],lo:e[4],ltt:e[6],prev:e[7],ttq:Math.max(e[5],h?.ttq||0)};else h.ttq=Math.max(h.ttq,e[5]);}
  if(!h||t-recv>60)continue; const a=t-h.ltt; n++;
  const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},fut_ltp:h.ltp,fut_hi:h.hi,fut_lo:h.lo,fut_prev:h.prev,fut_age:Math.max(0,t-recv),fut_trade_stamp_s:h.ltt,fut_trade_age_s:a<0?null:a,fut_book:{ttq:h.ttq},atm:Math.round(h.ltp/50)*50,eq:[],fut:h.ltp,fo_close:'15:30'};
  for(const side of ['CE','PE']){ const r=w.ApexEvidence.assess({structure:w.ApexLevels(s,side,{}).structure},false,true).rows[4], o=old(r,w.ApexEvidence), x=neu(r,w.ApexEvidence);
    bump('today: big number',o[0],side); bump('today: colour',o[1],side); bump('today: small line',o[2],side); bump('patch: big (next level)',x[0],side); bump('patch: small line',x[2],side); bump('patch: whole card',x.join('|'),side); bump('today: whole card',o.join('|'),side);
    const k=x[2].replace(/\d+ (min|s)/g,'N $1').replace(/held \d+ of \d+/,'held X of N'); words.set(k,(words.get(k)||0)+1); const len=(x[0]+' '+x[2]).split(/\s+/).filter(q=>q!=='·').length; seen.max=Math.max(seen.max||0,len); }
}
console.log(day,'seconds',n,((Date.now()-t0)/1000).toFixed(0)+' s to run; changes an hour, mean of call and put:'); for(const [k,v] of Object.entries(C))console.log('  ',String(Math.round(v/n*3600)).padStart(5),k);
console.log('   longest card',seen.max,'words | what the small line said:',[...words].sort((a,b)=>b[1]-a[1]).slice(0,6).map(([k,v])=>k+' '+(100*v/2/n).toFixed(1)+' %').join('; '));
