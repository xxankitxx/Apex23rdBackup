// The holds table again at the width the page really had on 23 and 24 Dec (2.5 points: the engine's volatility figure never goes under 5), and the clocks one by one.
// node t6_width.mjs
import {load,pub,row,OPEN} from './rig.mjs';
const n=(x,d=2)=>x==null?null:+(+x).toFixed(d), S5={domino:{sigma15:5}};
function make(holds,breaks=0,w5=true){ const w=load(); let t=OPEN+60; const go=px=>{const a=row(w,pub(w,t,px,null,w5?S5:{}));t++;return a;};
  const visit=[25420,25412,25405,25401,25401,25408,25414,25420]; go(25420);go(25420); for(let i=0;i<holds;i++)visit.forEach(go);
  for(let i=0;i<breaks;i++)[25412,25405,25401,25398,25393,25390,25395,25402,25410,25420].forEach(go); return {w,go}; }
console.log('A. fresh holds 8 s apart, width 2.5. Futures side only, points of 15 for a call');
for(const h of [1,2,3,5,12]){ const m=make(h), a=m.go(25420), z=a.re.FUT.support; [25412,25405].map(m.go); const b=m.go(25401); console.log(' holds',h,'| 20 points away',n(a.points),'(strength',z.strength+')','| 1 point away',n(b.points),'| covered',n(b.covered)); }
console.log('B. nothing happens at the level, price parks 10 points above. Share of the points left after 1, 5, 10, 15, 30 minutes');
for(const [h,f] of [[1,0],[3,0],[5,0],[3,1],[3,3]]){ const m=make(h,f); let first; const out=[]; let ratio=[]; for(let k=0;k<=1800;k++){ const a=m.go(25410), z=a.re.FUT.support; if(k===3)first=a.points; if([60,300,600,900,1800].includes(k))out.push(k/60+'min '+n(a.points)+' = '+Math.round(100*a.points/first)+'%'); }
  console.log(' ',h,'held',f,'broken: start',n(first),'|',out.join(' | ')); }
console.log('C. does a failure on record make the ageing faster? strength after 10 min / strength now (whole numbers, so about):');
for(const f of [0,1,3]){ const m=make(12,f); let a; for(let k=0;k<4;k++)a=m.go(25402); const s0=a.re.FUT.support.strength,d0=a.re.FUT.support.depth; for(let k=0;k<600;k++)a=m.go(25402); const z=a.re.FUT.support; console.log('  failures',f,'strength',s0,'->',z.strength,'=',Math.round(100*z.strength/s0)+'%, exp(-600/900) =',Math.round(100*Math.exp(-600/900))+'%','depth',d0,'->',z.depth); }
console.log('D. distance alone, three fresh holds:'); { const m=make(3); const o=[]; for(const px of [25401,25405,25410,25420,25430,25450,25480])o.push((px-25400)+' pts '+n(m.go(px).points)); console.log('  ',o.join(' | ')); }
console.log('E. three holds then failures, price 20 points above:'); for(const f of [0,1,2,3]){ const a=make(3,f).go(25420); console.log('   broken',f,'points',n(a.points),'covered',n(a.covered)); }
