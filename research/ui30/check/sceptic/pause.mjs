import {feed,hms,clock} from './feed.mjs';import {expected} from '../oracle.mjs';import fs from 'node:fs';
const secs=new Map();for(const r of JSON.parse(fs.readFileSync('marks_2026-12-24.json','utf8')).secs)secs.set(Math.floor(r[0])+'|'+r[1],r);
let m=null,last='';for(const {t,s,files} of feed('apex',hms('09:44:58'),hms('09:45:32'))){if(t%1)continue;const p=s.pos,o=p&&secs.get(Math.floor(t)+'|'+p.key),six=o?.[4][0]!=null?{net:o[4][0],coverage:o[4][1],at:t,strike:p.strike,side:p.rr}:undefined;
  const e=expected(s,{...files,six},t*1000,m);m=e.memory;const f=e.fields;
  console.log(clock(t),'feed',s.feed,'phase',s.phase,'lag',s.health?.lag_s,'blackout',JSON.stringify(s.blackout)?.slice(0,140),'| pos stale',p?.stale,p?.mark_stale,'| recorder',o?JSON.stringify(o[4]):'no row','| total',f.total.value?.toFixed(2),f.total.state,f.total.ageMs,'word',f.word.value,f.word.state,'printed',f.printed.value,'net',f.netRs.value?.toFixed(0),f.netRs.state);}
