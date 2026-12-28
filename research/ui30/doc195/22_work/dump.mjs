// Plays one recorded day through the page's own level code (agent 11's rebuild) and keeps a small extract:
// every second the price of the Nifty future and the levels around it; for each level its place, width, names, holds and breaks.
// node dump.mjs 24 on|off out.json.gz [HH:MM:SS end]
import fs from 'node:fs';import zlib from 'node:zlib';import os from 'node:os';
import {Day} from '../11_work/day.mjs';import {load,at} from '../11_work/lib.mjs';
os.setPriority(os.constants.priority.PRIORITY_BELOW_NORMAL);
const [dd,mode,out,end]=process.argv.slice(2),t0=Date.now();
const file='D:/ApexOptions/apex/static/insight-levels.js',sw={LEVEL_HISTORY_REPAIR:mode==='on'};
const D=new Day(dd),st=D.state.bind(D);
// only the chart of the future is needed here: the eight option prices are taken out of the packet, everything else stays
D.state=(...a)=>{const x=st(...a),m=x?.pack?.[0]?.anchors?.marks;if(m)for(const k in m)if(k!=='FUT')delete m[k];return x;};
const zones={},secs=[],resets=[];let run=0,lastDesk=null,prev='',n=0;
D.play(()=>{return load(file,{sw});},(r,s,page,t,ev,why)=>{
  if(why==='guard')return;const d=page.desk('FUT');n++;
  if(!d||!r)return;
  if(d!==lastDesk){lastDesk=d;run++;resets.push(t);}
  const near=d.ladder.slice(0,16).map(v=>{const k=run+':'+v.z.id;let z=zones[k];
    if(!z)z=zones[k]={p:v.z.p,w:+v.z.w.toFixed(3),c:v.z.created,s:[],r:[],f:[]};
    for(const x of v.z.src.keys())if(!z.s.includes(x))z.s.push(x);
    for(const x of v.z.reactions)if(!z.r.some(y=>y[0]===x.t))z.r.push([x.t,x.side]);
    for(const x of v.z.fails)if(!z.f.some(y=>y[0]===x.t&&y[1]===x.side&&y[2]===x.kind))z.f.push([x.t,x.side,x.kind]);
    return k;});
  const f=r.facts?.ruler;const sig=d.px+'/'+near.join()+'/'+(f?1:0);
  if(sig===prev)return;prev=sig;
  secs.push([+t.toFixed(2),d.px,near,f?1:0]);
},{side:'PE',to:end?at('2026-12-'+dd,end):null});
const o={day:'2026-12-'+dd,mode,file,resets,zones,secs};
fs.writeFileSync(new URL(out,import.meta.url),zlib.gzipSync(JSON.stringify(o)));
console.log(dd,mode,'publications',n,'kept',secs.length,'levels',Object.keys(zones).length,'fresh charts',resets.length,'sec',((Date.now()-t0)/1000).toFixed(1),'cpu',((process.cpuUsage().user+process.cpuUsage().system)/1e6).toFixed(1));
