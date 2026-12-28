const {series,run,H}=require('./sim.cjs');
for(const v of series.slice(0,4)){const o=run(v,5,10);let b=null;const seq=[];console.log(v.name,'changes at',o.times.map(H).join(' '),'late',o.late.map(x=>x.toFixed(0)).join(' '));
 // lasting changes: raw word that then stands 30 s
 let n=0,i=0;const p=v.pts.filter(p=>p.c);const z=x=>x>=20?1:x<=-20?-1:0;let start=0;const runs=[];for(let j=1;j<=p.length;j++)if(j===p.length||z(p[j].c.total)!==z(p[start].c.total)){runs.push([z(p[start].c.total),p[Math.min(j,p.length-1)].t-p[start].t]);start=j;}
 console.log('   raw spells',runs.length,'under 5 s',runs.filter(r=>r[1]<5).length,'under 10 s',runs.filter(r=>r[1]<10).length);}
