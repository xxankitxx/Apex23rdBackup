// recorded vs rig: total and which readings counted, same second
const fs=require('fs'),rl=require('readline');const hm=process.argv[2]||'09:3';
const pick=r=>{const a=r.analysis||r;return a;};
async function rd(f){const m=new Map();for await(const l of rl.createInterface({input:fs.createReadStream(f)})){if(!l)continue;let r;try{r=JSON.parse(l)}catch{continue}const k=r.at||r.now||r.t;m.set(k,r);}return m;}
(async()=>{const a=await rd('data/evidence/2026-12-24.jsonl'),b=await rd('research/ui30/rig/run/8801/evidence/2026-12-24.jsonl');
const k=[...b.keys()];console.log(a.size,b.size,k[0],k.at(-1),[...a.keys()][500]);
const x=b.get(k.at(-1));console.log(JSON.stringify(x).slice(0,1800));const y=a.get(k.at(-1))||[...a.values()][500];console.log(JSON.stringify(y).slice(0,1800));})();
