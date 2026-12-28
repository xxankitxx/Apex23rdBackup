// feed.mjs against the 40 seconds the real server sent: state (without the server's own ages) and the six side files.
import fs from 'node:fs';import {feed,clock} from './feed.mjs';
const served=JSON.parse(fs.readFileSync(new URL('./served.json',import.meta.url),'utf8'));let same=0;const diffs=[];
const eq=(a,b,p='')=>{if(a===b)return;if(a&&b&&typeof a==='object'&&typeof b==='object'&&Array.isArray(a)===Array.isArray(b)){for(const k of new Set([...Object.keys(a),...Object.keys(b)]))eq(a[k],b[k],p+'.'+k);return;}out.push([p,a,b]);};let out=[];
for(const o of served){
  const t=o.s.published_s;let r=null;for(const x of feed(o.tape,t,t+.01))r=x;
  const files=o.published_after===t;                       // otherwise the files belong to the next publication
  out=[];const {gateway_time_s,engine_age_ms,feed_age_ms,...s}=o.s;eq(JSON.parse(JSON.stringify(r.s)),s,'s');
  if(files)for(const n of ['agree','trade_card','side_watch','premium_hold','forecast_lab'])eq(JSON.parse(JSON.stringify(r.files[n])),o.files[n],n);
  if(files&&o.files.nifty_breadth)out.push(...[]);
  if(!out.length)same++;else diffs.push([o.tape,clock(t),out.length,...out.slice(0,3).map(x=>JSON.stringify(x))]);
}
console.log(same,'of',served.length,'the same');diffs.forEach(d=>console.log(...d));
