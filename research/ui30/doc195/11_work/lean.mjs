// The level row of a whole day, quickly: the page's own structure(), stopped before it writes its sentences and tables.
// mode 1 = the futures chart only, mode 2 = with the eight option charts (gives the points too).
import fs from 'node:fs'; import path from 'node:path'; import {HERE,ist,put} from './lib.mjs';
export const TMP='C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/doc195_11/';
export const input=dd=>({dd,day:'2026-12-'+dd,rows:fs.readFileSync(TMP+`in${dd}.jsonl`,'utf8').split('\n').map(JSON.parse),books:JSON.parse(fs.readFileSync(TMP+`in${dd}_books.json`,'utf8'))});
const TAIL=`if(levels.__mode===2&&source&&source.marks)for(const rr of ['CE','PE'])for(const step of [0,1,2,-1]){const key=(s.atm+(rr==='CE'?-50:50)*step)+'|'+rr,px=mark(s,source,key,now);if(!px)continue;
  const a=observe(s,now-Math.floor(s.published_s)+Math.floor(source.marks[key][1]),px,key);if(a.sup||a.res){account(a,rr===side?1:-1,.05);}}
  if(levels.__mode===2)for(const [key,x] of desks)if(now-x.t>HORIZON||desks.size>40)desks.delete(key);
  return {d,value:quality?Math.max(-100,Math.min(100,(pos-neg)/quality)):null,quality:Math.min(1,quality)};`;
export function loadLean(file,{sw={},mode=1,shuffle=null,probes=[]}={}){
  let c=fs.readFileSync(path.isAbsolute(file)?file:path.join(HERE,file),'utf8');
  c=put(c,'levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks; levels.__structure=structure;');
  c=put(c,"account(d,direction,.6);","account(d,direction,.6); if(levels.__mode){"+TAIL+"}");
  c=put(c,"items.push('Fresh Nifty futures last trade or quote age unavailable.');","if(levels.__mode){"+TAIL+"} items.push('Fresh Nifty futures last trade or quote age unavailable.');");
  if(shuffle)c=put(c,'for (const [name,level] of cur) add(level,name);','for (const [name,level] of levels.__shuffle(cur,id)) add(level,name);');
  // The switch groups its lines in gather(): the mixing has to reach that path too, and the past turns with it.
  if(shuffle&&c.includes('if (steady()) gather();'))c=put(c,'if (steady()) gather();','if (steady()) { cur.splice(0,cur.length,...levels.__shuffle(cur,id)); if(d.turns)d.turns=levels.__shuffle(d.turns,id); gather(); }');
  for(const [a,b] of probes)c=put(c,a,b);
  const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:false,...sw}};
  new Function('window',c)(w); w.ApexLevels.__mode=mode; if(shuffle)w.ApexLevels.__shuffle=shuffle;
  return {w,L:w.ApexLevels,desk:(id='FUT')=>w.ApexLevels.__desks.get(id)||null};
}
const W0='2026-12-29';
export function stateOf(I,r){
  const [t,,,k0,k1,px,hi,lo,prev,fa,ltt,ttq,sig,spot,spa,atm,W,L,K,marks]=r;
  const ta=t-ltt, open=I.open??=Date.parse(I.day+'T09:15:00+05:30')/1000;
  const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:W0,reconnects:k0,blackout:{on:false,gaps_today:k1},health:{lag_s:.2},eq:[],fo_close:'15:45',pos:null,domino:{sigma15:sig??undefined},
    fut_ltp:px,fut:px,fut_hi:hi||undefined,fut_lo:lo||undefined,fut_prev:prev,fut_age:fa,fut_trade_stamp_s:ltt,fut_trade_age_s:ltt>t||ltt<open?null:+ta.toFixed(3),fut_book:{ttq},atm,
    ...(spot?{spot,spot_range:{age:spa}}:{}),...(W?{chain_expiry:W0,chain:W[2],pressure:{walls_up:W[0],walls_dn:W[1],chain_age:W[3],chain_rejected:null}}:{})};
  const made=t-.05, m={}; let i=0; for(const rr of ['CE','PE'])for(const n of [0,1,2,-1]){const q=marks[i++];if(q)m[(atm+(rr==='CE'?-50:50)*n)+'|'+rr]=[q[0],Math.min(t-q[1],made)];}
  const printed=ltt>made&&ltt<=made+2?made:ltt, futMark=px&&printed<=made&&made-printed<=5&&ltt>=open, src={made,generation:k0,expiry:W0,marks:m,context:{depth:K>=0?{'NIFTY|FUT':{stamp:I.books[K][1],bids:I.books[K][2],asks:I.books[K][3]}}:{}}};
  const more={matrix:{rows:[futMark&&L?['Nifty fut',L[0],L[1],L[2]]:['Nifty fut',null,null,null]]},futurePivots:futMark&&L?L.slice(3).filter(x=>x>0):[]};
  return {s,src,more,now:Math.floor((t+19800)%86400)};
}
export function play(I,make,look,{side='CE',from=0,to=Infinity}={}){
  let page=make(),seen=0,stream='',sig='',R=null,n=0,calc=0;
  for(const r of I.rows){
    const t=r[0]; if(t>=to)break; if(t<from)continue;
    if(r[2]){page=make();seen=0;stream='';sig='';}
    if(r[1]){if(seen)page.L.interrupt();seen=0;stream='';look(null,page,t,'guard',r);continue;}
    const k=r[3]+'/'+r[4]; if(seen&&t-seen>4.5){page.L.interrupt();sig='';}else if(stream&&k!==stream){page.L.interrupt();sig='';}
    stream=k;seen=t;n++;
    const ta=t-r[10],q=[Math.floor(t),Math.floor(r[10]),r[5],r[9]===null,r[9]>5,ta<0,ta>5].join();
    if(q===sig){look(R,page,t,'same',r);continue;} sig=q;calc++;
    const x=stateOf(I,r); R=page.L.__structure(x.s,side,x.now,x.src,x.more); look(R,page,t,'',r,x);
  }
  return {page,n,calc};
}
