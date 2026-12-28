import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import {patch} from '../../rig/patch.mjs';
const T='D:/ApexOptions/research/ui30/rig/tape',name=process.argv[2]||'orb',want=process.argv[3]||'10:14:00';
const dir=path.join(T,name),head=JSON.parse(fs.readFileSync(path.join(dir,'head.json'),'utf8'));
const t0=Date.parse('2026-12-24T'+want+'+05:30')/1000;
let s=null,f={},n=0;
for(const [m0,m] of head.minutes)for(const l of zlib.gunzipSync(fs.readFileSync(path.join(dir,m+'.gz'))).toString('utf8').split('\n')){
  const r=JSON.parse(l);if(r.s)s=patch(s,r.s);if(r.f){f={...f};for(const k in r.f)f[k]=patch(f[k],r.f[k]);}n++;
  if(r.t>=t0){const cut=(o,d=0)=>{if(Array.isArray(o))return o.length>3?[...o.slice(0,2).map(x=>cut(x,d+1)),`… ${o.length}`]:o.map(x=>cut(x,d+1));if(o&&typeof o==='object')return Object.fromEntries(Object.entries(o).map(([k,v])=>[k,d>3?typeof v:cut(v,d+1)]));return o;};
    console.log(JSON.stringify({t:r.t,keys:Object.keys(s),pos:s.pos,heroes:s.heroes?.slice(0,2),book:s.book,trades:cut(s.trades),conductor:cut(s.conductor),forecast:cut(s.forecast),health:s.health,blackout:s.blackout,phase:s.phase,now:s.now,published_s:s.published_s,files:Object.keys(f)},null,1));process.exit(0);}
}
