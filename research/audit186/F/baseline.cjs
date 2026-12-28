'use strict';
// Step 1: is the baseline calm, balanced, fully numeric and qualified? No shock (X=0).
const {run,NAMES,f}=require('./fixture.cjs');
const r=run({X:0},[-1,5,30,60,120,300],{trace:true});
console.log('Baseline, no shock. Reading for the CALL at the ATM strike. Budgets 15/20/30/12/15/8.');
for(const [off,a] of r.at){
  console.log(`t${off>=0?'+':''}${off}s fut ${a.fut.toFixed(2)} atm ${a.atm} strike ${a.strike} coverage ${a.coverage.toFixed(2)} net ${f(a.net)} score ${f(a.score)} grade "${a.grade}" pending ${a.pending} essential ${a.essential}`);
  NAMES.forEach((n,j)=>console.log(`   ${n.padEnd(8)} value ${f(a.value[j],1).padStart(7)} quality ${a.quality[j].toFixed(3)} points ${f(a.points[j]).padStart(7)} overlap ${a.overlap[j].toFixed(2)}  ${String(a.why[j]).slice(0,70)}`));
}
// How much the reading wanders by itself over five minutes with no shock at all.
const win=r.all.filter(x=>x.off>=0&&x.off<=300);
const span=j=>{const v=win.map(x=>x.points[j]);return [Math.min(...v),Math.max(...v)];};
console.log('\nRange of each row over 300 s with NO shock (points):');
NAMES.forEach((n,j)=>{const [a,b]=span(j);console.log(`   ${n.padEnd(8)} ${f(a)} .. ${f(b)}`);});
const nets=win.map(x=>x.net),cov=win.map(x=>x.coverage);
console.log(`   net ${f(Math.min(...nets))} .. ${f(Math.max(...nets))}   coverage ${Math.min(...cov).toFixed(2)} .. ${Math.max(...cov).toFixed(2)}   grades ${[...new Set(win.map(x=>x.grade))].join(' / ')}`);
console.log('first numeric second for all six:',r.all.find(x=>x.value.every(v=>v!==null))?.i,' first coverage>=75:',r.all.find(x=>x.coverage>=75)?.i);
