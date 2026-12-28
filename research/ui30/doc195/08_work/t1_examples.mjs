import {load,pub,row,OPEN} from './rig.mjs';
const n=(x,d=5)=>x==null?null:+(+x).toFixed(d);
// 1. the document's futures example: one fresh hold, no failure, strength 50.
{ const w=load(); let t=OPEN+60, best=null;
  const path=[25420,25420,25420,25412,25405,25401,25401,25406,25412,25420,25420,25418,25416,25414,25413,25412,25411,25410.8,25410.6,25410.4,25410.2,25410,25409.8,25409.6,25409.4];
  for(const px of path){ const a=row(w,pub(w,t,px)); t++; const z=a.re.FUT?.support;
    if(z){ if(z.strength===50&&!best)best={px,...z,pts:n(a.points),cov:n(a.covered)}; } }
  console.log('futures, one hold, strength 50 ->',best&&{strength:best.strength,depth:best.depth,points:best.pts,covered:best.cov,distance:best.distance},'document says 1.125'); }
// 2. the option example: the at-the-money call alone, one hold, strength 50; futures not fresh.
{ const w=load(); let t=OPEN+60,best=null;
  const path=[103,103,103,102,101,100.2,100.2,101,102,103,103,102.6,102.4,102.2,102,101.8,101.7,101.6,101.55,101.5,101.45,101.4,101.35,101.3,101.25];
  for(const px of path){ const a=row(w,pub(w,t,null,{'25400|CE':px})); t++; const z=a.re['25400|CE']?.support;
    if(z&&z.strength===50&&!best)best={px,...z,pts:n(a.points),cov:n(a.covered)}; }
  console.log('one option, one hold, strength 50 ->',best&&{strength:best.strength,depth:best.depth,points:best.pts,covered:best.cov,distance:n(best.distance)},'document says 0.09375'); }
