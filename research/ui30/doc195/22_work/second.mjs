// one recorded second of a rig tape: node second.mjs orb 10:14:05
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';
import {patch} from '../../rig/patch.mjs';
const T='D:/ApexOptions/research/ui30/rig/tape/';
export const ist=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
const cache=new Map();
export function second(name,hms){
  const h=JSON.parse(fs.readFileSync(path.join(T,name,'head.json'),'utf8')),m=h.minutes.find(x=>x[1]===hms.slice(0,2)+hms.slice(3,5));if(!m)return null;
  const key=name+m[1];if(!cache.has(key))cache.set(key,zlib.gunzipSync(fs.readFileSync(path.join(T,name,m[1]+'.gz'))).toString('utf8').split('\n').filter(Boolean).map(JSON.parse));
  let s=null,at=null;const f={};
  for(const r of cache.get(key)){if(ist(r.t)>hms)break;s=patch(s,r.s);for(const k in r.f||{})f[k]=r.f[k];at=r.t;}
  return {s,f,t:at,head:h};
}
if(process.argv[1].endsWith('second.mjs')){const x=second(process.argv[2],process.argv[3]),s=x.s,p=s.pos;
  console.log(ist(x.t),s.now,'fut',s.fut,s.fut_ltp,'spot',s.spot,'greek age',s.greek_age_s,'slice',s.slice_limit,'lot',s.lot_size);
  if(p){const k={...p};for(const n of ['conviction','signal','edge_in','weather','photo'])delete k[n];const txt=Object.entries(k).filter(([,v])=>typeof v!=='object'||v===null).map(([a,b])=>a+'='+b).join('  ');console.log('pos',txt);console.log('objects',Object.entries(k).filter(([,v])=>v&&typeof v==='object').map(([a,v])=>a+':'+JSON.stringify(v).slice(0,140)).join('\n   '));
    console.log('hero',JSON.stringify(s.heroes.find(h=>h.strike===p.strike&&h.rr===p.rr)));}
  console.log('book',JSON.stringify(s.book).slice(0,400));
  console.log('files',Object.fromEntries(Object.entries(x.f).map(([k,v])=>[k,JSON.stringify(v).length])));}
