// A small engine and page for the level charts only: futures packets go through the feed's own rule for late prices, the engine publishes
// every half second, and the REAL insight-model.js (its next()) drives the REAL insight-levels.js. Nothing of the project is written.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
export const HERE=path.dirname(fileURLToPath(import.meta.url));
export const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
export const at=(day,hms)=>Date.parse(day+'T'+hms+'+05:30')/1000;
const memory=()=>{const m=new Map();return {getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),size:()=>[...m.values()].reduce((n,v)=>n+v.length,0),raw:m};};

// `mode` off | on: the owner's one line at the top of insight-model.js, changed exactly as he would change it.
export function page({dir,mode='off',storage=memory()}){
  const w={niftyBreadth:[],sessionStorage:storage};
  let levels=fs.readFileSync(path.join(dir,'insight-levels.js'),'utf8'), model=fs.readFileSync(path.join(dir,'insight-model.js'),'utf8');
  if(mode==='on'){
    const line='LEVEL_HISTORY_REPAIR: false,';
    if(model.split(line).length!==2)throw Error('switch line not found once');
    model=model.replace(line,'LEVEL_HISTORY_REPAIR: true, ');
  }
  const probe='levels.interrupt = pause;';
  if(levels.split(probe).length!==2)throw Error('probe place not found once');
  levels=levels.replace(probe,probe+' levels.__desks=desks;');
  new Function('window',levels)(w); new Function('window',model)(w);
  if(w.ApexSwitches.LEVEL_HISTORY_REPAIR!==(mode==='on'))throw Error('switch did not take');
  return {w,calc:w.ApexEvidence.create(),storage,desk:(id='FUT')=>w.ApexLevels.__desks.get(id)||null};
}

// What the engine publishes about the future (feed_core.py px_ok, dashboard_evidence.py attach_quotes).
export class Engine{
  constructor(o={}){Object.assign(this,{day:'2026-12-24',w0:'2026-12-29',skew:0,reconnects:0,gaps:0,blackout:false,fault:false,refuse:true,mode:'live'},o);
    this.open=at(this.day,'09:15:00');this.px=null;this.ltt=null;this.recv=null;this.hi=0;this.lo=0;this.ttq=0;this.refused=0;this.marks={};}
  // t: arrival on the laptop's clock · stamp: the exchange second of the last trade in the packet
  packet(t,stamp,px,qty){
    const ok=!this.refuse||this.ltt===null||!(stamp<this.ltt-2);
    if(ok){this.px=px;this.ltt=stamp;this.hi=Math.max(this.hi||px,px);this.lo=Math.min(this.lo||px,px);}else this.refused++;
    this.ttq=Math.max(this.ttq,qty??this.ttq+65);this.recv=t;
  }
  quote(t){this.recv=t;}
  // The observer's packet: option prices whose last trade is at most five seconds old, and the futures month (dashboard_anchors.py).
  packetOf(t){
    const made=t-.05,marks={},month=this.month||'2026-12-29';
    for(const [k,[px,at]] of Object.entries(this.marks))if(t-at>=0&&t-at<=5)marks[k]=[px,Math.min(at,made)];
    return {day:this.day,made,stream:'cash',anchors:{day:this.day,expiry:this.w0,generation:this.reconnects,previous:'2026-12-22',second:'2026-12-21',
      made,marks,options:{},future:{expiry:month}}};
  }
  state(t,over={}){
    const a=this.ltt===null?null:t-this.ltt;
    return {mode:this.mode,feed:'LIVE',phase:'OPEN',champion:'conductor',conductor:{policy:'pair',features:[],fault:this.fault,inputs:{paused:false}},
      now:ist(t),published_s:t,w0:this.w0,reconnects:this.reconnects,blackout:{on:this.blackout,gaps_today:this.gaps},health:{lag_s:.2},
      fut_ltp:this.px,fut:this.px,fut_hi:this.hi||undefined,fut_lo:this.lo||undefined,fut_prev:this.prev,fut_age:this.recv===null||this.recv>t+1e-6?null:Math.max(0,t-this.recv),
      fut_trade_stamp_s:this.ltt,fut_trade_age_s:a===null||a<0||this.ltt<this.open?null:+a.toFixed(3),fut_book:{ttq:this.ttq},
      atm:this.px?Math.round(this.px/50)*50:25000,spot:null,eq:[],heroes:[],trades:[],pos:null,fo_close:'15:45',...over};
  }
}

// The record of one level on the futures chart, read from the module's own memory.
export function levelAt(p,price=25000,id='FUT',side=1){
  const d=p.desk(id); if(!d)return {held:0,broke:0,gap:0,stalled:0,unseen:0,open:false,chart:false,restarts:0,watch:0};
  const z=d.zones.find(z=>Math.abs(z.p-price)<=(id==='FUT'?z.w+3:z.w)), f=k=>z?z.fails.filter(x=>x.side===side&&x.kind===k).length:0;
  return {held:z?z.reactions.filter(r=>r.side===side).length:0,broke:f('break'),gap:f('gap'),stalled:f('timeout'),
    unseen:z?.unseen?z.unseen.filter(x=>x.side===undefined||x.side===side).length:0,
    open:!!z&&z.touch!==null,chart:true,restarts:d.gaps,watch:d.t-d.since,strength:null};
}
export const structureOf=r=>r?.current?.rows?.[4]||null;
