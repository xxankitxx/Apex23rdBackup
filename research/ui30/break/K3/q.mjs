// K3: loads the cached answers. export function load(file)
import fs from 'node:fs';import zlib from 'node:zlib';
export function load(file){const P=[],Q=[];let last={};for(const l of zlib.gunzipSync(fs.readFileSync(`${process.env.K3OUT}/${file}.calc.gz`)).toString().split('\n')){if(l[0]==='P')P.push(JSON.parse(l.slice(1)));else if(l[0]==='Q'){const q=JSON.parse(l.slice(1));last={...last,...q.p};q.p=last;q.near=q.near.map(i=>P[i]);Q.push(q);}}return {P,Q};}
export const hh=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
export const n=t=>{if(t==null)return NaN;const m=/([+−-]?)\s*₹?\s*([\d,]+(?:\.\d+)?)/.exec(t);return m?(/[−-]/.test(m[1])?-1:1)*Number(m[2].replace(/,/g,'')):NaN;};
export const rsn=t=>{const m=/([+−]?)₹([\d,]+)/.exec(t||'');return m?(m[1]==='−'?-1:1)*Number(m[2].replace(/,/g,'')):NaN;};
