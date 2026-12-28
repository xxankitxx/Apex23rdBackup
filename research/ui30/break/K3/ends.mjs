import {load,hh} from './q.mjs';
for(const f of process.argv.slice(2)){const {Q}=load(f);let was='';for(const q of Q){const l=q.near.at(-1)?.line,p=q.p['t.ends'];const c=l?.hi?`high ${Math.round(l.hi[1])} (${hh(l.hi[0])}) low ${Math.round(l.lo[1])} (${hh(l.lo[0])})`:'-';const k=p;if(k!==was){console.log(f,hh(q.T/1000),q.p['c.total'],q.p['c.count'],'| page',p,'| calculator',c);was=k;}}}
