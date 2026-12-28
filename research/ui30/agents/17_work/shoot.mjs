import {chrome,sleep} from '../09_work/cdp.mjs'; import fs from 'fs';
const W=new URL('.',import.meta.url).pathname.slice(1).replace(/%20/g,' ');
const c=await chrome(+process.env.CP||9817,W+'chrome'); await c.size(1366,1400);
const tags=process.argv.slice(2);
const SEL=process.env.VC?{voice:'#voicecard',mmap:'#mmap'}:{trigger:'.vortex',trace:'.trace',mmap:'#mmap',shadow:'#shadow',ideas:'.ideas',straddle:'.straddle'};
for(const i of tags){
 console.log(i,JSON.stringify(await (await fetch('http://127.0.0.1:8817/set?i='+i)).json()));
 await c.send('Page.navigate',{url:'http://127.0.0.1:8817/'}); await sleep(9000);
 const r={H:await c.ev('document.documentElement.scrollHeight'),stale:await c.ev("document.getElementById('stale').textContent")};
 for(const k in SEL){ await c.ev(`document.querySelector('${SEL[k]}').scrollIntoView({block:'start'})`); await sleep(1500);
  r[k]=await c.ev(`(()=>{const e=document.querySelector('${SEL[k]}'),b=e.getBoundingClientRect(),t=e.innerText.trim();let cut=[],small=0,min=99;
  e.querySelectorAll('*').forEach(x=>{const own=[...x.childNodes].some(n=>n.nodeType==3&&n.nodeValue.trim());if(!own||!x.getClientRects().length)return;const cs=getComputedStyle(x),f=parseFloat(cs.fontSize);if(f<12)small++;min=Math.min(min,f);if(x.scrollWidth>x.clientWidth+1&&cs.overflowX!='visible'&&cs.display!='inline')cut.push(x.innerText.slice(0,40));});
  return {x:b.x,y:Math.round(b.y+scrollY),w:Math.round(b.width),h:Math.round(b.height),words:t.split(/\\s+/).length,nums:(t.match(/\\d[\\d.,]*/g)||[]).length,small,min,cut:cut.slice(0,8),text:t.slice(0,k_==='ideas'?6000:1500)};})()`.replace("k_",JSON.stringify(k)));
  const b=r[k]; const q=await c.send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false,clip:{x:b.x,y:b.y,width:b.w,height:Math.min(b.h,1300),scale:1}});
  fs.writeFileSync(W+`${k}_${i}.png`,Buffer.from(q.data,'base64'));}
 fs.writeFileSync(W+`m_${i}.json`,JSON.stringify(r,null,1)); }
await c.close(); process.exit(0);
