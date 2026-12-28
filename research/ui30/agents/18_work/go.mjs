import {chrome,sleep} from './cdp.mjs';import fs from 'fs';
const c=await chrome(9818,'D:/ApexOptions/research/ui30/agents/18_work/ch');const M=fs.readFileSync('measure.js','utf8');
const [,,sc,tag,...sizes]=process.argv;
for(const [i,z] of sizes.entries()){const [w,h]=z.split('x').map(Number);await c.size(w,h);
 if(!i){await c.send('Page.navigate',{url:'http://127.0.0.1:8818/?scenario='+sc});await sleep(16000);}
 await c.ev(`(()=>{const s=document.createElement('style');s.textContent='*{content-visibility:visible!important}';document.head.append(s)})()`);await sleep(1500);
 const r=await c.ev(M);fs.writeFileSync(`m_${tag}_${w}.json`,JSON.stringify(r));for(const k in r)console.log(w,k,JSON.stringify(r[k]));
 for(const k of ['ladder','oimap','heavy','trades','books','tape']){const b=await c.ev(`(()=>{const r=document.querySelector('.${k}').getBoundingClientRect();return [r.left+scrollX,r.top+scrollY,r.width,Math.min(r.height,1500)]})()`);
  let p;for(let q=0;q<6&&!p;q++)try{p=await c.send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:b[0],y:b[1],width:b[2],height:b[3],scale:1}});}catch{await sleep(1500);}if(!p){console.log('no picture',k);continue;}fs.writeFileSync(`p_${tag}_${w}_${k}.png`,Buffer.from(p.data,'base64'));}
 console.log('VOICE',await c.ev(`document.querySelector('#voicecard')?.innerText.slice(0,700)`));console.log('CHAMP',await c.ev(`['champ','refused','verdict'].map(i=>i+': '+(document.getElementById(i)?.textContent||'').slice(0,300)).join('\\n')`));
 if(!i)fs.writeFileSync(`t_${tag}.txt`,await c.ev(`['ladder','oimap','heavy','trades','books','tape'].map(k=>'## '+k+'\\n'+document.querySelector('.'+k).innerText).join('\\n')`));}
await c.close();process.exit(0);
