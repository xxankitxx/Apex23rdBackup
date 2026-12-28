import {chrome,sleep} from './cdp.mjs';
const W='D:/ApexOptions/research/ui30/agents/13_work';
const c=await chrome(9814,W+'/prof5'); await c.size(1366,768);
const J=(m,x='')=>fetch(`http://127.0.0.1:8813/mode/${m}?x=${x}`);
const R="JSON.stringify({hidden:tradeflash.hidden,text:tradeflash.innerText,top:Math.round(tradeflash.getBoundingClientRect().top),w:Math.round(tradeflash.offsetWidth),grid:[getComputedStyle(tradeflash).gridRowStart,getComputedStyle(tradeflash).position],vh:innerHeight})";
for(const [w,h] of [[1366,768],[1920,1000]]){await c.size(w,h);
await J('flat0');await c.send('Page.navigate',{url:'http://127.0.0.1:8813/'});
for(let i=0;i<150;i++){await sleep(400);if(await c.ev("typeof S!=='undefined'&&!!S&&!!S.book"))break;}
await sleep(3000);await J('fresh');
for(let i=0;i<60;i++){if(await c.ev("!tradeflash.hidden"))break;await sleep(150);}
await sleep(700);console.log('entry',w,await c.ev(R));
if(w==1366){await c.shot(W+'/shots/C_entry_first_screen.png');await c.ev("scrollTo(0,tradeflash.getBoundingClientRect().top-300)");await sleep(400);await c.shot(W+'/shots/C_entry_scrolled.png');}}
c.close();setTimeout(()=>process.exit(0),1500);
