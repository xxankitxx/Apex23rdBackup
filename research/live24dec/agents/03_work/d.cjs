const fs=require('fs'),rl=require('readline').createInterface({input:fs.createReadStream('D:/ApexOptions/data/evidence/2026-12-24.jsonl')});
const T0=Date.parse('2026-12-24T00:00:00+05:30')/1000;let last;const W={open:[9.25,9.4167],mid:[11,11.3333],late:[12.8424,15.75],day:[9.25,15.75]};const A={};
rl.on('line',l=>{let r;try{r=JSON.parse(l)}catch{return}const s=Math.floor(r.at);if(s===last)return;last=s;const h=(r.at-T0)/3600;
for(const w in W){if(h<W[w][0]||h>=W[w][1])continue;const a=A[w]??={n:0,lag:0,guard:0,f:[0,0,0,0,0,0],prem:0,held:0};a.n++;if(r.trade)a.held++;
 if(r.halted)r.guard?a.guard++:a.lag++;r.detail.forEach((d,i)=>{if(r.halted||!(d[1]>0))a.f[i]++});if(r.halted||!r.prices.some(p=>p[7]!=null||p[6]!=null||p[2]!=null))a.prem++}});
rl.on('close',()=>console.log(JSON.stringify(A)));
