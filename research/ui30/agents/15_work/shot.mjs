import {chrome,sleep} from './cdp.mjs'; import fs from 'fs';
const D='D:/ApexOptions/research/ui30/agents/15_work/'; const c=await chrome(9315,D+'prof');
await c.size(1536,864); await c.send('Page.navigate',{url:'http://127.0.0.1:8815/'}); await sleep(20000);
const out={};
for(const [w,o] of (process.argv[3]?JSON.parse(process.argv[3]):[['a',62],['a',430],['c',180]])){
 await fetch(`http://127.0.0.1:8815/sel/${w}/${o}`); await sleep(6000);
 for(const id of process.argv[2]?process.argv[2].split(','):['voicecard','cmt','swatch','phold','agree','tcard']){
  await c.ev(`document.getElementById('${id}').scrollIntoView();1`); await sleep(1200);
  const r=await c.ev(`(()=>{const e=document.getElementById('${id}');if(!e)return null;const b=e.getBoundingClientRect();
   const vis=[...e.querySelectorAll('*')].filter(x=>x.checkVisibility&&x.checkVisibility()&&[...x.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()));
   const small=vis.filter(x=>parseFloat(getComputedStyle(x).fontSize)<12); const cut=vis.filter(x=>x.scrollWidth>x.clientWidth+1&&getComputedStyle(x).overflowX==='hidden');
   const t=e.innerText||'';return {hidden:e.hidden,x:b.x,y:b.y+scrollY,w:b.width,h:b.height,words:t.split(/\\s+/).filter(Boolean).length,small:small.length,texts:vis.length,min:Math.min(...vis.map(x=>parseFloat(getComputedStyle(x).fontSize))),cut:cut.slice(0,4).map(x=>x.innerText.slice(0,50)),anc:(e.parentElement?.closest('details,[hidden]')?.id)||'',t:t.slice(0,2600)}})()`);
  out[`${w}${o}-${id}`]=r;
  if(r&&r.h>5){const s=await c.send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:r.x,y:r.y,width:r.w,height:Math.min(r.h,1400),scale:1}});fs.writeFileSync(`${D}${w}${o}-${id}.png`,Buffer.from(s.data,'base64'));}
 }}
await c.shot(D+'page.png',false);
fs.writeFileSync(D+'shots'+(process.argv[4]||'')+'.json',JSON.stringify(out,null,1)); 
for(const k in out){const r=out[k];console.log(k,r&&{h:r.h|0,y:r.y|0,words:r.words,small:r.small+'/'+r.texts,min:r.min,cut:r.cut,hidden:r.hidden,anc:r.anc})}
await Promise.race([c.close(),sleep(3000)]); process.exit(0);
