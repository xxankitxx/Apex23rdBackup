// How often does a tape carry the same contract twice in the forecast (two record styles of one instrument), and for the held one?
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import {patch} from '../../rig/patch.mjs';import {Minutes} from '../../rig/minute.mjs';
const T='D:/ApexOptions/research/ui30/rig/tape',M=new Minutes('D:/ApexOptions','2026-12-24',{}),clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
for(const name of process.argv.slice(2)){
  const dir=path.join(T,name),head=JSON.parse(fs.readFileSync(path.join(dir,'head.json'),'utf8'));let s=null,n=0,held=0,dupAny=0,dupHeld=0,dupExe=0,diffHeld=0,worst=0,noHeld=0,noExe=0;const at=[];
  for(const [,m] of head.minutes)for(const l of zlib.gunzipSync(fs.readFileSync(path.join(dir,m+'.gz'))).toString('utf8').split('\n')){
    const r=JSON.parse(l);if(r.s)s=patch(s,r.s);n++;
    const f=M.publication(s,r.t).forecast,p=s.pos,k=x=>x.strike+x.side,c=new Map();
    for(const x of f.rows)c.set(k(x),[...(c.get(k(x))||[]),x]);
    const d=[...c].filter(([,v])=>v.length>1);if(d.length){dupAny++;if(at.at(-1)?.[1]!==d.map(q=>q[0]).join())at.push([clock(r.t),d.map(q=>q[0]).join()]);}
    if(d.some(([,v])=>v.some(x=>x.tag==='exe')))dupExe++;
    if(p){held++;const mine=c.get(p.strike+p.rr);if(!mine)noHeld++;else if(mine.length>1){dupHeld++;const e=mine.map(x=>x.up-x.down);const g=Math.abs(e[0]-e[1])/.25;if(g>0){diffHeld++;worst=Math.max(worst,g);}}}
    else for(const q of ['CE','PE'])if(!f.rows.some(x=>x.side===q&&x.tag==='exe'))noExe++;
  }
  console.log(name,{publications:n,held,dupAny,dupExe,dupHeld,diffHeld,worst_reading_gap:+worst.toFixed(3),noHeldForecast:noHeld,flatSidesWithoutExe:noExe},at.slice(0,12).join(' ; '));
}
