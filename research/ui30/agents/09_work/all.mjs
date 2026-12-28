import {chrome,sleep} from './cdp.mjs'; import fs from 'fs';
const W='D:/ApexOptions/research/ui30/agents/09_work'; const js=fs.readFileSync(W+'/measure.js','utf8');
const m=process.argv[2]; const sizes=[[1280,720,1],[1366,768,1],[1536,864,1.25],[1920,1080,1],[2560,1440,1]].filter(x=>m!=='orb'||x[0]===1366); 
const c=await chrome(+(process.argv[3]||9809),W+'/prof_'+m); await c.send('Runtime.enable');
await fetch('http://127.0.0.1:8809/mode/'+m);await c.size(1366,768);await c.send('Page.navigate',{url:'http://127.0.0.1:8809/'});await sleep(20000);
for(const [w,h,s] of sizes){const t=Date.now();await c.size(w,h,s);await c.ev('scrollTo(0,0)');await sleep(1500);await c.shot(`${W}/shots2/${m}_${w}.png`);
 await c.ev(`(()=>{const s=document.createElement('style');s.id='cv';s.textContent='*{content-visibility:visible!important}';document.head.append(s)})()`);await sleep(1200);
 const r=JSON.parse(await c.ev(js));fs.writeFileSync(`${W}/out2_${m}_${w}.json`,JSON.stringify(r));console.log(m,w,r.doc,Date.now()-t);
 if(w===1366&&m!=='orb')for(let i=1;i*650<r.doc&&i<20;i++){await c.ev(`scrollTo(0,${i*650-150})`);await sleep(250);await c.shot(`${W}/shots2/${m}_s${String(i).padStart(2,'0')}.png`)}
 await c.ev(`document.getElementById('cv').remove()`);}
await c.close();process.exit(0);
