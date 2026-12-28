import {load,pub,row,OPEN} from './rig.mjs';
const n=(x,d=2)=>x==null?null:+(+x).toFixed(d);
// Level 25400 (a round number), zone half-width 3 (no volatility reading). A visit: from +20 down to +1 and back to +20 in 8 seconds.
const visit=[25420,25412,25405,25401,25401,25408,25414,25420];
function make(holds,breaks=0){
  const w=load(); let t=OPEN+60; const go=px=>{const a=row(w,pub(w,t,px));t++;return a;};
  go(25420);go(25420);
  for(let i=0;i<holds;i++)for(const px of visit)go(px);
  for(let i=0;i<breaks;i++){ for(const px of [25412,25405,25401,25398,25393,25390])go(px); for(const px of [25395,25402,25410,25420])go(px); }
  return {w,go,time:()=>t};
}
console.log('A. fresh holds, 8 seconds apart. Points out of 15 for a call buyer, futures support side only');
console.log('holds | at the bounce (20 pts away) | price back at the level (1 pt away) | covered of 15 | strength, depth');
for(const h of [1,2,3,5,12]){
  const m=make(h); const a=m.go(25420), z=a.re.FUT.support; const b0=[25412,25405].map(m.go), b=m.go(25401), y=b.re.FUT.support;
  console.log(h,'|',n(a.points),'| S',z.strength,'D',z.depth,'|| at level',n(b.points),'S',y.strength,'D',y.depth,'covered',n(b.covered));
}
console.log('\nB. three fresh holds, then the price parks 10 points above and nothing happens at the level');
{ const m=make(3); let first=null; const out=[];
  for(let k=0;k<=2760;k++){ const a=m.go(25410); if(k===3)first=a.points;
    if([3,60,180,300,360,600,900,1200,1800,2400,2640,2700,2730].includes(k)) out.push([(k/60).toFixed(1)+'min',n(a.points,3),Math.round(100*a.points/first)+'%','S'+(a.re.FUT.support?.strength??'-'),'D'+(a.re.FUT.support?.depth??'-'),'held '+(a.re.FUT.support?.count??0)]); }
  console.log(out.map(x=>x.join(' ')).join('\n')); }
console.log('\nC. one fresh hold, same parking');
{ const m=make(1); let first=null; const out=[];
  for(let k=0;k<=1800;k++){ const a=m.go(25410); if(k===3)first=a.points;
    if([3,60,180,300,360,600,900,1800].includes(k)) out.push((k/60).toFixed(1)+'min '+n(a.points,3)+' '+Math.round(100*a.points/first)+'%'); }
  console.log(out.join(' | ')); }
console.log('\nD. distance: three fresh holds, price walks away one second a step');
{ const m=make(3); const out=[]; for(const px of [25401,25405,25410,25418,25430,25450,25480]){ const a=m.go(px), z=a.re.FUT.support; out.push((px-25400)+'pts '+n(a.points,2)+' (S'+z.strength+')'); } console.log(out.join(' | ')); }
console.log('\nE. failures after three holds; price back above the level by 20 points');
for(const f of [0,1,2,3]){ const m=make(3,f); const a=m.go(25420), z=a.re.FUT.support; console.log('failed',f,'points',n(a.points,3),'S',z?.strength,'D',z?.depth,'held',z?.count,'failed',z?.failed,'covered',n(a.covered,2)); }
