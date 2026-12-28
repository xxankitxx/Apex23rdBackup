import fs from 'node:fs';import {ROWS} from './rows.mjs';
const want=process.argv.slice(2).map(Number);const L=(t,n)=>JSON.parse(fs.readFileSync(`logs/${t}_${n}.json`,'utf8'));
const runs={h:'held1366m',f:'flat1366'};const D={};for(const [k,t] of Object.entries(runs))D[k]={c:L(t,'closed'),o:L(t,'open1'),a:L(t,'openall')};
for(const no of want){const r=ROWS.find(x=>x.no===no);console.log(`#${no} sel ${JSON.stringify(r&&(r.sel+(r.has?' has '+r.has:'')))}`);
  for(const k of ['h','f'])for(const s of ['c','o','a']){const x=D[k][s].rows.find(z=>z.no===no);if(!x)continue;if(s!=='c'&&!x.shown)continue;if(s==='a'&&D[k].o.rows.find(z=>z.no===no).shown)continue;
    console.log(`   ${k}${s} n${x.n} shown ${x.shown} region ${x.region} rect ${JSON.stringify(x.rect)} px ${x.minPx} cr ${x.minCr} canvas ${x.canvas||''} ps ${x.pstate||''} | ${(x.vis||'').slice(0,230)}`);}}
