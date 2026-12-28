const fs=require('fs'),rl=require('readline').createInterface({input:fs.createReadStream('D:/ApexOptions/data/evidence/2026-12-24.jsonl')});
const hm=s=>new Date((s+19800)*1000).toISOString().slice(11,23);let p=null;const late={};
rl.on('line',l=>{let r;try{r=JSON.parse(l)}catch{return}
 const d=r.received-r.at;const k=Math.floor((r.at+19800)%86400/900)/4;(late[k]??=[]).push(d);
 if(p&&r.at-p.at>2.5)console.log(hm(p.at),'->',hm(r.at),'gap',(r.at-p.at).toFixed(1),'recv',hm(p.received),hm(r.received),'seq',p.sequence,r.sequence,'skipped',p.skipped,r.skipped,'gaps',p.gaps,r.gaps,'ageRej',p.ageRejected,r.ageRejected,'recov',JSON.stringify(p.recovery),JSON.stringify(r.recovery),r.contract[0],p.contract[0],!!r.trade);
 p=r});
rl.on('close',()=>{for(const k in late){const a=late[k].sort((x,y)=>x-y);console.log(k,a.length,'recv delay med',a[a.length>>1].toFixed(2),'p99',a[Math.floor(a.length*.99)].toFixed(2),'max',a.at(-1).toFixed(2),'min',a[0].toFixed(2))}});
