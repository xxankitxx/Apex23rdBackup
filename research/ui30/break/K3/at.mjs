// K3: node at.mjs FILE HH:MM:SS -> everything printed at that second
import {load,hh} from './q.mjs';const [,,f,...ts]=process.argv,{Q}=load(f);
for(const a of ts){const t=Date.parse('2026-12-24T'+a+'+05:30');const q=Q.reduce((b,x)=>Math.abs(x.T-t)<Math.abs(b.T-t)?x:b);console.log('\n### '+f+' '+hh(q.T/1000),'pub',hh(q.pub),'status',q.x.t?.status,'| calculator status',q.near.at(-1)?.status);for(const k of Object.keys(q.p).sort())if(q.p[k]!=null&&q.p[k]!=='')console.log('  '+k.padEnd(10),JSON.stringify(q.p[k]).slice(0,+(process.env.W||330)));}
