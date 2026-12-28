// prints ApexTrade.view() at several seconds of a scenario: node views.mjs scenario t1,t2,... [size]
import {spawnSync} from 'node:child_process';
const [,, sc, ts='8', size='1366x768', ...x]=process.argv;
const r=spawnSync('node',['shot.mjs','--url',`http://127.0.0.1:8843/?scenario=${sc}`,'--size',size,'--wait',ts,'--out',`../agents/B3_work/${sc}`,'--work','../agents/B3_work/chrome','--eval','JSON.stringify(ApexTrade.view(),null,1)',...x],{cwd:'D:/ApexOptions/research/ui30/rig',encoding:'utf8'});
const o=r.stdout||'';for(const l of o.split('\n')){if(l.startsWith('eval ')){try{console.log(JSON.parse(l.slice(5)))}catch{console.log(l)}}else console.log(l)}console.log(r.stderr);
