import fs from 'node:fs';import zlib from 'node:zlib';
export function patch(old,d){if(d[0]===0)return d[1];if(d[0]===1){const o={...old};for(const k of d[2])delete o[k];for(const k in d[1])o[k]=patch(o[k],d[1][k]);return o;}const a=old.slice();for(const i in d[1])a[i]=patch(a[i],d[1][i]);return a;}
export function tape(name){const D='research/ui30/rig/tape/'+name+'/',rows=[];let s=null,f={};
 for(const m of fs.readdirSync(D).filter(x=>x.endsWith('.gz')).sort())for(const l of zlib.gunzipSync(fs.readFileSync(D+m)).toString('utf8').split('\n')){
  if(!l)continue;const r=JSON.parse(l);if(r.s)s=patch(s,r.s);if(r.f){f={...f};for(const k in r.f)f[k]=patch(f[k],r.f[k]);}rows.push({t:r.t,s,f});}
 return {head:JSON.parse(fs.readFileSync(D+'head.json','utf8')),rows};}
if(process.argv[2]&&process.argv[1].endsWith("fields.mjs")){const T=tape(process.argv[2]);const r=T.rows.findLast(x=>x.s.pos)||T.rows.at(-1),s=r.s;
console.log(T.rows.length,'t0',T.rows[0].t,'tN',T.rows.at(-1).t,JSON.stringify(T.head.trades).slice(0,900));
for(const k in s)console.log(k.padEnd(18),JSON.stringify(s[k])?.length,JSON.stringify(s[k])?.slice(0,170));
console.log('FILES');for(const k in r.f)console.log(k,JSON.stringify(r.f[k])?.slice(0,300));}
