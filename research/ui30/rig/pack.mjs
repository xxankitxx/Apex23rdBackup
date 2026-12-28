// Cuts a finished tape into minutes, each starting with a whole publication, so a scenario opens without reading the rest.
//   node pack.mjs NAME      reads tape/NAME.jsonl.gz, writes tape/NAME/<HHMM>.gz + head.json, then removes the long file
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import {fileURLToPath} from 'node:url';import {patch} from './patch.mjs';
const T=path.join(path.dirname(fileURLToPath(import.meta.url)),'tape'),n=process.argv[2],f=path.join(T,n+'.jsonl.gz'),D=path.join(T,n);
const raw=zlib.gunzipSync(fs.readFileSync(f)).toString('utf8').split('\n').filter(Boolean),head=JSON.parse(raw[0]);
head.items=JSON.parse(fs.readFileSync(path.join(T,n+'.instruments.json'),'utf8'));head.minutes=[];
fs.mkdirSync(D,{recursive:true});let s,files={},cur=null,lines=[];
const flush=()=>{if(cur!=null){const h=new Date((cur*60+19800)*1000).toISOString().slice(11,16).replace(':','');head.minutes.push([cur*60,h]);
  fs.writeFileSync(path.join(D,h+'.gz'),zlib.gzipSync(lines.join('\n'),{level:9}));}lines=[];};
for(const l of raw.slice(1)){const r=JSON.parse(l),m=Math.floor(r.t/60);if(r.s)s=patch(s,r.s);if(r.f){files={...files};for(const k in r.f)files[k]=patch(files[k],r.f[k]);}
  if(m!==cur){flush();cur=m;lines.push(JSON.stringify({t:r.t,s:[0,s],f:Object.fromEntries(Object.entries(files).map(([k,v])=>[k,[0,v]]))}));}else lines.push(l);}
flush();head.first=JSON.parse(raw[1]).t;head.last=JSON.parse(raw.at(-1)).t;
fs.writeFileSync(path.join(D,'head.json'),JSON.stringify(head));fs.rmSync(f);fs.rmSync(path.join(T,n+'.instruments.json'));
console.log(n,raw.length-1,'publications',head.minutes.length,'minutes');
