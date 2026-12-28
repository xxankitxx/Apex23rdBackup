const fs=require('fs');const e=JSON.parse(fs.readFileSync(process.argv[2]||'D:/ApexOptions/research/ui30/build/B6_work/ev_sample.json','utf8'));
for(const r of e.held.rows)console.log(r.id.padEnd(10),'budget',r.budget,'value',r.value&&+r.value.toFixed(1),'quality',r.quality&&+r.quality.toFixed(2),'points',r.points&&+r.points.toFixed(2),'|',JSON.stringify(r.reason).slice(0,260));
console.log('coverage',e.held.coverage,'net',e.held.net,'score',e.held.score,'grade',e.held.grade,'|',e.held.clock);
