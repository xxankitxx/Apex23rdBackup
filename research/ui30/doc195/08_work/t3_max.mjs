import {load,pub,row,OPEN} from './rig.mjs';
const n=(x,d=3)=>x==null?null:+(+x).toFixed(d);
// The best case the formula allows for a call: the future and the four calls bounce off support, the four puts fall back from resistance,
// twelve times each within two minutes, nothing on the other side, and then every price stands on its level.
const w=load(); let t=OPEN+60, a;
const ce=[25400,25350,25300,25450].map(k=>k+'|CE'), pe=[25400,25450,25500,25350].map(k=>k+'|PE');
const step=(f,up,dn)=>{ const m={}; for(const k of ce)m[k]=up; for(const k of pe)m[k]=dn; a=row(w,pub(w,t,f,m)); t++; return a; };
step(25420,103,97); step(25420,103,97);
let top=0;
for(let i=0;i<13;i++){ for(const [f,u,d] of [[25410,101,99],[25400.2,100.02,99.98],[25420,103,97],[25420,103,97]]){ const x=step(f,u,d); top=Math.max(top,x.points); } }
console.log('best case: points now',n(a.points),'largest',n(top),'of 15; covered',n(a.covered),'value',n(a.value,1),'tested charts',a.x.scope);
// worst case mirrored for the put buyer
const y=row(w,pub(w,t,25400.2,Object.fromEntries([...ce.map(k=>[k,100.02]),...pe.map(k=>[k,99.98])])),'PE'); console.log('same market, a put:',n(y.points),'covered',n(y.covered));
