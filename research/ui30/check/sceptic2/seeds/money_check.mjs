import fs from 'node:fs';import {charge,walk,allIn} from '../../oracle.mjs';
const c=JSON.parse(fs.readFileSync('money_cases.json','utf8'));let bad=[],n=0,full=0;
for(const [q,v,b,x] of c.fees){n++;if(Math.abs(charge(q,v,b)-x)>1e-6)bad.push(['fees',q,v,b,x,charge(q,v,b)]);}
for(const [lv,q,buy,top,first,x] of c.sweep){n++;const w=walk(lv,q,buy,top,first),y=w&&w.units===q?w.average:null;if(x!=null)full++;if((x==null)!==(y==null)||x!=null&&Math.abs(x-y)>1e-9)bad.push(['sweep',JSON.stringify(lv),q,buy,top,first,x,y]);}
for(const [cash,px,x] of c.afford){n++;const y=allIn(cash,px);if(x!==y)bad.push(['afford',cash,px,x,y]);}
console.log(n,'cases,',full,'full sweeps,',bad.length,'different');for(const b of bad.slice(0,12))console.log(b.join(' | '));
const k={};for(const b of bad)k[b[0]]=(k[b[0]]||0)+1;console.log(k);
