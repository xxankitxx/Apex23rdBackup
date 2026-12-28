// per minute after 12:50: halted seconds, factor losses, and AVWAP failures relative to interrupts
const fs=require('fs'),rl=require('readline').createInterface({input:fs.createReadStream('D:/ApexOptions/data/evidence/2026-12-24.jsonl')});
const hm=s=>new Date((s+19800)*1000).toISOString().slice(11,16);let last;const M={};const D={};let cs=null;const since=[];
rl.on('line',l=>{let r;try{r=JSON.parse(l)}catch{return}const sec=Math.floor(r.at);if(sec===last)return;last=sec;const k=hm(sec).slice(0,4)+'0';
 const m=M[k]??={n:0,halt:0,none:0,f:[0,0,0,0,0,0],score:0,held:0};m.n++;if(r.trade)m.held++;
 if(r.halted){m.halt++;if(!r.guard)m.none++;return}
 if(r.reading[2]!=null)m.score++;r.detail.forEach((d,i)=>{if(!(d[1]>0))m.f[i]++});
 if(k>='13:30'&&!cs){cs=1;console.log(JSON.stringify(r).slice(0,3500))}
});
rl.on('close',()=>{for(const k in M){const m=M[k];console.log(k,'rows',m.n,'halted',m.halt,'(lag',m.none+')','score',m.score,'held',m.held,'missing AVWAP/N50/Queue/OI/Levels/Wing',m.f.join('/'))}});
