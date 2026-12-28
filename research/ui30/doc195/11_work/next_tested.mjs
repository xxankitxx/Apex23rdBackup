// How often is the next level on a side another one than the nearest that has held (the one that is scored)?   node next_tested.mjs <day> <switches>
import {input,loadLean,play} from './lean.mjs'; import {quant} from './lib.mjs';
const [,,dd,sw]=process.argv,I=input(dd);let n=0,next=0,both=0,other=0,none=0;const far=[];
play(I,()=>loadLean('orig/insight-levels.js',{sw:JSON.parse(sw)}),(r,p,t,w)=>{if(w||!r.d)return;for(const [a,b] of [[r.d.down,r.d.sup],[r.d.up,r.d.res]]){n++;if(a)next++;if(a&&!b)none++;if(a&&b){both++;if(a.z!==b.z){other++;far.push(Math.abs(a.z.p-b.z.p));}}}});
const pc=(a,b)=>(100*a/b).toFixed(1)+'%';
console.log(dd,sw,'sides looked at',n,'| a next level',pc(next,n),'| nothing on that side has held',pc(none,n),'| both, and the scored one stands behind a nearer one',pc(other,n),'=',pc(other,both),'of the sides with both | how much further, points 25/50/75 %',[.25,.5,.75].map(q=>quant(far,q).toFixed(1)).join(' / '));
