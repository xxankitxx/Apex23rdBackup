// A whole session (09:15 to 15:30, a publication every half second) through the level charts and the new record: how long does
// every list get, and does the memory grow?      node --expose-gc day195.mjs futures.json options.json [on] [FROM TO] [both] [one] [second] [nowide]
import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';
const require=createRequire(import.meta.url),here=path.dirname(process.argv[1]),q=process.argv.slice(2),on=q.includes('on'),both=q.includes('both'),one=q.includes('one'),slow=q.includes('second'),nowide=q.includes('nowide');
const F=JSON.parse(fs.readFileSync(q[0],'utf8')),O=JSON.parse(fs.readFileSync(q[1],'utf8')),num=q.slice(2).filter(x=>/^\d+$/.test(x)).map(Number),[a0,a1]=num.length?num:[0,F.at.length];
const T0=Date.parse(F.day+'T00:00:00+05:30')/1000,ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
globalThis.window={};globalThis.global=globalThis;
function make(name){
  const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:on}};
  let src=fs.readFileSync(path.join(here,name,'apex/static/insight-levels.js'),'utf8');
  const at='  window.ApexLevels = levels;';if(src.split(at).length!==2)throw Error('peek');
  src=src.replace(at,at+'\n  window.peek=()=>({desks,cross,gone:typeof gone==="undefined"?new Map():gone});');
  new Function('window',src)(w);w.ms=0;return w;
}
const A=make('after'),B=both?make('before'):null;
const {recorder}=require(path.join(here,'after/apex/session_evidence.cjs'));
A.ApexEvidence={callTotal:()=>({rows:[],total:null,n:0,of:0}),CALL:{version:4,old:{sidewatch:2700}},turned:()=>[]};A.ApexResearch={pauseCauses:()=>[]};
const rec=recorder(A,()=>({}));A.ApexLevels.heard=rec.heard;
// 60 wider-market charts on a random walk, as the peers board keeps them (their prices are made up, their number is not the point).
let seed=11;const rnd=()=>((seed=seed*1103515245+12345&0x7fffffff)/0x7fffffff)-.5,peers=Array.from({length:60},(_,i)=>({id:'x'+i,px:300+13*i,t:0}));
let bytes=0,rows=0,listed=0,futAll=0,futListed=0,busiest=['',0],full=0,restarts=0,recMs=0,n=0,differ=0,wide=0;const why={},most={};
const max=(k,v)=>{if(!(v<=most[k]))most[k]=v;};
const heapNow=()=>{globalThis.gc?.();return (process.memoryUsage().heapUsed/1048576).toFixed(1);};
const base=heapNow(),t0=performance.now();let hour='';
const show=now=>{
  const p=A.peek(),D=[...p.desks.values(),...p.cross.values()],g=f=>D.reduce((m,d)=>Math.max(m,f(d)),0),z=f=>D.reduce((m,d)=>d.zones.reduce((v,x)=>Math.max(v,f(x)),m),0);
  console.log(now,'heap MB',heapNow(),'| charts',p.desks.size,'+',p.cross.size,'| zones',g(d=>d.zones.length),'holds',z(x=>x.reactions.length),'fails',z(x=>x.fails.length),'names',z(x=>x.src.size),'10 s prices',g(d=>d.hist.length),
    'bars',g(d=>d.bars.length),'balance',g(d=>d.diff.length),'volume bins',g(d=>d.vol.size),'depth',g(d=>d.book.size),'| erased charts remembered',p.gone.size,'| restarts so far',restarts);
};
for(let k=a0;k<a1;k+=q.includes('two')?4:slow?2:1){
  const g=F.at[k];if(!g)continue;
  const t=T0+F.from+k/2+.25,sec=k>>1,now=ist(t),spot=O.spot[sec];if(!spot)continue;
  const [ltp,hi,lo,prev,ttq,ago,age]=g,atm=Math.round(spot/50)*50,marks={};
  for(const key in O.marks){const [px,old]=O.marks[key][sec]||[];if(px&&old<=5)marks[key]=[px,Math.max(t-1.2-old,1)];}
  const s={mode:'live',feed:'LIVE',now,published_s:t,w0:'2026-12-29',reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},fut_ltp:ltp,fut_hi:hi,fut_lo:lo,fut_prev:prev,
    fut_age:age,fut_trade_stamp_s:t-ago,fut_trade_age_s:ago<0?null:ago,fut_book:{ttq},fut:ltp,spot,atm,eq:[],fo_close:'15:45'};
  s.fut_trade_stamp_s=Math.round(s.fut_trade_stamp_s);
  const pack=[{day:F.day,made:t-.4,stream:'cash',anchors:{day:F.day,expiry:'2026-12-29',generation:0,previous:'2026-12-22',second:'2026-12-21',made:t-.4,marks,options:{},
    future:{today:ltp,previous:ltp,second:ltp,expiry:'2026-12-29',pivots:[]}}}];
  for(const w of both?(k%2?[A,B]:[B,A]):[A]){
    w.niftyBreadth=pack;const c=performance.now();
    w.out=[w.ApexLevels(s,'CE',{}).structure];if(!one)w.out.push(w.ApexLevels(s,'PE',{}).structure);
    if(k%8===0&&!both&&!nowide)for(const p of peers){p.px*=1+rnd()*4e-4;if(rnd()>-.35)p.t=Math.floor(t)-(rnd()>.46?1:0);wide++;w.ApexLevels.cross(s,p.id,p.t||Math.floor(t),p.px);}
    w.ms+=performance.now()-c;
  }
  if(both&&JSON.stringify(A.out)!==JSON.stringify(B.out))differ++;
  const c=performance.now();
  rec.note(s,{current:null,candidates:new Map()},{},2*k+2,t,{hard:1,soft:0,why:'session'});
  if(k%2===0||k===a1-1){ // a row each whole second
    let o;o=rec.row(s,{current:null},{paused:false},null,Math.floor(t));
    const x={resets:o.resets,resetSums:o.resetSums},j=JSON.stringify(x);if(j!=='{}')bytes+=j.length-1;rows++;listed+=o.resets?.length||0;futListed+=(o.resets||[]).filter(e=>e.chart==='FUT'&&e.kind!=='started').length;
    for(const m of o.resetSums||[]){restarts+=m.all;const fut=Object.values(m.FUT||{}).reduce((a,b)=>a+b,0);futAll+=fut;if(fut>busiest[1])busiest=[m.minute,fut];full+=fut>10;for(const grp of ['FUT','options','market'])for(const r in m[grp]||{})why[grp+' '+r]=(why[grp+' '+r]||0)+m[grp][r];
      for(const r in m.noFuture||{})why['no future price: '+r]=(why['no future price: '+r]||0)+m.noFuture[r];if(m.keptLate)why['late prints survived']=(why['late prints survived']||0)+m.keptLate;why['tested levels lost']=(why['tested levels lost']||0)+m.lost;}
    rec.written();
  }
  recMs+=performance.now()-c;n++;
  if(k%120===0){const p=A.peek();for(const d of [...p.desks.values(),...p.cross.values()]){max('zones',d.zones.length);max('hist',d.hist.length);max('bars',d.bars.length);max('diff',d.diff.length);max('vol',d.vol.size);max('book',d.book.size);
    for(const z of d.zones){max('reactions',z.reactions.length);max('fails',z.fails.length);max('src',z.src.size);}}max('charts',p.desks.size);max('cross',p.cross.size);max('gone',p.gone.size);}
  if(now.slice(11,13)!==hour&&now.slice(14,16)==='30'){hour=now.slice(11,13);show(now.slice(11,16));}
}
show('end  ');
console.log('publications',n,'in',((performance.now()-t0)/1000).toFixed(0)+' s | heap before the day',base,'MB | longest ever',JSON.stringify(most));
console.log('repair switch',on?'ON':'off','|',JSON.stringify(why));
console.log('futures chart: restarts',futAll,'listed one by one',futListed,'| busiest minute',busiest.join(' '),'| minutes with more than ten',full);
console.log('entries',listed,'| new bytes',bytes,'over',rows,'rows | ms a publication: levels after',(A.ms/n).toFixed(3),both?'before '+(B.ms/n).toFixed(3)+' · readings that differ '+differ:'','| recorder note + row',(recMs/n).toFixed(3),both?'':'| wider-market looks '+wide);
