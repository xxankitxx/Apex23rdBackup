const fs=require('fs'),rl=require('readline').createInterface({input:fs.createReadStream('D:/ApexOptions/data/evidence/2026-12-24.jsonl')});
const T0=Date.parse('2026-12-24T00:00:00+05:30')/1000;let last,ex=0;const c={};const W=[['open',9.25,9.4167],['mid',11,11.3333],['late',12.8424,15.75],['day',9.25,15.75]];const why={};
rl.on('line',l=>{let r;try{r=JSON.parse(l)}catch{return}const s=Math.floor(r.at);if(s===last)return;last=s;const h=(r.at-T0)/3600;
 if(h>10.75&&!ex++)console.log(JSON.stringify(r.prices));
 for(const [w,a,b] of W){if(h<a||h>=b)continue;const k=w+(r.trade?' held':' flat');const m=c[k]??={n:0,empty:0,noscore:0};m.n++;if(!r.prices.length)m.empty++;if(r.halted||!r.prices.some(p=>p[2]!=null))m.noscore++}});
rl.on('close',()=>console.log(JSON.stringify(c,null,1)));
