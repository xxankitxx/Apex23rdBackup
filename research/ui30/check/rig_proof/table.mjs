// The stored measurements of nine.mjs side by side: before_*.json (the rig as it was) and after_*.json (with minute.mjs). node table.mjs [--every 16]
import fs from 'node:fs';
const i=process.argv.indexOf('--every'),EVERY=i<0?16:Number(process.argv[i+1]),rd=f=>JSON.parse(fs.readFileSync(new URL(f+'.json',import.meta.url),'utf8')),num=x=>typeof x==='number'&&Number.isFinite(x);
const f=(x,n=1)=>num(x)?(x>0?'+':'')+x.toFixed(n):'–',clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19),mid=a=>{const b=a.filter(num).sort((x,y)=>x-y);return b.length?b[b.length>>1]:null;};
const NAME={orb:'Opening range put, held',apex:'Pullback put, won',loss:'Pullback put, lost',ce:'Pullback call, held'};
for(const t of ['orb','apex','loss','ce']){
  const a=rd('before_'+t),b=rd('after_'+t),B=new Map(b.rows.map(r=>[Math.floor(r.at),r]));let n=0,k=0,six=0;
  console.log(`\n${NAME[t]}\ntime      nine readings: before        after        | six-row total: recorded  before   after | recorded readings put together`);
  for(const r of a.rows){const q=B.get(Math.floor(r.at));if(!q)continue;n++;if(r.six[2]===q.six[2]&&r.six[0]===q.six[0]&&r.six[1]===q.six[1])six++;
    if(k++%EVERY===0)console.log(`${clock(r.at)}  ${(r.n+'/9').padStart(12)} ${f(r.total).padStart(6)}   ${q.n}/9 ${f(q.total).padStart(6)}  |          ${f(q.rec?.[2]).padStart(6)}  ${f(r.six[2]).padStart(6)}  ${f(q.six[2]).padStart(6)}  | ${q.ref.n}/9 ${f(q.ref.total).padStart(6)}`);}
  const s=x=>`${Object.entries(x.sum.answered).map(([m,c])=>`${m} of 9 in ${c} s`).join(', ')}; total ${f(x.sum.total.low)} / ${f(x.sum.total.middle)} / ${f(x.sum.total.high)}; away from the record ${f(x.sum.gap_to_record_built.middle,2).slice(1)} (worst ${f(x.sum.gap_to_record_built.worst,2).slice(1)}); seconds unlike the minute row ${JSON.stringify(x.sum.seconds_unlike_the_minute_row)}`;
  console.log(`  ${n} seconds in both, six-row score the same in ${six}\n  before: ${s(a)}\n  after:  ${s(b)}`);
}
console.log('\nThe totals the real observer kept (at a purchase, a decision, a sale), on the readings both sides have:');
const gaps=[];for(const x of ['marks_apex_fill','marks_apex_close','marks_orb_fill','marks_orb_close','marks_loss_fill','marks_loss_close','marks_ce_close'])for(const m of rd(x).marks){const g=Math.abs(m.on_the_same_readings.recorded-m.on_the_same_readings.rig);gaps.push(g);
  const off=Object.keys(m.recorded).filter(q=>num(m.recorded[q])&&num(m.rig[q])&&Math.abs(m.recorded[q]-m.rig[q])>.1&&q!=='winchance'&&q!=='reach').map(q=>`${q} ${f(m.recorded[q],2)} there, ${f(m.rig[q],2)} here`);
  console.log(`  ${m.at} ${m.stage.padEnd(8)} ${m.on_the_same_readings.n} readings: recorded ${f(m.on_the_same_readings.recorded).padStart(6)}, rig ${f(m.on_the_same_readings.rig).padStart(6)}${off.length?'   ('+off.join('; ')+')':''}`);}
console.log(`  middle gap ${mid(gaps).toFixed(1)}, worst ${Math.max(...gaps).toFixed(1)}`);
