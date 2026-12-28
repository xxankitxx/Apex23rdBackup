// Whole session, futures chart only: the recorded NIFTY future packets through feed_core's own 2 s rule,
// one publication every half second, the real page module. Compares module copies.
import fs from 'node:fs';
const [,,file,day,...srcs]=process.argv;
const ev=fs.readFileSync(file,'utf8').split('\n').filter(Boolean).map(JSON.parse).filter(r=>r[0]==='p');
const open=Date.parse(day+'T09:15:00+05:30')/1000,end=open+6.25*3600;
const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
const mods=srcs.map(p=>{const w={niftyBreadth:[]};new Function('window',fs.readFileSync(p,'utf8'))(w);return {p,w,wipe:0,prev:null,cov:[],pts:[],any:0,both:0,n:0,flip:0,ls:0,lost:0};});
let i=0,h=null,back=0,stale=0,ahead=0,pubs=0,recv=0;const t0=Date.now();
for(let t=open+2;t<end;t+=.5){
  for(;i<ev.length&&ev[i][1]<=t;i++){const e=ev[i];if(e[6]<open)continue;const ok=!h||!(e[6]<h.ltt-2);recv=e[1];
    if(ok){if(h&&e[6]<h.ltt)back++;h={ltp:e[2],hi:e[3],lo:e[4],ltt:e[6],prev:e[7],ttq:Math.max(e[5],h?.ttq||0)};}else h.ttq=Math.max(h.ttq,e[5]);}
  if(!h||t-recv>60)continue;pubs++;const a=t-h.ltt;if(a<0)ahead++;else if(a>5)stale++;
  const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},
    fut_ltp:h.ltp,fut_hi:h.hi,fut_lo:h.lo,fut_prev:h.prev,fut_age:Math.max(0,t-recv),fut_trade_stamp_s:h.ltt,fut_trade_age_s:a<0?null:a,fut_book:{ttq:h.ttq},atm:Math.round(h.ltp/50)*50,eq:[],fut:h.ltp,fo_close:'15:30'};
  for(const m of mods){const x=m.w.ApexLevels(s,'CE',{}).structure,r=x.facts?.record;m.n++;
    if(!r||!Number.isFinite(r.watch_s)){m.lost++;m.cov.push(0);continue;}
    if(r.watch_s<m.prev)m.wipe++;m.prev=r.watch_s;m.cov.push(15*x.quality);m.pts.push(.15*x.quality*(x.value||0));
    m.any+=!!(r.sup_level||r.res_level);m.both+=!!(r.sup_level&&r.res_level);const g=Math.sign(x.value||0);if(g&&m.ls&&g!==m.ls)m.flip++;if(g)m.ls=g;m.last=x;}
}
const q=(a,p)=>{a=[...a].sort((x,y)=>x-y);return +(a[Math.min(a.length-1,Math.floor(p*a.length))]||0).toFixed(2);};
console.log(day,'pubs',pubs,'stamp back',back,'ahead of clock',ahead,'last trade >5s',stale,((Date.now()-t0)/1000)+'s');
for(const m of mods)console.log(m.p.slice(-34),'restarts',m.wipe,'no reading',m.lost,'a tested level',(100*m.any/m.n).toFixed(1)+'%','both',(100*m.both/m.n).toFixed(1)+'%','covered(of 9) p25/50/75/95/max',[.25,.5,.75,.95,1].map(p=>q(m.cov,p)),'|pts| p50/95/max',[.5,.95,1].map(p=>q(m.pts.map(Math.abs),p)),'sign flips',m.flip);
